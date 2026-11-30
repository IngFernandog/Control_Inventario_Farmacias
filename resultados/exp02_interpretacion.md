# EXP-02 · Selección del próximo vencimiento

Protocolo completo: **sí**.

El entorno registrado para EXP-03 difiere del de EXP-02 (python: EXP-03='3.13.17', EXP-02='3.13.5'; equipo: EXP-03='Windows-11-10.0.26200-SP0', EXP-02='Windows-11-10.0.26300-SP0'; procesador: EXP-03='Intel64 Family 6 Model 142 Stepping 12, GenuineIntel', EXP-02='Intel64 Family 6 Model 186 Stepping 3, GenuineIntel'). No compares sus tiempos entre experimentos sin repetirlos en un mismo entorno.

La consulta del heap usa el índice ya construido. En el segundo escenario, el 10 % de las raíces cronológicamente más próximas se agota o desactiva después de insertarse; el heap las descarta al consultar. El barrido examina los mismos lotes y aplica el mismo criterio (vencimiento, secuencia).

El tiempo mide solo la selección. La memoria del heap mide el pico de su índice y selección, con los objetos Lote preparados antes de trazar; la memoria del barrido mide asignaciones adicionales de la consulta sobre la lista preparada. Se excluyen SQL, red, generación y gráficos.

| Escenario | Lotes | Variante | Mediana (s) | Rango (s) | Mediana pico (bytes) |
| --- | ---: | --- | ---: | ---: | ---: |
| raices_descartadas | 100 | Barrido | 0.000016300 | 0.000015100–0.000019900 | 216 |
| raices_descartadas | 100 | Heap | 0.000029200 | 0.000027100–0.000042800 | 25844 |
| raices_descartadas | 1000 | Barrido | 0.000148900 | 0.000134800–0.000392100 | 216 |
| raices_descartadas | 1000 | Heap | 0.000359900 | 0.000348600–0.000772500 | 218240 |
| raices_descartadas | 10000 | Barrido | 0.002237200 | 0.001743400–0.004263800 | 216 |
| raices_descartadas | 10000 | Heap | 0.005948550 | 0.005080600–0.007583000 | 2370144 |
| raiz_valida | 100 | Barrido | 0.000017250 | 0.000016200–0.000037200 | 216 |
| raiz_valida | 100 | Heap | 0.000001800 | 0.000000800–0.000003600 | 19276 |
| raiz_valida | 1000 | Barrido | 0.000150300 | 0.000144400–0.000159900 | 216 |
| raiz_valida | 1000 | Heap | 0.000002850 | 0.000001200–0.000004700 | 138248 |
| raiz_valida | 10000 | Barrido | 0.002316550 | 0.001935100–0.005274800 | 216 |
| raiz_valida | 10000 | Heap | 0.000003550 | 0.000002900–0.000005000 | 1570088 |

## Lectura de resultados

El barrido tiene costo O(n) por consulta. El heap consulta la raíz válida en O(1) y puede tardar O(k log n) cuando debe retirar k raíces inválidas; construirlo cuesta O(n log n) mediante inserciones y ocupa O(n).
- Con 10000 lotes y escenario raiz_valida, el barrido tardó 652.56 veces lo que el heap.
- Con 10000 lotes y escenario raices_descartadas, el heap tardó 2.66 veces lo que el barrido.

Las cifras describen únicamente el entorno registrado en exp02_entorno.json; no son garantías para otras máquinas o distribuciones.
