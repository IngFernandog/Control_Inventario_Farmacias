# EXP-01: Hash frente a búsqueda secuencial

Protocolo ejecutado: 10 repeticiones por tamaño y variante.

Cada medición comprende 1000 consultas por ID.

| Medicamentos | Hash (s) | Lista (s) | Lista/Hash |
|---:|---:|---:|---:|
| 100 | 0.001400450 | 0.003446000 | 2.46 |
| 1000 | 0.001357500 | 0.032126500 | 23.67 |
| 10000 | 0.001471850 | 0.397133000 | 269.82 |

## Lectura de resultados

| Medicamentos | Memoria Hash (bytes) | Memoria lista (bytes) |
|---:|---:|---:|
| 100 | 21463 | 9808 |
| 1000 | 122223 | 17008 |
| 10000 | 1130223 | 89008 |

La tabla Hash permite localizar medicamentos mediante una función de dispersión, con complejidad esperada O(1) para claves de longitud acotada.

La búsqueda secuencial revisa los registros uno por uno hasta encontrar el medicamento o llegar al final de la lista.

La tabla Hash utiliza memoria adicional para almacenar sus cubetas y nodos enlazados.

Los tiempos excluyen la construcción de las estructuras.

La memoria corresponde a la construcción y consulta de cada estructura, sin volver a contar los medicamentos.

Los resultados corresponden al entorno registrado y no constituyen una garantía de rendimiento en otros equipos.