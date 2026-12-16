# Planificación y cronograma — Cowsmo: Space Rescue

> Estado: síntesis de planificación. El periodo oficial de ejecución documentado es de cuatro meses, septiembre–diciembre; no se confirmó el año ni fechas exactas. Esto no confirma que las actividades se hayan ejecutado ni que exista una línea base diaria aprobada.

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
| Persistencia | MongoDB Atlas para documentos del ecosistema y MySQL para catalogos/temporadas segun consultas observadas. | Acceso configurado en codigo, no ejecutado; instalacion nueva mediante inicializador y seed alineados. El dump raiz contiene DROP. Detalles en [bases de datos](../arquitectura/base-de-datos.md). |
| Integración, pruebas y lanzamiento | Cuentas, datos y progreso compartidos; pruebas de los productos y posible publicación. | Integración completa y resultados de pruebas no acreditados; lanzamiento no confirmado. |

El alcance general del videojuego comprende **cinco macro niveles**. La decisión confirmada establece que **tres macro niveles** forman parte del MVP inicial y los otros dos quedan fuera de ese MVP, aunque dentro del alcance general. Falta identificar cuáles tres. No se deben confundir macro niveles con niveles jugables internos o actos narrativos.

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

El periodo oficial de ejecución es de cuatro meses, septiembre–diciembre; el año no está confirmado. La gráfica disponible muestra esos mismos cuatro meses, pero no identifica el año ni una leyenda suficiente para asignar fechas o avance. El presupuesto conserva un horizonte relativo de diez meses. Son referencias de distinta naturaleza y no deben combinarse como una misma duración:

| Fuente | Horizonte o periodo que muestra | Interpretación y límite |
|---|---|---|
| Decisión oficial de ejecución | Cuatro meses: septiembre–diciembre; año no confirmado. | Periodo documentado por decisión del responsable; no acredita ejecución ni fechas exactas. |
| [Cronograma gráfico](../recursos/diagramas/Cronograma%20del%20Proyecto.jpg) | Columnas de septiembre, octubre, noviembre y diciembre. No indica año. | Coincide con la duración/meses oficiales; la cuadrícula no explica las celdas resaltadas y repite tareas. No permite inferir fechas exactas ni avance. |
| Presupuesto actualizado | Diez meses relativos: M1 a M10. | Referencia de dimensionamiento de fases y recursos para desarrollo/lanzamiento; no señala fechas de calendario. No está reconciliada con los cuatro meses oficiales. |
| Canvas profesional histórico | Periodo académico septiembre–diciembre de 2026. | Es una referencia histórica con año expresado en el Canvas; no confirma que el año 2026 sea el año del periodo oficial de ejecución ni que las tareas se completaran. |

El presupuesto organiza su horizonte estimado de diez meses así; sus duraciones, actividades y cifras se conservan como referencia financiera de dimensionamiento y no se convierten en un nuevo periodo oficial de ejecución:

| Fase relativa | Meses de referencia | Actividad planificada |
|---|---|---|
| Descubrimiento y alcance | M1 | Validar alcance, requerimientos, riesgos, arquitectura, backlog y criterios de aceptación. |
| Diseño UX/UI y arquitectura | M2–M3 | Definir flujos, wireframes, prototipos, arquitectura, contratos y ambientes iniciales. |
| Construcción del núcleo | M3–M5 | Desarrollar mecánicas base y estructuras iniciales de los productos y servicios. |
| Desarrollo de funcionalidades | M5–M7 | Completar contenido inicial y funciones priorizadas de usuarios, progreso y datos. |
| Integración multiplataforma | M7–M8 | Integrar Unity, Flutter y React con el backend y probar sincronización y errores. |
| QA, rendimiento y seguridad | M8–M9 | Ejecutar pruebas planificadas, corregir defectos y revisar compatibilidad y rendimiento. |
| Beta, publicación y lanzamiento | M10 | Preparar piloto, aceptación, publicación y monitoreo inicial, sujeto a decisiones y alcance. |

Esta secuencia es una estimación del presupuesto, no evidencia de avance ni autorización para contratar o publicar. No contiene flujo de caja u horizonte de operación anual; las fuentes no explican si los diez meses estiman esfuerzo distribuido en fases más amplias, si incluyen trabajo fuera de la ejecución oficial de cuatro meses o si requieren reprogramación. El responsable debe decidir cómo reconciliar la estimación temporal, sin alterar importes ni duraciones en este documento.

## 7. Hitos y entregables

Los hitos siguientes son referencias de planificación. “Disponible” indica que existe documentación o avance reportado, no que un entregable haya sido aceptado.

| Hito de referencia | Evidencia o entregable esperado | Estado |
|---|---|---|
| Alcance y MVP definidos | Decisión documentada sobre plataformas, funcionalidades y selección de niveles. | Se confirmó el alcance de tres de cinco macro niveles para el MVP; falta registrar cuáles tres y cerrar otros aspectos funcionales. |
| Diseño documentado | GDD, UX, arquitectura y modelo de negocio de referencia. | Documentos disponibles; no se afirma aprobación final de sus decisiones pendientes. |
| Prototipos por producto | Incrementos verificables de Unity, PWA, Flutter, API y persistencia. | Parciales según el estado reportado; no se certifica una versión integrada. |
| Integración entre productos | Evidencia de comunicación y coherencia de cuentas, progreso y datos entre clientes y servicios. | Pendiente; no hay integración completa confirmada. |
| Pruebas y correcciones | Resultados documentados, incidencias y correcciones asociadas a una versión. | Pendiente; no se reportan resultados verificables. |
| Beta o lanzamiento | Build y evidencia de distribución o publicación autorizada. | No confirmado; permanece como actividad planeada en el presupuesto. |

## 8. Dependencias entre actividades

Las dependencias son relaciones de planificación a alto nivel; no describen contratos técnicos ni prueban que las actividades hayan ocurrido.

| Actividad | Requiere o depende de | Estado de la dependencia |
|---|---|---|
| Estimar recursos y calendario | Alcance priorizado, plataformas y selección de los tres macro niveles del MVP definidos. | Pendiente; falta identificar nominalmente los tres macro niveles. |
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
| Selección de macro niveles del MVP | El alcance está fijado en tres de cinco macro niveles; falta elegir sus nombres para cerrar contenido, esfuerzo y entregables. |
| Diferencia entre periodo oficial y horizonte presupuestario | La ejecución está fijada en cuatro meses, septiembre–diciembre; el presupuesto estima diez meses relativos. No existe explicación que reconcilie ambos periodos. |
| Desarrollo parcial de varios componentes | El trabajo de integración depende de completar y especificar los clientes y servicios. |
| Contratos, autenticación y datos no definidos por completo | La integración y sincronización podrían requerir tareas adicionales al dimensionar el alcance. |
| Roles y responsabilidades inconsistentes | No se puede atribuir con certeza la ejecución de cada actividad o hito. |
| Sistemas móviles y decisiones técnicas pendientes | El presupuesto alude a pruebas Android/iOS y a Redis/caché, mientras el destino de Flutter y la selección de Redis no están confirmados en la arquitectura. |
| Pruebas y publicación sin evidencia | No hay base para planificar fechas de aceptación, beta o lanzamiento como compromisos. |
| Operación anual no estimada | El plan de lanzamiento no define por sí mismo la capacidad de mantenimiento y soporte posterior. |

## 13. Limitaciones y decisiones pendientes

- El periodo oficial de ejecución es de cuatro meses, septiembre–diciembre; el año y las fechas exactas no están confirmados, ni se conoce el significado de las celdas resaltadas del gráfico.
- La selección nominal de tres macro niveles del MVP entre los cinco del alcance general está pendiente; no debe confundirse con el recuento de niveles jugables internos o actos narrativos.
- No están cerrados el alcance funcional de PWA y Flutter, las plataformas móviles objetivo ni la integración completa.
- La estimación presupuestaria de diez meses no está reconciliada con el periodo oficial de ejecución de cuatro meses. El responsable debe confirmar qué representa el desfase o autorizar una reprogramación; no se alteran cifras ni duraciones sin esa decisión.
- No se definen responsables, disponibilidad, cadencia de trabajo, criterios de aceptación, herramienta de seguimiento vigente ni autoridad de aprobación.
- No se presentan porcentajes de avance, entregables aceptados, resultados de pruebas, publicaciones ni fechas cumplidas.
- El presupuesto de $350,000 MXN es una estimación de desarrollo y lanzamiento, no un compromiso financiero; la operación anual queda fuera y pendiente de estimación.
- Deben resolverse las discrepancias en roles, el alcance Android/iOS de Flutter y la inclusión presupuestaria de Redis frente a la arquitectura vigente.
