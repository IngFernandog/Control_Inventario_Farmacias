# EXP-02 · Selección del próximo vencimiento

Protocolo completo: **sí**.

El registro de EXP-03 coincide en Python, sistema y procesador.

La consulta del heap usa el índice ya construido. En el segundo escenario, el 10 % de las raíces cronológicamente más próximas se agota o desactiva después de insertarse; el heap las descarta al consultar. El barrido examina los mismos lotes y aplica el mismo criterio (vencimiento, secuencia).

El tiempo mide solo la selección. La memoria del heap mide el pico de su índice y selección, con los objetos Lote preparados antes de trazar; la memoria del barrido mide asignaciones adicionales de la consulta sobre la lista preparada. Se excluyen SQL, red, generación y gráficos.

| Escenario | Lotes | Variante | Mediana (s) | Rango (s) | Mediana pico (bytes) |
| --- | ---: | --- | ---: | ---: | ---: |
| raices_descartadas | 100 | Barrido | 0.000041900 | 0.000036000–0.000066200 | 240 |
| raices_descartadas | 100 | Heap | 0.000078050 | 0.000062100–0.000098200 | 26732 |
| raices_descartadas | 1000 | Barrido | 0.000314350 | 0.000303100–0.000379800 | 240 |
| raices_descartadas | 1000 | Heap | 0.000832550 | 0.000797100–0.001035300 | 226400 |
| raices_descartadas | 10000 | Barrido | 0.004784250 | 0.003388000–0.005920900 | 240 |
| raices_descartadas | 10000 | Heap | 0.012199650 | 0.011583300–0.017861600 | 2450272 |
| raiz_valida | 100 | Barrido | 0.000041050 | 0.000035000–0.000065100 | 240 |
| raiz_valida | 100 | Heap | 0.000004050 | 0.000002200–0.000007100 | 19300 |
| raiz_valida | 1000 | Barrido | 0.000357450 | 0.000307000–0.000454900 | 240 |
| raiz_valida | 1000 | Heap | 0.000004300 | 0.000002500–0.000007500 | 138272 |
| raiz_valida | 10000 | Barrido | 0.004556750 | 0.003661900–0.008427400 | 240 |
| raiz_valida | 10000 | Heap | 0.000004800 | 0.000003900–0.000010600 | 1570112 |

## Lectura de resultados

El barrido tiene costo O(n) por consulta. El heap consulta la raíz válida en O(1) y puede tardar O(k log n) cuando debe retirar k raíces inválidas; construirlo cuesta O(n log n) mediante inserciones y ocupa O(n).
- Con 10000 lotes y escenario raiz_valida, el barrido tardó 949.32 veces lo que el heap.
- Con 10000 lotes y escenario raices_descartadas, el heap tardó 2.55 veces lo que el barrido.

Las cifras describen únicamente el entorno registrado en exp02_entorno.json; no son garantías para otras máquinas o distribuciones.
