"""Medición común: tiempo y memoria en construcciones independientes.

Las entradas, la recolección y las validaciones quedan fuera del cronometraje.
Los comparadores de cada integrante pueden reutilizar medir_construccion().
"""
import gc
from time import perf_counter
import tracemalloc
from collections.abc import Callable, Iterable
from typing import Protocol, TypeVar

class ArbolMedible(Protocol):
    @property
    def altura(self) -> int: ...


T = TypeVar('T')
A = TypeVar('A', bound=ArbolMedible)


def medir_construccion(construir: Callable[[Iterable[T]], A], datos: list[T],
                       validar: Callable[[A], None]) -> tuple[float, int, int]:
    gc.collect()
    inicio = perf_counter()
    arbol = construir(datos)
    tiempo = perf_counter() - inicio
    validar(arbol)
    altura = arbol.altura
    del arbol
    gc.collect()
    tracemalloc.start()
    try:
        otro = construir(datos)
        _, pico = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    validar(otro)
    return tiempo, pico, altura
