# Control_Inventario_Farmacias
Sistema en Python para controlar el inventario de medicamentos, consultar próximos vencimientos y gestionar solicitudes entre sedes de una red de farmacias.

## Estado del desarrollo

Esta rama prepara la interfaz web con Flask y la persistencia en MySQL Server 8.0.
Ya están implementados el modelo, hash, AVL, BST de contraste, cola enlazada,
grafo y los comparadores de EXP-01 y EXP-03. Las pruebas de estas estructuras
se ejecutan con Python 3.10 o superior desde la raíz.

La estructura nueva está lista para desarrollar:

- `main.py` y `src/rutas.py`: arranque de Flask y operaciones web.
- `templates/index.html`, `static/css/estilos.css` y `static/js/app.js`: interfaz.
- `sql/esquema.sql` y `src/persistencia.py`: esquema y acceso a MySQL Server 8.0.
- `tests/test_web.py` y `tests/test_persistencia.py`: futuras pruebas de integración.
- `requirements.txt`: dependencias web y de conexión; instalar con
  `python -m pip install -r requirements.txt` en el entorno virtual del proyecto.

Los CSV de `datos/` conservan los encabezados para la carga inicial.
El esquema SQL, la persistencia y el bloque HTML/JavaScript de lotes están implementados.
El gestor, las rutas, el arranque Flask, el heap y la carga inicial siguen pendientes.
El medidor común ya ofrece `medir_construccion()` para EXP-03 y los demás comparadores.

## Base de datos del proyecto

El equipo utiliza MySQL Community Server 8.0 (versión comprobada: 8.0.46).
MySQL Workbench es el cliente de administración. Para preparar la base local:

1. Abrir en Workbench la conexión al servidor MySQL correspondiente.
   En el equipo de Fernando, la conexión guardada es `GRFM_LOCAL` en `127.0.0.1:3306`.
2. Abrir y ejecutar `sql/esquema.sql`. El script crea y selecciona la base
   `control_inventario_farmacias`. Puede repetirse si la base ya existe.
3. Actualizar el panel **Schemas** de Workbench para ver la base.

Python usará PyMySQL para conectarse al servidor. La dependencia incluye el
soporte RSA para cuentas MySQL 8 que usan `caching_sha2_password`.
El script define las seis tablas InnoDB. `PersistenciaMySQL` implementa la conexión,
las escrituras y la recuperación; el gestor y el arranque deben integrarla.

## Ejecución de pruebas

Desde la raíz del repositorio:

```bash
python -m unittest discover -s tests -v
```

También se pueden ejecutar directamente `python tests/test_hash.py` y
`python tests/test_avl.py`. Los imports de los módulos propios usan el paquete
`src`, por ejemplo `from src.modelos import Lote`.

## Modelo y reglas de integración

```python
Medicamento(id_medicamento, denominacion)
Sede(id)
Lote(id_lote, id_medicamento, sede, vencimiento, cantidad, activo=True)
Movimiento(id_op, id_lote, delta, saldo_anterior, saldo_posterior)
Solicitud(id, sede, medicamento, cantidad, orden)
```

- Los IDs y textos se normalizan quitando espacios exteriores; no se aceptan vacíos.
- `vencimiento` es `datetime.date`; la carga convierte el texto AAAA-MM-DD.
- El lote conserva fijos ID, medicamento, sede y vencimiento. Sus setters validan
  cantidad entera no negativa y estado booleano. `True` no es una cantidad válida.
- Medicamento, sede, solicitud y movimiento son registros inmutables.
- El gestor valida las referencias a medicamentos y sedes existentes, los IDs
  repetidos, las salidas y la coherencia entre índices antes de aplicar cambios.
- Los intentos inválidos se registran en la bitácora del gestor. `Movimiento`
  representa exclusivamente una operación aplicada y sus saldos coherentes.
- El gestor asigna y conserva la secuencia original de alta para el heap. Esta
  secuencia no es el ID del lote ni el orden de la solicitud.
- Hash, AVL y heap deben almacenar el mismo objeto `Lote`. El gestor es la capa
  responsable de modificar cantidad/estado y asegurar la presencia en el heap
  cuando repone o reactiva un lote elegible.
- Las alertas se calculan para pares medicamento-sede con lotes registrados,
  incluidos agotados e inactivos, sumando solo cantidades de lotes activos.
- Atender una solicitud FIFO no modifica el inventario automáticamente; la salida
  se registra como una operación explícita.

## Hash de medicamentos y lotes

`HashMedicamentos[T]` usa cubetas con nodos enlazados y función hash polinómica
determinista. Rechaza duplicados con `ValueError`, sin cambiar el registro original.
`buscar(id)` devuelve el objeto canónico o `None`. No admite `None` como registro.
Crece al superar carga 0.75; conserva identidad y cantidad durante el rehashing.

```python
from datetime import date
from src.modelos import Medicamento, Lote
from src.hash import HashMedicamentos
from src.avl import ArbolLotes

medicamentos = HashMedicamentos[Medicamento]()
lotes = HashMedicamentos[Lote]()
arbol = ArbolLotes()
medicamentos.insertar("M1", Medicamento("M1", "Medicamento simulado"))
lote = Lote("L1", "M1", "A", date(2027, 1, 10), 5)
lotes.insertar(lote.id_lote, lote)
arbol.insertar(lote)
assert arbol.buscar(lote.clave) is lotes.buscar("L1")
```

## AVL de lotes

`ArbolLotes.insertar(lote)` ordena por `(lote.vencimiento, lote.id_lote)` y rechaza
claves duplicadas. La unicidad global del ID se controla primero en el hash del
gestor. `buscar((fecha, id))` devuelve el mismo lote o `None`; `en_orden()` devuelve
todos los lotes, incluidos los agotados/inactivos, que conservan su posición.
`validar_balance()` comprueba orden global, alturas reales y factores de balance.

Ambos árboles experimentales usan altura 0 para vacío y 1 para una hoja.
El AVL inserta y busca en O(log n), lista en O(n) y ocupa O(n) memoria.
El hash tiene búsqueda esperada O(1), peor caso O(n) y memoria O(m+n).

## Contrato de los experimentos

`experimentos/comparar_hash.py` expone:

- `construir_hash(medicamentos)` y `construir_lista(medicamentos)` para preparar índices.
- `buscar_hash(indice, ids)` y `buscar_lista(lista, ids)` para medir consultas
  equivalentes, presentes y ausentes, en el mismo orden. Devuelven los mismos objetos.
- La tabla experimental usa capacidad `2*n+1`, con carga próxima a 0.5. Registrar
  capacidad, cantidad y factor de carga para cada tamaño; separar carga y búsqueda.

`experimentos/comparar_avl.py` expone `construir_avl(lotes)` y `construir_bst(lotes)`.
Ambas devuelven un árbol con `altura`, `buscar(clave)` y `en_orden()`.
`BSTLotes` usa ciclos en inserción, búsqueda, inorden y altura, sin modificar el
límite de recursión. Sus entradas ordenadas forman una cadena y su construcción
cuesta O(n²). El AVL utiliza balanceo y puede usar recursividad.

Ejemplo de comprobación previo a la medición:

```python
from datetime import date, timedelta
from src.modelos import Lote
from experimentos.comparar_avl import construir_avl, construir_bst

lotes = [Lote(f"L{i:05d}", "M1", "A", date(2027, 1, 1) + timedelta(days=i), 5)
         for i in range(100)]
avl = construir_avl(lotes)
bst = construir_bst(lotes)
assert avl.en_orden() == bst.en_orden()
assert avl.validar_balance()
assert bst.altura == 100
```

Fernandito integra estas operaciones en `experimentos/medir.py`: datos de
100/1 000/10 000, calentamiento y al menos diez repeticiones por variante,
`perf_counter`, pasadas separadas de `tracemalloc`, mediana y dispersión.
Preparar las entradas fuera del cronómetro y crear estructuras nuevas por
repetición. Consultar alturas/inórdenes fuera del tiempo de construcción.
Conservar resultados crudos y metadatos del entorno; evitar medir impresión o
generación de datos. Los ejemplos anteriores verifican comportamiento, no son
resultados de rendimiento.

## Distribución de responsabilidades

| Autor | Archivos de código |
| --- | --- |
| Fernando | `src/modelos.py`, `src/hash.py`, `tests/test_hash.py`, `experimentos/comparar_hash.py` y README |
| Harold | `src/avl.py`, `src/persistencia.py`, `tests/test_avl.py`, `tests/test_persistencia.py`, `experimentos/comparar_avl.py` y bloque web de lotes |
| Inmundo | `src/heap.py`, `tests/test_heap.py`, `experimentos/comparar_heap.py` |
| Marciano | `src/cola.py`, `src/grafo.py`, `tests/test_red_cola.py` |
| Garrido | `src/gestor.py`, `tests/test_gestor.py` |
| Fernandito | `main.py`, `src/datos.py`, `tests/test_web.py`, `experimentos/medir.py` y CSV |

Marciano explica teóricamente lista/matriz del grafo. Se mantienen los tres
experimentos principales del contrato. Informe, presentación, acta y fichas de
evidencia se completan con resultados reales conforme al reparto del equipo.


## Contrato de Harold: persistencia y recuperación

Se conserva MySQL Server 8.0 con PyMySQL. No se cambió a XAMPP/MariaDB.
La conexión se configura al construir el repositorio, sin credenciales versionadas:

```python
from src.persistencia import PersistenciaMySQL

repositorio = PersistenciaMySQL(host="127.0.0.1", usuario="usuario_local",
                               password="clave_local", puerto=3306,
                               base_datos="control_inventario_farmacias")
```

No existe una conexión global compartida entre peticiones. Cada escritura pública
es una transacción: confirma completa o intenta revertir ante un fallo; los errores
de conexión se propagan y el gestor no debe publicar cambios de memoria si falla.
`registrar_movimiento(id_op, id_lote, delta)` bloquea el lote con `FOR UPDATE`,
valida y escribe saldo y movimiento juntos. Devuelve `Movimiento`. Un `id_op`
repetido se rechaza sin descontar de nuevo. El gestor debe serializar el acceso a
sus TAD compartidos; el bloqueo SQL no sincroniza por sí solo esos objetos.

`guardar_lote(lote) -> int` devuelve la secuencia original asignada por SQL.
`listar_lotes() -> list[tuple[Lote, int]]` conserva orden de alta para reconstruir;
no es la fuente del orden de la tabla web. `buscar_lote()` y
`buscar_medicamento()` devuelven objeto o `None` y crean objetos recuperados:
el gestor no debe usarlos para sustituir arbitrariamente sus objetos canónicos.

`cargar_estado()` lee las seis tablas en una conexión y una instantánea de lectura
`REPEATABLE READ`. Devuelve:

- `medicamentos`: objetos Medicamento.
- `sedes`: todas las Sede, incluidas las aisladas.
- `lotes`: pares `(Lote, secuencia_alta)`, por secuencia.
- `solicitudes`: solo pendientes, por `(orden, id)`.
- `conexiones`: tuplas `(origen, destino, activa)`, incluidas bloqueadas.
- `movimientos`: objetos Movimiento, por ID; no representa orden cronológico.
- `siguiente_orden_solicitud`: máximo orden histórico más uno (1 si no hay filas).

Garrido reconstruye estructuras vacías y comparte cada Lote recuperado entre hash,
AVL y heap. Entrega al heap la secuencia SQL y solo conecta los enlaces activos.
Publica el nuevo estado después de completar la reconstrucción. El siguiente orden
es una ayuda para el gestor único; si hay varios escritores, una colisión de orden
se rechaza mediante la restricción UNIQUE y debe recargarse antes de reintentar.

Errores para las rutas: `RegistroDuplicadoError` (subclase de ValueError) -> 409;
`KeyError` en modificación de lote ausente -> 404;
`ReferenciaInexistenteError`, TypeError y otros ValueError de entrada -> 400.
Errores operativos de SQL deben producir un error controlado del servidor, nunca
mostrar contraseña ni detalles internos. Las consultas ausentes devuelven None.

## Bloque web de lotes (Harold)

`index.html` contiene `sec-lotes`, `form-lote-alta`, `btn-lotes-listar`,
`estado-lotes` y `tabla-lotes`. `app.js` inicia `initLotes()` y reutiliza
`apiFetch()` y `mostrarEstado()`. Las otras secciones se conservan.
No puede probarse extremo a extremo hasta que Garrido implemente las rutas y el
gestor y Fernandito el arranque Flask. Contrato que deben implementar:

- `POST /api/lotes`: JSON con `id_lote`, `id_medicamento`, `sede`,
  `vencimiento` (AAAA-MM-DD) y `cantidad` (entero no negativo). Activo por defecto.
  Convertir fecha con `date.fromisoformat`, validar y crear Lote. Tras confirmar e
  indexar, responder 201 con `{"lote": {...}}`.
- `GET /api/lotes`: 200 con `{"lotes": [...]}`. Obtener la lista desde
  `ArbolLotes.en_orden()`, no desde ORDER BY de SQL. Cada elemento contiene
  `id_lote`, `id_medicamento`, `sede`, `vencimiento` ISO, `cantidad` y `activo` booleano.
- Error: `{"error": "mensaje claro"}`, con el código HTTP correspondiente.

La tabla preserva el orden recibido y escribe valores mediante textContent.
Alta confirmada limpia el formulario y vuelve a consultar; error conserva entradas.
Los botones se desactivan mientras se procesa su propia petición.

## Pruebas de MySQL

Instalar dependencias en el entorno del proyecto y ejecutar:

```powershell
python -m unittest discover -s tests -v
```

Las pruebas unitarias de transacción usan dobles. Las pruebas reales no se simulan:
se omiten explícitamente si falta `FARMACIAS_TEST_DB`. Crear previamente una base
EXCLUSIVA con nombre terminado en `_test`, por ejemplo desde Workbench:

```sql
CREATE DATABASE control_inventario_farmacias_test
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Después, en PowerShell (sustituir usuario y clave por los de tu equipo):

```powershell
$env:FARMACIAS_TEST_DB = "control_inventario_farmacias_test"
$env:FARMACIAS_DB_HOST = "127.0.0.1"
$env:FARMACIAS_DB_USER = "usuario_local"
$env:FARMACIAS_DB_PASSWORD = "clave_local"
$env:FARMACIAS_DB_PORT = "3306"
python -m unittest discover -s tests -p test_persistencia.py -v
```

El test crea tablas usando solo el DDL del esquema (no ejecuta su USE) y vacía las
seis tablas de ESA base entre casos. Nunca configurar una base con datos útiles.
Con configuración presente, un error de conexión hace fallar la suite, no la omite.
CP-16 prueba FIFO y bloqueo tras reconexión; CP-17 fuerza fallo entre saldo y
movimiento y consulta desde otra conexión. CP-19 verifica secuencia e identidad
del lote reconstruido en hash/AVL; la selección del heap queda para su integración.
También se intercala un alta concurrente durante cargar_estado para comprobar
que la instantánea no mezcla registros posteriores.

## Ejecutar EXP-03

```powershell
python -m experimentos.comparar_avl
```

Predeterminado: 100/1000/10000 lotes crecientes, semilla 7, un calentamiento por
variante y tamaño y diez repeticiones. `experimentos/medir.py` contiene la función
compartida `medir_construccion(construir, datos, validar)`; Fernandito puede ampliar
ese módulo para los otros experimentos. Tiempo y memoria se obtienen en pasadas
separadas; se comprueban inorden, altura y balance fuera de la medición.

Se actualizan solo las filas EXP-03 en resultados/crudos.csv y resumen.csv,
conservando otras experiencias. Se generan exp03_entorno.json,
exp03_graficos.png/.svg y exp03_interpretacion.md con valores realmente medidos.
La memoria es el pico adicional al construir índices, sin incluir los Lote ya creados.

Para una comprobación rápida sin sustituir resultados oficiales:

```powershell
python -m experimentos.comparar_avl --tamanos 100 --repeticiones 1 --salida resultados/comprobacion
```

Una ejecución reducida queda marcada como tal en sus metadatos e interpretación.
