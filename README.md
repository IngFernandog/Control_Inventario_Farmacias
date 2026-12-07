# Control de Inventario de Farmacias - Grupo 07

Sistema desarrollado en Python para controlar el inventario de medicamentos, gestionar lotes, consultar próximos vencimientos y administrar solicitudes entre las sedes de una red de farmacias.

El proyecto aplica estructuras de datos orientadas a objetos y utiliza una interfaz web desarrollada con Flask y una base de datos MySQL para conservar la información.

## 1. Objetivos del proyecto

- Gestionar medicamentos y lotes mediante estructuras de datos propias.
- Optimizar la búsqueda de medicamentos por identificador.
- Organizar los lotes según sus fechas de vencimiento.
- Identificar el próximo lote activo con unidades disponibles.
- Controlar entradas, salidas y alertas de stock.
- Atender solicitudes según su orden de llegada.
- Representar las conexiones entre las sedes de una red de farmacias.
- Garantizar la persistencia de los registros mediante MySQL.
- Evaluar experimentalmente el rendimiento de las estructuras implementadas.

## 2. Tecnologías utilizadas

| Tecnología | Aplicación |
| --- | --- |
| Python | Lógica del sistema y estructuras de datos |
| Flask | Servidor web y API REST |
| MySQL Server 8.0 | Persistencia de información |
| PyMySQL | Comunicación entre Python y MySQL |
| HTML | Estructura de la interfaz web |
| CSS | Diseño y distribución visual |
| JavaScript | Interacción con el usuario y consultas a la API |
| Matplotlib | Generación de gráficos experimentales |
| Unittest | Pruebas automatizadas |
| Git y GitHub | Control de versiones y trabajo colaborativo |

El proyecto utiliza Python 3.10 o superior. La ejecución final de los experimentos se realizó con Python 3.14.7 en Windows 11.

## 3. Estado del desarrollo

El sistema cuenta con las estructuras de datos, el gestor de inventario, la persistencia, las rutas HTTP y la interfaz web integrados.

Funcionalidades implementadas:

- Registro y búsqueda de medicamentos.
- Registro de lotes.
- Listado de lotes mediante recorrido inorden del AVL.
- Consulta del próximo vencimiento mediante Min-Heap.
- Activación y desactivación de lotes.
- Registro de entradas y salidas de inventario.
- Consulta de stock por medicamento y sede.
- Alertas de reposición.
- Registro y atención de solicitudes FIFO.
- Registro de nuevas sedes.
- Conexión y reconexión entre sedes.
- Bloqueo de enlaces.
- Recorridos BFS y DFS.
- Identificación de sedes aisladas.
- Exportación del inventario en formato CSV.
- Carga inicial de datos y recuperación del estado desde MySQL.

La interfaz permite acceder a las operaciones principales del gestor sin necesidad de utilizar directamente la consola de Python.

## 4. Estructura del proyecto

```text
Control_Inventario_Farmacias/
│
├── datos/
│   ├── medicamentos.csv
│   ├── lotes.csv
│   ├── solicitudes.csv
│   └── conexiones.csv
│
├── experimentos/
│   ├── comparar_hash.py
│   ├── comparar_heap.py
│   ├── comparar_avl.py
│   └── medir.py
│
├── muestra_farmacias/
│   ├── medicamentos.csv
│   ├── lotes.csv
│   ├── solicitudes.csv
│   └── conexiones.csv
│
├── resultados/
│   ├── crudos.csv
│   ├── resumen.csv
│   ├── exp01_entorno.json
│   ├── exp01_graficos.png
│   ├── exp01_graficos.svg
│   ├── exp01_interpretacion.md
│   ├── exp02_entorno.json
│   ├── exp02_graficos.png
│   ├── exp02_graficos.svg
│   ├── exp02_interpretacion.md
│   ├── exp03_entorno.json
│   ├── exp03_graficos.png
│   ├── exp03_graficos.svg
│   └── exp03_interpretacion.md
│
├── sql/
│   └── esquema.sql
│
├── src/
│   ├── __init__.py
│   ├── avl.py
│   ├── cola.py
│   ├── datos.py
│   ├── gestor.py
│   ├── grafo.py
│   ├── hash.py
│   ├── heap.py
│   ├── modelos.py
│   ├── persistencia.py
│   └── rutas.py
│
├── static/
│   ├── css/
│   │   └── estilos.css
│   └── js/
│       └── app.js
│
├── templates/
│   └── index.html
│
├── tests/
│   ├── test_avl.py
│   ├── test_datos.py
│   ├── test_gestor.py
│   ├── test_hash.py
│   ├── test_heap.py
│   ├── test_persistencia.py
│   ├── test_red_cola.py
│   └── test_web.py
│
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## 5. Instalación y configuración

### 5.1. Clonar el repositorio

```bash
git clone https://github.com/IngFernandog/Control_Inventario_Farmacias.git
cd Control_Inventario_Farmacias
```

### 5.2. Crear un entorno virtual

Desde la terminal de Visual Studio Code:

```powershell
python -m venv .venv
```

Activar el entorno virtual en Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5.3. Instalar las dependencias

```powershell
python -m pip install -r requirements.txt
```

Las dependencias principales son:

```text
Flask>=3.1,<4
PyMySQL[rsa]>=1.1,<2
matplotlib>=3.9,<4
```

### 5.4. Configurar MySQL

El proyecto utiliza MySQL Community Server 8.0. La versión de referencia comprobada por el equipo es 8.0.46.

MySQL Workbench se utiliza como cliente de administración.

1. Abrir MySQL Workbench.
2. Establecer una conexión con el servidor local.
3. Abrir el archivo `sql/esquema.sql`.
4. Ejecutar el script completo.
5. Actualizar el panel Schemas.

El script crea la base de datos:

```sql
control_inventario_farmacias
```

La base utiliza el motor InnoDB y contiene seis tablas:

| Tabla | Información almacenada |
| --- | --- |
| medicamentos | Catálogo de medicamentos |
| sedes | Farmacias registradas |
| lotes | Vencimientos, cantidades y estados |
| conexiones | Enlaces activos y bloqueados |
| solicitudes | Solicitudes pendientes y atendidas |
| movimientos | Historial de entradas y salidas |

El script utiliza `CREATE IF NOT EXISTS`, por lo que puede ejecutarse nuevamente sin eliminar las tablas existentes.

### 5.5. Configurar la conexión del sistema

La conexión con MySQL se realiza mediante la clase `PersistenciaMySQL`.

Parámetros de referencia:

| Parámetro | Valor |
| --- | --- |
| Host | 127.0.0.1 |
| Puerto | 3306 |
| Base de datos | control_inventario_farmacias |
| Usuario | Usuario configurado en MySQL |
| Contraseña | Contraseña local |

Ejemplo de configuración del repositorio:

```python
from src.persistencia import PersistenciaMySQL

repositorio = PersistenciaMySQL(
    host="127.0.0.1",
    usuario="usuario_local",
    password="clave_local",
    puerto=3306,
    base_datos="control_inventario_farmacias"
)
```

En la configuración actual, revisar los parámetros de conexión utilizados por `main.py` antes de iniciar el servidor.

Las credenciales personales deben configurarse localmente y no deben incluirse en los archivos publicados en GitHub.

## 6. Ejecutar el sistema

Desde la raíz del proyecto y con el entorno virtual activado:

```powershell
python main.py
```

Abrir la siguiente dirección en el navegador:

```text
http://127.0.0.1:5000
```

El servidor inicializa la conexión con MySQL, recupera los datos almacenados, carga los registros iniciales que todavía no existen y registra las rutas de Flask.

Para detener el servidor, presionar:

```text
Ctrl + C
```

El servidor de desarrollo está destinado a la ejecución local del proyecto.

## 7. Arquitectura del sistema

El sistema separa la interfaz, las reglas del negocio, las estructuras de datos y la persistencia.

```text
Usuario
   |
Interfaz web (HTML, CSS y JavaScript)
   |
API REST (Flask)
   |
GestorInventario
   |
   +-- Tabla Hash
   +-- Árbol AVL
   +-- Min-Heap
   +-- Cola FIFO
   +-- Grafo de farmacias
   |
PersistenciaMySQL
   |
Base de datos MySQL
```

La interfaz realiza peticiones HTTP al servidor Flask.

Las rutas reciben los datos, verifican su formato y delegan las operaciones al gestor.

El gestor administra las reglas del inventario, coordina las estructuras de datos y solicita a MySQL las operaciones de persistencia.

Las modificaciones confirmadas en la base de datos se reflejan en las estructuras de datos utilizadas durante la ejecución.

## 8. Modelo de datos

Los registros principales se encuentran en `src/modelos.py`.

```python
Medicamento(id_medicamento, denominacion)

Sede(id)

Lote(id_lote, id_medicamento, sede, vencimiento, cantidad, activo=True)

Movimiento(id_op, id_lote, delta, saldo_anterior, saldo_posterior)

Solicitud(id, sede, medicamento, cantidad, orden)
```

### Reglas de integración

- Los identificadores y textos no pueden estar vacíos.
- Los espacios exteriores se eliminan durante la validación.
- Las fechas de vencimiento utilizan `datetime.date`.
- La cantidad de un lote debe ser un entero no negativo.
- El estado de un lote debe ser booleano.
- Los identificadores, medicamento, sede y vencimiento del lote permanecen fijos.
- Medicamento, sede, solicitud y movimiento son registros inmutables.
- No se permiten identificadores duplicados.
- Los medicamentos y sedes relacionados deben existir previamente.
- Las cantidades solicitadas deben ser mayores que cero.
- No se permiten movimientos que generen un saldo negativo.
- Los movimientos con identificadores repetidos son rechazados.
- Los rechazos del dominio se registran en la bitácora del gestor.
- La secuencia original de alta se conserva para el desempate del Heap.
- Hash, AVL y Heap utilizan referencias al mismo objeto Lote cuando este se encuentra indexado.

La atención FIFO descuenta de los lotes activos y vigentes de la sede por orden de vencimiento y registra un movimiento por lote en la misma transacción.

## 9. Estructuras de datos implementadas

### 9.1. Tabla Hash

Archivo: `src/hash.py`

La clase `HashMedicamentos[T]` permite almacenar y buscar medicamentos y lotes mediante su identificador.

Utiliza una función hash polinómica determinista y resuelve las colisiones mediante cadenas de nodos enlazados.

Características:

- Búsqueda directa por ID.
- Manejo de colisiones.
- Rechazo de identificadores duplicados.
- Redimensionamiento automático cuando el factor de carga supera 0.75.
- Conservación de la identidad de los objetos durante el redimensionamiento.
- Retorno de `None` cuando el registro no existe.

Complejidad:

| Operación | Complejidad |
| --- | --- |
| Búsqueda promedio | O(1) |
| Búsqueda en el peor caso | O(n) |
| Inserción promedio amortizada | O(1) |
| Memoria | O(m+n) |

Donde `m` representa la cantidad de cubetas y `n` la cantidad de registros. La complejidad esperada supone claves de longitud acotada y una dispersión adecuada.

### 9.2. Árbol AVL

Archivo: `src/avl.py`

La clase `ArbolLotes` mantiene los lotes ordenados mediante la clave:

```python
(vencimiento, id_lote)
```

Si dos lotes tienen la misma fecha de vencimiento, se utiliza el identificador como criterio de desempate.

El árbol utiliza rotaciones para conservar su equilibrio después de cada inserción.

Características:

- Inserción de lotes.
- Búsqueda por fecha e identificador.
- Recorrido inorden.
- Validación del balance y las alturas.
- Conservación de lotes agotados e inactivos en el listado.

La altura de un árbol vacío es 0 y la altura de una hoja es 1.

Complejidad:

| Operación | Complejidad |
| --- | --- |
| Inserción | O(log n) |
| Búsqueda | O(log n) |
| Recorrido inorden | O(n) |
| Validación del balance | O(n) |
| Memoria | O(n) |

### 9.3. Min-Heap

Archivo: `src/heap.py`

La clase `HeapVencimientos` permite identificar el lote elegible con la fecha de vencimiento más próxima.

La prioridad se determina mediante:

```python
(vencimiento, secuencia_alta)
```

Cuando dos lotes tienen la misma fecha de vencimiento, tiene prioridad el que fue registrado primero.

El Heap considera elegibles los lotes activos con cantidad mayor que cero.

Los lotes agotados o inactivos se descartan cuando llegan a la raíz. Si posteriormente son repuestos o reactivados, pueden reincorporarse conservando su secuencia original.

Consultar el próximo lote no consume unidades ni elimina un lote elegible.

Complejidad:

| Operación | Complejidad |
| --- | --- |
| Consultar raíz válida | O(1) |
| Insertar lote | O(log n) |
| Eliminar raíz | O(log n) |
| Descartar k raíces inválidas | O(k log n) |
| Memoria | O(n) |

### 9.4. Cola FIFO

Archivo: `src/cola.py`

La clase `ColaSolicitudes` utiliza nodos enlazados para almacenar solicitudes pendientes.

Aplica el principio FIFO: First In, First Out.

La primera solicitud registrada es la primera en ser atendida.

Operaciones:

- Encolar.
- Consultar el frente.
- Desencolar.
- Verificar si la cola está vacía.
- Consultar su tamaño.

Complejidad:

| Operación | Complejidad |
| --- | --- |
| Encolar | O(1) |
| Consultar frente | O(1) |
| Desencolar | O(1) |
| Consultar tamaño | O(1) |
| Memoria | O(n) |

### 9.5. Grafo de farmacias

Archivo: `src/grafo.py`

La clase `GrafoFarmacias` representa las sedes mediante un grafo no dirigido y sin pesos, utilizando listas de adyacencia.

Cada vértice representa una farmacia y cada arista representa una conexión activa entre dos sedes.

Operaciones:

- Registrar sedes.
- Conectar sedes.
- Bloquear enlaces.
- Consultar vecinos.
- Recorrido BFS.
- Recorrido DFS.
- Identificar sedes aisladas.

BFS realiza un recorrido por niveles utilizando una cola FIFO.

DFS explora las conexiones en profundidad utilizando una pila.

Ambos algoritmos permiten identificar las sedes alcanzables desde un origen. El orden de visita depende del algoritmo y del orden de los vecinos.

Complejidad:

| Operación | Complejidad |
| --- | --- |
| BFS | O(V+E) |
| DFS | O(V+E) |
| Identificar sedes aisladas | O(V) |
| Memoria del grafo | O(V+E) |

Donde `V` representa la cantidad de vértices y `E` la cantidad de aristas.

Una sede aislada es aquella que no posee conexiones activas. La ausencia de sedes aisladas no garantiza que toda la red esté conectada.

## 10. Integración de las estructuras de datos

Archivo: `src/gestor.py`

La clase `GestorInventario` centraliza las operaciones del sistema.

Sus responsabilidades son:

- Validar las referencias entre medicamentos, lotes y sedes.
- Coordinar las operaciones sobre las estructuras de datos.
- Controlar los movimientos de inventario.
- Calcular el stock disponible.
- Generar alertas de reposición.
- Registrar y atender solicitudes.
- Administrar las conexiones del grafo.
- Recuperar las estructuras desde MySQL.
- Serializar el acceso al estado compartido mediante RLock.

Se utilizan dos instancias independientes de la tabla Hash: una para medicamentos y otra para lotes.

El AVL y el Heap comparten referencias a los lotes almacenados en el Hash, evitando mantener copias independientes del saldo y estado.

Ejemplo de comprobación:

```python
from datetime import date
from src.modelos import Lote
from src.hash import HashMedicamentos
from src.avl import ArbolLotes

lotes = HashMedicamentos[Lote]()
arbol = ArbolLotes()

lote = Lote("L1", "M1", "A", date(2027, 1, 10), 5)

lotes.insertar(lote.id_lote, lote)
arbol.insertar(lote)

assert arbol.buscar(lote.clave) is lotes.buscar("L1")
```

La cantidad y el estado pueden cambiar sin alterar la clave utilizada por el AVL.

### Stock y alertas

El stock se obtiene sumando las cantidades de los lotes activos correspondientes a un medicamento y una sede.

Las alertas identifican los pares medicamento-sede cuyo saldo es menor o igual al umbral ingresado.

Se consideran los pares que poseen lotes registrados, incluidos los agotados e inactivos.

## 11. Persistencia y recuperación

Archivo: `src/persistencia.py`

La clase `PersistenciaMySQL` administra las operaciones realizadas sobre la base de datos.

No se utiliza una conexión global compartida entre todas las peticiones.

Cada escritura pública se ejecuta como una transacción. Si ocurre un error, se intenta revertir la operación.

### Movimientos de inventario

La operación:

```python
registrar_movimiento(id_op, id_lote, delta)
```

Bloquea el registro del lote mediante `FOR UPDATE`, valida el movimiento y registra el nuevo saldo junto con su historial dentro de la misma transacción.

Los identificadores de operación duplicados se rechazan para evitar aplicar nuevamente una entrada o salida.

El gestor actualiza el lote en memoria después de que MySQL confirme la operación.

### Recuperación del sistema

El método `cargar_estado()` recupera la información utilizando una instantánea de lectura REPEATABLE READ.

Devuelve:

- Medicamentos registrados.
- Todas las sedes, incluidas las aisladas.
- Lotes con su secuencia original de alta.
- Solicitudes pendientes ordenadas.
- Conexiones activas y bloqueadas.
- Movimientos registrados.
- Siguiente orden de solicitud.

El gestor reconstruye sus estructuras de datos antes de sustituir el estado anterior.

Los lotes recuperados se incorporan al Hash, AVL y, cuando corresponde, al Heap.

Las solicitudes atendidas no se reincorporan a la cola FIFO.

Las conexiones bloqueadas no se agregan al grafo activo.

La secuencia original de cada lote se conserva para mantener el criterio de desempate del Heap después de reiniciar el sistema.

El diseño utiliza un gestor compartido por la aplicación. En caso de múltiples escritores externos, pueden producirse colisiones de orden que deben rechazarse y gestionarse mediante una recarga del estado.

## 12. Interfaz web

La interfaz está organizada en bloques según las operaciones del sistema.

| Bloque | Funcionalidades |
| --- | --- |
| Catálogo de medicamentos | Registro y búsqueda mediante Hash |
| Solicitudes | Registro y atención FIFO |
| Red de sedes | Registro, conexión, bloqueo, BFS, DFS y sedes aisladas |
| Lotes por vencimiento | Registro, listado AVL y cambio de estado |
| Próximo vencimiento | Consulta mediante Min-Heap |
| Gestión de stock | Entradas, salidas, stock y alertas |
| Reporte de inventario | Exportación CSV |

La interfaz utiliza CSS propio y JavaScript para comunicarse con Flask.

Las consultas previamente realizadas de stock, alertas y red se actualizan automáticamente cuando se ejecutan operaciones relacionadas.

El listado AVL y el próximo vencimiento se actualizan después de registrar un lote, cambiar su estado o realizar movimientos.

Los datos recibidos se incorporan a los elementos HTML mediante `textContent`, evitando interpretar los valores de los registros como código HTML.

## 13. Rutas de la API

Archivo: `src/rutas.py`

| Método | Ruta | Función |
| --- | --- | --- |
| GET | `/` | Mostrar la interfaz |
| POST | `/api/medicamentos` | Registrar medicamento |
| GET | `/api/medicamentos/<id>` | Buscar medicamento |
| POST | `/api/sedes` | Registrar sede |
| GET | `/api/lotes` | Listar lotes mediante AVL |
| POST | `/api/lotes` | Registrar lote |
| GET | `/api/lotes/proximo` | Consultar próximo vencimiento |
| PATCH | `/api/lotes/<id>/estado` | Activar o desactivar lote |
| POST | `/api/movimientos` | Registrar movimiento |
| GET | `/api/stock` | Consultar stock |
| GET | `/api/alertas` | Consultar alertas |
| POST | `/api/solicitudes` | Encolar solicitud |
| POST | `/api/solicitudes/atender` | Atender solicitud |
| POST | `/api/red/conectar` | Conectar sedes |
| POST | `/api/red/bloquear` | Bloquear enlace |
| GET | `/api/red/bfs/<sede>` | Ejecutar BFS |
| GET | `/api/red/dfs/<sede>` | Ejecutar DFS |
| GET | `/api/red/aisladas` | Consultar sedes aisladas |
| GET | `/exportar` | Descargar inventario CSV |

### Manejo de errores

| Código HTTP | Significado |
| --- | --- |
| 200 | Operación correcta |
| 201 | Registro creado |
| 400 | Datos inválidos o incumplimiento de reglas |
| 404 | Registro inexistente |
| 409 | Registro u operación duplicada |
| 500 | Error interno del servidor |

Las respuestas de error utilizan mensajes controlados. Los errores operativos de MySQL no deben exponer credenciales ni detalles internos de la conexión.

## 14. Datos iniciales

Los datos iniciales se encuentran en la carpeta `datos/`.

Son registros sintéticos generados con la semilla 7 y no contienen información personal ni indicaciones clínicas.

| Registro | Cantidad inicial |
| --- | --- |
| Medicamentos | 12 |
| Lotes | 40 |
| Solicitudes | 15 |
| Sedes | 5 |
| Conexiones | 4 |
| Lotes agotados | 7 |
| Fechas repetidas | 8 |

Las fechas de vencimiento se encuentran entre enero y marzo de 2027.

Las sedes iniciales son A, B, C, D y E.

Las conexiones iniciales son:

```text
A - B
B - C
A - C
C - D
```

La sede E se encuentra inicialmente aislada.

Los archivos CSV contienen:

```text
medicamentos.csv
id_medicamento,denominacion

lotes.csv
id_lote,id_medicamento,sede,vencimiento,cantidad

solicitudes.csv
id,sede,medicamento,cantidad,orden

conexiones.csv
origen,destino
```

Las sedes se obtienen a partir de los lotes, solicitudes y conexiones.

La carga inicial valida los registros antes de importarlos y conserva los cambios realizados posteriormente.

Para generar nuevamente los datos en otra carpeta:

```powershell
python -m src.datos generar --semilla 7 --salida datos_generados
```

La generación evita sobrescribir archivos CSV que ya contienen registros.

Las cantidades indicadas corresponden a la carga inicial. Pueden variar después de utilizar el sistema.

## 15. Experimentos de rendimiento

El proyecto incorpora tres experimentos para evaluar el comportamiento de las estructuras de datos.

| Experimento | Comparación | Operación evaluada |
| --- | --- | --- |
| EXP-01 | Hash vs. búsqueda secuencial | Búsqueda por ID |
| EXP-02 | Min-Heap vs. barrido | Selección del próximo vencimiento |
| EXP-03 | AVL vs. BST | Construcción de árboles con entradas ordenadas |

### Protocolo experimental

- Tamaños de 100, 1000 y 10000 registros.
- Semilla fija: 7.
- Diez repeticiones por tamaño, variante y escenario aplicable.
- Calentamiento previo de las variantes.
- Entradas equivalentes para cada comparación.
- Medición del tiempo mediante `perf_counter`.
- Medición de memoria mediante `tracemalloc`.
- Pasadas independientes para tiempo y memoria.
- Validación de los resultados fuera del cronometraje.
- Registro de medianas, mínimos y máximos.
- Registro del entorno de ejecución.
- Generación de gráficos PNG y SVG.

Los experimentos no incluyen el tiempo de acceso a MySQL, peticiones HTTP, generación de datos ni procesamiento del navegador.

La medición de memoria corresponde a las asignaciones adicionales de las estructuras y operaciones evaluadas, según el protocolo de cada experimento.

### 15.1. EXP-01: Hash frente a búsqueda secuencial

Archivo: `experimentos/comparar_hash.py`

Compara el rendimiento de una tabla Hash propia con la búsqueda lineal sobre una lista de medicamentos.

El archivo conserva las funciones:

```python
construir_hash(medicamentos)
construir_lista(medicamentos)
buscar_hash(indice, ids)
buscar_lista(lista, ids)
```

La tabla experimental utiliza una capacidad de:

```text
2n + 1
```

| Medicamentos | Capacidad | Factor de carga aproximado |
| ---: | ---: | ---: |
| 100 | 201 | 0.4975 |
| 1000 | 2001 | 0.4998 |
| 10000 | 20001 | 0.5000 |

Cada repetición realiza 1000 consultas, distribuidas en:

- 500 búsquedas de identificadores existentes.
- 500 búsquedas de identificadores inexistentes.

Ambas variantes utilizan los mismos medicamentos y consultas.

La construcción de las estructuras se realiza fuera del cronometraje de búsqueda.

La memoria incluye la construcción y la consulta, sin volver a contabilizar los objetos Medicamento previamente preparados.

Ejecutar:

```powershell
python -m experimentos.comparar_hash
```

Resultados generados:

```text
exp01_entorno.json
exp01_graficos.png
exp01_graficos.svg
exp01_interpretacion.md
```

Se registran 60 mediciones y 6 filas de resumen.

La hipótesis establece que la tabla Hash presenta una búsqueda esperada O(1), mientras que la búsqueda secuencial requiere O(n) en promedio y en el peor caso bajo la distribución evaluada.

### 15.2. EXP-02: Min-Heap frente a barrido

Archivo: `experimentos/comparar_heap.py`

Compara la selección del próximo lote elegible mediante Min-Heap con el recorrido secuencial de una lista.

Se evalúan dos escenarios:

1. Raíz válida: el próximo lote se encuentra disponible.
2. Raíces descartadas: el 10 % de los lotes de mayor prioridad se agota o desactiva después de construir la estructura.

El Heap descarta las raíces inválidas hasta encontrar un lote elegible.

El barrido utiliza el mismo criterio de prioridad:

```python
(vencimiento, secuencia_alta)
```

Ejecutar:

```powershell
python -m experimentos.comparar_heap --tamanos 100 1000 10000 --repeticiones 10 --semilla 7 --salida resultados
```

Resultados generados:

```text
exp02_entorno.json
exp02_graficos.png
exp02_graficos.svg
exp02_interpretacion.md
```

Se registran 120 mediciones y 12 filas de resumen.

El Heap permite consultar una raíz válida en O(1), mientras que el barrido requiere O(n).

Cuando se deben retirar varias raíces inválidas, el costo del Heap aumenta y puede superar al barrido en determinadas condiciones.

### 15.3. EXP-03: AVL frente a BST

Archivo: `experimentos/comparar_avl.py`

Compara un árbol AVL con un árbol binario de búsqueda sin balanceo.

Las funciones principales son:

```python
construir_avl(lotes)
construir_bst(lotes)
```

Ambos árboles permiten consultar su altura, realizar búsquedas y obtener un recorrido inorden.

El BST experimental utiliza operaciones iterativas sin modificar el límite de recursión de Python.

Se utilizan lotes con fechas estrictamente crecientes para evaluar el efecto de las entradas ordenadas.

El BST puede degenerarse en una cadena, mientras que el AVL conserva su equilibrio mediante rotaciones.

La función común:

```python
medir_construccion(construir, datos, validar)
```

Se encuentra en `experimentos/medir.py` y permite medir tiempo, memoria y altura.

Ejecutar:

```powershell
python -m experimentos.comparar_avl --tamanos 100 1000 10000 --repeticiones 10 --semilla 7 --salida resultados
```

Resultados generados:

```text
exp03_entorno.json
exp03_graficos.png
exp03_graficos.svg
exp03_interpretacion.md
```

Se registran 60 mediciones y 6 filas de resumen.

Con entradas ordenadas, la construcción del BST requiere O(n²), mientras que el AVL mantiene una complejidad de O(n log n).

Para una comprobación reducida sin sustituir los resultados principales:

```powershell
python -m experimentos.comparar_avl --tamanos 100 --repeticiones 1 --salida resultados/comprobacion
```

### 15.4. Resultados consolidados

Los resultados de los tres experimentos se almacenan en:

```text
resultados/crudos.csv
resultados/resumen.csv
```

Cada experimento actualiza únicamente las filas correspondientes a su identificador, conservando las mediciones de los demás.

| Experimento | Mediciones crudas | Filas de resumen |
| --- | ---: | ---: |
| EXP-01 | 60 | 6 |
| EXP-02 | 120 | 12 |
| EXP-03 | 60 | 6 |
| Total | 240 | 24 |

Los tres experimentos fueron ejecutados en una misma computadora con Windows 11, Python 3.14.7 y procesador AMD.

Los detalles específicos del entorno se conservan en los archivos JSON correspondientes.

Para verificar las cantidades:

```powershell
Import-Csv resultados/crudos.csv | Group-Object experimento | Select-Object Name, Count
```

```powershell
Import-Csv resultados/resumen.csv | Group-Object experimento | Select-Object Name, Count
```

Para revisar los entornos:

```powershell
Get-ChildItem resultados/*_entorno.json | ForEach-Object { Get-Content $_.FullName -Raw | ConvertFrom-Json } | Format-Table experimento, python, equipo, procesador, protocolo_completo
```

Los resultados experimentales corresponden a las condiciones registradas y no constituyen una garantía de rendimiento para otros equipos.

Los tiempos de experimentos distintos no deben compararse directamente como si evaluaran la misma operación.

## 16. Pruebas del sistema

Las pruebas automatizadas se encuentran en la carpeta `tests/`.

| Archivo | Componente evaluado |
| --- | --- |
| test_hash.py | Tabla Hash y modelos |
| test_avl.py | AVL y BST experimental |
| test_heap.py | Min-Heap |
| test_red_cola.py | Grafo y cola FIFO |
| test_gestor.py | Integración de estructuras de datos |
| test_datos.py | Generación y carga de datos |
| test_persistencia.py | Persistencia y transacciones |
| test_web.py | Rutas HTTP e integración web |

### 16.1. Configuración de la base de pruebas

Las pruebas reales de MySQL deben ejecutarse sobre una base exclusiva de pruebas cuyo nombre termine en `_test`.

Crear la base desde MySQL Workbench:

```sql
CREATE DATABASE IF NOT EXISTS control_inventario_farmacias_test
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Configurar las variables de entorno desde PowerShell:

```powershell
$env:FARMACIAS_TEST_DB = "control_inventario_farmacias_test"
$env:FARMACIAS_DB_HOST = "127.0.0.1"
$env:FARMACIAS_DB_USER = "root"
$env:FARMACIAS_DB_PASSWORD = Read-Host "Contraseña local de MySQL"
$env:FARMACIAS_DB_PORT = "3306"
```

Las pruebas de persistencia pueden eliminar los registros de la base de pruebas entre casos.

Nunca se debe utilizar la base principal del sistema para ejecutar estas pruebas.

Si no se configura `FARMACIAS_TEST_DB`, las pruebas reales pueden omitirse.

Cuando la configuración está presente, los errores de conexión provocan un fallo en la suite.

### 16.2. Ejecutar todas las pruebas

```powershell
python -m unittest discover -s tests -v
```

Resultado obtenido durante la integración:

```text
Ran 59 tests

OK
```

También es posible ejecutar las pruebas por componente.

Gestor de inventario:

```powershell
python -m unittest discover -s tests -p "test_gestor.py" -v
```

Tabla Hash:

```powershell
python -m unittest discover -s tests -p "test_hash.py" -v
```

Persistencia:

```powershell
python -m unittest discover -s tests -p "test_persistencia.py" -v
```

### 16.3. Pruebas de persistencia

Las pruebas de persistencia verifican:

- Conservación de los registros almacenados.
- Rechazo de movimientos duplicados.
- Reversión de transacciones ante fallos.
- Validación de saldos.
- Recuperación de solicitudes pendientes.
- Conservación del estado de las conexiones.
- Recuperación de la secuencia de alta de los lotes.
- Coherencia de la instantánea de lectura.

Los casos CP-16, CP-17 y CP-19 comprueban aspectos relacionados con FIFO, bloqueo de conexiones, atomicidad de movimientos y reconstrucción de índices.

### 16.4. Pruebas funcionales manuales

Durante la integración se realizaron 20 pruebas funcionales desde la interfaz web.

| N.º | Funcionalidad | Resultado |
| ---: | --- | --- |
| 1 | Búsqueda de medicamentos | Aprobado |
| 2 | Registro y rechazo de duplicados | Aprobado |
| 3 | Listado ordenado mediante AVL | Aprobado |
| 4 | Consulta del próximo vencimiento | Aprobado |
| 5 | Consulta de stock | Aprobado |
| 6 | Movimientos y validaciones | Aprobado |
| 7 | Alertas de reposición | Aprobado |
| 8 | Atención de solicitudes FIFO | Aprobado |
| 9 | Recorrido BFS | Aprobado |
| 10 | Recorrido DFS | Aprobado |
| 11 | Detección de sedes aisladas | Aprobado |
| 12 | Bloqueo de conexiones | Aprobado |
| 13 | Exportación CSV | Aprobado |
| 14 | Persistencia después de reiniciar | Aprobado |
| 15 | Reconexión C-D | Aprobado |
| 16 | Reconexión A-B | Aprobado |
| 17 | Registro de sede F | Aprobado |
| 18 | Conexión E-F | Aprobado |
| 19 | Desactivación de lote | Aprobado |
| 20 | Reactivación de lote | Aprobado |

Las comprobaciones también incluyeron la actualización automática del stock y de las consultas relacionadas con el grafo.

### 16.5. Resumen de validación

| Indicador | Resultado |
| --- | --- |
| Pruebas automatizadas | 59 de 59 aprobadas |
| Pruebas funcionales manuales | 20 de 20 aprobadas |
| Experimentos ejecutados | 3 de 3 |
| Mediciones experimentales | 240 |
| Registros estadísticos | 24 |

Los resultados corresponden a las ejecuciones realizadas durante la integración del proyecto.

## 17. Distribución de responsabilidades

| Integrante | Responsabilidades originales |
| --- | --- |
| Fernando | Modelos, tabla Hash, pruebas Hash, comparador EXP-01 y README |
| Harold | Árbol AVL, persistencia MySQL, pruebas AVL y persistencia, comparador EXP-03 y bloque web de lotes |
| Inmundo | Min-Heap, pruebas Heap y comparador EXP-02 |
| Marciano | Cola FIFO, grafo de farmacias y pruebas de red y cola |
| Garrido | Gestor de inventario y pruebas de integración del gestor |
| Fernandito | Arranque Flask, carga de datos, pruebas web, medición común y archivos CSV |

Marciano también desarrolla la explicación teórica de las representaciones de grafos mediante listas y matrices de adyacencia.

Durante la integración final se realizaron ajustes compartidos en el funcionamiento de la aplicación, la interfaz, las pruebas, los experimentos y la documentación.

La distribución original de responsabilidades se conserva como referencia del trabajo realizado por cada integrante.

## 18. Limitaciones y alcance

- Los medicamentos utilizados en la carga inicial son simulados.
- El sistema no contiene información clínica de pacientes.
- El grafo representa conexiones sin pesos.
- No se calculan distancias geográficas ni costos de transporte.
- La disponibilidad para nuevas solicitudes excluye las unidades ya comprometidas en pedidos pendientes.
- La prioridad del Heap depende del vencimiento y la secuencia de alta.
- La elegibilidad de los lotes depende del estado activo y la cantidad disponible.
- El sistema no desactiva automáticamente los lotes vencidos según la fecha actual.
- Las alertas se generan a partir de los pares medicamento-sede con lotes registrados.
- La interfaz está destinada a una ejecución local y no incorpora autenticación de usuarios.
- Los resultados experimentales dependen del hardware, software y distribución de entradas utilizados.

## 19. Conclusiones

La integración de las estructuras de datos permite resolver diferentes necesidades del control de inventario.

La tabla Hash facilita la búsqueda de medicamentos y lotes. El árbol AVL mantiene los lotes ordenados sin perder el equilibrio. El Min-Heap permite consultar los próximos vencimientos y la cola FIFO conserva el orden de atención de solicitudes.

El grafo representa las conexiones entre farmacias y permite evaluar su accesibilidad mediante BFS y DFS.

La persistencia en MySQL permite conservar los registros y reconstruir las estructuras de datos al reiniciar el sistema.

Los experimentos realizados permiten estudiar las ventajas, limitaciones y costos computacionales de las estructuras implementadas.

---

Grupo 07

Estructura de Datos Orientada a Objetos

Universidad Nacional de Trujillo

2026-II