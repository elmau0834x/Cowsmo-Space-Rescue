# Calidad, pruebas y evidencias — Cowsmo: Space Rescue

> Estado: estrategia y casos de prueba propuestos. En el repositorio revisado no se localizaron resultados de ejecución que permitan declarar pruebas aprobadas.

## 1. Introducción

Este documento describe cómo verificar los componentes de Cowsmo: Space Rescue, registra las áreas de prueba mencionadas en las fuentes y diferencia el diseño de pruebas de su ejecución. No certifica la calidad, integración ni preparación para producción de ningún producto.

Fuentes consultadas:

- [README](../../README.md).
- [Documento general del proyecto](../proyecto.md).
- [GDD](../videojuego/gdd.md).
- [Arquitectura](../arquitectura/arquitectura.md).
- [UX y navegación](../producto/ux-y-navegacion.md).
- [Modelo de negocio](../negocio/canvas.md).
- [Presupuesto](../gestion/presupuesto.md).
- [Planificación y cronograma](../gestion/planificacion-y-cronograma.md).
- Recursos gráficos y archivos del repositorio actual, incluidos diagramas y referencias visuales.

## 2. Objetivo de calidad

Establecer una base verificable para comprobar que cada componente cumple requisitos acordados, que los datos y servicios se comportan según la arquitectura aprobada y que los flujos previstos pueden completarse en las plataformas definidas.

La documentación actual no contiene requisitos de aceptación completos, builds identificados, scripts de pruebas ni informes de ejecución. Por ello, los criterios de este documento son una propuesta de control que debe concretarse con requisitos y artefactos de prueba antes de usarla para aceptar una versión.

## 3. Alcance de las pruebas

La estrategia comprende los componentes previstos y sus integraciones. El estado conocido es reportado en la documentación del proyecto y no se volvió a verificar contra código o compilaciones:

| Componente | Alcance que se propone verificar | Estado reportado y límite |
|---|---|---|
| Videojuego Unity | Mecánicas, controles, niveles, progresión, guardado y compatibilidad en plataformas acordadas. | Prototipo jugable parcial de un nivel reportado; no se encontró el proyecto ejecutable en este repositorio. |
| PWA | Navegación, formularios, perfil, contenidos y comportamiento sin conexión que finalmente se especifique. | Navegación, perfil y algunas funciones parciales reportadas; no se encontró código ejecutable aquí. |
| Aplicación Flutter | Flujos y funciones móviles, junto con compatibilidad en sistemas operativos definidos. | Pantallas iniciales reportadas; sistema operativo objetivo no confirmado. |
| Backend FastAPI | Contratos de API, validación, autenticación, manejo de errores y persistencia. | Prototipo funcional reportado; no se encontraron código, contratos ni informes de prueba en este repositorio. |
| MongoDB | Persistencia y consulta de los datos que asigne el modelo aprobado. | Implementación parcial reportada; colecciones, esquema y evidencia no disponibles aquí. |
| MySQL | Persistencia e integridad de los datos estructurados asignados. | Implementación parcial reportada; tablas, esquema y evidencia no disponibles aquí. |
| Integración | Cuentas, perfiles, puntuaciones y progreso entre clientes, API y almacenes, según las reglas aprobadas. | Integración completa pendiente. |

El GDD conserva cinco macro niveles narrativos y el Canvas/cronograma menciona tres para el MVP. Hasta acordar cuáles entran en la primera versión, las pruebas de progresión y cobertura de niveles no pueden cerrarse.

## 4. Estrategia de verificación por componente

### Videojuego Unity

Cuando exista una build identificada y se definan los controles y el alcance del MVP, verificar por separado movimiento, interacción, Pistola de Succión, limpieza, Bio-Bloom, Eco-Crafting, progresión, guardado y compatibilidad. El GDD enumera áreas de prueba pendientes, pero no aporta resultados ejecutados ni especificaciones completas de controles, puntuación o inventario.

### PWA

Contrastar cada flujo con una navegación aprobada, no solo con las conexiones propuestas en los sketches. Verificar los formularios, perfiles, contenidos, errores y acceso sin conexión únicamente cuando estén definidos sus requisitos y estados. Los sketches son referencias de interfaz; no prueban comportamiento funcional.

### Aplicación Flutter

Verificar navegación, formularios y funciones acordadas con builds del producto. Antes de declarar compatibilidad deben definirse los sistemas operativos y dispositivos objetivo; el proyecto no confirma si Flutter se dirige a Android, iOS o ambos.

### Backend FastAPI

Probar las solicitudes contra contratos de API aprobados, incluidos datos válidos e inválidos, autorización y respuestas de error. Las fuentes no especifican endpoints ni contratos completos. La existencia reportada de un prototipo funcional no constituye evidencia de estas pruebas ni de integración con todos los clientes.

### MongoDB

Verificar persistencia y recuperación de los datos que el modelo aprobado asigne a MongoDB, incluidos contenido y clasificaciones si se confirman en el diseño. No se deben presuponer colecciones, índices ni relaciones: el esquema requiere definición previa.

### MySQL

Verificar persistencia e integridad de la información estructurada del videojuego una vez aprobado el modelo relacional. No se encontraron esquemas, migraciones ni pruebas de base de datos en el repositorio revisado.

### Integración entre componentes

Cuando los clientes, los contratos de API, la autenticación y la distribución de datos estén definidos, verificar la continuidad de cuentas y perfiles, el guardado y la sincronización del progreso, las puntuaciones y el comportamiento ante errores de conexión. La arquitectura documenta estas capacidades como previstas, no como una integración terminada.

## 5. Tipos de pruebas aplicables

| Tipo | Aplicación prevista | Estado |
|---|---|---|
| Funcionales | Mecánicas, pantallas y flujos descritos para cada producto. | Áreas de prueba mencionadas en GDD/UX; ejecución sin evidencia. |
| Unitarias | Reglas o funciones aislables cuando exista código y una estructura de pruebas. | No se localizaron suites ni configuraciones. |
| Integración | Clientes con API, API con almacenes y servicios entre sí. | Pendiente; la integración completa está reportada como pendiente. |
| Persistencia | Escritura y lectura según los modelos MongoDB/MySQL que se aprueben. | Pendiente de esquemas y datos de prueba. |
| Compatibilidad | Videojuego en plataformas previstas, PWA en navegadores definidos y Flutter en sistemas operativos por confirmar. | Área mencionada; no hay matriz de dispositivos ni resultados. |
| Usabilidad y accesibilidad | Comprensión de flujos, controles, legibilidad y criterios accesibles acordados. | Pendiente; UX no reporta pruebas con usuarios. |
| Rendimiento | Respuesta de los componentes bajo escenarios y umbrales definidos. | Planeado en fuentes de diseño/presupuesto; no hay umbrales ni resultados. |
| Seguridad | Revisión de autenticación, autorización, datos y configuración dentro de un alcance aprobado. | El presupuesto incluye una estimación para una prueba externa; no demuestra que se haya contratado o ejecutado. |
| Aceptación | Comprobar requisitos acordados con participantes autorizados y registrar la decisión. | Pendiente de criterios, participantes y evidencia. |

## 6. Casos de prueba identificados

Los casos siguientes son propuestos para convertir las áreas descritas en verificaciones reproducibles. “Resultado esperado” expresa una condición general; los detalles deben derivarse de requisitos aprobados. Ningún caso de la tabla tiene resultado de ejecución documentado.

| ID | Componente | Objetivo | Procedimiento resumido | Resultado esperado | Estado | Evidencia |
|---|---|---|---|---|---|---|
| UNI-01 | Unity | Verificar movimiento e interacción con los controles definidos. | Ejecutar una build identificada y realizar las acciones asignadas para cada plataforma. | Cada entrada produce la respuesta definida para el control y la plataforma. | Área documentada en GDD; caso y ejecución pendientes. | No se localizó build, registro ni resultado. |
| UNI-02 | Unity | Verificar recolección, limpieza y respuesta ambiental. | Recorrer el escenario de prueba y ejecutar las mecánicas especificadas para los objetos y zonas incluidos. | Los objetos y el estado del entorno cambian según las reglas aprobadas. | Área documentada en GDD; ejecución pendiente. | No se localizó reporte, captura de ejecución ni resultado. |
| UNI-03 | Unity | Verificar progreso y conclusión de niveles del MVP. | Completar los niveles seleccionados y revisar el progreso guardado según las reglas definidas. | La secuencia y el progreso corresponden al alcance aprobado del MVP. | Pendiente; selección de tres niveles no confirmada. | No hay selección de MVP ni resultados de ejecución. |
| PWA-01 | PWA | Verificar navegación y formularios especificados. | Seguir los flujos aprobados en un build y registrar destinos, validaciones y errores observados. | Los flujos corresponden a la especificación aprobada y muestran estados definidos. | Propuesta; sketches no equivalen a flujos aprobados. | No se localizó build ni reporte de prueba. |
| PWA-02 | PWA | Verificar disponibilidad sin conexión de contenido designado. | Preparar el contenido que se determine como almacenado y repetir el acceso sin conexión. | El contenido definido está disponible y los demás estados siguen la regla offline aprobada. | Propuesta; alcance offline y estados pendientes. | No se localizó configuración de caché ni evidencia de ejecución. |
| FLT-01 | Flutter | Verificar navegación y funciones definidas para móvil. | Ejecutar los flujos acordados en dispositivos/sistemas operativos objetivo y registrar resultados. | Las funciones cumplen los requisitos para cada plataforma soportada. | Pendiente; sistema operativo y build no confirmados en el repositorio. | No se localizó build ni resultados. |
| API-01 | FastAPI | Verificar solicitudes válidas, inválidas y errores conforme al contrato. | Ejecutar casos definidos contra una versión identificada de la API y registrar solicitudes y respuestas. | Las respuestas corresponden al contrato y los errores se manejan según la especificación. | Propuesta; endpoints y contratos pendientes. | No se localizaron código, colección de solicitudes ni reportes. |
| API-02 | FastAPI | Verificar autenticación y autorización previstas. | Ejecutar los casos de acceso permitidos y denegados una vez definidos los flujos JWT y permisos. | El acceso coincide con las reglas aprobadas de identidad y autorización. | Pendiente de especificación de JWT y permisos. | No se localizó configuración ni evidencia de ejecución. |
| MDB-01 | MongoDB | Verificar persistencia y consulta según el modelo aprobado. | Crear o actualizar datos de prueba mediante las operaciones previstas y leerlos desde la API. | Los datos persisten y se recuperan conforme al esquema acordado. | Propuesta; modelo y colecciones pendientes. | No se localizaron esquemas, scripts o resultados. |
| SQL-01 | MySQL | Verificar persistencia e integridad de datos estructurados. | Ejecutar operaciones definidas en el modelo aprobado y comprobar el resultado persistido. | Los datos cumplen las reglas de integridad aprobadas. | Propuesta; modelo relacional pendiente. | No se localizaron migraciones, scripts o resultados. |
| INT-01 | Ecosistema | Verificar continuidad de cuenta y progreso entre clientes y servicios. | Registrar y consultar el mismo estado desde los clientes integrados según el flujo acordado. | El estado coincide con las reglas aprobadas de sincronización y persistencia. | Pendiente; integración completa reportada como no realizada. | No se localizó evidencia integrada. |
| INT-02 | Ecosistema | Verificar coherencia de puntuaciones y clasificaciones. | Registrar el resultado de prueba y comparar su persistencia y visualización entre componentes integrados. | Los datos mostrados corresponden a las reglas de puntuación y clasificación aprobadas. | Pendiente; reglas y flujo integrado por validar. | No se localizó reporte ni resultado. |
| COMP-01 | Multiplataforma | Verificar compatibilidad en las plataformas y versiones acordadas. | Repetir los casos funcionales seleccionados en cada entorno de la matriz aprobada. | Los casos críticos cumplen los resultados esperados en cada entorno definido. | Área documentada; matriz de plataformas y ejecución pendientes. | No se encontró matriz ni reporte de compatibilidad. |
| UX-01 | PWA, Flutter y juego | Evaluar usabilidad y accesibilidad de tareas priorizadas. | Realizar tareas acordadas con participantes y aplicar criterios de accesibilidad definidos antes de la sesión. | Los resultados se comparan con criterios y tareas previamente aprobados. | Área documentada en UX; no hay resultados de usuarios. | No se localizaron protocolos ni informes de sesiones. |
| SEC-01 | Backend y ecosistema | Revisar seguridad según alcance y requisitos aprobados. | Ejecutar una evaluación autorizada sobre la versión y los componentes definidos; registrar hallazgos. | Los hallazgos se documentan y se resuelven o aceptan mediante decisión registrada. | Presupuestada como posibilidad; ejecución no acreditada. | No se localizó informe de seguridad. |
| PERF-01 | Componentes integrados | Verificar rendimiento frente a umbrales acordados. | Ejecutar escenarios de carga o rendimiento definidos sobre una configuración identificada. | Las mediciones cumplen los umbrales aprobados antes de la prueba. | Área pendiente; no hay umbrales ni resultados. | No se localizaron scripts, mediciones ni reportes. |

## 7. Estado de ejecución de las pruebas

| Clasificación | Estado encontrado |
|---|---|
| Prueba propuesta | Los casos de la sección 6 son propuestas de verificación futura. |
| Prueba documentada | El GDD, UX, arquitectura, presupuesto y planificación mencionan áreas o necesidades de prueba. Esto documenta intención, no una ejecución. |
| Prueba ejecutada con evidencia | No se localizaron resultados que permitan clasificar una prueba como ejecutada con evidencia en el repositorio actual. |
| Prueba pendiente | Los casos requieren especificaciones, builds, entornos, datos y registros de ejecución según cada componente. |

## 8. Evidencias disponibles

La inspección de los archivos del repositorio actual encontró documentación y recursos de diseño, pero no evidencias de ejecución de pruebas.

| Recurso | Qué respalda | Qué no demuestra |
|---|---|---|
| [GDD](../videojuego/gdd.md) | Mecánicas, niveles, plataformas y áreas de prueba previstas. | Que las mecánicas, niveles o pruebas funcionen o hayan sido aceptados. |
| [UX y navegación](../producto/ux-y-navegacion.md) | Catálogo de sketches históricos, flujos propuestos y estados por definir. | Que existan pantallas funcionales, pruebas de usabilidad o resultados con usuarios. |
| [Arquitectura](../arquitectura/arquitectura.md) | Relaciones y servicios previstos, además de decisiones técnicas pendientes. | Que los servicios estén conectados, desplegados o probados. |
| [Documento general](../proyecto.md) y [README](../../README.md) | Estado parcial reportado para los componentes. | Evidencia directa de una build, ejecución o integración. |
| [Modelo de negocio](../negocio/canvas.md) | Supuestos comerciales y segmentos propuestos. | Validación de mercado, publicación o evaluación de usuarios. |
| [Presupuesto](../gestion/presupuesto.md) | Partidas estimadas para pruebas de usuarios, accesibilidad y seguridad externa. | Que esos servicios se contrataran o que las pruebas se realizaran. |
| [Planificación](../gestion/planificacion-y-cronograma.md) y [cronograma gráfico](../recursos/diagramas/Cronograma%20del%20Proyecto.jpg) | Actividades planeadas y referencias temporales sin línea base aprobada. | Avance, cumplimiento de fechas, pruebas completadas o aceptación de entregables. |
| Diagramas y referencias visuales | Diseño, organización y conceptos del proyecto. | Resultados de prueba o validación funcional. |

En la rama inspeccionada no se localizaron proyectos ejecutables, archivos de dependencias, scripts de pruebas, configuraciones de test, builds, logs, reportes de defectos ni informes de resultados. La presencia de áreas de prueba en el GDD o de una partida presupuestaria para servicios de seguridad no sustituye esas evidencias.

## 9. Incidencias y riesgos conocidos

No se encontró un registro de incidencias, por lo que no se atribuyen defectos específicos como reproducidos, abiertos o resueltos. Los siguientes elementos son riesgos y vacíos documentados:

- El alcance de tres niveles para el MVP no está seleccionado frente a los cinco macro niveles del GDD.
- Los controles, el HUD, reglas de puntuación, criterios de progresión y requisitos de hardware necesitan especificación.
- La arquitectura no define contratos completos de API, esquemas de base de datos, ciclo de vida de JWT ni reglas de sincronización y resolución de conflictos.
- Flutter no tiene sistema operativo objetivo confirmado; la compatibilidad no puede cerrarse sin una matriz de plataformas.
- Los estados de carga, error, vacío, conectividad y sincronización de PWA/Flutter requieren definición.
- El diagrama de arquitectura histórico incluye Node.js, Keycloak y Redis; no debe usarse como configuración actual. El presupuesto incluye Redis/caché como partida provisional que requiere decisión arquitectónica.
- El estado parcial de los prototipos es reportado, pero no se dispone en el repositorio actual de builds o registros que permitan revalidarlo.
- No se reportan pruebas de seguridad, accesibilidad, rendimiento, integración o aceptación con resultados verificables.

## 10. Criterios de aceptación

Los siguientes criterios son una propuesta para aprobar una versión de prueba; no constan como política aprobada del proyecto:

1. La versión, build y entorno de prueba están identificados, incluidas las plataformas, servicios y datos usados.
2. Cada caso está vinculado a un requisito acordado, cuenta con precondiciones, procedimiento reproducible y resultado esperado inequívoco.
3. El resultado real se registra como aprobado, fallido, bloqueado o no ejecutado; los casos no ejecutados no se cuentan como aprobados.
4. Se conserva evidencia suficiente para relacionar el resultado con la versión probada, sin tratar un diagrama o una pantalla de diseño como evidencia funcional.
5. Las pruebas de integración comparan el comportamiento con los contratos, modelos de datos y reglas de sincronización aprobados.
6. La matriz de compatibilidad, los umbrales de rendimiento y los criterios de accesibilidad se acuerdan antes de ejecutar esas pruebas; este documento no inventa valores numéricos.
7. Las incidencias y excepciones se registran con su estado y decisión. La aceptación final requiere una autoridad responsable por definir y evidencia de los criterios acordados.

## 11. Pruebas pendientes

- Obtener builds o entornos de prueba identificables para cada componente.
- Cerrar requisitos funcionales y criterios para controles, progresión, puntuaciones, pantallas, perfiles y sincronización.
- Confirmar qué tres niveles se incluyen en el MVP y cómo se relacionan con la estructura de cinco macro niveles.
- Definir contratos de API, permisos, flujos JWT y manejo de errores antes de preparar pruebas de backend e integración.
- Aprobar esquemas y datos de prueba para MongoDB y MySQL.
- Confirmar sistemas operativos, navegadores, dispositivos y versiones que integrarán la matriz de compatibilidad.
- Definir estados sin conexión y sincronización para PWA y Flutter.
- Acordar umbrales de rendimiento, criterios de accesibilidad y alcance de evaluación de seguridad.
- Preparar casos, entornos, datos, registro de incidencias y evidencias de ejecución.
- Ejecutar pruebas de aceptación y registrar resultados antes de afirmar que un producto está listo para publicación.

## 12. Limitaciones de la validación

- La inspección se limitó al contenido disponible en el repositorio actual y a las fuentes documentales indicadas; no se accedió a proyectos Unity, PWA, Flutter o backend ejecutables.
- Los estados parciales se reproducen como reportes documentales y no se presentan como revalidación técnica.
- No se ejecutaron scripts de pruebas porque no se localizaron scripts o proyectos de test en el repositorio actual.
- No se encontraron registros de ejecución, capturas de pruebas, builds, reportes de cobertura, logs ni resultados de aceptación.
- Los casos y criterios de este documento no sustituyen requisitos funcionales, de seguridad o rendimiento aprobados.

## 13. Conclusiones

La documentación disponible identifica áreas de calidad que deben verificarse, pero el repositorio revisado no contiene evidencia de pruebas ejecutadas con resultados comprobables. Los sketches, diagramas, prototipos reportados y partidas presupuestarias respaldan el diseño o la planificación, no la validación funcional.

Antes de declarar cualquier componente probado o listo para producción se requieren versiones ejecutables identificadas, criterios de aceptación acordados, ejecución reproducible y evidencias vinculadas a los resultados. La integración completa entre plataformas y las pruebas correspondientes permanecen pendientes.
