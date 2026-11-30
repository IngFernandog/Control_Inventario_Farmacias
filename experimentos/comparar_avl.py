"""EXP-03: construcción AVL/BST con los mismos lotes y convención de altura.

medir.py debe preparar los lotes antes de medir y construir un árbol nuevo en
cada repetición. Altura, inorden y validaciones se consultan fuera del tiempo
de construcción. El BST es totalmente iterativo para soportar claves ordenadas.
"""

from collections.abc import Iterable
from pathlib import Path
import sys

# Permite ejecución directa y python -m experimentos.comparar_avl.
RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
from dataclasses import dataclass

from src.avl import ArbolLotes, ClaveLote, validar_clave
from src.modelos import Lote


@dataclass
class NodoBST:
    lote: Lote
    izquierdo: "NodoBST | None" = None
    derecho: "NodoBST | None" = None


class BSTLotes:
    """BST sin balanceo. Vacío tiene altura 0 y hoja 1.

    Inserción/búsqueda O(h); construcción ordenada O(n²), inorden O(n).
    """

    def __init__(self) -> None:
        self._raiz: NodoBST | None = None

    def insertar(self, lote: Lote) -> None:
        if not isinstance(lote, Lote):
            raise TypeError("insertar espera un Lote")
        nuevo = NodoBST(lote)
        if self._raiz is None:
            self._raiz = nuevo
            return
        actual = self._raiz
        clave = lote.clave
        while True:
            if clave == actual.lote.clave:
                raise ValueError(f"clave de lote duplicada: {clave}")
            if clave < actual.lote.clave:
                if actual.izquierdo is None:
                    actual.izquierdo = nuevo
                    return
                actual = actual.izquierdo
            else:
                if actual.derecho is None:
                    actual.derecho = nuevo
                    return
                actual = actual.derecho

    def buscar(self, clave: ClaveLote) -> Lote | None:
        clave = validar_clave(clave)
        actual = self._raiz
        while actual is not None:
            if clave == actual.lote.clave:
                return actual.lote
            if clave < actual.lote.clave:
                actual = actual.izquierdo
            else:
                actual = actual.derecho
        return None

    def en_orden(self) -> list[Lote]:
        resultado: list[Lote] = []
        pila: list[NodoBST] = []
        actual = self._raiz
        while pila or actual is not None:
            while actual is not None:
                pila.append(actual)
                actual = actual.izquierdo
            actual = pila.pop()
            resultado.append(actual.lote)
            actual = actual.derecho
        return resultado

    @property
    def altura(self) -> int:
        if self._raiz is None:
            return 0
        maxima = 0
        pila = [(self._raiz, 1)]
        while pila:
            nodo, nivel = pila.pop()
            maxima = max(maxima, nivel)
            if nodo.izquierdo is not None:
                pila.append((nodo.izquierdo, nivel + 1))
            if nodo.derecho is not None:
                pila.append((nodo.derecho, nivel + 1))
        return maxima


def construir_avl(lotes: Iterable[Lote]) -> ArbolLotes:
    arbol = ArbolLotes()
    for lote in lotes:
        arbol.insertar(lote)
    return arbol


def construir_bst(lotes: Iterable[Lote]) -> BSTLotes:
    arbol = BSTLotes()
    for lote in lotes:
        arbol.insertar(lote)
    return arbol


def ejecutar_experimento(tamanos=(100, 1000, 10000), repeticiones=10,
                         semilla=7, salida=None):
    """EXP-03 reproducible. No incluye SQL, red, generación ni dibujo al medir."""
    import csv
    from datetime import date, timedelta, datetime, timezone
    import json
    import platform
    import random
    from statistics import median
    from experimentos.medir import medir_construccion

    if repeticiones < 1 or not tamanos or any(type(n) is not int or n < 1 for n in tamanos):
        raise ValueError("Usar tamaños y repeticiones positivos")
    salida = Path(salida) if salida else RAIZ / "resultados"
    salida.mkdir(parents=True, exist_ok=True)
    rng = random.Random(semilla)
    crudos, resumen = [], []
    for n in tamanos:
        lotes = [Lote(f"L{i:06d}", "M1", "A", date(2027, 1, 1) + timedelta(days=i), 5)
                 for i in range(n)]
        esperadas = [l.clave for l in lotes]

        def validar(arbol):
            if [l.clave for l in arbol.en_orden()] != esperadas:
                raise AssertionError("El inorden difiere de las entradas")
            if isinstance(arbol, ArbolLotes):
                if not arbol.validar_balance():
                    raise AssertionError("AVL inválido")
            elif arbol.altura != n:
                raise AssertionError("El BST creciente debe tener altura n")

        variantes = [("AVL", construir_avl), ("BST", construir_bst)]
        for _, construir in variantes:
            validar(construir(lotes))  # Calentamiento fuera de las mediciones.
        for repeticion in range(1, repeticiones + 1):
            turno = variantes.copy()
            rng.shuffle(turno)
            for nombre, construir in turno:
                tiempo, memoria, altura = medir_construccion(construir, lotes, validar)
                crudos.append(dict(experimento="EXP-03", variante=nombre, tamano=n,
                                   repeticion=repeticion, semilla=semilla, tiempo_s=tiempo,
                                   memoria_pico_bytes=memoria, altura=altura))
            print(f"EXP-03 n={n}, repetición {repeticion}/{repeticiones}", flush=True)
        for nombre, _ in variantes:
            filas = [f for f in crudos if f["tamano"] == n and f["variante"] == nombre]
            tiempos = [f["tiempo_s"] for f in filas]
            memorias = [f["memoria_pico_bytes"] for f in filas]
            resumen.append(dict(experimento="EXP-03", variante=nombre, tamano=n,
                                repeticiones=repeticiones, mediana_tiempo_s=median(tiempos),
                                min_tiempo_s=min(tiempos), max_tiempo_s=max(tiempos),
                                mediana_memoria_bytes=median(memorias),
                                min_memoria_bytes=min(memorias), max_memoria_bytes=max(memorias)))

    def guardar(nombre, nuevas):
        archivo = salida / nombre
        anteriores = []
        campos = list(nuevas[0])
        if archivo.exists():
            with archivo.open(encoding="utf-8-sig", newline="") as f:
                lector = csv.DictReader(f)
                campos = list(dict.fromkeys(campos + (lector.fieldnames or [])))
                anteriores = [r for r in lector if r.get("experimento") != "EXP-03"]
        temporal = archivo.with_suffix(".tmp")
        with temporal.open("w", encoding="utf-8", newline="") as f:
            escritor = csv.DictWriter(f, fieldnames=campos)
            escritor.writeheader()
            escritor.writerows(anteriores + nuevas)
        temporal.replace(archivo)

    guardar("crudos.csv", crudos)
    guardar("resumen.csv", resumen)
    completo = repeticiones >= 10 and {100, 1000, 10000}.issubset(tamanos)
    metadatos = dict(experimento="EXP-03", fecha_utc=datetime.now(timezone.utc).isoformat(),
                     python=platform.python_version(), equipo=platform.platform(),
                     procesador=platform.processor(), semilla=semilla, tamanos=list(tamanos),
                     repeticiones=repeticiones, protocolo_completo=completo,
                     distribucion="Fechas estrictamente crecientes; misma lista de lotes para ambas variantes",
                     hipotesis="Construcción ordenada BST O(n²), AVL O(n log n); memoria de índices O(n)",
                     medicion="perf_counter y tracemalloc en pasadas separadas; sin SQL/red/dibujo",
                     memoria="Pico adicional de construcción; objetos Lote preparados antes de trazar",
                     condicion="Construcción de árboles nuevos; una pasada de calentamiento; orden alternado por semilla")
    (salida / "exp03_entorno.json").write_text(json.dumps(metadatos, indent=2, ensure_ascii=False), encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figura, ejes = plt.subplots(1, 3, figsize=(14, 4))
    for nombre in ("AVL", "BST"):
        filas = [r for r in resumen if r["variante"] == nombre]
        xs = [r["tamano"] for r in filas]
        ejes[0].plot(xs, [r["mediana_tiempo_s"] for r in filas], "o-", label=nombre)
        ejes[1].plot(xs, [r["mediana_memoria_bytes"] / 1024 for r in filas], "o-", label=nombre)
        alturas = [next(f["altura"] for f in crudos if f["variante"] == nombre and f["tamano"] == n) for n in xs]
        ejes[2].plot(xs, alturas, "o-", label=nombre)
    for eje, titulo, unidad in zip(ejes, ["Construcción (mediana)", "Memoria pico (mediana)", "Altura"],
                                  ["Tiempo (s)", "Memoria (KiB)", "Niveles"]):
        eje.set(title=titulo, xlabel="Lotes", ylabel=unidad, xscale="log", yscale="log")
        eje.grid(True, alpha=.25)
        eje.legend()
    figura.suptitle("EXP-03: AVL frente a BST con entradas crecientes")
    figura.tight_layout()
    figura.savefig(salida / "exp03_graficos.png", dpi=160)
    figura.savefig(salida / "exp03_graficos.svg")
    plt.close(figura)

    texto = ["# EXP-03: resultados medidos", "",
             "Protocolo completo." if completo else "Ejecución reducida: no sustituye el protocolo completo.", "",
             "| Lotes | AVL (s) | BST (s) | BST/AVL | Altura AVL | Altura BST |",
             "|---:|---:|---:|---:|---:|---:|"]
    for n in tamanos:
        avl = next(r for r in resumen if r["tamano"] == n and r["variante"] == "AVL")
        bst = next(r for r in resumen if r["tamano"] == n and r["variante"] == "BST")
        ha = next(r["altura"] for r in crudos if r["tamano"] == n and r["variante"] == "AVL")
        hb = next(r["altura"] for r in crudos if r["tamano"] == n and r["variante"] == "BST")
        razon = bst["mediana_tiempo_s"] / avl["mediana_tiempo_s"]
        texto.append(f"| {n} | {avl['mediana_tiempo_s']:.6f} | {bst['mediana_tiempo_s']:.6f} | {razon:.2f} | {ha} | {hb} |")
    texto += ["", "Las alturas verificadas muestran la cadena del BST y el equilibrio del AVL. "
              "La construcción creciente del BST requiere O(n²); el AVL mantiene O(n log n). "
              "Los tiempos son observaciones del entorno registrado, no una prueba de Big-O.", "",
              "La memoria mide solo las asignaciones durante la construcción, sin volver a contar los lotes "
              "compartidos. Revisar medianas y rangos en resumen.csv; las diferencias incluyen alturas "
              "almacenadas y temporales de ejecución. No se midió rendimiento de MySQL ni del navegador."]
    (salida / "exp03_interpretacion.md").write_text("\n".join(texto) + "\n", encoding="utf-8")
    return resumen


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="EXP-03: construcción AVL/BST")
    parser.add_argument("--tamanos", nargs="+", type=int, default=[100, 1000, 10000])
    parser.add_argument("--repeticiones", type=int, default=10)
    parser.add_argument("--semilla", type=int, default=7)
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    ejecutar_experimento(args.tamanos, args.repeticiones, args.semilla, args.salida)
