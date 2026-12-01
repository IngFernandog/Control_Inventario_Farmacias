# Datos sintéticos de Farmacias

- Fecha de generación: 2026-12-01
- Semilla: 7 (`random.Random(semilla)`, sin estado global)
- Comando: `python -m src.datos generar --semilla 7` (escribe en `datos/`; no sobrescribe CSV con filas)
- Verificación: repetir el comando con `--salida otra_carpeta` y comparar con `diff -r`; los archivos son idénticos.

## Distribución

- Medicamentos: 12 (`M001`…`M012`), nombres ficticios.
- Lotes: 40 (`L0001`…`L0040`). Los primeros cinco cubren las sedes A–E; los demás se reparten al azar. Vencen entre 2027-01-01 y 2027-03-31 (rango corto a propósito: exactamente 8 fechas se repiten, cada una en dos lotes, para probar el desempate por ID y secuencia). Cantidad entre 1 y 50; exactamente 7 lotes con saldo 0 (17,5 %) para probar el descarte del heap.
- Solicitudes: 15 (`S0001`…`S0015`) con orden 1…15, cantidad 1–10.
- Conexiones: A–B, B–C, A–C y C–D. La sede E tiene inventario y ningún enlace, por lo que `aisladas()` debe devolver solo E.

## Supuestos

- Datos ficticios, sin información personal ni indicaciones clínicas.
- Las sedes no tienen archivo propio: se derivan de lotes, solicitudes y extremos de conexiones.
- Enlaces simétricos y sin pesos; `(A,B)` y `(B,A)` son el mismo enlace.
- Los IDs no chocan con la muestra de demostración (`M1`, `L1`); las sedes A/B/C pueden coincidir con las de la web.
- La carga se puede repetir: solo agrega lo que falta y conserva los movimientos posteriores.
