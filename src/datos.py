"""Lectura y generación de los cuatro CSV de la carga inicial de farmacias."""

import csv
import random
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from src.modelos import Lote, Medicamento, Solicitud

if TYPE_CHECKING:
    from src.gestor import GestorInventario


COLUMNAS = {
    "medicamentos.csv": ("id_medicamento", "denominacion"),
    "lotes.csv": ("id_lote", "id_medicamento", "sede", "vencimiento", "cantidad"),
    "solicitudes.csv": ("id", "sede", "medicamento", "cantidad", "orden"),
    "conexiones.csv": ("origen", "destino"),
}


@dataclass
class DatosIniciales:
    medicamentos: list[Medicamento] = field(default_factory=list)
    lotes: list[Lote] = field(default_factory=list)
    solicitudes: list[Solicitud] = field(default_factory=list)
    conexiones: list[tuple[str, str]] = field(default_factory=list)

    def sedes(self) -> list[str]:
        """Una sede puede aparecer solo en un lote o en una solicitud."""
        ids = {lote.sede for lote in self.lotes}
        ids.update(s.sede for s in self.solicitudes)
        for origen, destino in self.conexiones:
            ids.update((origen, destino))
        return sorted(ids)


def _filas(carpeta: Path, nombre: str) -> Iterator[tuple[int, list[str]]]:
    with (carpeta / nombre).open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.reader(archivo, strict=True)
        try:
            if tuple(next(lector, [])) != COLUMNAS[nombre]:
                raise ValueError(f"{nombre}, fila 1: encabezado esperado: {','.join(COLUMNAS[nombre])}")
            for fila in lector:
                if not fila:
                    continue
                campos = [valor.strip() for valor in fila]
                if len(campos) != len(COLUMNAS[nombre]) or not all(campos):
                    raise ValueError(f"{nombre}, fila {lector.line_num}: faltan o sobran campos")
                yield lector.line_num, campos
        except csv.Error as error:
            raise ValueError(f"{nombre}, fila {lector.line_num}: CSV inválido") from error


def _unico(clave, vistos: set, campo: str) -> None:
    if clave in vistos:
        raise ValueError(f"{campo} repetido: {clave}")
    vistos.add(clave)


def leer_datos(carpeta: str | Path) -> DatosIniciales:
    """Valida todo el conjunto antes de escribir. Conserva el orden de alta de lotes."""
    carpeta = Path(carpeta)
    datos = DatosIniciales()
    medicamentos: set[str] = set()
    ordenes: set[int] = set()
    for nombre in COLUMNAS:
        vistos = set()
        for numero, campos in _filas(carpeta, nombre):
            try:
                if nombre == "medicamentos.csv":
                    medicamento = Medicamento(*campos)
                    _unico(medicamento.id_medicamento, medicamentos, "ID")
                    datos.medicamentos.append(medicamento)
                elif nombre == "lotes.csv":
                    id_lote, med, sede, fecha, cantidad = campos
                    vencimiento = date.fromisoformat(fecha)
                    if vencimiento.isoformat() != fecha:
                        raise ValueError("Se espera una fecha AAAA-MM-DD")
                    lote = Lote(id_lote, med, sede, vencimiento, int(cantidad))
                    if med not in medicamentos:
                        raise ValueError(f"Medicamento desconocido: {med}")
                    _unico(id_lote, vistos, "ID de lote")
                    datos.lotes.append(lote)
                elif nombre == "solicitudes.csv":
                    id_sol, sede, med, cantidad, orden = campos
                    solicitud = Solicitud(id_sol, sede, med, int(cantidad), int(orden))
                    if med not in medicamentos:
                        raise ValueError(f"Medicamento desconocido: {med}")
                    _unico(id_sol, vistos, "ID de solicitud")
                    _unico(solicitud.orden, ordenes, "Orden")
                    datos.solicitudes.append(solicitud)
                else:
                    origen, destino = sorted(campos)
                    if origen == destino:
                        raise ValueError("Una conexión requiere dos sedes distintas")
                    _unico((origen, destino), vistos, "Enlace")
                    datos.conexiones.append((origen, destino))
            except ValueError as error:
                raise ValueError(f"{nombre}, fila {numero}: {error}") from error
    datos.solicitudes.sort(key=lambda s: s.orden)
    return datos


def cargar(carpeta: str | Path, gestor: "GestorInventario") -> dict[str, int]:
    """Importa las altas ausentes; devuelve cuántos registros nuevos hubo por tabla."""
    return gestor.importar_datos(leer_datos(carpeta))


def generar_muestra(carpeta: str | Path, semilla: int = 7) -> None:
    """Genera CSV sintéticos en un directorio nuevo o sin CSV del proyecto."""
    destino = Path(carpeta)
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in COLUMNAS:
        if (destino / nombre).exists():
            raise FileExistsError(destino / nombre)
    azar = random.Random(semilla)
    sedes = ("A", "B", "C", "D")
    medicamentos = [(f"M{i}", f"Medicamento simulado {i}") for i in range(1, 5)]
    lotes = []
    for i in range(12):
        fecha = date(2027, 1, 1) + timedelta(days=azar.randrange(30))
        lotes.append((f"L{i+1}", medicamentos[i % 4][0], sedes[i % 4],
                      fecha.isoformat(), azar.randint(1, 20)))
    solicitudes = [(f"S{i+1}", sede, medicamentos[i][0], 1, i+1)
                   for i, sede in enumerate(sedes)]
    muestras = {"medicamentos.csv": medicamentos, "lotes.csv": lotes,
                "solicitudes.csv": solicitudes, "conexiones.csv": [("A", "B"), ("B", "C")]}
    for nombre, filas in muestras.items():
        with (destino / nombre).open("x", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(COLUMNAS[nombre])
            escritor.writerows(filas)
