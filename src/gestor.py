"""Reglas del inventario. Compartir un único gestor entre las rutas Flask."""

from datetime import date
from contextlib import contextmanager
from threading import RLock

from src.avl import ArbolLotes
from src.cola import ColaSolicitudes
from src.grafo import GrafoFarmacias
from src.hash import HashMedicamentos
from src.heap import HeapVencimientos
from src.datos import DatosIniciales
from src.modelos import Lote, Medicamento, Movimiento, Sede, Solicitud, _entero, _texto
from src.persistencia import PersistenciaMySQL, ReferenciaInexistenteError, RegistroDuplicadoError


class GestorInventario:
    def __init__(self, repositorio: PersistenciaMySQL) -> None:
        self._repo = repositorio
        self._lock = RLock()
        self.bitacora: list[tuple[str, str]] = []
        self.recargar()

    @contextmanager
    def _operacion(self, nombre: str):
        """Serializa escrituras y deja constancia de rechazos del dominio."""
        with self._lock:
            try:
                yield
            except (ValueError, TypeError, KeyError) as error:
                self.bitacora.append((nombre, str(error)))
                raise

    def recargar(self) -> None:
        """Construye los índices aparte antes de sustituir el estado en uso."""
        with self._lock:
            estado = self._repo.cargar_estado()
            medicamentos = HashMedicamentos[Medicamento]()
            lotes = HashMedicamentos[Lote]()
            arbol = ArbolLotes()
            heap = HeapVencimientos()
            secuencias = {}
            red = GrafoFarmacias()
            cola = ColaSolicitudes[Solicitud]()

            for medicamento in estado["medicamentos"]:
                medicamentos.insertar(medicamento.id_medicamento, medicamento)
            for lote, secuencia in estado["lotes"]:
                lotes.insertar(lote.id_lote, lote)
                arbol.insertar(lote)
                heap.agregar(lote, secuencia)
                secuencias[lote.id_lote] = secuencia
            for sede in estado["sedes"]:
                red.agregar_sede(sede.id)
            for origen, destino, activa in estado["conexiones"]:
                if activa:
                    red.conectar(origen, destino)
            for solicitud in estado["solicitudes"]:
                cola.encolar(solicitud)

            self._medicamentos, self._lotes = medicamentos, lotes
            self._arbol, self._heap = arbol, heap
            self._secuencias = secuencias
            self._red, self._cola = red, cola
            self._siguiente_orden = estado["siguiente_orden_solicitud"]

    def _validar_referencias(self, medicamento: str, sede: str) -> None:
        if self._medicamentos.buscar(medicamento) is None:
            raise ReferenciaInexistenteError(f"Medicamento desconocido: {medicamento}")
        if sede not in self._red.sedes():
            raise ReferenciaInexistenteError(f"Sede desconocida: {sede}")

    def registrar_medicamento(self, medicamento: Medicamento) -> None:
        with self._operacion("registrar medicamento"):
            if self._medicamentos.buscar(medicamento.id_medicamento) is not None:
                raise RegistroDuplicadoError(medicamento.id_medicamento)
            self._repo.guardar_medicamento(medicamento)
            self._medicamentos.insertar(medicamento.id_medicamento, medicamento)

    def buscar_medicamento(self, id_medicamento: str) -> Medicamento | None:
        with self._lock:
            return self._medicamentos.buscar(id_medicamento)

    def registrar_sede(self, sede: Sede) -> None:
        with self._operacion("registrar sede"):
            self._repo.guardar_sede(sede)
            self._red.agregar_sede(sede.id)

    def registrar_lote(self, lote: Lote) -> None:
        with self._operacion("registrar lote"):
            if lote.cantidad < 1:
                raise ValueError("El lote nuevo debe tener al menos una unidad.")
            if lote.vencimiento < date.today():
                raise ValueError("El lote ya venció.")
            self._validar_referencias(lote.id_medicamento, lote.sede)
            if self._lotes.buscar(lote.id_lote) is not None:
                raise RegistroDuplicadoError(lote.id_lote)
            secuencia = self._repo.guardar_lote(lote)
            self._lotes.insertar(lote.id_lote, lote)
            self._arbol.insertar(lote)
            self._heap.agregar(lote, secuencia)
            self._secuencias[lote.id_lote] = secuencia

    def estado_panel(self) -> dict:
        """Lee el panel bajo el mismo bloqueo que usan las escrituras."""
        with self._lock:
            return {
                "medicamentos": self._repo.listar_medicamentos(),
                "solicitudes": self._repo.listar_solicitudes(),
                "enlaces": self._repo.listar_conexiones(incluir_bloqueadas=True),
                "sedes": self._red.sedes(),
                "aisladas": self._red.aisladas(),
                "lotes": self._arbol.en_orden(),
                "proximo": self._heap.proximo(date.today()),
                "alertas": len(self.alertas(5)),
            }

    def listar_lotes(self) -> list[Lote]:
        with self._lock:
            return self._arbol.en_orden()

    def proximo(self) -> Lote | None:
        with self._lock:
            return self._heap.proximo(date.today())

    def buscar_lote(self, id_lote: str) -> Lote:
        with self._lock:
            return self._obtener_lote(id_lote)

    def _obtener_lote(self, id_lote: str) -> Lote:
        lote = self._lotes.buscar(id_lote)
        if lote is None:
            raise KeyError(id_lote)
        return lote

    def mover(self, id_op: str, id_lote: str, delta: int) -> Movimiento:
        with self._operacion("movimiento"):
            lote = self._obtener_lote(id_lote)
            # MySQL valida saldo, estado e ID bajo el bloqueo del registro.
            movimiento = self._repo.registrar_movimiento(id_op, lote.id_lote, delta)
            lote.cantidad = movimiento.saldo_posterior
            self._heap.asegurar_presencia(lote, self._secuencias[lote.id_lote])
            return movimiento

    def cambiar_estado_lote(self, id_lote: str, activo: bool) -> None:
        with self._operacion("cambiar estado"):
            lote = self._obtener_lote(id_lote)
            self._repo.cambiar_estado_lote(lote.id_lote, activo)
            lote.activo = activo
            self._heap.asegurar_presencia(lote, self._secuencias[lote.id_lote])

    def stock(self, medicamento: str, sede: str) -> int:
        with self._lock:
            medicamento = _texto(medicamento, "medicamento")
            sede = _texto(sede, "sede")
            self._validar_referencias(medicamento, sede)
            return sum(lote.cantidad for lote in self._arbol.en_orden()
                       if lote.activo and lote.vencimiento >= date.today() and lote.id_medicamento == medicamento and lote.sede == sede)

    def alertas(self, umbral: int) -> list[tuple[str, str, int]]:
        """Devuelve (medicamento, sede, saldo) para pares con lotes registrados."""
        with self._lock:
            _entero(umbral, "umbral")
            totales = {}
            for lote in self._arbol.en_orden():
                par = (lote.id_medicamento, lote.sede)
                totales[par] = totales.get(par, 0) + (lote.cantidad if lote.activo and lote.vencimiento >= date.today() else 0)
            return [(med, sede, saldo) for (med, sede), saldo in sorted(totales.items())
                    if saldo <= umbral]

    def encolar_solicitud(self, id_solicitud: str, sede: str, medicamento: str,
                         cantidad: int) -> Solicitud:
        with self._operacion("encolar solicitud"):
            solicitud = Solicitud(id_solicitud, sede, medicamento, cantidad, self._siguiente_orden)
            self._guardar_solicitud(solicitud)
            return solicitud

    def solicitar(self, solicitud: Solicitud) -> None:
        with self._operacion("registrar solicitud"):
            self._guardar_solicitud(solicitud)

    def _guardar_solicitud(self, solicitud: Solicitud) -> None:
        self._validar_referencias(solicitud.medicamento, solicitud.sede)
        if solicitud.orden < self._siguiente_orden:
            raise ValueError("El orden debe continuar la secuencia de solicitudes")
        self._repo.guardar_solicitud(solicitud)
        self._cola.encolar(solicitud)
        self._siguiente_orden = solicitud.orden + 1

    def atender(self) -> Solicitud | None:
        with self._operacion("atender solicitud"):
            primera = self._cola.frente()
            if primera is not None:
                movimientos = self._repo.atender_solicitud(primera.id)
                for movimiento in movimientos:
                    lote = self._obtener_lote(movimiento.id_lote)
                    lote.cantidad = movimiento.saldo_posterior
                self._cola.desencolar()
            return primera

    def conectar(self, origen: str, destino: str) -> None:
        with self._operacion("conectar sedes"):
            origen, destino = _texto(origen, "origen"), _texto(destino, "destino")
            self._red.vecinos(origen)
            self._red.vecinos(destino)
            self._repo.guardar_conexion(origen, destino)
            self._red.conectar(origen, destino)

    def bloquear(self, origen: str, destino: str) -> bool:
        with self._operacion("bloquear enlace"):
            origen, destino = _texto(origen, "origen"), _texto(destino, "destino")
            self._red.vecinos(origen)
            self._red.vecinos(destino)
            bloqueado = self._repo.bloquear_conexion(origen, destino)
            self._red.bloquear(origen, destino)
            return bloqueado

    def bfs(self, origen: str) -> list[str]:
        with self._lock:
            return self._red.bfs(origen)

    def dfs(self, origen: str) -> list[str]:
        with self._lock:
            return self._red.dfs(origen)

    def aisladas(self) -> list[str]:
        with self._lock:
            return self._red.aisladas()

    def importar_datos(self, datos: "DatosIniciales") -> dict[str, int]:
        """Serializa la carga y reconstruye los TAD tras confirmar los cambios."""
        with self._operacion("carga inicial"):
            cantidades = self._repo.importar_datos(datos)
            self.recargar()
            return cantidades
