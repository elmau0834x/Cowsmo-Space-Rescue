# Calidad, pruebas y evidencias — Cowsmo: Space Rescue

> Estado: estrategia y casos propuestos con resultados parciales de la auditoría final. Los resultados concretos están en [estado de pruebas](estado-de-pruebas.md); no equivalen a aceptación integral del producto.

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

La documentación no contiene requisitos de aceptación completos. Hay pruebas para Backend, PWA y Flutter; algunos tests del Backend quedaron bloqueados antes de ejecutar por dependencias faltantes, los tests PWA del protocolo pasaron y Flutter no pudo arrancar en el entorno. Consulta [estado de pruebas](estado-de-pruebas.md).

## 3. Alcance de las pruebas

El código fuente disponible se revisó estáticamente; las validaciones ejecutadas y sus límites se registran por plataforma en [estado de pruebas](estado-de-pruebas.md).

| Componente | Alcance que se propone verificar | Estado reportado y límite |
|---|---|---|
| Videojuego Unity | Mecánicas, controles, niveles, progresión, guardado y compatibilidad en plataformas acordadas. | Proyecto fuente disponible; versión compatible de Editor y compilación no disponibles en esta revisión. |
| PWA | Navegación, formularios, perfil, contenidos y offline especificado. | Fuente disponible; 4 tests del protocolo y TypeScript aprobados; Vite build bloqueado. |
| Aplicación Flutter | Flujos y funciones móviles, junto con compatibilidad Android configurada. | Fuente y pruebas disponibles; launcher/análisis/tests no se pudieron validar. |
| Backend FastAPI | Contratos de API, validación, autenticación, manejo de errores y persistencia. | Código y 21 módulos de prueba presentes; importación de tests bloqueada por `PyJWT` ausente. |
| MongoDB | Persistencia y consulta del modelo de datos. | Colecciones e índices declarados en código; conexión/pruebas no verificadas. |
| MySQL | Persistencia e integridad de los datos estructurados asignados. | SQL raíz y scripts backend disponibles; coherencia entre fuentes y pruebas pendientes. |
| Integración | Cuentas, perfiles, puntuaciones y progreso entre clientes, API y almacenes, según las reglas aprobadas. | Clientes presentes; falta prueba end-to-end. Unity no sincroniza partidas. |

El alcance general comprende cinco macro niveles y el MVP inicial incluye tres; la selección nominal de esos tres sigue pendiente. Las pruebas de progresión y cobertura deberán tomar esa selección aprobada como base. La decisión de alcance no acredita que los niveles estén implementados ni probados.

## 4. Estrategia de verificación por componente

### Videojuego Unity

Con la versión Unity declarada instalada, verificar por separado movimiento, interacción, Pistola de Succión, limpieza, Bio-Bloom, Eco-Crafting, progresión, guardado y compatibilidad. El GDD enumera áreas de prueba pendientes, pero no aporta resultados ejecutados ni especificaciones completas de controles, puntuación o inventario.

### PWA

Contrastar cada flujo con una navegación aprobada, no solo con las conexiones propuestas en los sketches. Verificar los formularios, perfiles, contenidos, errores y acceso sin conexión únicamente cuando estén definidos sus requisitos y estados. Los sketches son referencias de interfaz; no prueban comportamiento funcional.

### Aplicación Flutter

Verificar navegación, formularios y funciones acordadas con builds del producto. El proyecto incluye configuración Android; compatibilidad con otros sistemas operativos y dispositivos requiere confirmación y validación.

### Backend FastAPI

El código contiene endpoints y modelos de entrada; véase [API](../arquitectura/api-y-endpoints.md). No hay resultados de pruebas de contrato.

### MongoDB

Las colecciones declaradas se describen en [bases de datos](../arquitectura/base-de-datos.md); falta validar conexiones y persistencia en un entorno de prueba.

### MySQL

El SQL raíz y los scripts del backend contienen esquemas; véase [bases de datos](../arquitectura/base-de-datos.md). No se ejecutaron pruebas de persistencia.

### Integración entre componentes

Cuando los clientes, los contratos de API, la autenticación y la distribución de datos estén definidos, verificar la continuidad de cuentas y perfiles, el guardado y la sincronización del progreso, las puntuaciones y el comportamiento ante errores de conexión. La arquitectura documenta estas capacidades como previstas, no como una integración terminada.

## 5. Tipos de pruebas aplicables

| Tipo | Aplicación prevista | Estado |
|---|---|---|
| Funcionales | Mecánicas, pantallas y flujos descritos para cada producto. | Áreas de prueba mencionadas en GDD/UX; ejecución sin evidencia. |
| Unitarias | Reglas o funciones aislables cuando exista código y una estructura de pruebas. | Backend 21 módulos, PWA 4 tests de protocolo y Flutter una suite; resultados por plataforma en el reporte. |
| Integración | Clientes con API, API con almacenes y servicios entre sí. | Prueba real end-to-end pendiente; los tests WebSocket PWA usan funciones aisladas y Flutter usa servidor local simulado. |
| Persistencia | Escritura y lectura según los modelos MongoDB/MySQL que se aprueben. | Esquemas disponibles con discrepancias entre SQL; pruebas no ejecutadas. |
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
| UNI-03 | Unity | Verificar progreso y conclusión de macro niveles del MVP. | Completar los tres macro niveles que se seleccionen y revisar el progreso guardado según reglas aprobadas. | La secuencia y el progreso corresponden al alcance aprobado del MVP. | Pendiente; falta identificar los tres macro niveles y no hay resultados de ejecución. | No hay selección nominal ni resultados de ejecución. |
| PWA-01 | PWA | Verificar navegación y formularios especificados. | Seguir los flujos aprobados en un build y registrar destinos, validaciones y errores observados. | Los flujos corresponden a la especificación aprobada y muestran estados definidos. | Propuesta; sketches no equivalen a flujos aprobados. | No se localizó build ni reporte de prueba. |
| PWA-02 | PWA | Verificar disponibilidad sin conexión de contenido designado. | Preparar el contenido que se determine como almacenado y repetir el acceso sin conexión. | El contenido definido está disponible y los demás estados siguen la regla offline aprobada. | Propuesta; alcance offline y estados pendientes. | El Service Worker está presente; no se localizó evidencia de ejecución offline. |
| FLT-01 | Flutter | Verificar navegación y funciones definidas para móvil. | Ejecutar los flujos acordados en dispositivos/sistemas operativos objetivo y registrar resultados. | Las funciones cumplen los requisitos para cada plataforma soportada. | Pendiente; sistema operativo y build no confirmados en el repositorio. | No se localizó build ni resultados. |
| API-01 | FastAPI | Verificar solicitudes válidas, inválidas y errores conforme al contrato. | Ejecutar casos definidos contra una versión identificada de la API y registrar solicitudes y respuestas. | Las respuestas corresponden al contrato y los errores se manejan según la especificación. | Propuesta; endpoints implementados, ejecución pendiente. | No se localizaron resultados de ejecución ni reportes. |
| API-02 | FastAPI | Verificar autenticación y autorización previstas. | Ejecutar los casos de acceso permitidos y denegados una vez definidos los flujos JWT y permisos. | El acceso coincide con las reglas aprobadas de identidad y autorización. | Mecanismos básicos presentes; ejecución de pruebas pendiente. | No se localizaron resultados de ejecución. |
| MDB-01 | MongoDB | Verificar persistencia y consulta según el modelo aprobado. | Crear o actualizar datos de prueba mediante las operaciones previstas y leerlos desde la API. | Los datos persisten y se recuperan conforme al esquema acordado. | Modelo parcial observado en código; persistencia sin prueba. | Hay configuración/colecciones en código; no hay resultados de ejecución. |
| SQL-01 | MySQL | Verificar persistencia e integridad de datos estructurados. | Ejecutar operaciones definidas en el modelo aprobado y comprobar el resultado persistido. | Los datos cumplen las reglas de integridad aprobadas. | Esquemas presentes con discrepancias por resolver; persistencia sin prueba. | Hay SQL raíz y scripts backend; no hay resultados de ejecución. |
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

En la rama inspeccionada hay fuentes de backend y PWA, pruebas backend, manifests y SQL. No se localizaron builds, logs, reportes de defectos ni informes de resultados de pruebas. La presencia de código y de casos propuestos no demuestra su ejecución.

## 9. Incidencias y riesgos conocidos

No se encontró un registro de incidencias, por lo que no se atribuyen defectos específicos como reproducidos, abiertos o resueltos. Los siguientes elementos son riesgos y vacíos documentados:

- La decisión fija tres de los cinco macro niveles generales para el MVP; falta la selección nominal. No hay evidencia de implementación del MVP completo.
- Los controles, el HUD, reglas de puntuación, criterios de progresión y requisitos de hardware necesitan especificación.
La API y los esquemas tienen documentación técnica basada en las fuentes; faltan validar la totalidad de contratos de salida, la concordancia del SQL y reglas de sincronización.
- Flutter no tiene sistema operativo objetivo confirmado; la compatibilidad no puede cerrarse sin una matriz de plataformas.
- Los estados de carga, error, vacío, conectividad y sincronización de PWA/Flutter requieren definición.
El JPG histórico incluye Node.js, Keycloak y Redis; no es la arquitectura actual. El diagrama editable vigente refleja los estados reportados, pero no es evidencia de ejecución.
El estado de ejecución no se revalidó: no se dispone de builds o registros que acrediten comportamiento en runtime.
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
- Registrar cuáles tres de los cinco macro niveles generales corresponden al MVP inicial y vincular las pruebas a esa selección.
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
