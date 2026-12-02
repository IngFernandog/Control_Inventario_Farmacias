**UNT · INGENIERÍA DE SISTEMAS · ESTRUCTURA DE DATOS OO** 

## **_GUÍA ACADÉMICA INDEPENDIENTE  ·  GRUPO 07_** 

# **Sistema de inventario, vencimientos y distribución de medicamentos** 

|**Dato**|**Especificación**|
|---|---|
|Asignatura|Estructura de Datos Orientada a Objetos · IV ciclo · 2026-II|
|Modalidad|Proyecto final integradorgrupal · 4–5 integrantes (propuesto)|
|Lenguajey paradigma|i<br>Python · Programación orientada a objetos|
|Áreaynivel|Gestión farmacéutica / abastecimiento (simulación) · Alto|
|Producto|ii<br>Software funcional + informe Word/PDF + pruebas y mediciones +<br>sustentación|



## **1. Realidad problemática** 

Una red de farmacias ficticia necesita localizar medicamentos y lotes, atender solicitudes, priorizar vencimientos y conocer transferencias posibles. Los errores de consistencia entre existencias y solicitudes pueden provocar decisiones incorrectas. Se utilizarán datos simulados y no se emitirán indicaciones clínicas. 

Pregunta orientadora: ¿Qué estructuras permiten consultas eficientes, control de lotes y selección de próximos vencimientos en una red de farmacias? 

Beneficiarios/usuarios: Responsable de inventario, encargado de sede, analista de abastecimiento. 

## **2. Objetivos** 

### **2.1 Objetivo general** 

Diseñar, implementar y evaluar un prototipo de inventarios farmacéuticos que integre hash, AVL, heaps, colas y grafos. 

### **2.2 Objetivos específicos** 

- Modelar medicamentos, lotes, sedes y solicitudes. 

- Implementar índices hash y AVL con criterios de clave diferenciados. 

- Gestionar lotes por fecha de vencimiento mediante min-heap. 

- Representar sedes con grafo y comprobar conectividad. 

- Validar integridad de cantidades y eficiencia en consultas y selección. 

## **3. Alcance y restricciones del sistema** 

Control de existencias simuladas, búsqueda, vencimientos, solicitudes y transferencias conceptuales. Excluye prescripción, dispensación real y reglas regulatorias no modeladas. 

Requisitos transversales: registro de entradas inválidas, identificación de operaciones repetidas, resultados deterministas para datos iguales, separación entre interfaz, lógica de dominio y TAD; datos sintéticos cuando no exista autorización de uso de datos reales. 

## **4. Requerimientos funcionales verificables** 

RF-01. Registrar medicamentos y lotes separados con IDs únicos. RF-02. Consultar medicamento por ID con tabla hash. RF-03. Listar lotes por clave ordenada mediante AVL. RF-04. Registrar entradas y salidas con validación de saldo. RF-05. Identificar próximo lote a vencer con min-heap. RF-06. Descartar lotes agotados o inactivos al seleccionar. RF-07. Encolar solicitudes ordinarias en orden de registro. RF-08. Consultar stock consolidado por medicamento y sede. RF-09. Comprobar conectividad de sedes por BFS. RF-10. Detectar sedes aisladas y generar alertas de reposición simuladas. 

Proyecto 07 | Semestre 2026-II  ·  Página 1 

**UNT · INGENIERÍA DE SISTEMAS · ESTRUCTURA DE DATOS OO** 

### **4.1 Requerimientos no funcionales** 

- RNF-01. Código Python modular y tipado, con encapsulamiento y excepciones controladas. 

- RNF-02. TAD críticos implementados por el equipo (no delegados a librerías que ya hacen el trabajo). 

- RNF-03. Documentación de contratos, pre/postcondiciones e invariantes de los TAD. 

- RNF-04. Pruebas repetibles; conjunto de datos sintético versionado y semilla de generación documentada. 

- RNF-05. Reportes de tiempos y memoria medidos bajo el mismo equipo y entorno. 

- RNF-06. Interfaz de consola o gráfica que permita demostrar todos los casos de uso. 

## **5. Diseño obligatorio de estructuras de datos** 

|**Estructura / TAD**|**Funcióny operaciones**|**Costo teórico / clase**|**Justificacióny alternativa**|
|---|---|---|---|
|Hash|Medicamento/ID lote → registro|esperado O(1)<br>Clase: HashMedicamentos|Acceso puntual frecuente<br>Alternativa: Lista O(n)|
|AVL|Lotes ordenados por<br>(fecha_vencimiento, ID)|O(log n)<br>Clase: ArbolLotes|Consultas cronológicas eficientes<br>Alternativa: BST sin equilibrio|
|Min-heap|Próximo lote a vencer|O(log n) pop/push<br>Clase: HeapVencimientos|Selecciona vencimiento inmediato<br>Alternativa: Buscar mínimo O(n)|
|Cola enlazada|Solicitudes ordinarias|O(1)<br>Clase: ColaSolicitudes|Respeta orden de recepción<br>Alternativa:pop(0)|
|Grafo|Red de sedes y conexiones|BFS/DFS O(V+E)<br>Clase: GrafoFarmacias|Comprueba transferencias<br>posibles<br>Alternativa: Lista de sedes sin<br>relaciones|



Es obligatorio implementar por cuenta del equipo al menos cuatro familias de estructuras (una lineal, una asociativa, una jerárquica y un grafo). La implementación de la cola usada por BFS podrá reutilizarse en otros módulos. Si se utiliza un tipo nativo auxiliar, se distinguirá de los TAD sometidos a evaluación. 

### **5.1 Modelo del grafo** 

Grafo de sedes, inicialmente no ponderado. Conexión representa posibilidad logística abstracta, no disponibilidad real de transporte. 

### **5.2 Clases mínimas sugeridas** 

Medicamento, Lote, Sede, Movimiento, Solicitud, HashMedicamentos, ArbolLotes, HeapVencimientos, ColaSolicitudes, GrafoFarmacias, GestorInventario. 

### **5.3 Algoritmos a demostrar** 

A-01. Hash con colisiones para búsqueda exacta. 

A-02. AVL para inserción, búsqueda y recorrido ordenado de lotes. 

A-03. Heap de vencimientos por (fecha, secuencia) con validación de estado. 

A-04. BFS/DFS de conectividad de sedes. 

## **6. Datos y preparación experimental** 

medicamentos.csv: id_medicamento, denominacion; lotes.csv: id_lote, id_medicamento, sede, vencimiento, cantidad; solicitudes.csv: id, sede, medicamento, cantidad, orden; conexiones.csv: origen, destino. 

Tamaños orientativos: 100, 1 000 y 10 000 registros para índices; 50, 150 y 300 nodos para comparación de matriz/lista (ajustables si se documenta una limitación reproducible). Registrar fecha de generación, semilla, distribución y supuestos. No incluir datos personales reales. 

## **7. Proceso de desarrollo obligatorio** 

- Fase 1. Análisis: Formular el problema, usuarios, alcance, RF, RNF, riesgos y criterios de aceptación. 

- Fase 2. Diseño: Elaborar UML, arquitectura, contratos de TAD, decisiones de claves y diagramas de recorridos. 

- Fase 3. Implementación de TAD: Programar desde cero índices, estructuras lineales, estructuras jerárquicas y TAD Grafo; incluir invariantes y pruebas unitarias. 

- Fase 4. Integración: Conectar TAD con reglas de negocio e interfaz; gestionar estados y errores. 

- Fase 5. Validación: Ejecutar 12 o más casos, contrastar resultados esperados, corregir defectos y documentar evidencia. 

- Fase 6. Experimentos: Comparar al menos dos alternativas funcionalmente equivalentes; analizar Big-O, tiempo y memoria. 

Proyecto 07 | Semestre 2026-II  ·  Página 2 

**UNT · INGENIERÍA DE SISTEMAS · ESTRUCTURA DE DATOS OO** 

- Fase 7. Comunicación: Elaborar informe, preparar presentación y ensayar sustentación individual y demostración. 

## **8. Casos mínimos de prueba (12 exigidos)** 

CP-01. No aceptar medicamento duplicado. 

CP-02. No aceptar cantidad inicial negativa. CP-03. Rechazar salida mayor que saldo. CP-04. Consultar medicamento inexistente. CP-05. Retornar próximo vencimiento de forma correcta. CP-06. Ignorar lote agotado en heap. CP-07. Desempatar vencimientos iguales. CP-08. Mantener orden por fecha en AVL. CP-09. Atender solicitudes FIFO. CP-10. Bloquear enlace entre sedes y reevaluar alcance. CP-11. Detectar sede aislada. 

CP-12. Conciliar stock antes y después de movimientos. 

Para cada caso incluir ID, datos iniciales/entrada, salida esperada, salida real, resultado (aprobado/no aprobado) y evidencia. Agregar pruebas unitarias automatizadas con unittest o pytest para las operaciones de TAD e invariantes. 

## **9. Análisis de complejidad y experimentos** 

EXP-01. Búsqueda: hash versus lista sobre 100/1 000/10 000 medicamentos. EXP-02. Consulta de vencimientos con heap versus barrido completo. 

EXP-03. Altura/tiempo de AVL versus BST con lotes ordenados por fecha. 

Procedimiento obligatorio: definir hipótesis y operación; generar datos comparables; ejecutar calentamiento y al menos 10 repeticiones; medir tiempo con time.perf_counter y memoria con tracemalloc; reportar mediana y rango o dispersión; describir equipo, versión de Python, semilla y condiciones; elaborar tabla/gráfico; explicar diferencias entre teoría y práctica. No utilizar capturas de resultados inventados. 

Indicadores de verificación: Consistencia de stock; exactitud del vencimiento mínimo; tiempos de búsqueda y selección; conexiones de sedes; memoria máxima. 

### **9.1 Retos de nivel avanzado (opcionales con crédito extra según docente)** 

- Política FEFO simulada aplicada a extracción de lotes y registrada. 

- Índices por sede y medicamento para consultas agregadas eficientes. 

- Simular lotes retirados y mantener coherencia sin reconstruir todos los índices. 

## **10. Estructura obligatoria del informe académico** 

### **I. Introducción y realidad problemática** 

1.1 Introducción; 1.2 Realidad problemática; 1.3 Formulación del problema; 1.4 Justificación técnica, práctica y académica; 1.5 Alcances, supuestos y limitaciones. Identificar claramente qué hechos provienen de una observación y cuáles son escenarios hipotéticos. 

### **II. Objetivos** 

2.1 Objetivo general; 2.2 Objetivos específicos (4 a 6), redactados con verbos evaluables y vinculados a evidencias. 

### **III. Marco teórico** 

3.1 Antecedentes de soluciones comparables; 3.2 TAD y diseño orientado a objetos; 3.3 Estructuras lineales; 3.4 Hash, árboles y heaps; 3.5 Grafos y recorridos; 3.6 Notación Big-O y compromisos tiempo/memoria; 3.7 Justificación específica de cada estructura usada. 

### **IV. Metodología** 

4.1 Enfoque de ingeniería aplicada; 4.2 Etapas; 4.3 Levantamiento y priorización de requisitos; 4.4 Diseño OO; 4.5 Herramientas y entorno; 4.6 Fuentes/diseño de datos; 4.7 Procedimiento de pruebas; 4.8 Diseño experimental reproducible; 4.9 Criterios de aceptación. 

Proyecto 07 | Semestre 2026-II  ·  Página 3 

**UNT · INGENIERÍA DE SISTEMAS · ESTRUCTURA DE DATOS OO** 

### **V. Proceso de desarrollo del proyecto** 

5.1 Arquitectura por capas; 5.2 Diagrama UML; 5.3 Contratos de TAD e invariantes; 5.4 Algoritmos y pseudocódigo; 5.5 Clases y módulos; 5.6 Integración; 5.7 Pantallas/menús; 5.8 Control de errores; 5.9 Fragmentos clave explicados; 5.10 Pruebas e incidencias de desarrollo. 

### **VI. Resultados y discusión** 

6.1 Evidencias de funcionamiento; 6.2 Matriz de pruebas esperadas/obtenidas; 6.3 Tabla de tiempos; 6.4 Memoria pico; 6.5 Gráficos; 6.6 Análisis Big-O versus evidencia; 6.7 Comparación de alternativas; 6.8 Cumplimiento por objetivo; 6.9 Limitaciones e interpretación, sin inventar resultados. 

### **VII. Conclusiones** 

Una conclusión por objetivo específico, sustentada en evidencia y sin prometer propiedades no probadas. 

### **VIII. Recomendaciones** 

Mejoras de algoritmos y estructuras, escalabilidad, experiencia de usuario, extensibilidad y nuevas pruebas. 

### **Referencias bibliográficas** 

APA 7, mínimo ocho fuentes pertinentes y verificables; priorizar el sílabo y bibliografía técnica adecuada. No inventar citas, DOI o resultados de investigación. 

### **Anexos** 

UML, diagramas, pseudocódigo, capturas, pruebas, archivos CSV de muestra, resultados crudos, manual de ejecución, enlace a repositorio, distribución de responsabilidades y evidencias de trabajo colaborativo. 

## **11. Entregables y criterios de aceptación** 

- E1. Informe académico editable en Word y copia PDF, con capítulos I–VIII, referencias y anexos. 

- E2. Código fuente Python en repositorio, estructura de carpetas, requirements.txt si corresponde y README con instrucciones de ejecución. 

- E3. Evidencia técnica: UML, contratos de TAD, pseudocódigo, pruebas automatizadas y archivos de datos sintéticos. 

- E4. Experimentos: script de medición, datos/resultados crudos CSV, tablas y gráficos con interpretación. 

- E5. Presentación PowerPoint de 12–18 diapositivas y demostración del sistema en funcionamiento. 

- E6. Registro de aportes individuales (tareas, commits o bitácora) y acta breve de responsabilidades. 

- Se considera no conforme un proyecto que solo implemente CRUD, que sustituya todas las estructuras evaluables por contenedores nativos o bibliotecas, o que no demuestre pruebas y mediciones replicables. 

## **12. Rúbrica de evaluación — 20 puntos** 

|**Criterio**|**Puntos**|**Evidenciaque se evalúa**|
|---|---|---|
|Planteamiento del problema y objetivos|3|Problema situado, delimitado, con pregunta y<br>objetivos verificables.<br>i|
|Diseño de TAD y selección de estructuras|4|Contratos e invariantes definidos; elección<br>explicadapor operacionesycomplejidad.|
|Implementación funcional y POO|5|TAD propios, encapsulamiento, modularidad,<br>errores controlados e integración operativa.|
|Pruebas y evaluación experimental|3|12 casos como mínimo; dos comparaciones;<br>metodología replicable, tiempo/memoria y<br>análisis.|
|Informe académico|2|Todos los capítulos, evidencias, claridad,<br>referencias reales APA 7yanexos.|
|Sustentación y demostración técnica|2|Demostración en vivo y explicaciones<br>individuales correctas de código, TADyBig-O.|
|Organización y contribución del equipo|1|Roles transparentes, commits/evidencias y<br>participación equitativa.|



Niveles orientativos de logro por criterio: Excelente 90–100 %; Bueno 75–89 %; Básico 50–74 %; Insuficiente 0–49 %. Aplicar el porcentaje sobre el máximo del criterio y justificar el puntaje con evidencia observada. 

Proyecto 07 | Semestre 2026-II  ·  Página 4 

**UNT · INGENIERÍA DE SISTEMAS · ESTRUCTURA DE DATOS OO** 

### **12.1 Descriptores analíticos de desempeño** 

**Problema y objetivos. Excelente:** Contexto delimitado, pregunta coherente y objetivos plenamente verificables. **Bueno:** Problema y objetivos claros con un detalle menor sin sustentar. **Básico:** Contexto general y objetivos parcialmente verificables. **Insuficiente:** Problema ausente o sin relación con objetivos. 

**Diseño y selección de TAD. Excelente:** Cuatro familias implementadas, contratos e invariantes y Big-O bien justificados. **Bueno:** Cuatro familias funcionales, con alguna justificación incompleta. **Básico:** TAD parcialmente implementados o selección superficial. **Insuficiente:** No demuestra implementaciones ni selección fundamentada. 

**Implementación y POO. Excelente:** Sistema completo, modular, robusto y con POO demostrable. **Bueno:** Sistema funcional con fallas menores de modularidad o validación. **Básico:** Funciona solo parcialmente o presenta diseño OO insuficiente. **Insuficiente:** No ejecuta funciones esenciales o carece de arquitectura OO. 

**Pruebas y experimentación. Excelente:** 12+ pruebas evidenciadas y 3 experimentos comparables, reproducibles y analizados. **Bueno:** 12 pruebas y mediciones presentes con alguna limitación metodológica. **Básico:** Pruebas incompletas y mediciones poco comparables. **Insuficiente:** Sin pruebas verificables ni comparaciones reproducibles. 

**Informe académico. Excelente:** Capítulos completos, análisis crítico, referencias reales y anexos claros. **Bueno:** Informe completo con errores menores de forma o argumentación. **Básico:** Secciones importantes incompletas o referencias débiles. **Insuficiente:** Informe ausente o sin estructura/evidencia esencial. 

**Sustentación técnica. Excelente:** Todo el equipo demuestra código, invariantes, algoritmos y resultados con precisión. **Bueno:** Respuestas correctas sobre componentes principales con vacíos menores. **Básico:** Explicación parcial o dependencia excesiva de un integrante. **Insuficiente:** No explica código ni demuestra funcionamiento. 

**Organización grupal. Excelente:** Tareas equitativas y evidencia verificable de contribución individual. **Bueno:** Roles identificados y contribuciones mayormente demostradas. **Básico:** Aportes desiguales o evidencia limitada. **Insuficiente:** No demuestra trabajo colaborativo ni aportes. 

## **13. Preguntas orientadoras de sustentación** 

P-01. ¿Cuál es la diferencia entre medicamento y lote? 

P-02. ¿Qué ventajas proporciona un heap para vencimientos? 

P-03. ¿Cómo actualiza el índice cuando se agota un lote? 

P-04. ¿Por qué elegir dos estructuras para consultas exactas y ordenadas? 

P-05. ¿Qué datos faltarían para operar una distribución real? 

## **14. Hitos sugeridos de ejecución** 

|**Hito**|**Periodopropuesto**|**Evidencia**<br>i|
|---|---|---|
|H1. Problemay propuesta|16–20 noviembre 2026|Objetivos, alcance, requerimientos, datos.<br>i|
|H2. Diseño y prototipo|23–27 noviembre 2026|UML, contratos TAD y prototipo de<br>operaciones.|
|H3. Integración y pruebas|30 noviembre–4 diciembre 2026|Sistema integrado, casos de prueba y<br>mediciones.<br>ii|
|H4. Sustentación|7–11 diciembre 2026|Informe final, diapositivasydemostración.|



Estos hitos son una propuesta organizativa acorde al calendario del curso, no una modificación oficial de las fechas de evaluación establecidas en el sílabo. 

## **15. Bibliografía de referencia del sílabo** 

- Roughgarden, T. (2022). Algoritmos iluminados 2: Algoritmos para grafos y estructuras de datos. OJ Books. 

- Nadal, M. (2022). Estructuras de datos y algoritmos. Anaya Multimedia. 

- Hernández Bejarano, M., & Baquero Rey, L. E. (2022). Estructuras de datos: Fundamentación práctica. RA-MA Editorial. 

- Joyanes Aguilar, L. (2020). Fundamentos de programación: Algoritmos, estructura de datos y objetos (5.ª ed.). McGraw-Hill. 

- Universidad Nacional de Trujillo. (2026). Sílabo de Estructura de Datos Orientada a Objetos, 2026-II. 

Proyecto 07 | Semestre 2026-II  ·  Página 5 

