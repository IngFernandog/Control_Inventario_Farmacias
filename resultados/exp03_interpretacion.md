# EXP-03: resultados medidos

Protocolo completo.

| Lotes | AVL (s) | BST (s) | BST/AVL | Altura AVL | Altura BST |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.000727 | 0.001176 | 1.62 | 7 | 100 |
| 1000 | 0.010922 | 0.126660 | 11.60 | 10 | 1000 |
| 10000 | 0.187169 | 14.681169 | 78.44 | 14 | 10000 |

Las alturas verificadas muestran la cadena del BST y el equilibrio del AVL. La construcción creciente del BST requiere O(n²); el AVL mantiene O(n log n). Los tiempos son observaciones del entorno registrado, no una prueba de Big-O.

La memoria mide solo las asignaciones durante la construcción, sin volver a contar los lotes compartidos. Revisar medianas y rangos en resumen.csv; las diferencias incluyen alturas almacenadas y temporales de ejecución. No se midió rendimiento de MySQL ni del navegador.
