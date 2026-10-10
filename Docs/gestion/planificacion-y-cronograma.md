# Planificación y cronograma — Cowsmo: Space Rescue

> Estado: síntesis de referencias de planificación. No constituye una línea base aprobada ni confirma fechas, responsables, avance porcentual o aceptación de entregables.

## 1. Introducción

Este documento consolida la planificación disponible para Cowsmo: Space Rescue y contrasta el cronograma gráfico con el alcance, el estado reportado y el horizonte referencial del presupuesto actualizado. Separa el trabajo planeado del avance parcial reportado y de las actividades cuya ejecución no está acreditada.

### Fuentes consultadas

- [README](../../README.md).
- [Documento general del proyecto](../proyecto.md).
- [Modelo de negocio](../negocio/canvas.md).
- [Presupuesto y estimación de diez meses](./presupuesto.md).
- [GDD](../videojuego/gdd.md).
- [Arquitectura](../arquitectura/arquitectura.md).
- [UX y navegación](../producto/ux-y-navegacion.md).
- [Cronograma gráfico](../recursos/diagramas/Cronograma%20del%20Proyecto.jpg).
- Material histórico revisado: `Practica_04/README.md` y `Practica_05/imagenes/README.md`, en el repositorio de referencia.

## 2. Objetivo de la planificación

Ordenar las actividades necesarias para definir, desarrollar, integrar, probar y preparar el lanzamiento del ecosistema, de manera que su alcance, dependencias, estado y riesgos puedan revisarse antes de asumir compromisos de tiempo o costo.

Las fuentes actuales sirven como referencias de trabajo, pero no definen una línea base con fechas de inicio, fechas de entrega, responsables por actividad, criterios de aceptación ni capacidad confirmada del equipo.

## 3. Alcance del proyecto

La planificación abarca los componentes contemplados en la documentación:

| Componente | Alcance de diseño | Estado reportado |
|---|---|---|
| Videojuego Unity | Aventura 2.5D para Windows/PC y Android. | Prototipo jugable parcial de un nivel. |
| PWA | Producto web complementario, con funciones como perfil, progreso y contenido por especificar. | Navegación, perfil y algunas funciones parciales. |
| Aplicación Flutter | Producto móvil complementario; sistemas operativos objetivo por confirmar. | Desarrollo inicial y pantallas parciales. |
| Backend y API | Servicios compartidos previstos con Python/FastAPI. | Prototipo FastAPI funcional reportado; no acredita integración completa. |
| Persistencia | MongoDB y MySQL según las responsabilidades previstas en la arquitectura. | Implementación parcial reportada; modelo y distribución por validar. |
| Integración, pruebas y lanzamiento | Cuentas, datos y progreso compartidos; pruebas de los productos y posible publicación. | Integración completa y resultados de pruebas no acreditados; lanzamiento no confirmado. |

El GDD describe **cinco macro niveles** como estructura narrativa completa. El Canvas y el cronograma mencionan **tres niveles** para integrar en el MVP. La selección de esos tres niveles y su relación con los cinco queda pendiente; no se asume que todos se integrarán ni que los conteos sean necesariamente contradictorios.

## 4. Enfoque de trabajo y organización

La documentación disponible agrupa el trabajo por definición del alcance, diseño, desarrollo de productos, integración y validación. El documento general menciona Jira y SCRUM como referencias de organización; el README vigente también los menciona como herramientas o referencias, pero no describe su uso operativo. Ninguna fuente establece una cadencia de sprints, duración de iteraciones, criterios de salida ni un mecanismo vigente de seguimiento. Por ello, esas referencias no acreditan un proceso Scrum activo.

Una versión anterior del README principal consignaba los roles de Product Owner, Scrum Master y Developer para integrantes del equipo. La planificación y las referencias históricas añaden otras asignaciones. Como las fuentes difieren y el documento general pide confirmar responsabilidades, esas etiquetas no se convierten aquí en asignaciones vigentes por tarea.

## 5. Etapas del proyecto

Las etapas siguientes reúnen la secuencia del presupuesto actualizado y el alcance de los documentos. Las duraciones M1–M10 son meses relativos de una referencia presupuestaria pendiente de revalidación; no tienen fecha de inicio confirmada.

| Etapa | Trabajo previsto | Estado según las fuentes |
|---|---|---|
| Definición y alcance | Revisar objetivos, requisitos, riesgos, alcance del MVP y criterios de aceptación. | Documentos de proyecto disponibles; no consta aprobación formal del alcance ni selección de niveles. |
| Diseño de UX y arquitectura | Definir flujos, pantallas, arquitectura, contratos de servicios y distribución de datos. | GDD, UX y arquitectura están documentados como referencias; no se acredita cierre de especificaciones ni validación integral. |
| Desarrollo del núcleo | Implementar mecánicas base del videojuego y estructuras iniciales de API, PWA y Flutter. | Avance parcial reportado por componente; no se confirma cobertura de todos los productos. |
| Desarrollo de funcionalidades | Completar contenido priorizado, perfiles, progreso y servicios según alcance definido. | Pendiente de priorización; varias capacidades están documentadas como diseño, no como implementación verificada. |
| Integración multiplataforma | Conectar clientes, API, almacenamiento, cuentas y sincronización. | Integración completa pendiente. |
| Calidad y preparación | Ejecutar pruebas funcionales, regresión, compatibilidad, rendimiento y seguridad; corregir incidencias. | Planeado; no se aportan resultados de pruebas ejecutadas. |
| Beta, publicación y lanzamiento | Preparar una versión de evaluación, publicación, documentación y transferencia según alcance aprobado. | Planeado en el presupuesto; no se confirman beta, publicación ni lanzamiento. |

## 6. Cronograma general

Hay dos referencias temporales distintas que no deben combinarse como si fueran un calendario vigente:

| Fuente | Horizonte o periodo que muestra | Interpretación y límite |
|---|---|---|
| [Cronograma gráfico](../recursos/diagramas/Cronograma%20del%20Proyecto.jpg) | Columnas de septiembre, octubre, noviembre y diciembre. No indica año. | La cuadrícula no incluye leyenda que explique el significado de las celdas resaltadas. Además, repite tareas de diseño y configuración. No permite inferir fechas exactas, duración contractual ni ejecución. |
| Presupuesto actualizado | Diez meses relativos: M1 a M10. | Es un horizonte referencial pendiente de revalidación; no señala fecha de inicio ni compromiso de terminación. |
| Canvas profesional histórico | Periodo académico septiembre–diciembre de 2026. | Corresponde al contexto de esa propuesta histórica; no demuestra que las tareas se completaran ni establece un plan futuro. |

El presupuesto organiza su horizonte de diez meses así:

| Fase relativa | Meses de referencia | Actividad planificada |
|---|---|---|
| Descubrimiento y alcance | M1 | Validar alcance, requerimientos, riesgos, arquitectura, backlog y criterios de aceptación. |
| Diseño UX/UI y arquitectura | M2–M3 | Definir flujos, wireframes, prototipos, arquitectura, contratos y ambientes iniciales. |
| Construcción del núcleo | M3–M5 | Desarrollar mecánicas base y estructuras iniciales de los productos y servicios. |
| Desarrollo de funcionalidades | M5–M7 | Completar contenido inicial y funciones priorizadas de usuarios, progreso y datos. |
| Integración multiplataforma | M7–M8 | Integrar Unity, Flutter y React con el backend y probar sincronización y errores. |
| QA, rendimiento y seguridad | M8–M9 | Ejecutar pruebas planificadas, corregir defectos y revisar compatibilidad y rendimiento. |
| Beta, publicación y lanzamiento | M10 | Preparar piloto, aceptación, publicación y monitoreo inicial, sujeto a decisiones y alcance. |

Esta secuencia es una estimación del presupuesto, no evidencia de avance ni autorización para contratar o publicar. No se asignan fechas de calendario ni porcentajes de progreso.

## 7. Hitos y entregables

Los hitos siguientes son referencias de planificación. “Disponible” indica que existe documentación o avance reportado, no que un entregable haya sido aceptado.

| Hito de referencia | Evidencia o entregable esperado | Estado |
|---|---|---|
| Alcance y MVP definidos | Decisión documentada sobre plataformas, funcionalidades y selección de niveles. | Pendiente; la relación entre cinco macro niveles y tres para el MVP no está resuelta. |
| Diseño documentado | GDD, UX, arquitectura y modelo de negocio de referencia. | Documentos disponibles; no se afirma aprobación final de sus decisiones pendientes. |
| Prototipos por producto | Incrementos verificables de Unity, PWA, Flutter, API y persistencia. | Parciales según el estado reportado; no se certifica una versión integrada. |
| Integración entre productos | Evidencia de comunicación y coherencia de cuentas, progreso y datos entre clientes y servicios. | Pendiente; no hay integración completa confirmada. |
| Pruebas y correcciones | Resultados documentados, incidencias y correcciones asociadas a una versión. | Pendiente; no se reportan resultados verificables. |
| Beta o lanzamiento | Build y evidencia de distribución o publicación autorizada. | No confirmado; permanece como actividad planeada en el presupuesto. |

## 8. Dependencias entre actividades

Las dependencias son relaciones de planificación a alto nivel; no describen contratos técnicos ni prueban que las actividades hayan ocurrido.

| Actividad | Requiere o depende de | Estado de la dependencia |
|---|---|---|
| Estimar recursos y calendario | Alcance priorizado, plataformas y MVP definidos. | Pendiente; el alcance de tres niveles no está precisado. |
| Construir productos | Requisitos y diseños suficientemente definidos para cada componente. | Los documentos de diseño existen, pero varias funciones y decisiones siguen pendientes. |
| Integrar clientes con servicios | Componentes implementados, contratos de API y distribución de datos definidos. | Pendiente; contratos y modelo de datos no están especificados completamente. |
| Sincronizar progreso y cuentas | Persistencia local/remota, autenticación y reglas de conflicto definidas. | Pendiente según la arquitectura. |
| Ejecutar pruebas de sistema | Incrementos integrados y criterios de aceptación aprobados. | No hay evidencia de integración completa ni resultados. |
| Preparar beta o lanzamiento | Versión candidata, pruebas, requisitos de plataforma y costos posteriores revisados. | Pendiente; canales y publicación no están confirmados. |

## 9. Responsabilidades y participación del equipo

Las siguientes asignaciones aparecen en las fuentes y se presentan solo para señalar su procedencia. No constituyen una matriz vigente de responsables por etapa o entregable.

| Integrante | Versión anterior del README principal | Planificación histórica de roles | Estado para esta planificación |
|---|---|---|---|
| Mauricio Rosales Gabriel | Product Owner y Developer. | Líder de proyecto / programador principal. | Asignación por actividad y disponibilidad por confirmar. |
| Carlos Daniel García Pluma | Scrum Master y Developer. | Diseño de niveles 2.5D / arte y assets. | Las funciones entre fuentes difieren; requieren confirmación. |
| Brisa Nallely García Gregorio | Developer. | QA, pruebas, documentación y Jira. | Las funciones entre fuentes difieren; requieren confirmación. |

Los roles del README corresponden a una versión anterior del README principal, previa a su consolidación como índice maestro. La planificación histórica corresponde a `Practica_05/imagenes/README.md` del repositorio anterior. Ninguna de estas fuentes especifica fechas, capacidad, dedicaciones ni responsables para las etapas actuales. El presupuesto, por su parte, enumera perfiles profesionales estimados, no personas contratadas ni asignaciones al equipo existente.

## 10. Seguimiento y control del avance

Las fuentes no proporcionan un tablero vigente, reportes periódicos, métricas de avance, criterios de aceptación por etapa ni evidencia de revisiones de hitos. El cronograma gráfico tampoco tiene una leyenda de estados.

Como criterio propuesto para futuras actualizaciones —no como proceso ya adoptado—, cada actividad debería registrar responsable confirmado, estado respaldado por evidencia, fecha de actualización, dependencia y cambio de alcance o costo asociado. Un hito solo debería marcarse completado cuando exista evidencia del entregable y su aceptación por la autoridad que se defina.

## 11. Gestión de cambios

No se encontró un procedimiento aprobado para gestionar cambios de alcance, fechas, presupuesto o prioridades. Como control pendiente de acordar, los cambios que afecten el MVP, los niveles, las plataformas o la integración deberían documentar su justificación e impacto en recursos, dependencias y calendario antes de actualizar la línea de trabajo. Este criterio es una recomendación, no una política vigente.

## 12. Riesgos de planificación

| Riesgo | Posible efecto en el plan |
|---|---|
| Diferencia entre cinco macro niveles y tres niveles para el MVP | Impide cerrar contenido, esfuerzo y entregables del videojuego hasta seleccionar el alcance inicial. |
| Referencias temporales incompatibles | El gráfico muestra cuatro meses sin año; el presupuesto usa diez meses relativos. No existe una línea base común. |
| Desarrollo parcial de varios componentes | El trabajo de integración depende de completar y especificar los clientes y servicios. |
| Contratos, autenticación y datos no definidos por completo | La integración y sincronización podrían requerir tareas adicionales al dimensionar el alcance. |
| Roles y responsabilidades inconsistentes | No se puede atribuir con certeza la ejecución de cada actividad o hito. |
| Sistemas móviles y decisiones técnicas pendientes | El presupuesto alude a pruebas Android/iOS y a Redis/caché, mientras el destino de Flutter y la selección de Redis no están confirmados en la arquitectura. |
| Pruebas y publicación sin evidencia | No hay base para planificar fechas de aceptación, beta o lanzamiento como compromisos. |
| Operación anual no estimada | El plan de lanzamiento no define por sí mismo la capacidad de mantenimiento y soporte posterior. |

## 13. Limitaciones y decisiones pendientes

- No hay fechas de inicio o término aprobadas, ni se puede reconciliar el gráfico de septiembre–diciembre con la referencia de diez meses sin una nueva línea base.
- No se confirma el año del cronograma gráfico ni el significado de sus celdas resaltadas.
- La selección de los tres niveles del MVP, frente a los cinco macro niveles narrativos, está pendiente.
- No están cerrados el alcance funcional de PWA y Flutter, las plataformas móviles objetivo ni la integración completa.
- La secuencia de diez meses del presupuesto es una referencia, no un compromiso; el alcance que cubriría debe validarse.
- No se definen responsables, disponibilidad, cadencia de trabajo, criterios de aceptación, herramienta de seguimiento vigente ni autoridad de aprobación.
- No se presentan porcentajes de avance, entregables aceptados, resultados de pruebas, publicaciones ni fechas cumplidas.
- El presupuesto de $350,000 MXN es una estimación de desarrollo y lanzamiento, no un compromiso financiero; la operación anual queda fuera y pendiente de estimación.
- Deben resolverse las discrepancias en roles, el alcance Android/iOS de Flutter y la inclusión presupuestaria de Redis frente a la arquitectura vigente.
