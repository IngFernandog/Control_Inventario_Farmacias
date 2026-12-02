**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **Reparto del proyecto · Grupo 07 · Farmacias y medicamentos** 

Proyecto final integrador | IV ciclo, semestre 2026-II | Rama de trabajo: dev-2 

El profesor usará el navegador para registrar lotes, consultar vencimientos, atender solicitudes y explorar la red. Flask recibirá las acciones; el gestor en Python aplicará las reglas y los TAD del curso. MySQL Server 8.0 conservará los cambios entre sesiones. El grupo utilizará MySQL Workbench para preparar e inspeccionar la base. 

## **1. Responsabilidad y revisión cruzada** 

|**Integrante**|**Archivos propios**<br>**principales**|**Entrega principal**|**Su trabajo lo**<br>**revisa**|
|---|---|---|---|
|**Fernando**|modelos.py, hash.py,<br>esquema.sql|Modelo, índices por ID, esquema relacional, alta<br>y búsqueda de medicamentos; EXP-01.|Fernandito|
|**Harold**|avl.py, persistencia.py,<br>test_persistencia.py|AVL/BST, acceso a MySQL y reconstrucción de<br>registros; EXP-03.|Fernando|
|**Inmundo**|heap.py,<br>comparar_heap.py,<br>estilos.css|Vencimientos, reposición, estilos de la aplicación<br>y EXP-02.|Harold|
|**Marciano**|cola.py, grafo.py, app.js|FIFO, BFS/DFS, interacción de la página con Flask<br>y presentación.|Inmundo|
|**Garrido**|gestor.py, test_gestor.py,<br>rutas.py|Movimientos, consistencia, integración del<br>gestor con las rutas y edición final del informe.|Marciano|
|**Fernandito**|main.py, datos.py,<br>medir.py, index.html,<br>test_web.py|Arranque Flask, HTML base, carga inicial,<br>medidor común y prueba desde copia limpia.|Garrido|



## **Punto de partida** 

En el commit dce3d53 ya figuran modelos, hash, AVL, comparadores de hash y AVL, cola, grafo y sus pruebas. Los archivos web y SQL preparan el esqueleto. El script crea y selecciona la base; falta definir las tablas. Las 23 pruebas unitarias verificadas anteriormente sirven de referencia para detectar regresiones. 

Cada integrante entrega su código, su prueba y el texto del informe sobre lo que hizo. El dueño de un archivo compartido integra los bloques de los demás. El revisor reproduce la prueba y el autor corrige los fallos. 

1 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **2. Repositorio y archivos del proyecto** 

Fernando mantiene el repositorio y el acta. Los seis parten de dev-2. Los nombres a la derecha indican quién responde por el archivo en la entrega. 

```
Control_Inventario_Farmacias/
  .gitignore, README.md, acta.md                  Fernando
  main.py                                         Fernandito
  requirements.txt                                Fernandito
  datos/                                          Fernandito
    medicamentos.csv, lotes.csv, solicitudes.csv
    conexiones.csv, generacion.md
  experimentos/
    comparar_hash.py                              Fernando
    comparar_avl.py                               Harold
    comparar_heap.py                              Inmundo
    medir.py                                      Fernandito
  resultados/
    crudos.csv, resumen.csv                       Fernandito
  sql/
    esquema.sql                                   Fernando
  src/
    __init__.py, modelos.py, hash.py               Fernando
    avl.py, persistencia.py                       Harold
    heap.py                                       Inmundo
    cola.py, grafo.py                             Marciano
    gestor.py, rutas.py                           Garrido
    datos.py                                      Fernandito
  static/
    css/estilos.css                               Inmundo
    js/app.js                                     Marciano
  templates/
    index.html                                    Fernandito
  tests/
    test_hash.py                                  Fernando
    test_avl.py, test_persistencia.py              Harold
    test_heap.py                                  Inmundo
    test_red_cola.py                              Marciano
    test_gestor.py                                Garrido
    test_web.py                                   Fernandito
```

test_web.py continúa el trabajo de integración de test_consola.py. Fernando documenta cómo ejecutar el SQL en Workbench, configurar la conexión local, cargar los CSV, arrancar Flask y ejecutar pruebas. Fernandito sigue el README desde una copia limpia. 

Fuera de Git: matriz de evidencias, informe Word/PDF, UML y presentación. Garrido reúne el informe y Marciano el PowerPoint. Los archivos experimentales crudos.csv y resumen.csv sí se versionan en resultados/. 

2 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **3. Contrato común de implementación** 

Acuerdos propuestos del equipo para programar en paralelo. Los métodos ya implementados conservan sus firmas. Antes de escribir las pantallas, los seis acuerdan las rutas HTTP, campos JSON y nombres de los controles HTML. 

|**Archivo o**<br>**componente**|**Responsable**|**Qué ofrece a los demás**|**Quién lo usa**|
|---|---|---|---|
|**modelos.py / hash.py**|Fernando|HashMedicamentos.insertar(id, objeto) y buscar(id)<br>→ objeto o None. Índices separados por tipo.<br>Duplicado → ValueError.|Garrido y Harold|
|**avl.py / heap.py**|Harold /<br>Inmundo|ArbolLotes.en_orden() lista por (fecha, ID).<br>HeapVencimientos.proximo() devuelve lote activo<br>con saldo o None; empata por secuencia de alta.|Garrido|
|**cola.py / grafo.py**|Marciano|frente() y desencolar() → solicitud o None;<br>bfs/dfs(sede) → IDs en orden. bloquear(a,b) → bool;<br>aisladas() → sedes de grado cero.|Garrido|
|**esquema.sql /**<br>**persistencia.py**|Fernando /<br>Harold|Tablas de medicamentos, lotes, sedes, conexiones,<br>solicitudes y movimientos. cargar_estado() entrega<br>registros y relaciones en orden reproducible. Las<br>escrituras de una operación comparten transacción.|Garrido y<br>Fernandito|
|**gestor.py / rutas.py**|Garrido|El gestor registra, busca, mueve stock, lista y atiende.<br>La ruta valida la petición y convierte el resultado a<br>JSON. Un alta válida → 201; consulta → 200; datos<br>inválidos → 400; ID ausente → 404; duplicado → 409.|Autores de vistas|
|**main.py / index.html**|Fernandito|Inicializa Flask, conecta gestor y repositorio, registra<br>rutas y sirve la página desde /. Recibe los bloques<br>HTML identificados por función.|Todo el grupo|
|**app.js / estilos.css**|Marciano /<br>Inmundo|JavaScript envía JSON, actualiza tablas y conserva<br>errores visibles. CSS define formularios, tablas,<br>alertas y estado vacío. Cada autor entrega los campos<br>y la respuesta esperada de su sección.|Las seis vistas|



## **Primer contrato que deben probar juntos** 

POST /api/medicamentos recibe id_medicamento = M1 y denominacion = Medicamento simulado. GET /api/medicamentos/M1 devuelve esos dos campos. Fernando aporta los dos casos, Marciano prepara el botón y Garrido enlaza las rutas al gestor. Hasta conectar MySQL se puede usar un doble del repositorio. 

3 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **3. Contrato común · persistencia, interfaz y reglas** 

Muestra de trabajo compartida: M1, sedes A/B/C, lote L1 en A con cinco unidades y fecha 2027-01-10. Definir el fixture en una base de pruebas separada y restablecerlo entre casos. 

## **Al iniciar o reiniciar** 

Harold lee las tablas y convierte fecha, cantidad y activo a los tipos del dominio. Garrido crea una instancia canónica de cada lote y la inserta en hash, AVL y, cuando corresponda, heap. Carga solicitudes pendientes por orden de registro, enlaces vigentes en orden estable y todas las sedes, incluidas las de grado cero. Persistir secuencia de alta y estado de atención. 

## **Al modificar el inventario** 

El gestor valida saldo, estado e ID de operación. Harold agrupa actualización de existencias y registro del movimiento en una transacción. Evitar ventas concurrentes sobre el mismo saldo mediante bloqueo o actualización condicionada. Garrido publica el nuevo saldo en memoria al confirmarse la escritura; si debe reconstruir índices, los recupera desde la base antes de servir la siguiente consulta. Una operación repetida conserva el saldo. 

## **Al repartir los bloques de pantalla** 

|**Bloque / autor del**|**Acciones para la demostración**|
|---|---|
|**comportamiento**||
|**Catálogo · Fernando**|Alta y búsqueda exacta; distinguir registro confirmado, ID repetido y ausente.|
|**Lotes · Harold**|Alta y listado cronológico mediante el AVL, con desempate por ID.|
|**Vencimientos · Inmundo**|Ver el próximo lote elegible. Mostrar el estado vacío y el desempate por<br>secuencia.|
|**Solicitudes y sedes · Marciano**|Encolar y atender en orden. Ejecutar BFS/DFS, bloquear un enlace y mostrar<br>sedes aisladas.|
|**Movimientos y stock · Garrido**|Ingresar o retirar unidades; consultar saldo por medicamento y sede; alertar<br>cuando alcance el umbral acordado.|
|**Página e integración · Fernandito**|Conectar las secciones, preparar navegación y ejecutar el recorrido completo<br>desde el navegador.|



Cada autor prepara el bloque HTML, el comportamiento del botón y su caso web. Fernandito integra el HTML, Marciano el JavaScript y Garrido las rutas. Inmundo entrega estilos comunes. Acordar un bloque por persona antes de modificar los archivos compartidos para facilitar la revisión. 

## **Datos y teoría aplicable** 

Los cuatro CSV conservan los encabezados de la guía. Fernandito documenta semilla, fecha, distribución y supuestos. La carga inicial se ejecuta una vez por conjunto; repetirla debe conservar movimientos posteriores. Semana 06: identidad por clave. Semana 07: colisiones y carga del hash. Semana 08: propiedad global del BST e inorden. Sesión 11: vecinos simétricos, BFS con cola y DFS con pila. 

4 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **4. Qué implementa y expone cada integrante** 

Quién entrega qué, con quién lo integra y qué debe reproducir su revisor. 

## **Fernando · Modelo, hash y esquema MySQL** 

Archivos. README.md, .gitignore, acta.md, src/__init__.py, src/modelos.py, src/hash.py, tests/test_hash.py, experimentos/comparar_hash.py y sql/esquema.sql. 

Trabajo. 1) Conservar modelo, encadenamiento y contratos existentes. 2) Completar el SQL con claves primarias y foráneas, unicidad del ID de operación y campos de saldo, estado, secuencia y orden. 3) Preparar el bloque de alta/búsqueda M1. 4) Ejecutar EXP-01 y actualizar las instrucciones de instalación y arranque. 

Coordinación. Entrega a Harold el diccionario de tablas y tipos. Acuerda con Marciano la clave de cada enlace y con Inmundo el campo de secuencia del heap. Entrega a Garrido el contrato de alta duplicada y a Fernandito los comandos de preparación. 

Prueba y entrega. Desde Workbench crear el esquema en una base vacía y repetir el script conservando los datos. Forzar una colisión y verificar que M1 y M2 se recuperan. Un M1 repetido conserva el original. Entrega esquema, evidencia de CP-01/04 y análisis de EXP-01. Redacta modelo, hash y diseño relacional; expone diapositivas 1–3. 

Revisión. Fernandito reproduce la preparación desde el README y compara los registros antes y después del alta duplicada. 

## **Harold · AVL, BST y acceso a datos** 

Archivos. src/avl.py, tests/test_avl.py, experimentos/comparar_avl.py, src/persistencia.py y tests/test_persistencia.py. 

Trabajo. 1) Conservar AVL y BST iterativo. 2) Implementar conexión PyMySQL, lectura de estado y escrituras transaccionales con parámetros. 3) Implementar el listado web con el inorden del AVL. 4) Ejecutar EXP-03 con lotes crecientes e idénticos. 

Coordinación. Recibe el esquema de Fernando. Ofrece a Garrido una interfaz de lectura/escritura con confirmación y reversión. Inmundo, Marciano y Garrido entregan casos de reinicio de sus módulos para el archivo común de pruebas. 

Prueba y entrega. Cargar dos lotes con igual fecha en orden L2,L1; el AVL lista L1,L2 antes y después de reiniciar. Verificar altura, balance y claves de los dos árboles. Entrega prueba de recuperación, comparación de alturas, tiempo y memoria, y redacción sobre índice, persistencia y EXP-03. Expone diapositivas 4–5. 

Revisión. Fernando instala las tablas, reproduce el reinicio y comprueba la igualdad de los inórdenes. 

5 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **4. Qué implementa y expone cada integrante** 

## **Inmundo · Vencimientos e interfaz visual** 

Archivos. src/heap.py, tests/test_heap.py, experimentos/comparar_heap.py y static/css/estilos.css. 

Trabajo. 1) Implementar min-heap con subir/bajar y clave (vencimiento,secuencia). 2) Descartar raíces con saldo cero o inactivas; consultar dos veces conserva la raíz válida. Al reponer, conservar la secuencia y evitar entradas duplicadas. 3) Diseñar los estilos compartidos a partir del HTML acordado. 4) Preparar el bloque de próximo vencimiento y EXP-02 contra barrido completo. 

Coordinación. Recibe Lote de Fernando y la secuencia recuperada por Harold. Con Garrido define el aviso que recibe el heap al reponerse un lote. Entrega a Fernandito y Marciano los estilos y los tres estados visuales: hay lote, inventario sin elegibles y error al consultar. 

Prueba y entrega. Registrar L2 antes de L1 con igual fecha; debe salir L2. Agotar L2 y consultar: sale L1. Tras reiniciar y reponer L2, debe ganar L2 por secuencia original. Adjuntar CP-05/06/07/15, captura web y análisis de EXP-02. Redacta heap, descarte, estilos de su vista y comparación; expone diapositivas 6–7. 

Revisión. Harold contrasta contra el barrido las selecciones con empate, agotamiento, inactividad y reposición. 

## **Marciano · Cola, red y JavaScript** 

Archivos. src/cola.py, src/grafo.py, tests/test_red_cola.py y static/js/app.js. Reúne el PowerPoint elaborado por los seis. 

Trabajo. 1) Conservar cola enlazada, simetría del grafo y recorridos propios. 2) Implementar las acciones de solicitudes y red. 3) Proveer la función común para enviar solicitudes HTTP y mostrar errores; integrar en app.js los manejadores de los otros autores. 4) Entregar a Harold los casos de recuperación de FIFO y bloqueo. 

Coordinación. Acuerda con Fernandito los identificadores de la página y con Garrido el formato de las respuestas. Cada autor le entrega el manejador de su botón ya probado con un ejemplo JSON. 

Prueba y entrega. Encolar S1 y S2, atender S1, reiniciar y obtener S2. Bloquear B–C en A–B–C y volver a abrir la página: desde A se alcanzan A y B; C queda aislada. Entrega CP-09/10/11, trazas de cola, BFS y DFS y captura de la red. Redacta FIFO, conectividad y comunicación JavaScript; expone diapositivas 8–10. 

Revisión. Inmundo compara el recorrido en pantalla con los vecinos reales y comprueba el vaciado de la cola. 

6 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **4. Qué implementa y expone cada integrante** 

## **Garrido · Gestor, rutas Flask y edición final** 

Archivos. src/gestor.py, tests/test_gestor.py y src/rutas.py. Coordina el UML y unifica el informe fuera del repositorio. 

Trabajo. 1) Conectar los TAD con referencias compartidas. 2) Validar movimientos, duplicados, stock y alertas; coordinar escrituras con Harold. 3) Registrar las rutas HTTP y ensamblar los bloques entregados por sus autores. 4) Implementar el bloque de movimientos, consulta de stock y alerta de reposición. 

Coordinación. Define una respuesta común de éxito/error con Marciano y Fernandito. Recibe de Fernando el hash y de Inmundo el contrato de reposición. Cada autor entrega el texto revisado de su módulo; Garrido normaliza títulos, figuras, referencias y exportación Word/PDF. 

Prueba y entrega. Lotes de 5 y 3 unidades en A; retirar 4 del primero deja total 4. Repetir el ID mantiene 4. Forzar fallo antes de confirmar y comprobar saldo previo tanto en memoria como en MySQL. Adjuntar CP-02/03/12/13/15, UML y captura de movimientos. Redacta arquitectura, reglas e integración; expone diapositivas 11–12. 

Revisión. Marciano repite la operación y comprueba saldos y registros antes y después del reinicio. 

## **Fernandito · Arranque, datos y prueba web integral** 

Archivos. main.py, requirements.txt, templates/index.html, src/datos.py, tests/test_web.py, experimentos/medir.py, los cinco archivos de datos/ y los dos CSV de resultados/. 

Trabajo. 1) Definir el arranque Flask, configuración local de conexión y carga inicial separada del arranque. 2) Generar CSV sintéticos reproducibles. 3) Integrar en index.html los bloques de los seis. 4) Ejecutar la prueba web de extremo a extremo; mantener el medidor común y reunir las mediciones validadas por cada autor. 

Coordinación. Arranca con un gestor de prueba que devuelve M1. Recibe las rutas de Garrido, la carga persistente de Harold, los estilos de Inmundo y los manejadores de Marciano. Entrega a Fernando los comandos verificados y a Garrido la matriz de pruebas. 

Prueba y entrega. Desde un clon limpio instalar requirements.txt, crear la base, cargar la muestra y abrir la página. Completar CP-14 y comprobar tras reinicio. Repetir importación después de un movimiento y verificar el saldo. Redacta datos, entorno, navegación y prueba integral; opera la demo y expone diapositivas 13–15. 

Revisión. Garrido sigue los pasos del README en otra copia y coteja la captura, el estado de la base y una fila de resultados crudos. 

7 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **5. Pruebas, evidencias y entrega final** 

Cada caso comienza con su propio estado inicial. Registrar ID, entrada, esperado, obtenido, aprobado/no aprobado, commit y enlace a la evidencia. Estas salidas son predicciones que deben contrastarse con la ejecución. 

|**Requisito o**<br>**prueba**|**Responsable**|**Entrada o escenario**|**Resultado esperado**|**Evidencia que**<br>**entregará**|
|---|---|---|---|---|
|**CP-01 RF-01**|Fernando|Alta doble de M1.|Un registro; rechazo visible.|Conteo y error.|
|**CP-02 RF-01/04**|Garrido|Lote con −1 unidades.|Error; sin alta en SQL ni<br>índices.|Antes/después.|
|**CP-03 RF-04**|Garrido|Retirar 4 de saldo 3.|Conserva 3.|Saldo y bitácora.|
|**CP-04 RF-02**|Fernando|Consultar M99 ausente.|Ausencia en hash; aviso web.|Caso y respuesta.|
|**CP-05 RF-05**|Inmundo|L1: 10 ene.; L2: 9 ene.|Devuelve L2.|ID y fecha.|
|**CP-06 RF-06**|Inmundo|L2 agotado o inactivo.|Devuelve L1 elegible.|Traza.|
|**CP-07 A-03**|Inmundo|Igual fecha; alta L2, L1.|Gana L2 por secuencia.|Claves.|
|**CP-08 RF-03**|Harold|L1/L2 misma fecha; L3<br>anterior.|AVL lista L3,L1,L2.|Inorden.|
|**CP-09 RF-07**|Marciano|Encolar S1 y S2.|S1 sale primero; queda S2.|IDs y cola.|
|**CP-10 RF-09**|Marciano|Bloquear B–C en A–B–C.|BFS(A) pasa de A,B,C a A,B.|Dos trazas.|
|**CP-11 RF-10**|Marciano|A–B y C sin vecinos.|Solo C aislada.|Lista y captura.|
|**CP-12 RF-08**|Garrido|Stock 5+3; entrada 2,<br>salida 4.|Total 8 → 10 → 6.|Conciliación.|
|**CP-13 RF-10**|Garrido|Saldo 2, umbral 2; añadir<br>1.|Alerta en 2; desaparece en 3.|Dos consultas.|
|**CP-14 integral**|Fernandito|Solo sede A. Desde la<br>web: alta M1 y L1 con 5,<br>retirar 5, reiniciar.|M1 visible; saldo 0, sin<br>próximo; alerta con umbral 0.|Navegador y SQL.|
|**CP-15 integral**|Garrido e<br>Inmundo|Agotar L1, consultar,<br>reponer 2.|L1 reaparece una vez; saldo 2.|Traza gestor y<br>heap.|



Los revisores ejecutan las unitarias de modelos, rotaciones, colisiones, cola y recorridos. Cada autor corrige su módulo y conserva la nueva salida. 

8 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **5. Pruebas, evidencias y entrega final · integración y experimentos** 

## **Pruebas adicionales de la versión web** 

|**Caso / responsable**|**Procedimiento y resultado esperado**|**Evidencia mínima**|
|---|---|---|
|**CP-16 · Harold y**<br>**Marciano**|Atender S1, bloquear B–C y reiniciar. Persisten S2<br>pendiente, el bloqueo en ambos sentidos y las sedes<br>aisladas.|Estado SQL y recorrido web<br>antes y después.|
|**CP-17 · Harold y Garrido**|Simular error entre registro de movimiento y actualización<br>de saldo. Revertir y repetir lectura desde otra conexión.|Saldo e historial coherentes<br>en SQL y gestor; respuesta<br>de error.|
|**CP-18 · Fernandito**|Cargar CSV, retirar una unidad, repetir carga inicial y<br>reiniciar. Se conservan conteos y saldo reducido.|Conteos, saldo y comandos.|
|**CP-19 · Inmundo y**|Registrar L2 antes de L1 con igual fecha; reiniciar. El AVL|Clave AVL, secuencia y|
|**Harold**|lista L1,L2 y el heap elige L2.|captura.|



## **Tres experimentos bajo el mismo protocolo** 

EXP-01 · Fernando. Búsqueda hash frente a lista. Preparar ambas estructuras antes de medir las mismas consultas presentes y ausentes. Registrar capacidad y factor de carga. 

EXP-02 · Inmundo. Próximo lote con heap frente a barrido. Usar las mismas fechas, estados y desempate. Restaurar estado por repetición y separar raíz válida de descartes. 

EXP-03 · Harold. Construcción AVL frente a BST con fechas crecientes. Crear árboles nuevos con idénticas entradas. Verificar altura e inorden fuera del cronometraje. 

Fernandito prepara el medidor. Cada autor ejecuta en el mismo equipo con 100, 1 000 y 10 000 registros; calentamiento y al menos 10 repeticiones por tamaño y alternativa. Usar perf_counter y tracemalloc en pasadas separadas. Excluir tiempos de SQL, red y dibujo. Documentar hipótesis, equipo, versión de Python, semilla y condiciones, y justificar cualquier ajuste de tamaños. 

Cada autor remite filas crudas, mediana y rango, tabla, gráfico con unidades e interpretación frente a Big-O. Marciano justifica lista frente a matriz para la red; los tamaños orientativos para esa comparación son 50, 150 y 300 nodos. 

9 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **5. Pruebas, evidencias y entrega final · informe y rúbrica** 

Cada uno escribe diseño, implementación, pruebas y resultados de su módulo. Entrega el texto revisado al cerrar su módulo y completa los gráficos al medir. Garrido unifica estilos, figuras y referencias y exporta Word/PDF. 

|**Capítulos**|**Autoría y coordinación**|
|---|---|
|**I. Introducción y realidad**<br>**problemática / II. Objetivos**|Fernando reúne contexto, usuarios, pregunta, riesgos, alcance y 4–6 objetivos<br>específicos con evidencia. Los seis validan criterios de aceptación.|
|**III. Marco teórico**|Harold reúne aportes: Fernando explica hash; Harold, BST/AVL; Inmundo, heap;<br>Marciano, cola y grafo; Garrido, OO. Cada autor fundamenta complejidad y<br>alternativas.|
|**IV. Metodología**|Fernandito integra entorno, etapas, datos y protocolos. Fernando aporta diseño<br>SQL; Harold, recuperación; los tres autores describen sus experimentos.|
|**V. Desarrollo**|Cada uno documenta sus archivos, pantalla, contrato, pseudocódigo, código y<br>prueba. Garrido aporta UML, arquitectura e integración; Fernandito, arranque y<br>navegación.|
|**VI. Resultados y discusión**|Inmundo reúne capturas, matriz de pruebas y análisis individuales de tiempo,<br>memoria, cumplimiento de objetivos y límites de la simulación.|
|**VII. Conclusiones / VIII.**<br>**Recomendaciones**|Fernando reúne una conclusión por objetivo con evidencia. Marciano reúne<br>mejoras propuestas por los seis. Garrido da formato a las referencias (APA 7,<br>mínimo 8 fuentes verificables) y anexos.|



## **Productos y evaluación** 

E1 · Garrido reúne informe Word y PDF. E2 · Fernando cierra repositorio y manual README. E3 · Los seis aportan UML, contratos, pseudocódigo, pruebas y CSV; Garrido reúne anexos. E4 · Fernando, Inmundo y Harold entregan mediciones y Fernandito consolida. E5 · Marciano ensambla 15 diapositivas y los seis hacen la demo. E6 · Fernando cierra acta, commits y revisiones. 

Rúbrica de 20 puntos: problema y objetivos, 3; diseño de TAD, 4; implementación y POO, 5; pruebas y experimentos, 3; informe, 2; sustentación, 2; organización, 1. Adjuntar al informe evidencias colaborativas, datos sintéticos, mediciones crudas, capturas, diagramas, manual y enlace al repositorio. 

10 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

**EDOO   /   GRUPO 07** 

**INVENTARIO WEB DE MEDICAMENTOS   /   DEV-2** 

# **6. Orden de trabajo y revisión cruzada** 

Hitos orientativos 2026. H1: 16–20 de noviembre, propuesta. H2: 23–27 de noviembre, diseño y prototipo. H3: 30 de noviembre–4 de diciembre, integración y pruebas. H4: 7–11 de diciembre, sustentación. 

|**Orden**|**Quiénes trabajan**|**Qué hacen**|
|---|---|---|
|**1. Confirmar repositorio y**<br>**contrato**|Fernando y los seis|Partir de dev-2 y ejecutar unitarias. Fernando y<br>Harold fijan tablas y tipos; Garrido acuerda rutas;<br>Fernandito, Marciano e Inmundo fijan campos,<br>estados y controles de la página.|
|**2. Trabajar en paralelo**|Fernando, Harold, Inmundo,<br>Marciano, Garrido y Fernandito|Fernando prepara SQL y catálogo. Harold<br>implementa persistencia y lotes. Inmundo<br>desarrolla heap y estilos. Marciano conecta<br>solicitudes/red y JavaScript. Garrido implementa<br>gestor y rutas. Fernandito prepara arranque,<br>página, carga y medidor. Cada autor redacta su<br>sección.|
|**3. Integrar los módulos y**<br>**el main**|Fernando, Harold, Garrido y<br>Fernandito primero; después<br>Inmundo y Marciano|Registrar M1 desde la web, reiniciar y recuperarlo<br>por hash. Integrar un lote compartido con AVL y<br>heap: CP-14/15. Añadir cola y red y comprobar<br>recuperación: CP-16.|
|**4. Ejecutar las pruebas y**<br>**la demostración o**<br>**experimento**|Los seis; Fernandito opera el<br>navegador|Ejecutar CP-01–19 y unitarias. Fernando mide<br>EXP-01, Inmundo EXP-02 y Harold EXP-03. Garrido<br>verifica conciliación y reversión; Marciano prueba<br>atención y bloqueo. Guardar salidas reales.|
|**5. Revisar y preparar la**<br>**entrega**|Los seis; Garrido reúne la versión<br>final|Fernandito revisa a Fernando. Fernando revisa a<br>Harold. Harold revisa a Inmundo. Inmundo revisa a<br>Marciano. Marciano revisa a Garrido. Garrido<br>revisa a Fernandito. Cada autor corrige y entrega<br>su texto; Marciano cierra el PowerPoint, Fernando<br>el acta y Garrido la edición Word/PDF.|



11 / 11 

UNT  ·  Ingeniería de Sistemas  ·  2026-II 

