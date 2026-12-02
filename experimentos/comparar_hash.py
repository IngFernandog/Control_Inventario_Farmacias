"""EXP-01: Tabla Hash frente a búsqueda secuencial."""

import csv
import gc
import json
import platform
import random
import tracemalloc

from collections.abc import Iterable, Sequence
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from time import perf_counter

from src.hash import HashMedicamentos
from src.modelos import Medicamento


# Funciones originales de comparación

def construir_hash(medicamentos: Sequence[Medicamento]) -> HashMedicamentos[Medicamento]:
    indice = HashMedicamentos[Medicamento](capacidad=2 * len(medicamentos) + 1)
    for medicamento in medicamentos:
        indice.insertar(medicamento.id_medicamento, medicamento)
    return indice


def construir_lista(medicamentos: Sequence[Medicamento]) -> list[Medicamento]:
    return list(medicamentos)


def buscar_hash(indice: HashMedicamentos[Medicamento], ids: Iterable[str]
                ) -> list[Medicamento | None]:
    return [indice.buscar(id_medicamento) for id_medicamento in ids]


def buscar_lista(medicamentos: Sequence[Medicamento], ids: Iterable[str]
                 ) -> list[Medicamento | None]:
    resultados: list[Medicamento | None] = []
    for id_medicamento in ids:
        encontrado = None
        for medicamento in medicamentos:
            if medicamento.id_medicamento == id_medicamento:
                encontrado = medicamento
                break
        resultados.append(encontrado)
    return resultados


# Configuración del experimento

SEMILLA = 7
TAMANOS = (100, 1000, 10000)
REPETICIONES = 10
CONSULTAS = 1000

SALIDA = Path(__file__).resolve().parents[1] / "resultados"


def generar_entradas(n, azar):
    medicamentos = [
        Medicamento(f"M{i:05d}", f"Medicamento simulado {i}")
        for i in range(1, n + 1)
    ]

    azar.shuffle(medicamentos)

    # Consultas existentes.
    consultas = [
        azar.choice(medicamentos).id_medicamento
        for _ in range(CONSULTAS // 2)
    ]

    # Consultas inexistentes.
    consultas += [
        f"M{n + i + 1:05d}"
        for i in range(CONSULTAS // 2)
    ]

    azar.shuffle(consultas)

    return medicamentos, consultas


def medir_busqueda(construir, buscar, medicamentos, consultas, esperados):
    estructura = construir(medicamentos)

    gc.collect()

    inicio = perf_counter()
    resultado = buscar(estructura, consultas)
    tiempo = perf_counter() - inicio

    # Verificar que ambas variantes obtengan los mismos resultados.
    assert len(resultado) == len(esperados)
    assert all(a is b for a, b in zip(resultado, esperados))

    del estructura, resultado

    gc.collect()

    # Medición independiente de memoria.
    tracemalloc.start()

    try:
        estructura = construir(medicamentos)
        resultado = buscar(estructura, consultas)
        _, memoria = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    assert len(resultado) == len(esperados)
    assert all(a is b for a, b in zip(resultado, esperados))

    return tiempo, memoria


def resumir(crudos):
    resumen = []

    for n in TAMANOS:
        for variante in ("Hash", "Lista"):

            grupo = [
                fila for fila in crudos
                if fila["tamano"] == n
                and fila["variante"] == variante
            ]

            tiempos = [f["tiempo_s"] for f in grupo]
            memorias = [f["memoria_pico_bytes"] for f in grupo]

            resumen.append({
                "experimento": "EXP-01",
                "variante": variante,
                "tamano": n,
                "repeticiones": len(grupo),
                "mediana_tiempo_s": median(tiempos),
                "min_tiempo_s": min(tiempos),
                "max_tiempo_s": max(tiempos),
                "mediana_memoria_bytes": median(memorias),
                "min_memoria_bytes": min(memorias),
                "max_memoria_bytes": max(memorias),
                "escenario": "",
                "raices_descartadas": ""
            })

    return resumen


# Conserva los resultados de los demás experimentos.

def actualizar_csv(nombre, nuevos):
    ruta = SALIDA / nombre
    anteriores = []
    columnas = list(nuevos[0].keys())

    if ruta.exists() and ruta.stat().st_size > 0:
        with ruta.open("r", encoding="utf-8-sig", newline="") as archivo:
            lector = csv.DictReader(archivo)
            columnas = list(lector.fieldnames or [])

            if not set(nuevos[0]).issubset(columnas):
                raise ValueError(
                    f"Revisar las columnas existentes de {nombre}"
                )

            anteriores = [
                fila for fila in lector
                if fila["experimento"] != "EXP-01"
            ]

    temporal = ruta.with_suffix(".tmp")

    with temporal.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(
            archivo,
            fieldnames=columnas
        )

        escritor.writeheader()
        escritor.writerows(anteriores)
        escritor.writerows(nuevos)

    temporal.replace(ruta)


def generar_graficos(resumen):
    import matplotlib.pyplot as plt

    fig, ejes = plt.subplots(1, 2, figsize=(12, 5))

    for variante in ("Hash", "Lista"):

        filas = [
            f for f in resumen
            if f["variante"] == variante
        ]

        tamanos = [f["tamano"] for f in filas]
        tiempos = [f["mediana_tiempo_s"] for f in filas]

        memorias = [
            f["mediana_memoria_bytes"] / 1024
            for f in filas
        ]

        ejes[0].plot(
            tamanos,
            tiempos,
            marker="o",
            label=variante
        )

        ejes[1].plot(
            tamanos,
            memorias,
            marker="o",
            label=variante
        )

    ejes[0].set_title("Búsqueda (mediana)")
    ejes[0].set_ylabel("Tiempo (s)")

    ejes[1].set_title("Memoria pico (mediana)")
    ejes[1].set_ylabel("Memoria (KiB)")

    for eje in ejes:
        eje.set_xlabel("Medicamentos")
        eje.set_xscale("log")
        eje.set_yscale("log")
        eje.grid(True, alpha=0.25)
        eje.legend()

    fig.suptitle("EXP-01: Hash frente a búsqueda secuencial")
    fig.tight_layout()

    fig.savefig(SALIDA / "exp01_graficos.png", dpi=160)
    fig.savefig(SALIDA / "exp01_graficos.svg")

    plt.close(fig)


def guardar_entorno():
    entorno = {
        "experimento": "EXP-01",
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "equipo": platform.platform(),
        "procesador": platform.processor(),
        "semilla": SEMILLA,
        "tamanos": list(TAMANOS),
        "repeticiones": REPETICIONES,
        "consultas_por_repeticion": CONSULTAS,
        "protocolo_completo": True,
        "distribucion": "50% consultas existentes y 50% inexistentes",
        "hipotesis": "Hash O(1) esperado; búsqueda secuencial O(n)",
        "medicion": "perf_counter y tracemalloc en pasadas separadas",
        "memoria": "Pico adicional de construcción y búsqueda",
        "condicion": "Construcción fuera del cronometraje; sin SQL ni red"
    }

    with (SALIDA / "exp01_entorno.json").open(
        "w", encoding="utf-8"
    ) as archivo:

        json.dump(
            entorno,
            archivo,
            indent=2,
            ensure_ascii=False
        )


def generar_interpretacion(resumen):
    lineas = [
        "# EXP-01: Hash frente a búsqueda secuencial",
        "",
        "Protocolo ejecutado: 10 repeticiones por tamaño y variante.",
        "",
        "Cada medición comprende 1000 consultas por ID.",
        "",
        "| Medicamentos | Hash (s) | Lista (s) | Lista/Hash |",
        "|---:|---:|---:|---:|"
    ]

    for n in TAMANOS:

        fila_hash = next(
            f for f in resumen
            if f["tamano"] == n and f["variante"] == "Hash"
        )

        fila_lista = next(
            f for f in resumen
            if f["tamano"] == n and f["variante"] == "Lista"
        )

        th = fila_hash["mediana_tiempo_s"]
        tl = fila_lista["mediana_tiempo_s"]

        lineas.append(
            f"| {n} | {th:.9f} | {tl:.9f} | {tl / th:.2f} |"
        )

    lineas.extend([
        "",
        "## Lectura de resultados",
        "",
        "| Medicamentos | Memoria Hash (bytes) | Memoria lista (bytes) |",
        "|---:|---:|---:|"
    ])

    for n in TAMANOS:

        fila_hash = next(
            f for f in resumen
            if f["tamano"] == n and f["variante"] == "Hash"
        )

        fila_lista = next(
            f for f in resumen
            if f["tamano"] == n and f["variante"] == "Lista"
        )

        mh = fila_hash["mediana_memoria_bytes"]
        ml = fila_lista["mediana_memoria_bytes"]

        lineas.append(f"| {n} | {mh:.0f} | {ml:.0f} |")

    lineas.extend([
        "",
        "La tabla Hash permite localizar medicamentos mediante una "
        "función de dispersión, con complejidad esperada O(1) "
        "para claves de longitud acotada.",
        "",
        "La búsqueda secuencial revisa los registros uno por uno "
        "hasta encontrar el medicamento o llegar al final de la lista.",
        "",
        "La tabla Hash utiliza memoria adicional para almacenar "
        "sus cubetas y nodos enlazados.",
        "",
        "Los tiempos excluyen la construcción de las estructuras.",
        "",
        "La memoria corresponde a la construcción y consulta de "
        "cada estructura, sin volver a contar los medicamentos.",
        "",
        "Los resultados corresponden al entorno registrado y "
        "no constituyen una garantía de rendimiento en otros equipos."
    ])

    (SALIDA / "exp01_interpretacion.md").write_text(
        "\n".join(lineas),
        encoding="utf-8"
    )


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)

    azar = random.Random(SEMILLA)
    crudos = []

    variantes = [
        ("Hash", construir_hash, buscar_hash),
        ("Lista", construir_lista, buscar_lista)
    ]

    print("EXP-01: Hash frente a busqueda secuencial")

    for n in TAMANOS:

        print(f"\nMedicamentos: {n}")

        medicamentos, consultas = generar_entradas(n, azar)

        referencia = {
            medicamento.id_medicamento: medicamento
            for medicamento in medicamentos
        }

        esperados = [
            referencia.get(identificador)
            for identificador in consultas
        ]

        # Calentamiento de ambas variantes.
        for _, construir, buscar in variantes:
            buscar(construir(medicamentos), consultas)

        for repeticion in range(1, REPETICIONES + 1):

            orden = variantes[:]
            azar.shuffle(orden)

            for nombre, construir, buscar in orden:

                tiempo, memoria = medir_busqueda(
                    construir,
                    buscar,
                    medicamentos,
                    consultas,
                    esperados
                )

                crudos.append({
                    "experimento": "EXP-01",
                    "variante": nombre,
                    "tamano": n,
                    "repeticion": repeticion,
                    "semilla": SEMILLA,
                    "tiempo_s": tiempo,
                    "memoria_pico_bytes": memoria,
                    "altura": "",
                    "escenario": "",
                    "raices_descartadas": "",
                    "id_seleccionado": ""
                })

                print(
                    f"{nombre:6} | "
                    f"Rep. {repeticion:02} | "
                    f"{tiempo:.9f} s | "
                    f"{memoria} bytes"
                )

    resumen = resumir(crudos)

    actualizar_csv("crudos.csv", crudos)
    actualizar_csv("resumen.csv", resumen)

    generar_graficos(resumen)
    guardar_entorno()
    generar_interpretacion(resumen)

    print("\nEXP-01 completado correctamente.")
    print(f"Mediciones realizadas: {len(crudos)}")
    print(f"Resultados guardados en: {SALIDA}")


if __name__ == "__main__":
    main()