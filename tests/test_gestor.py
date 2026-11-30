"""Integración de los TAD con un doble de la frontera MySQL."""
import unittest
from datetime import date
from unittest.mock import create_autospec

from src.gestor import GestorInventario
from src.modelos import Lote, Medicamento, Movimiento, Sede
from src.persistencia import PersistenciaMySQL, RegistroDuplicadoError, ReferenciaInexistenteError


class TestGestor(unittest.TestCase):
    def setUp(self):
        self.repo = create_autospec(PersistenciaMySQL, instance=True)
        self.med = Medicamento("M1", "Simulado")
        self.lote = Lote("L2", "M1", "A", date(2027, 1, 10), 5)
        self.repo.cargar_estado.return_value = {
            "medicamentos": [self.med], "sedes": [Sede(s) for s in "ABC"],
            "lotes": [(self.lote, 1)], "solicitudes": [], "movimientos": [],
            "conexiones": [("A", "B", True), ("B", "C", False)],
            "siguiente_orden_solicitud": 8,
        }
        self.g = GestorInventario(self.repo)

    def test_hash_y_alta_confirmada(self):
        self.assertIs(self.g.buscar_medicamento("M1"), self.med)
        with self.assertRaises(RegistroDuplicadoError):
            self.g.registrar_medicamento(self.med)
        self.repo.guardar_medicamento.assert_not_called()
        nuevo = Medicamento("M2", "Otro")
        self.repo.guardar_medicamento.side_effect = RuntimeError("fallo SQL")
        with self.assertRaises(RuntimeError):
            self.g.registrar_medicamento(nuevo)
        self.assertIsNone(self.g.buscar_medicamento("M2"))
        self.repo.guardar_medicamento.side_effect = None
        self.g.registrar_medicamento(nuevo)
        self.assertIs(self.g.buscar_medicamento("M2"), nuevo)

    def test_cp15_indices_y_reposicion_con_secuencia_original(self):
        otro = Lote("L1", "M1", "A", self.lote.vencimiento, 3)
        self.repo.guardar_lote.return_value = 2
        self.g.registrar_lote(otro)
        self.assertEqual(self.g.listar_lotes(), [otro, self.lote])
        self.assertIs(self.g.proximo(), self.lote)
        self.repo.registrar_movimiento.return_value = Movimiento("OP1", "L2", -5, 5, 0)
        self.g.mover("OP1", "L2", -5)
        self.assertIs(self.g.proximo(), otro)
        self.assertEqual(self.g.stock("M1", "A"), 3)
        self.assertEqual(self.g.alertas(3), [("M1", "A", 3)])
        self.repo.registrar_movimiento.return_value = Movimiento("OP2", "L2", 2, 0, 2)
        self.g.mover("OP2", "L2", 2)
        self.assertIs(self.g.proximo(), self.lote)
        self.assertEqual(self.g.listar_lotes()[1].cantidad, 2)
        self.assertEqual(self.g.alertas(3), [])

    def test_rechazo_no_cambia_saldo_ni_prioridad(self):
        for error in [ValueError("Stock insuficiente"), RegistroDuplicadoError("Duplicado"),
                      RuntimeError("fallo SQL")]:
            self.repo.registrar_movimiento.side_effect = error
            with self.assertRaises(type(error)):
                self.g.mover("OP", "L2", -8)
            self.assertEqual(self.g.stock("M1", "A"), 5)
            self.assertIs(self.g.proximo(), self.lote)
        self.assertEqual(len(self.g.bitacora), 2)

    def test_lote_inactivo_y_referencia_desconocida(self):
        self.g.cambiar_estado_lote("L2", False)
        self.assertIsNone(self.g.proximo())
        self.assertEqual(self.g.alertas(0), [("M1", "A", 0)])
        self.g.cambiar_estado_lote("L2", True)
        self.assertIs(self.g.proximo(), self.lote)
        with self.assertRaises(ReferenciaInexistenteError):
            self.g.registrar_lote(Lote("L3", "M99", "A", self.lote.vencimiento, 1))
        self.repo.guardar_lote.assert_not_called()

    def test_cola_con_fallo_y_orden_historico(self):
        primera = self.g.encolar_solicitud("S8", "A", "M1", 1)
        segunda = self.g.encolar_solicitud("S9", "B", "M1", 1)
        self.assertEqual((primera.orden, segunda.orden), (8, 9))
        self.repo.atender_solicitud.side_effect = RuntimeError("fallo SQL")
        with self.assertRaises(RuntimeError):
            self.g.atender()
        self.repo.atender_solicitud.side_effect = None
        self.assertIs(self.g.atender(), primera)
        self.assertIs(self.g.atender(), segunda)
        self.assertIsNone(self.g.atender())
        self.assertEqual(self.g.stock("M1", "A"), 5)

    def test_red_tras_recarga_y_bloqueo(self):
        self.assertEqual(self.g.bfs("A"), ["A", "B"])
        self.assertEqual(self.g.aisladas(), ["C"])
        self.g.conectar("B", "C")
        self.assertEqual(self.g.dfs("A"), ["A", "B", "C"])
        self.repo.bloquear_conexion.return_value = True
        self.assertTrue(self.g.bloquear("C", "B"))
        self.assertEqual(self.g.aisladas(), ["C"])

    def test_recarga_fallida_conserva_estado_anterior(self):
        self.repo.cargar_estado.return_value["conexiones"] = [("A", "Z", True)]
        with self.assertRaises(KeyError):
            self.g.recargar()
        self.assertEqual(self.g.bfs("A"), ["A", "B"])
        self.assertIs(self.g.proximo(), self.lote)
