"""Pruebas de recursos/transacciones y de integración en una base *_test.

Integración: configurar FARMACIAS_TEST_DB y FARMACIAS_DB_HOST/USER/PASSWORD/PORT.
La base debe existir y ser exclusiva: se vacían sus seis tablas entre casos.
Sin FARMACIAS_TEST_DB, los casos reales se omiten explícitamente.
"""
import os
from datetime import date
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock, patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import pymysql
from pymysql.cursors import DictCursor
from src.avl import ArbolLotes
from src.hash import HashMedicamentos
from src.modelos import Medicamento, Sede, Lote, Solicitud
from src.persistencia import PersistenciaMySQL, RegistroDuplicadoError, ReferenciaInexistenteError


class TestTransacciones(unittest.TestCase):
    def setUp(self):
        self.repo = PersistenciaMySQL(base_datos='farmacias_test')
        self.conexion = MagicMock()
        self.cursor = self.conexion.cursor.return_value.__enter__.return_value
        self.parche = patch.object(self.repo, 'conectar', return_value=self.conexion)
        self.parche.start()
        self.addCleanup(self.parche.stop)

    def test_confirmacion_y_cierre(self):
        self.repo.guardar_medicamento(Medicamento('M1', 'Simulado'))
        self.conexion.commit.assert_called_once()
        self.conexion.rollback.assert_not_called()
        self.conexion.cursor.return_value.__exit__.assert_called_once()
        self.conexion.close.assert_called_once()

    def test_fallo_al_confirmar_revierte_y_cierra(self):
        self.conexion.commit.side_effect = pymysql.OperationalError(2013, 'Conexión perdida')
        with self.assertRaises(pymysql.OperationalError):
            self.repo.guardar_sede(Sede('A'))
        self.conexion.rollback.assert_called_once()
        self.conexion.close.assert_called_once()

    def test_duplicado_traducido_sin_ocultar_causa(self):
        self.cursor.execute.side_effect = pymysql.IntegrityError(1062, 'Duplicado')
        with self.assertRaises(RegistroDuplicadoError) as caso:
            self.repo.guardar_sede(Sede('A'))
        self.assertIsInstance(caso.exception.__cause__, pymysql.IntegrityError)
        self.conexion.commit.assert_not_called()
        self.conexion.rollback.assert_called_once()

    def test_entrada_invalida_no_abre_conexion(self):
        with self.assertRaises(ValueError):
            self.repo.registrar_movimiento('OP1', 'L1', True)
        self.repo.conectar.assert_not_called()

    def test_recuperacion_usa_una_conexion_y_conserva_tipos_y_secuencia(self):
        self.cursor.fetchall.side_effect = [
            [{'id_medicamento': 'M1', 'denominacion': 'Simulado'}],
            [{'id': 'A'}],
            [{'id_lote': 'L2', 'id_medicamento': 'M1', 'sede': 'A',
              'vencimiento': date(2027, 1, 10), 'cantidad': 0, 'activo': 0,
              'secuencia_alta': 12}],
            [],
            [{'origen': 'A', 'destino': 'B', 'activa': 0}],
            [],
        ]
        self.cursor.fetchone.return_value = {'siguiente': 42}
        estado = self.repo.cargar_estado()
        self.repo.conectar.assert_called_once()
        lote, secuencia = estado['lotes'][0]
        self.assertEqual(lote.vencimiento, date(2027, 1, 10))
        self.assertFalse(lote.activo)
        self.assertEqual(secuencia, 12)
        self.assertEqual(estado['conexiones'], [('A', 'B', False)])
        self.assertEqual(estado['siguiente_orden_solicitud'], 42)
        comandos = [llamada.args[0] for llamada in self.cursor.execute.call_args_list]
        self.assertEqual(comandos[:2], [
            'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ',
            'START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY'])
        self.conexion.commit.assert_not_called()
        self.conexion.close.assert_called_once()


# ---------------------------------------------------------------------------
# CONFIGURACIÓN AUTOMÁTICA PARA EVITAR EL "SKIPPED" EN TERMINALES NUEVAS
# ---------------------------------------------------------------------------
TEST_DB_DEFAULT = os.getenv('FARMACIAS_TEST_DB', 'control_inventario_farmacias_test')
TEST_PASS_DEFAULT = os.getenv('FARMACIAS_DB_PASSWORD', 'admin')


@unittest.skipUnless(TEST_DB_DEFAULT,
                     'Integración MySQL no ejecutada')
class TestPersistenciaMySQL(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = TEST_DB_DEFAULT
        if not base.endswith('_test'):
            raise ValueError('La base de pruebas debe terminar en _test; no usar inventario real')
        cls.config = dict(host=os.getenv('FARMACIAS_DB_HOST', '127.0.0.1'),
                          usuario=os.getenv('FARMACIAS_DB_USER', 'root'),
                          password=TEST_PASS_DEFAULT,
                          puerto=int(os.getenv('FARMACIAS_DB_PORT', '3306')),
                          base_datos=base)
        cls.repo = PersistenciaMySQL(**cls.config)
        
        # Solo DDL de tablas: nunca ejecutar CREATE DATABASE ni USE del script.
        sql = (RAIZ / 'sql/esquema.sql').read_text(encoding='utf-8-sig')
        sql = '\n'.join(linea for linea in sql.splitlines() if not linea.lstrip().startswith('--'))
        conexion = cls.repo.conectar()
        try:
            with conexion.cursor() as cursor:
                for sentencia in sql.split(';'):
                    if sentencia.strip().startswith('CREATE TABLE'):
                        cursor.execute(sentencia)
            conexion.commit()
        finally:
            conexion.close()

    def setUp(self):
        self.limpiar()
        self.addCleanup(self.limpiar)
        self.repo.guardar_medicamento(Medicamento('M1', 'Medicamento simulado'))
        for id_sede in ('A', 'B', 'C'):
            self.repo.guardar_sede(Sede(id_sede))

    def limpiar(self):
        with self.repo._sesion(escritura=True) as cursor:
            for tabla in ('movimientos', 'solicitudes', 'conexiones', 'lotes', 'sedes', 'medicamentos'):
                cursor.execute('DELETE FROM ' + tabla)

    def lote(self, id_lote='L1', cantidad=5):
        return Lote(id_lote, 'M1', 'A', date(2027, 1, 10), cantidad)

    def test_guardado_recuperacion_y_ausencias(self):
        original = self.lote()
        secuencia = self.repo.guardar_lote(original)
        recuperado = PersistenciaMySQL(**self.config).buscar_lote('L1')
        self.assertEqual(recuperado.clave, original.clave)
        self.assertEqual(recuperado.cantidad, 5)
        self.assertTrue(recuperado.activo)
        self.assertGreater(secuencia, 0)
        self.assertIsNone(self.repo.buscar_lote('L99'))
        self.assertIsNone(self.repo.buscar_medicamento('M99'))

    def test_duplicados_y_referencia_inexistente(self):
        with self.assertRaises(RegistroDuplicadoError):
            self.repo.guardar_medicamento(Medicamento('M1', 'Reemplazo'))
        with self.assertRaises(ReferenciaInexistenteError):
            self.repo.guardar_lote(Lote('L1', 'M99', 'A', date(2027, 1, 10), 1))
        self.assertEqual(self.repo.buscar_medicamento('M1').denominacion, 'Medicamento simulado')
        self.assertEqual(self.repo.listar_lotes(), [])

    def test_movimiento_confirmado_e_id_repetido(self):
        self.repo.guardar_lote(self.lote())
        movimiento = self.repo.registrar_movimiento('OP1', 'L1', -4)
        self.assertEqual((movimiento.saldo_anterior, movimiento.saldo_posterior), (5, 1))
        with self.assertRaises(RegistroDuplicadoError):
            self.repo.registrar_movimiento('OP1', 'L1', -4)
        self.assertEqual(self.repo.buscar_lote('L1').cantidad, 1)
        self.assertEqual(len(self.repo.listar_movimientos()), 1)

    def test_stock_insuficiente_e_inactivo_no_dejan_movimiento(self):
        self.repo.guardar_lote(self.lote(cantidad=3))
        with self.assertRaises(ValueError):
            self.repo.registrar_movimiento('OP1', 'L1', -4)
        self.repo.cambiar_estado_lote('L1', False)
        self.repo.cambiar_estado_lote('L1', False)  # Repetir el estado es válido.
        with self.assertRaises(ValueError):
            self.repo.registrar_movimiento('OP2', 'L1', 1)
        self.assertEqual(self.repo.buscar_lote('L1').cantidad, 3)
        self.assertEqual(self.repo.listar_movimientos(), [])
        self.assertEqual(self.repo.consultar_stock('M1', 'A'), 0)

    def test_cp17_fallo_despues_de_actualizar_revierte_ambas_escrituras(self):
        self.repo.guardar_lote(self.lote())
        original = self.repo.conectar

        class CursorConFallo(DictCursor):
            def execute(self, query, args=None):
                if query.startswith('INSERT INTO movimientos'):
                    raise RuntimeError('Fallo simulado antes de registrar movimiento')
                return super().execute(query, args)

        def conectar_con_fallo():
            conexion = original()
            conexion.cursorclass = CursorConFallo
            return conexion

        with patch.object(self.repo, 'conectar', side_effect=conectar_con_fallo):
            with self.assertRaises(RuntimeError):
                self.repo.registrar_movimiento('OP1', 'L1', -4)
        otra = PersistenciaMySQL(**self.config)
        self.assertEqual(otra.buscar_lote('L1').cantidad, 5)
        self.assertEqual(otra.listar_movimientos(), [])

    def test_solicitudes_reserva_y_despacho_en_dos_lotes(self):
        from datetime import timedelta
        fecha = date.today() + timedelta(days=20)
        self.repo.guardar_lote(Lote("primero", "M1", "A", fecha, 2))
        self.repo.guardar_lote(Lote("segundo", "M1", "A", fecha + timedelta(days=1), 4))
        with self.assertRaises(ValueError):
            self.repo.guardar_solicitud(Solicitud("excesiva", "A", "M1", 100, 1))
        self.repo.guardar_solicitud(Solicitud("pedido", "A", "M1", 4, 1))
        with self.assertRaises(ValueError):
            self.repo.guardar_solicitud(Solicitud("otra", "A", "M1", 3, 2))
        movimientos = self.repo.atender_solicitud("pedido")
        self.assertEqual([(m.id_lote, m.delta) for m in movimientos],
                         [("primero", -2), ("segundo", -2)])
        self.assertEqual(self.repo.consultar_stock("M1", "A"), 2)
        with self.assertRaises(ValueError):
            self.repo.atender_solicitud("pedido")
        self.assertEqual(len(self.repo.listar_movimientos()), 2)

    def test_cp16_recupera_fifo_bloqueo_aislados_y_siguiente_orden(self):
        self.repo.guardar_lote(self.lote("FIFO-STOCK"))
        self.repo.guardar_solicitud(Solicitud('S1', 'A', 'M1', 1, 1))
        self.repo.guardar_solicitud(Solicitud('S2', 'A', 'M1', 1, 2))
        self.repo.atender_solicitud('S1')
        self.repo.guardar_conexion('A', 'B')
        self.repo.guardar_conexion('C', 'B')
        self.assertTrue(self.repo.bloquear_conexion('B', 'C'))
        estado = PersistenciaMySQL(**self.config).cargar_estado()
        self.assertEqual([s.id for s in estado['solicitudes']], ['S2'])
        self.assertEqual(estado['siguiente_orden_solicitud'], 3)
        from src.grafo import GrafoFarmacias
        grafo = GrafoFarmacias()
        for sede in estado['sedes']:
            grafo.agregar_sede(sede.id)
        for a, b, activa in estado['conexiones']:
            if activa:
                grafo.conectar(a, b)
        self.assertEqual(grafo.bfs('A'), ['A', 'B'])
        self.assertEqual(grafo.aisladas(), ['C'])
        self.repo.atender_solicitud('S2')
        self.assertEqual(self.repo.cargar_estado()['siguiente_orden_solicitud'], 3)

    def test_cp19_reconstruye_avl_con_identidad_y_secuencia_original(self):
        s2 = self.repo.guardar_lote(self.lote('L2'))
        s1 = self.repo.guardar_lote(self.lote('L1'))
        estado = PersistenciaMySQL(**self.config).cargar_estado()
        arbol, tabla = ArbolLotes(), HashMedicamentos()
        for lote, secuencia in estado['lotes']:
            tabla.insertar(lote.id_lote, lote)
            arbol.insertar(lote)
        self.assertEqual([l.id_lote for l in arbol.en_orden()], ['L1', 'L2'])
        self.assertEqual([(l.id_lote, s) for l, s in estado['lotes']], [('L2', s2), ('L1', s1)])
        self.assertLess(s2, s1)
        self.assertIs(arbol.en_orden()[0], tabla.buscar('L1'))
        self.assertTrue(arbol.validar_balance())

    def test_instantanea_no_mezcla_un_alta_concurrente(self):
        original = self.repo.conectar
        escritor = PersistenciaMySQL(**self.config)
        alta = self.lote('L_NUEVO')

        class CursorConcurrente(DictCursor):
            def execute(self, query, args=None):
                if query == 'SELECT * FROM lotes ORDER BY secuencia_alta':
                    escritor.guardar_lote(alta)
                return super().execute(query, args)

        def conectar_intercalado():
            conexion = original()
            conexion.cursorclass = CursorConcurrente
            return conexion

        with patch.object(self.repo, 'conectar', side_effect=conectar_intercalado):
            estado = self.repo.cargar_estado()
        self.assertEqual(estado['lotes'], [])
        self.assertIsNotNone(escritor.buscar_lote('L_NUEVO'))


if __name__ == '__main__':
    unittest.main(verbosity=2)