"""Persistencia MySQL: operaciones atómicas y recuperación de los TAD.

El gestor publica los cambios en memoria después de confirmar cada escritura.
No se comparten conexiones entre peticiones y no se construyen índices aquí.
"""
import os
from uuid import uuid4
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, TypedDict

import pymysql
from pymysql.connections import Connection
from pymysql.cursors import DictCursor

from src.datos import DatosIniciales
from src.modelos import Medicamento, Sede, Lote, Movimiento, Solicitud, _texto


class RegistroDuplicadoError(ValueError):
    """ID u orden ya registrado; la ruta puede responder HTTP 409."""


class ReferenciaInexistenteError(ValueError):
    """Una referencia del registro no existe."""


class EstadoInventario(TypedDict):
    medicamentos: list[Medicamento]
    sedes: list[Sede]
    lotes: list[tuple[Lote, int]]
    solicitudes: list[Solicitud]
    conexiones: list[tuple[str, str, bool]]
    movimientos: list[Movimiento]
    siguiente_orden_solicitud: int


def _lote(fila: dict[str, Any]) -> Lote:
    return Lote(fila['id_lote'], fila['id_medicamento'], fila['sede'],
                fila['vencimiento'], fila['cantidad'], bool(fila['activo']))


def _solicitud(fila: dict[str, Any]) -> Solicitud:
    return Solicitud(fila['id'], fila['sede'], fila['medicamento'],
                     fila['cantidad'], fila['orden'])


def _movimiento(fila: dict[str, Any]) -> Movimiento:
    return Movimiento(fila['id_op'], fila['id_lote'], fila['delta'],
                      fila['saldo_anterior'], fila['saldo_posterior'])


class PersistenciaMySQL:
    def __init__(self, host: str = 'localhost', usuario: str = 'root',
                 password: str | None = None, puerto: int = 3306,
                 base_datos: str | None = None) -> None:
        self.host = _texto(host, 'host')
        self.usuario = _texto(usuario, 'usuario')
        # Por defecto usa 'admin1' o la variable de entorno si existe
        self.password = password or os.getenv("FARMACIAS_DB_PASSWORD", "admin1")
        if type(puerto) is not int or not 1 <= puerto <= 65535:
            raise ValueError('El puerto debe estar entre 1 y 65535')
        self.puerto = puerto
        
        # Soporta base de datos normal o la de pruebas (terminada en _test) automáticamente
        db_default = os.getenv("FARMACIAS_TEST_DB") or os.getenv("FARMACIAS_DB", "control_inventario_farmacias")
        self.base_datos = _texto(base_datos or db_default, 'base_datos')

    def conectar(self) -> Connection:
        return pymysql.connect(host=self.host, user=self.usuario,
                               password=self.password, port=self.puerto,
                               database=self.base_datos, charset='utf8mb4',
                               cursorclass=DictCursor, autocommit=False,
                               connect_timeout=5)

    @contextmanager
    def _sesion(self, escritura: bool = False,
                instantanea: bool = False) -> Iterator[DictCursor]:
        conexion = self.conectar()
        try:
            with conexion.cursor() as cursor:
                if instantanea:
                    cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
                    cursor.execute('START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY')
                yield cursor
                if escritura:
                    conexion.commit()
                else:
                    conexion.rollback()  # Finaliza también la transacción de lectura.
        except pymysql.IntegrityError as error:
            conexion.rollback()
            if error.args[0] == 1062:
                raise RegistroDuplicadoError('ID u orden ya registrado') from error
            if error.args[0] == 1452:
                raise ReferenciaInexistenteError('Referencia inexistente') from error
            raise
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def _consultar(self, sql: str, datos: tuple = ()) -> list[dict[str, Any]]:
        with self._sesion() as cursor:
            cursor.execute(sql, datos)
            return list(cursor.fetchall())

    def comprobar_conexion(self) -> str:
        return self._consultar('SELECT VERSION() AS version')[0]['version']

    def guardar_medicamento(self, medicamento: Medicamento) -> None:
        if not isinstance(medicamento, Medicamento):
            raise TypeError('Se esperaba un Medicamento')
        with self._sesion(escritura=True) as cursor:
            cursor.execute('INSERT INTO medicamentos (id_medicamento, denominacion) '
                           'VALUES (%s, %s)',
                           (medicamento.id_medicamento, medicamento.denominacion))

    def buscar_medicamento(self, id_medicamento: str) -> Medicamento | None:
        filas = self._consultar('SELECT id_medicamento, denominacion FROM medicamentos '
                                'WHERE id_medicamento = %s',
                                (_texto(id_medicamento, 'id_medicamento'),))
        return Medicamento(**filas[0]) if filas else None

    def listar_medicamentos(self) -> list[Medicamento]:
        return [Medicamento(**f) for f in self._consultar(
            'SELECT id_medicamento, denominacion FROM medicamentos ORDER BY id_medicamento')]

    def guardar_sede(self, sede: Sede) -> None:
        if not isinstance(sede, Sede):
            raise TypeError('Se esperaba una Sede')
        with self._sesion(escritura=True) as cursor:
            cursor.execute('INSERT INTO sedes (id) VALUES (%s)', (sede.id,))

    def listar_sedes(self) -> list[Sede]:
        return [Sede(f['id']) for f in self._consultar('SELECT id FROM sedes ORDER BY id')]

    def guardar_lote(self, lote: Lote) -> int:
        """Devuelve la secuencia SQL; el gestor comparte el lote con los índices."""
        if not isinstance(lote, Lote):
            raise TypeError('Se esperaba un Lote')
        with self._sesion(escritura=True) as cursor:
            cursor.execute('INSERT INTO lotes '
                           '(id_lote,id_medicamento,sede,vencimiento,cantidad,activo) '
                           'VALUES (%s,%s,%s,%s,%s,%s)',
                           (lote.id_lote, lote.id_medicamento, lote.sede,
                            lote.vencimiento, lote.cantidad, lote.activo))
            secuencia = int(cursor.lastrowid)
        return secuencia

    def buscar_lote(self, id_lote: str) -> Lote | None:
        filas = self._consultar('SELECT * FROM lotes WHERE id_lote = %s',
                                (_texto(id_lote, 'id_lote'),))
        return _lote(filas[0]) if filas else None

    def listar_lotes(self) -> list[tuple[Lote, int]]:
        # Orden de reconstrucción, no sustituye el listado web mediante el AVL.
        return [(_lote(f), int(f['secuencia_alta'])) for f in self._consultar(
            'SELECT * FROM lotes ORDER BY secuencia_alta')]

    def cambiar_estado_lote(self, id_lote: str, activo: bool) -> None:
        id_lote = _texto(id_lote, 'id_lote')
        if type(activo) is not bool:
            raise TypeError('El estado debe ser booleano')
        with self._sesion(escritura=True) as cursor:
            cursor.execute('SELECT id_lote FROM lotes WHERE id_lote=%s FOR UPDATE', (id_lote,))
            if cursor.fetchone() is None:
                raise KeyError(id_lote)
            cursor.execute('UPDATE lotes SET activo=%s WHERE id_lote=%s', (activo, id_lote))

    def registrar_movimiento(self, id_op: str, id_lote: str, delta: int) -> Movimiento:
        """Bloquea el saldo y confirma movimiento y actualización juntos.

        Un ID repetido se rechaza sin volver a descontar. Un fallo no cambia SQL
        ni el Lote en memoria, que esta clase nunca modifica.
        """
        id_op, id_lote = _texto(id_op, 'id_op'), _texto(id_lote, 'id_lote')
        if type(delta) is not int or delta == 0:
            raise ValueError('El movimiento debe ser un entero distinto de cero')
        with self._sesion(escritura=True) as cursor:
            cursor.execute('SELECT cantidad,activo FROM lotes WHERE id_lote=%s FOR UPDATE',
                           (id_lote,))
            fila = cursor.fetchone()
            if fila is None:
                raise KeyError(id_lote)
            cursor.execute('SELECT id_op FROM movimientos WHERE id_op=%s', (id_op,))
            if cursor.fetchone() is not None:
                raise RegistroDuplicadoError('Operación duplicada')
            if not fila['activo']:
                raise ValueError('Lote inactivo')
            if fila['cantidad'] + delta < 0:
                raise ValueError('Stock insuficiente')
            movimiento = Movimiento(id_op, id_lote, delta, fila['cantidad'],
                                    fila['cantidad'] + delta)
            cursor.execute('UPDATE lotes SET cantidad=%s WHERE id_lote=%s',
                           (movimiento.saldo_posterior, id_lote))
            cursor.execute('INSERT INTO movimientos '
                           '(id_op,id_lote,delta,saldo_anterior,saldo_posterior) '
                           'VALUES (%s,%s,%s,%s,%s)',
                           (id_op, id_lote, delta, movimiento.saldo_anterior,
                            movimiento.saldo_posterior))
        return movimiento

    def listar_movimientos(self) -> list[Movimiento]:
        return [_movimiento(f) for f in self._consultar(
            'SELECT * FROM movimientos ORDER BY id_op')]

    def consultar_stock(self, id_medicamento: str, sede: str) -> int:
        filas = self._consultar('SELECT COALESCE(SUM(cantidad),0) AS total FROM lotes '
                                'WHERE id_medicamento=%s AND sede=%s AND activo=TRUE AND vencimiento>=CURRENT_DATE',
                                (_texto(id_medicamento, 'id_medicamento'), _texto(sede, 'sede')))
        return int(filas[0]['total'])

    @staticmethod
    def _lotes_despachables(cursor, sede, medicamento):
        cursor.execute(
            "SELECT id_lote,cantidad FROM lotes WHERE sede=%s AND id_medicamento=%s "
            "AND activo=TRUE AND cantidad>0 AND vencimiento>=CURRENT_DATE "
            "ORDER BY vencimiento,secuencia_alta FOR UPDATE", (sede, medicamento))
        return cursor.fetchall()

    def guardar_solicitud(self, solicitud: Solicitud) -> None:
        if not isinstance(solicitud, Solicitud):
            raise TypeError('Se esperaba una Solicitud')
        with self._sesion(escritura=True) as cursor:
            lotes = self._lotes_despachables(cursor, solicitud.sede, solicitud.medicamento)
            cursor.execute("SELECT cantidad FROM solicitudes WHERE sede=%s AND medicamento=%s "
                           "AND atendida=FALSE FOR UPDATE", (solicitud.sede, solicitud.medicamento))
            comprometido = sum(fila["cantidad"] for fila in cursor.fetchall())
            libre = max(0, sum(l["cantidad"] for l in lotes) - comprometido)
            if solicitud.cantidad > libre:
                raise ValueError(f"Stock disponible para nuevas solicitudes: {libre} unidades.")
            cursor.execute('INSERT INTO solicitudes '
                           '(id,sede,medicamento,cantidad,orden,atendida) '
                           'VALUES (%s,%s,%s,%s,%s,FALSE)',
                           (solicitud.id, solicitud.sede, solicitud.medicamento,
                            solicitud.cantidad, solicitud.orden))

    def listar_solicitudes(self, solo_pendientes: bool = True) -> list[Solicitud]:
        filtro = ' WHERE atendida=FALSE' if solo_pendientes else ''
        return [_solicitud(f) for f in self._consultar(
            'SELECT * FROM solicitudes' + filtro + ' ORDER BY orden,id')]

    def atender_solicitud(self, id_solicitud: str) -> list[Movimiento]:
        with self._sesion(escritura=True) as cursor:
            cursor.execute("SELECT id,sede,medicamento,cantidad FROM solicitudes "
                           "WHERE atendida=FALSE ORDER BY orden LIMIT 1 FOR UPDATE")
            pedido = cursor.fetchone()
            if not pedido or pedido["id"] != id_solicitud:
                raise ValueError("La solicitud ya no está al frente de la cola.")
            lotes = self._lotes_despachables(cursor, pedido["sede"], pedido["medicamento"])
            restante = pedido["cantidad"]
            if sum(l["cantidad"] for l in lotes) < restante:
                raise ValueError(f"Stock insuficiente para {id_solicitud}. Repón stock en "
                                 f"{pedido['sede']} para {pedido['medicamento']}. Sigue pendiente.")
            movimientos = []
            for lote in lotes:
                salida = min(restante, lote["cantidad"])
                saldo = lote["cantidad"] - salida
                mov = Movimiento("FIFO-" + uuid4().hex, lote["id_lote"], -salida,
                                 lote["cantidad"], saldo)
                cursor.execute("UPDATE lotes SET cantidad=%s WHERE id_lote=%s", (saldo, mov.id_lote))
                cursor.execute("INSERT INTO movimientos "
                               "(id_op,id_lote,delta,saldo_anterior,saldo_posterior) "
                               "VALUES (%s,%s,%s,%s,%s)",
                               (mov.id_op,mov.id_lote,mov.delta,mov.saldo_anterior,saldo))
                movimientos.append(mov)
                restante -= salida
                if restante == 0:
                    break
            cursor.execute("UPDATE solicitudes SET atendida=TRUE WHERE id=%s", (id_solicitud,))
        return movimientos

    @staticmethod
    def _enlace(origen: str, destino: str) -> tuple[str, str]:
        origen, destino = _texto(origen, 'origen'), _texto(destino, 'destino')
        if origen == destino:
            raise ValueError('Las sedes deben ser diferentes')
        return (origen, destino) if origen < destino else (destino, origen)

    def guardar_conexion(self, origen: str, destino: str) -> None:
        enlace = self._enlace(origen, destino)
        with self._sesion(escritura=True) as cursor:
            cursor.execute('INSERT INTO conexiones (origen,destino,activa) VALUES (%s,%s,TRUE) '
                           'ON DUPLICATE KEY UPDATE activa=TRUE', enlace)

    def bloquear_conexion(self, origen: str, destino: str) -> bool:
        enlace = self._enlace(origen, destino)
        with self._sesion(escritura=True) as cursor:
            cursor.execute('UPDATE conexiones SET activa=FALSE '
                           'WHERE origen=%s AND destino=%s AND activa=TRUE', enlace)
            bloqueada = cursor.rowcount == 1
        return bloqueada

    def listar_conexiones(self, incluir_bloqueadas: bool = False) -> list[dict[str, Any]]:
        filtro = '' if incluir_bloqueadas else ' WHERE activa=TRUE'
        return self._consultar('SELECT origen,destino,activa FROM conexiones' + filtro +
                               ' ORDER BY origen,destino')

    def cargar_estado(self) -> EstadoInventario:
        """Una instantánea InnoDB para todas las tablas, incluidos aislados.

        El gestor reconstruye los TAD con estos objetos canónicos; el próximo
        orden considera también solicitudes atendidas. No reemplaza estado en
        memoria hasta terminar correctamente esta recuperación.
        """
        with self._sesion(instantanea=True) as cursor:
            cursor.execute('SELECT id_medicamento,denominacion FROM medicamentos ORDER BY id_medicamento')
            medicamentos = [Medicamento(**f) for f in cursor.fetchall()]
            cursor.execute('SELECT id FROM sedes ORDER BY id')
            sedes = [Sede(f['id']) for f in cursor.fetchall()]
            cursor.execute('SELECT * FROM lotes ORDER BY secuencia_alta')
            lotes = [(_lote(f), int(f['secuencia_alta'])) for f in cursor.fetchall()]
            cursor.execute('SELECT * FROM solicitudes WHERE atendida=FALSE ORDER BY orden,id')
            solicitudes = [_solicitud(f) for f in cursor.fetchall()]
            cursor.execute('SELECT COALESCE(MAX(orden),0)+1 AS siguiente FROM solicitudes')
            siguiente = int(cursor.fetchone()['siguiente'])
            cursor.execute('SELECT origen,destino,activa FROM conexiones ORDER BY origen,destino')
            conexiones = [(f['origen'], f['destino'], bool(f['activa'])) for f in cursor.fetchall()]
            cursor.execute('SELECT * FROM movimientos ORDER BY id_op')
            movimientos = [_movimiento(f) for f in cursor.fetchall()]
        return EstadoInventario(medicamentos=medicamentos, sedes=sedes, lotes=lotes,
                                solicitudes=solicitudes, conexiones=conexiones,
                                movimientos=movimientos, siguiente_orden_solicitud=siguiente)

    def importar_datos(self, datos: "DatosIniciales") -> dict[str, int]:
        """Inserta altas en una transacción, conservando todo registro ya existente."""
        cantidades = {}

        def insertar_faltantes(cursor, tabla, columnas, claves, filas):
            condicion = " AND ".join(f"{campo}=%s" for campo in claves)
            consulta = f"SELECT 1 FROM {tabla} WHERE {condicion} FOR UPDATE"
            valores = ", ".join(["%s"] * len(columnas))
            alta = f"INSERT INTO {tabla} ({', '.join(columnas)}) VALUES ({valores})"
            nuevos = 0
            for fila in filas:
                cursor.execute(consulta, fila[:len(claves)])
                if cursor.fetchone() is None:
                    cursor.execute(alta, fila)
                    nuevos += 1
            cantidades[tabla] = nuevos

        with self._sesion(escritura=True) as cursor:
            insertar_faltantes(cursor, "medicamentos", ("id_medicamento", "denominacion"),
                               ("id_medicamento",),
                               ((m.id_medicamento, m.denominacion) for m in datos.medicamentos))
            insertar_faltantes(cursor, "sedes", ("id",), ("id",), ((s,) for s in datos.sedes()))
            insertar_faltantes(cursor, "lotes",
                               ("id_lote", "id_medicamento", "sede", "vencimiento", "cantidad"),
                               ("id_lote",), ((lote.id_lote, lote.id_medicamento, lote.sede,
                                              lote.vencimiento, lote.cantidad) for lote in datos.lotes))
            # Conservar la cola existente y anexar las solicitudes nuevas en orden FIFO.
            cursor.execute("SELECT orden FROM solicitudes ORDER BY orden DESC LIMIT 1 FOR UPDATE")
            ultima = cursor.fetchone()
            ultimo_orden = ultima["orden"] if ultima else -1
            cantidades["solicitudes"] = 0
            for solicitud in sorted(datos.solicitudes, key=lambda s: s.orden):
                cursor.execute("SELECT 1 FROM solicitudes WHERE id=%s FOR UPDATE", (solicitud.id,))
                if cursor.fetchone() is not None:
                    continue
                ultimo_orden = max(ultimo_orden + 1, solicitud.orden)
                cursor.execute(
                    "INSERT INTO solicitudes (id, sede, medicamento, cantidad, orden) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (solicitud.id, solicitud.sede, solicitud.medicamento,
                     solicitud.cantidad, ultimo_orden),
                )
                cantidades["solicitudes"] += 1
            insertar_faltantes(cursor, "conexiones", ("origen", "destino"),
                               ("origen", "destino"), datos.conexiones)
        return cantidades