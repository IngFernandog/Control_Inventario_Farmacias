"""EXP-02: selección del próximo lote con heap frente a barrido completo.

La generación y preparación quedan fuera del cronometraje. Se distinguen las
consultas con raíz válida de las que deben retirar raíces agotadas/inactivas.
"""

from __future__ import annotations

import argparse
import csv
import gc
import json
import platform
import random
import sys
import tracemalloc
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Callable

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.heap import HeapVencimientos
from src.modelos import Lote

ESCENARIOS = ("raiz_valida", "raices_descartadas")
VARIANTES = ("Heap", "Barrido")
FRACCION_DESCARTADA = 0.10
FECHA_BASE = date(2027, 1, 1)


def _crear_datos(tamano: int, semilla: int) -> list[tuple[Lote, int]]:
    """Crea lotes con empates de fecha y orden de entrada reproducible."""
    rng = random.Random(semilla)
    registros = [
        (
            Lote(
                f"L{secuencia:06d}",
                "M1",
                "A",
                FECHA_BASE + timedelta(days=secuencia // 5),
                5,
            ),
            secuencia,
        )
        for secuencia in range(tamano)
    ]
    rng.shuffle(registros)
    return registros


def _clonar(registros: list[tuple[Lote, int]]) -> list[tuple[Lote, int]]:
    """Da a cada variante lotes independientes con los mismos datos."""
    return [
        (
            Lote(
                lote.id_lote,
                lote.id_medicamento,
                lote.sede,
                lote.vencimiento,
                5,
                True,
            ),
            secuencia,
        )
        for lote, secuencia in registros
    ]


def _invalidar_raices(registros: list[tuple[Lote, int]], escenario: str) -> int:
    if escenario == "raiz_valida":
        return 0
    if escenario != "raices_descartadas":
        raise ValueError(f"Escenario desconocido: {escenario}")

    cantidad = min(
        max(1, int(len(registros) * FRACCION_DESCARTADA)),
        max(0, len(registros) - 1),
    )
    primeros = sorted(registros, key=lambda par: (par[0].vencimiento, par[1]))[:cantidad]
    for posicion, (lote, _) in enumerate(primeros):
        # Alterna las dos condiciones que el heap debe descartar.
        if posicion % 2 == 0:
            lote.cantidad = 0
        else:
            lote.activo = False
    return cantidad


def _construir_heap(registros: list[tuple[Lote, int]]) -> HeapVencimientos:
    heap = HeapVencimientos()
    for lote, secuencia in registros:
        heap.agregar(lote, secuencia)
    return heap


def _barrido(registros: list[tuple[Lote, int]]) -> Lote | None:
    """Devuelve el mínimo elegible por vencimiento y secuencia."""
    mejor: tuple[Lote, int] | None = None
    for lote, secuencia in registros:
        if not lote.activo or lote.cantidad <= 0:
            continue
        if mejor is None or (lote.vencimiento, secuencia) < (
            mejor[0].vencimiento,
            mejor[1],
        ):
            mejor = (lote, secuencia)
    return mejor[0] if mejor is not None else None


def _medir_tiempo(accion: Callable[[], Lote | None]) -> tuple[float, Lote | None]:
    gc.collect()
    inicio = perf_counter()
    seleccionado = accion()
    return perf_counter() - inicio, seleccionado


def _medir_memoria_heap(
    datos: list[tuple[Lote, int]], escenario: str, esperado: str | None
) -> int:
    registros = _clonar(datos)
    gc.collect()
    tracemalloc.start()
    try:
        heap = _construir_heap(registros)
        _invalidar_raices(registros, escenario)
        seleccionado = heap.proximo()
        _, pico = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    if (seleccionado.id_lote if seleccionado else None) != esperado:
        raise AssertionError("El heap no devolvió el lote esperado en la pasada de memoria")
    return pico


def _medir_memoria_barrido(
    datos: list[tuple[Lote, int]], escenario: str, esperado: str | None
) -> int:
    registros = _clonar(datos)
    _invalidar_raices(registros, escenario)
    gc.collect()
    tracemalloc.start()
    try:
        seleccionado = _barrido(registros)
        _, pico = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    if (seleccionado.id_lote if seleccionado else None) != esperado:
        raise AssertionError("El barrido no devolvió el lote esperado en la pasada de memoria")
    return pico


def _guardar_csv(archivo: Path, filas: list[dict], experimento: str) -> None:
    anteriores: list[dict] = []
    campos = list(filas[0])
    if archivo.exists():
        with archivo.open(encoding="utf-8-sig", newline="") as entrada:
            lector = csv.DictReader(entrada)
            campos = list(dict.fromkeys((lector.fieldnames or []) + campos))
            anteriores = [fila for fila in lector if fila.get("experimento") != experimento]
    temporal = archivo.with_suffix(".tmp")
    with temporal.open("w", encoding="utf-8", newline="") as salida:
        escritor = csv.DictWriter(salida, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(anteriores + filas)
    temporal.replace(archivo)


def _crear_graficos(salida: Path, resumen: list[dict]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figura, ejes = plt.subplots(2, 2, figsize=(12, 8))
    paneles = (
        (ejes[0, 0], "raiz_valida", "Consulta con raíz válida", "tiempo", "Tiempo (s)"),
        (
            ejes[0, 1],
            "raices_descartadas",
            "Consulta con raíces descartadas",
            "tiempo",
            "Tiempo (s)",
        ),
        (ejes[1, 0], "raiz_valida", "Memoria, raíz válida", "memoria", "Pico (bytes)"),
        (
            ejes[1, 1],
            "raices_descartadas",
            "Memoria, raíces descartadas",
            "memoria",
            "Pico (bytes)",
        ),
    )
    for eje, escenario, titulo, medida, unidad in paneles:
        for variante in VARIANTES:
            filas = sorted(
                (
                    fila
                    for fila in resumen
                    if fila["escenario"] == escenario and fila["variante"] == variante
                ),
                key=lambda fila: fila["tamano"],
            )
            campo = "mediana_tiempo_s" if medida == "tiempo" else "mediana_memoria_bytes"
            eje.plot(
                [fila["tamano"] for fila in filas],
                [fila[campo] for fila in filas],
                "o-",
                label=variante,
            )
        eje.set(title=titulo, xlabel="Lotes", ylabel=unidad, xscale="log", yscale="log")
        eje.grid(True, alpha=0.25)
        eje.legend()
    figura.suptitle("EXP-02: heap de vencimientos frente a barrido")
    figura.tight_layout()
    figura.savefig(salida / "exp02_graficos.png", dpi=160)
    figura.savefig(salida / "exp02_graficos.svg")
    plt.close(figura)


def _crear_interpretacion(
    salida: Path, resumen: list[dict], protocolo_completo: bool, metadatos: dict
) -> None:
    lineas = [
        "# EXP-02 · Selección del próximo vencimiento",
        "",
        f"Protocolo completo: **{'sí' if protocolo_completo else 'no'}**.",
        "",
        metadatos["comparabilidad_exp03"]["nota"],
        "",
        "La consulta del heap usa el índice ya construido. En el segundo escenario, "
        "el 10 % de las raíces cronológicamente más próximas se agota o desactiva "
        "después de insertarse; el heap las descarta al consultar. El barrido examina "
        "los mismos lotes y aplica el mismo criterio (vencimiento, secuencia).",
        "",
        "El tiempo mide solo la selección. La memoria del heap mide el pico de su "
        "índice y selección, con los objetos Lote preparados antes de trazar; la "
        "memoria del barrido mide asignaciones adicionales de la consulta sobre la "
        "lista preparada. Se excluyen SQL, red, generación y gráficos.",
        "",
        "| Escenario | Lotes | Variante | Mediana (s) | Rango (s) | Mediana pico (bytes) |",
        "| --- | ---: | --- | ---: | ---: | ---: |",
    ]
    for fila in sorted(
        resumen,
        key=lambda dato: (dato["escenario"], dato["tamano"], dato["variante"]),
    ):
        lineas.append(
            "| {escenario} | {tamano} | {variante} | {tiempo:.9f} | "
            "{minimo:.9f}–{maximo:.9f} | {memoria:.0f} |".format(
                escenario=fila["escenario"],
                tamano=fila["tamano"],
                variante=fila["variante"],
                tiempo=fila["mediana_tiempo_s"],
                minimo=fila["min_tiempo_s"],
                maximo=fila["max_tiempo_s"],
                memoria=fila["mediana_memoria_bytes"],
            )
        )
    lineas.extend(
        [
            "",
            "## Lectura de resultados",
            "",
            "El barrido tiene costo O(n) por consulta. El heap consulta la raíz válida "
            "en O(1) y puede tardar O(k log n) cuando debe retirar k raíces inválidas; "
            "construirlo cuesta O(n log n) mediante inserciones y ocupa O(n).",
        ]
    )
    mayor_tamano = max(fila["tamano"] for fila in resumen)
    filas_mayores = [fila for fila in resumen if fila["tamano"] == mayor_tamano]
    for escenario in ESCENARIOS:
        heap = next(
            fila for fila in filas_mayores
            if fila["escenario"] == escenario and fila["variante"] == "Heap"
        )
        barrido = next(
            fila for fila in filas_mayores
            if fila["escenario"] == escenario and fila["variante"] == "Barrido"
        )
        if heap["mediana_tiempo_s"] > 0:
            razon = barrido["mediana_tiempo_s"] / heap["mediana_tiempo_s"]
            if razon >= 1:
                lineas.append(
                    f"- Con {heap['tamano']} lotes y escenario {escenario}, "
                    f"el barrido tardó {razon:.2f} veces lo que el heap."
                )
            else:
                lineas.append(
                    f"- Con {heap['tamano']} lotes y escenario {escenario}, "
                    f"el heap tardó {1 / razon:.2f} veces lo que el barrido."
                )
    lineas.extend(
        [
            "",
            "Las cifras describen únicamente el entorno registrado en exp02_entorno.json; "
            "no son garantías para otras máquinas o distribuciones.",
            "",
        ]
    )
    (salida / "exp02_interpretacion.md").write_text(
        "\n".join(lineas), encoding="utf-8"
    )


def _comparar_entorno_exp03(salida: Path, metadatos: dict) -> dict:
    archivo = salida / "exp03_entorno.json"
    if not archivo.exists():
        return {
            "comparable": None,
            "diferencias": [],
            "nota": (
                "No hay metadatos de EXP-03 en este directorio; no se puede "
                "cotejar si ambos experimentos se ejecutaron en el mismo entorno."
            ),
        }

    anterior = json.loads(archivo.read_text(encoding="utf-8"))
    claves = ("python", "equipo", "procesador")
    diferencias = [clave for clave in claves if anterior.get(clave) != metadatos.get(clave)]
    if not diferencias:
        nota = "El registro de EXP-03 coincide en Python, sistema y procesador."
    else:
        detalle = "; ".join(
            f"{clave}: EXP-03={anterior.get(clave)!r}, EXP-02={metadatos.get(clave)!r}"
            for clave in diferencias
        )
        nota = (
            "El entorno registrado para EXP-03 difiere del de EXP-02 ("
            + detalle
            + "). No compares sus tiempos entre experimentos sin repetirlos "
            "en un mismo entorno."
        )
    return {
        "comparable": not diferencias,
        "claves_comparadas": list(claves),
        "diferencias": diferencias,
        "nota": nota,
    }


def ejecutar_experimento(
    tamanos: tuple[int, ...] | list[int] = (100, 1000, 10000),
    repeticiones: int = 10,
    semilla: int = 7,
    salida: Path | str | None = None,
) -> tuple[list[dict], list[dict]]:
    """Ejecuta EXP-02 y actualiza solo sus filas en los CSV compartidos."""
    if not tamanos or any(type(n) is not int or n < 1 for n in tamanos):
        raise ValueError("Los tamaños deben ser enteros positivos")
    if type(repeticiones) is not int or repeticiones < 1:
        raise ValueError("Las repeticiones deben ser un entero positivo")
    if type(semilla) is not int:
        raise ValueError("La semilla debe ser un entero")

    directorio = Path(salida) if salida is not None else RAIZ / "resultados"
    directorio.mkdir(parents=True, exist_ok=True)
    rng = random.Random(semilla)
    crudos: list[dict] = []
    resumen: list[dict] = []

    for tamano in tamanos:
        datos = _crear_datos(tamano, semilla)
        trabajos = [(escenario, variante) for escenario in ESCENARIOS for variante in VARIANTES]

        # Calentamiento con el mismo contrato y ambos patrones de raíz.
        for escenario, variante in trabajos:
            registros = _clonar(datos)
            if variante == "Heap":
                heap = _construir_heap(registros)
                _invalidar_raices(registros, escenario)
                heap.proximo()
            else:
                _invalidar_raices(registros, escenario)
                _barrido(registros)

        for repeticion in range(1, repeticiones + 1):
            turno = trabajos.copy()
            rng.shuffle(turno)
            for escenario, variante in turno:
                registros = _clonar(datos)
                if variante == "Heap":
                    heap = _construir_heap(registros)
                    descartes = _invalidar_raices(registros, escenario)
                    accion = heap.proximo
                else:
                    descartes = _invalidar_raices(registros, escenario)
                    accion = lambda registros=registros: _barrido(registros)

                if escenario == "raices_descartadas":
                    datos_esperados = _clonar(datos)
                    _invalidar_raices(datos_esperados, escenario)
                    esperado = _barrido(datos_esperados)
                else:
                    esperado = _barrido(_clonar(datos))
                esperado_id = esperado.id_lote if esperado is not None else None

                tiempo, seleccionado = _medir_tiempo(accion)
                seleccionado_id = seleccionado.id_lote if seleccionado is not None else None
                if seleccionado_id != esperado_id:
                    raise AssertionError(
                        f"{variante} seleccionó {seleccionado_id}; se esperaba {esperado_id}"
                    )

                if variante == "Heap":
                    memoria = _medir_memoria_heap(datos, escenario, esperado_id)
                else:
                    memoria = _medir_memoria_barrido(datos, escenario, esperado_id)
                crudos.append(
                    {
                        "experimento": "EXP-02",
                        "variante": variante,
                        "tamano": tamano,
                        "repeticion": repeticion,
                        "semilla": semilla,
                        "escenario": escenario,
                        "raices_descartadas": descartes,
                        "tiempo_s": tiempo,
                        "memoria_pico_bytes": memoria,
                        "id_seleccionado": seleccionado_id or "",
                    }
                )
            print(
                f"EXP-02 n={tamano}, repetición {repeticion}/{repeticiones}",
                flush=True,
            )

        for escenario, variante in trabajos:
            filas = [
                fila
                for fila in crudos
                if fila["tamano"] == tamano
                and fila["escenario"] == escenario
                and fila["variante"] == variante
            ]
            tiempos = [fila["tiempo_s"] for fila in filas]
            memorias = [fila["memoria_pico_bytes"] for fila in filas]
            resumen.append(
                {
                    "experimento": "EXP-02",
                    "variante": variante,
                    "tamano": tamano,
                    "repeticiones": repeticiones,
                    "escenario": escenario,
                    "raices_descartadas": filas[0]["raices_descartadas"],
                    "mediana_tiempo_s": median(tiempos),
                    "min_tiempo_s": min(tiempos),
                    "max_tiempo_s": max(tiempos),
                    "mediana_memoria_bytes": median(memorias),
                    "min_memoria_bytes": min(memorias),
                    "max_memoria_bytes": max(memorias),
                }
            )

    protocolo_completo = repeticiones >= 10 and {100, 1000, 10000}.issubset(tamanos)
    _guardar_csv(directorio / "crudos.csv", crudos, "EXP-02")
    _guardar_csv(directorio / "resumen.csv", resumen, "EXP-02")
    metadatos = {
        "experimento": "EXP-02",
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "equipo": platform.platform(),
        "procesador": platform.processor(),
        "semilla": semilla,
        "tamanos": list(tamanos),
        "repeticiones": repeticiones,
        "protocolo_completo": protocolo_completo,
        "distribucion": (
            "Cada cinco secuencias de alta comparten fecha; orden de inserción "
            "barajado con semilla fija."
        ),
        "hipotesis": (
            "Barrido O(n); raíz válida del heap O(1); descartar k raíces "
            "agotadas/inactivas O(k log n); almacenamiento del heap O(n)."
        ),
        "escenarios": {
            "raiz_valida": "Todas las raíces son elegibles; la primera consulta devuelve la raíz.",
            "raices_descartadas": (
                "El 10 % de las raíces más próximas se agota o desactiva después "
                "de insertarse; la consulta las elimina antes de devolver el mínimo elegible."
            ),
        },
        "medicion": (
            "perf_counter para consulta con datos preparados; tracemalloc en pasada "
            "separada. Sin SQL, red, generación ni gráficos."
        ),
        "memoria": (
            "Heap: pico de construcción del índice y consulta, con Lote preexistentes. "
            "Barrido: asignación adicional de la consulta sobre una lista preexistente."
        ),
        "condicion": (
            "Lotes y estados restaurados en cada repetición; el orden de variantes "
            "y escenarios se alterna con la semilla."
        ),
    }
    metadatos["comparabilidad_exp03"] = _comparar_entorno_exp03(directorio, metadatos)
    (directorio / "exp02_entorno.json").write_text(
        json.dumps(metadatos, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    _crear_graficos(directorio, resumen)
    _crear_interpretacion(directorio, resumen, protocolo_completo, metadatos)
    return crudos, resumen


def _argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ejecuta la comparación heap/barrido EXP-02.")
    parser.add_argument("--tamanos", type=int, nargs="+", default=[100, 1000, 10000])
    parser.add_argument("--repeticiones", type=int, default=10)
    parser.add_argument("--semilla", type=int, default=7)
    parser.add_argument("--salida", type=Path, default=RAIZ / "resultados")
    return parser.parse_args()


if __name__ == "__main__":
    argumentos = _argumentos()
    ejecutar_experimento(
        tamanos=argumentos.tamanos,
        repeticiones=argumentos.repeticiones,
        semilla=argumentos.semilla,
        salida=argumentos.salida,
    )
