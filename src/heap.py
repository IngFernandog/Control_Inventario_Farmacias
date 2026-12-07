"""Min-heap de lotes por (vencimiento, secuencia original de alta)."""

from dataclasses import dataclass, field
from datetime import date

from src.modelos import Lote


@dataclass(order=True, frozen=True)
class _Entrada:
    vencimiento: date
    secuencia: int
    lote: Lote = field(compare=False)


class HeapVencimientos:
    """Cada padre tiene prioridad menor o igual a la de sus hijos.

    El gestor entrega el lote canónico y su secuencia única de alta.
    Al reponer o reactivar un lote, llama a asegurar_presencia con esa
    misma secuencia. El conjunto auxiliar solo registra los IDs presentes.
    """

    def __init__(self) -> None:
        self._datos: list[_Entrada] = []
        self._presentes: set[str] = set()

    def agregar(self, lote: Lote, secuencia: int) -> None:
        """Incorpora un lote elegible una sola vez, en O(log n)."""
        if not isinstance(lote, Lote):
            raise TypeError("Se esperaba un Lote")
        if type(secuencia) is not int or secuencia < 0:
            raise ValueError("La secuencia debe ser un entero no negativo")
        if not lote.activo or lote.cantidad == 0 or lote.id_lote in self._presentes:
            return

        self._datos.append(_Entrada(lote.vencimiento, secuencia, lote))
        self._presentes.add(lote.id_lote)
        self._subir(len(self._datos) - 1)

    def asegurar_presencia(self, lote: Lote, secuencia: int) -> None:
        """Reincorpora el lote repuesto si una consulta ya lo había descartado."""
        self.agregar(lote, secuencia)

    def proximo(self, desde: date | None = None) -> Lote | None:
        """Consulta sin consumir. Solo retira raíces agotadas o inactivas."""
        while self._datos:
            lote = self._datos[0].lote
            if lote.activo and lote.cantidad > 0 and (desde is None or lote.vencimiento >= desde):
                return lote
            self._quitar_raiz()
        return None

    def _subir(self, hijo: int) -> None:
        while hijo > 0:
            padre = (hijo - 1) // 2
            if self._datos[padre] <= self._datos[hijo]:
                break
            self._datos[padre], self._datos[hijo] = self._datos[hijo], self._datos[padre]
            hijo = padre

    def _quitar_raiz(self) -> None:
        self._presentes.remove(self._datos[0].lote.id_lote)
        ultimo = self._datos.pop()
        if self._datos:
            self._datos[0] = ultimo
            self._bajar(0)

    def _bajar(self, padre: int) -> None:
        while 2 * padre + 1 < len(self._datos):
            menor = 2 * padre + 1 #hijo izquierdo (candidato)
            derecho = menor + 1
            if derecho < len(self._datos) and self._datos[derecho] < self._datos[menor]:
                menor = derecho
            if self._datos[padre] <= self._datos[menor]:
                break
            self._datos[padre], self._datos[menor] = self._datos[menor], self._datos[padre]
            padre = menor
