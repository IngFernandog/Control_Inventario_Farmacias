"""Lectura y generación de los cuatro CSV de la carga inicial de farmacias."""

import argparse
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


SEDES_RED = ("A", "B", "C", "D", "E")
ENLACES_RED = (("A", "B"), ("B", "C"), ("A", "C"), ("C", "D"))  # E queda sin enlaces
N_MEDICAMENTOS, N_LOTES, N_SOLICITUDES = 12, 40, 15
N_FECHAS_REPETIDAS, N_LOTES_AGOTADOS = 8, 7
DIAS_VENCIMIENTO = 90  # 2027-01-01 a 2027-03-31


def generar_datos(carpeta: str | Path, semilla: int = 7) -> dict[str, int]:
    """Genera el conjunto sintético de datos/ de forma reproducible.
    Falla si algún CSV del proyecto ya existe en la carpeta.
    """
    destino = Path(carpeta)
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in COLUMNAS:
        if (destino / nombre).exists() and (destino / nombre).stat().st_size > 0:
            # Los CSV que solo traen el encabezado se consideran vacíos.
            with (destino / nombre).open(encoding="utf-8-sig", newline="") as f:
                if sum(1 for _ in f) > 1:
                    raise FileExistsError(destino / nombre)
    azar = random.Random(semilla)
    medicamentos = [(f"M{i:03d}", f"Medicamento simulado {i:03d}")
                    for i in range(1, N_MEDICAMENTOS + 1)]
    n_distintas = N_LOTES - N_FECHAS_REPETIDAS
    dias = azar.sample(range(DIAS_VENCIMIENTO), n_distintas)
    dias += azar.sample(dias, N_FECHAS_REPETIDAS)
    azar.shuffle(dias)
    agotados = set(azar.sample(range(N_LOTES), N_LOTES_AGOTADOS))
    lotes = []
    for i in range(N_LOTES):
        sede = SEDES_RED[i] if i < len(SEDES_RED) else azar.choice(SEDES_RED)
        fecha = date(2027, 1, 1) + timedelta(days=dias[i])
        cantidad = 0 if i in agotados else azar.randint(1, 50)
        lotes.append((f"L{i+1:04d}", azar.choice(medicamentos)[0], sede,
                      fecha.isoformat(), cantidad))
    solicitudes = [(f"S{i+1:04d}", azar.choice(SEDES_RED), azar.choice(medicamentos)[0],
                    azar.randint(1, 10), i + 1) for i in range(N_SOLICITUDES)]
    muestras = {"medicamentos.csv": medicamentos, "lotes.csv": lotes,
                "solicitudes.csv": solicitudes, "conexiones.csv": list(ENLACES_RED)}
    for nombre, filas in muestras.items():
        with (destino / nombre).open("w", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(COLUMNAS[nombre])
            escritor.writerows(filas)
    return {nombre: len(filas) for nombre, filas in muestras.items()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m src.datos")
    sub = parser.add_subparsers(dest="orden", required=True)
    gen = sub.add_parser("generar", help="genera los cuatro CSV sintéticos")
    gen.add_argument("--semilla", type=int, default=7)
    gen.add_argument("--salida", default="datos", help="carpeta de destino (por defecto: datos)")
    args = parser.parse_args(argv)
    try:
        cuentas = generar_datos(args.salida, args.semilla)
    except FileExistsError as error:
        print(f"No se sobrescribe: {error}. Borra los CSV o elige otra --salida.")
        return 1
    for nombre, n in cuentas.items():
        print(f"{args.salida}/{nombre}: {n} filas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
