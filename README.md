<div align="center">

<img src="Docs/recursos/identidad/Logo%20sin%20fondo.png" alt="Orbital Create" width="100" align="left">
<img src="Docs/recursos/identidad/GameLogo.png" alt="Cowsmo: Space Rescue" width="300" align="right">

<br><br>

# Cowsmo: Space Rescue

### Aventura espacial · rescate · restauración ambiental

**ORBITAL CREATE · VIDEOJUEGO 2.5D Y ECOSISTEMA DIGITAL**

<br><br>

[Índice](#indice) · [Diseño del juego](Docs/videojuego/gdd.md) · [Arquitectura](Docs/arquitectura/arquitectura.md) · [Documentación](Docs/README.md)

</div>

<div align="center">

<img src="Docs/recursos/identidad/Portada%20del%20juego.jpeg" alt="Moo-Ry en el universo artesanal de Cowsmo: Space Rescue" width="480">

*Concepto visual de Moo-Ry y los entornos de cartón. Es una referencia artística, no una captura de una versión ejecutable.*

</div>

> Cowsmo se encuentra en desarrollo. Las funciones, tecnologías y conexiones descritas distinguen entre diseño, avance reportado y validación pendiente; su documentación no acredita por sí sola una implementación terminada.

<a id="indice"></a>

## Índice

1. [Identidad del proyecto](#1-identidad-del-proyecto)
2. [Descripción general](#2-descripción-general)
3. [Problemática](#3-problemática)
4. [Justificación](#4-justificación)
5. [Objetivos](#5-objetivos)
6. [Público objetivo](#6-público-objetivo)
7. [Propuesta de valor](#7-propuesta-de-valor)
8. [Solución propuesta y funcionamiento](#8-solución-propuesta-y-funcionamiento)
9. [Alcance de la primera versión](#9-alcance-de-la-primera-versión)
10. [Arquitectura del sistema](#10-arquitectura-del-sistema)
11. [Gestión y planificación](#11-gestión-y-planificación-del-proyecto)
12. [Tecnologías](#12-tecnologías-y-herramientas)
13. [Roles de usuario](#13-roles-de-usuario)
14. [Productos y diseño de interfaces](#14-productos-y-diseño-de-interfaces)
15. [Business Model Canvas](#15-business-model-canvas)
16. [Evaluación del proyecto](#16-evaluación-del-proyecto)
17. [Relación con los ODS](#17-relación-con-los-ods)
18. [Estado y próximos pasos](#18-estado-del-proyecto-y-próximos-pasos)
19. [Integrantes del equipo](#19-integrantes-del-equipo)

---

## 1. Identidad del proyecto

Cowsmo: Space Rescue combina una aventura espacial con una dirección visual artesanal. La documentación describe materiales con apariencia de cartón corrugado y papel kraft, escenarios construidos en capas, una ambientación espacial y el contraste entre zonas contaminadas y restauradas.

### Marcas del proyecto

<div align="center">

| Estudio | Videojuego |
|:---:|:---:|
| <img src="Docs/recursos/identidad/Logo%20sin%20fondo.png" alt="Logotipo de Orbital Create" height="145"> | <img src="Docs/recursos/identidad/GameLogo.png" alt="Logotipo de Cowsmo: Space Rescue" height="110"> |
| Orbital Create | Cowsmo: Space Rescue |

</div>

### Lenguaje visual

El papel, las texturas de cartón y la composición en capas son referencias conceptuales. Las paletas existentes orientan escenarios y materiales, pero no constituyen tokens aprobados ni una guía final de arte. El [catálogo de recursos visuales](Docs/recursos/catalogo-de-recursos.md) registra su alcance y limitaciones.

[Volver al índice](#indice)

---

## 2. Descripción general

**Cowsmo: Space Rescue** propone una aventura de plataformas 2.5D protagonizada por Moo-Ry. En el universo narrativo, el personaje explora zonas afectadas por la contaminación, recupera materiales y busca rescatar a sus amigos. La recuperación ambiental forma parte de la progresión y se representa mediante cambios visibles en el entorno.

El videojuego es el producto central de un ecosistema que contempla una PWA y una aplicación móvil Flutter con contenido y funciones complementarias. La integración total de estos productos está pendiente.

La historia, personajes, niveles y mecánicas se desarrollan en el [Game Design Document](Docs/videojuego/gdd.md). El [documento general](Docs/proyecto.md) consolida el contexto, alcance y estado reportado.

[Volver al índice](#indice)

---

## 3. Problemática

La propuesta toma como motivación la contaminación, la acumulación de residuos y la degradación de los ecosistemas. Cowsmo busca representar estos temas dentro de una aventura, mediante recolección, reutilización de materiales y recuperación de los entornos de juego.

La relación entre esas mecánicas y los temas ambientales es una intención de diseño. Las fuentes consultadas no aportan estudios de público, evaluaciones de aprendizaje ni mediciones de impacto ambiental directo. Por ello, no se presenta como una solución ambiental comprobada.

[Volver al índice](#indice)

---

## 4. Justificación

La propuesta combina tres razones documentadas:

- **Experiencia interactiva:** las acciones del jugador y los cambios del escenario buscan hacer visible la progresión del rescate.
- **Contenido ambiental:** la narrativa incorpora recolección, reutilización y conservación como temas del juego.
- **Exploración multiplataforma:** el proyecto contempla un videojuego y productos web y móviles con servicios compartidos.

Estas razones expresan el propósito del proyecto. La utilidad educativa, la aceptación del público y la viabilidad de la integración técnica requieren evaluación; no se reportan resultados que las confirmen.

[Volver al índice](#indice)

---

## 5. Objetivos

### Objetivo general

Desarrollar un ecosistema multiplataforma compuesto por un videojuego 2.5D, una aplicación móvil y una PWA que combine entretenimiento interactivo con recursos educativos sobre reciclaje, economía circular y conservación ambiental.

### Objetivos específicos

1. Diseñar una aventura 2.5D con exploración, recolección de residuos y recuperación de entornos.
2. Crear una aplicación móvil complementaria para perfiles, estadísticas, progreso y contenido educativo.
3. Crear una PWA para información del ecosistema, clasificaciones y recursos educativos.
4. Definir servicios compartidos de autenticación y cuentas mediante una API.
5. Diseñar el guardado y la sincronización del progreso entre productos.
6. Definir reglas de puntuación y clasificación sujetas a implementación y validación.
7. Validar funcionamiento, integración y usabilidad mediante pruebas documentadas.

Son objetivos de proyecto, no entregables terminados. El detalle se encuentra en [Docs/proyecto.md](Docs/proyecto.md).

[Volver al índice](#indice)

---

## 6. Público objetivo

Las fuentes no coinciden en una segmentación definitiva y no se encontraron estudios de mercado que validen edades, demanda o disposición de compra.

| Grupo contemplado | Fuente y descripción | Estado |
|---|---|---|
| Jugadores casuales de 8 a 25 años | Público descrito en el GDD para PC o dispositivos móviles. | Referencia de diseño, no validada mediante investigación. |
| Jugadores de 8 a 17 años y jóvenes de 18 a 25 | Segmentación propuesta por el Canvas profesional. | Hipótesis pendiente de validar. |
| Docentes y estudiantes | Mencionados como posibles participantes de evaluación o usuarios del juego como recurso complementario. | No se definen como clientes o aliados confirmados. |
| Compradores adultos | El Canvas contempla adultos, madres, padres o tutores como posibles compradores. | Disposición de compra no evaluada. |

Debe acordarse el público prioritario y distinguir jugadores, compradores, usuarios de la PWA/Flutter y participantes de pruebas. Consulta [público y alcance](Docs/proyecto.md) y [segmentos del Canvas](Docs/negocio/canvas.md).

[Volver al índice](#indice)

---

## 7. Propuesta de valor

La propuesta vincula una aventura de rescate con acciones de recolección y reutilización de materiales. Moo-Ry explora entornos contaminados; la limpieza y Bio-Bloom representan visualmente su recuperación; Eco-Crafting usa materiales para construir la nave Cowsmo-1.

| Para | Valor propuesto |
|---|---|
| Jugadores | Aventura 2.5D con exploración, objetivos y cambios visibles del entorno. |
| Personas interesadas en temas ambientales | Una representación interactiva de recolección, reciclaje y conservación dentro de la ficción. |
| Usuarios del ecosistema digital | Contenido complementario y funciones de perfil o progreso contempladas para PWA y Flutter. |

Esta propuesta no constituye evidencia de aprendizaje, impacto ecológico, preferencia de usuarios ni diferenciación comercial validada. Sus supuestos están descritos en el [Canvas](Docs/negocio/canvas.md).

[Volver al índice](#indice)

---

## 8. Solución propuesta y funcionamiento

El ecosistema contempla tres productos cliente y servicios compartidos. El alcance funcional de PWA y Flutter continúa pendiente de especificación completa.

### Videojuego Unity

El GDD describe exploración 2.5D, movimiento, salto e interacción con el entorno. La Pistola de Succión se plantea para recuperar residuos; Bio-Bloom representa la restauración y Eco-Crafting reutiliza materiales para construir Cowsmo-1. Las mecánicas son diseño documentado; el prototipo jugable parcial de un nivel es un estado reportado, no una validación del juego completo.

### PWA y aplicación Flutter

Se contemplan perfiles, estadísticas, progreso, clasificaciones y contenido educativo complementario. Los sketches históricos muestran pantallas como inicio, perfil, logros, Wiki-Cowsmo, configuración y sincronización. No todas las funciones o conexiones tienen especificación aprobada ni se consideran implementadas por aparecer en un sketch.

### Backend y datos

La arquitectura prevé una API Python/FastAPI para servicios compartidos, MongoDB para datos de API, contenido y clasificaciones, y MySQL para información estructurada del videojuego. JWT se contempla para autenticación. Los contratos, modelos, reglas de sincronización y la integración entre todos los productos están pendientes.

| Flujo previsto | Descripción | Estado |
|---|---|---|
| Juego ↔ servicios | Consultar o guardar cuentas, puntuaciones y progreso según contratos por definir. | Integración completa pendiente. |
| PWA/Flutter ↔ API | Acceder a funciones complementarias y datos compartidos. | Avances parciales reportados; integración no acreditada. |
| API ↔ bases de datos | Distribuir datos entre MongoDB y MySQL conforme a un modelo pendiente de validar. | Implementación parcial reportada. |

[Volver al índice](#indice)

---

## 9. Alcance de la primera versión

El alcance definitivo del MVP todavía no está aprobado. El Canvas y el cronograma mencionan tres niveles; el GDD desarrolla cinco macro niveles narrativos. Las fuentes no identifican cuáles tres integrarían el MVP ni cómo se tratarían los demás.

| Área | Alcance contemplado | Límite actual |
|---|---|---|
| Videojuego | Aventura 2.5D para PC/Windows y Android; exploración, recolección y restauración. | Prototipo parcial de un nivel reportado; selección de niveles del MVP pendiente. |
| PWA | Información y funciones complementarias como perfil, progreso y contenido educativo. | Funciones y prioridades por especificar. |
| Flutter | Experiencia móvil complementaria. | Sistema operativo objetivo y funciones prioritarias por confirmar. |
| Servicios | API, cuentas, persistencia y sincronización entre productos. | Integración completa pendiente. |
| Calidad | Pruebas funcionales, de integración y usabilidad previstas. | No se localizaron resultados ejecutados con evidencia. |

No se presenta esta tabla como una lista de entregables aprobados. Consulta [alcance del proyecto](Docs/proyecto.md) y [decisiones del MVP](Docs/gestion/planificacion-y-cronograma.md).

[Volver al índice](#indice)

---

## 10. Arquitectura del sistema

La arquitectura lógica conecta Unity, React/PWA y Flutter con una API FastAPI. MongoDB y MySQL aparecen como almacenes con responsabilidades previstas distintas. La autenticación JWT y el despliegue también forman parte del diseño documentado, no de una integración confirmada.

### Componentes y relaciones

| Capa | Componentes | Relación documentada |
|---|---|---|
| Clientes | Videojuego Unity, PWA React y aplicación Flutter. | Se contempla que consuman servicios compartidos mediante la API. |
| Servicios | API Python/FastAPI. | Prototipo funcional reportado; no confirma integración completa con los clientes. |
| Persistencia | MongoDB y MySQL. | Responsabilidades previstas por tipo de datos; modelos y distribución por validar. |
| Acceso y despliegue | JWT, Docker Compose y Google Cloud Run. | JWT y despliegue son referencias previstas; configuración y publicación no confirmadas. |

La imagen resume esta arquitectura lógica. Las líneas representan conexiones previstas, no integraciones verificadas.

<div align="center">

<img src="Docs/Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png" alt="Diagrama de arquitectura lógica prevista de Cowsmo" width="880">

*Diagrama vigente de consulta. Las conexiones representan relaciones previstas; el propio diagrama indica que no prueban integración.*

</div>

El [archivo editable Draw.io](Docs/recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) es la fuente gráfica editable. El JPG histórico conserva tecnologías anteriores y no debe confundirse con la arquitectura vigente. Más detalle en [arquitectura técnica](Docs/arquitectura/arquitectura.md).

[Volver al índice](#indice)

---

## 11. Gestión y planificación del proyecto

La planificación disponible agrupa el trabajo en definición, diseño, desarrollo, integración, calidad y preparación de una posible publicación. Jira y SCRUM aparecen como referencias documentales; no se confirma una operación activa, cadencia de sprints o línea base aprobada.

### Secuencia de trabajo documentada

| Etapa | Trabajo previsto | Estado |
|---|---|---|
| Definición y alcance | Acordar MVP, requisitos, riesgos y criterios de aceptación. | Decisiones pendientes. |
| Diseño UX y arquitectura | Definir flujos, pantallas, contratos y distribución de datos. | Documentos disponibles; especificaciones por cerrar. |
| Desarrollo | Implementar mecánicas y funciones priorizadas en los productos. | Avances parciales reportados. |
| Integración | Conectar clientes, API, almacenamiento y sincronización. | Integración completa pendiente. |
| Calidad y preparación | Ejecutar pruebas, corregir incidencias y preparar una versión de evaluación. | Planeado; sin resultados de prueba localizados. |
| Beta y publicación | Preparar distribución conforme al alcance aprobado. | No confirmada. |

Esta secuencia sintetiza las etapas de [planificación y cronograma](Docs/gestion/planificacion-y-cronograma.md); no demuestra ejecución de tareas. El repositorio no contiene un diagrama de workflow independiente, por lo que aquí se presenta el flujo documentado en forma de tabla.

### Cronograma gráfico

<div align="center">

<img src="Docs/recursos/diagramas/Cronograma%20del%20Proyecto.jpg" alt="Referencia gráfica del cronograma de Cowsmo" width="880">

*El gráfico muestra septiembre a diciembre sin año ni leyenda para las celdas resaltadas. Es referencia histórica, no calendario vigente ni evidencia de avance.*

</div>

El presupuesto usa además un horizonte relativo de diez meses, sin fecha de inicio aprobada. Consulta [planificación](Docs/gestion/planificacion-y-cronograma.md), [presupuesto](Docs/gestion/presupuesto.md) y [equipo](Docs/gestion/equipo-y-responsabilidades.md).

[Volver al índice](#indice)

---

## 12. Tecnologías y herramientas

La tabla refleja las selecciones y referencias tecnológicas documentadas. “Seleccionada” o “prevista” describe la documentación; no demuestra uso validado en todos los prototipos.

<div align="center">

<img src="https://img.shields.io/badge/UNITY_6-263238?style=flat-square&logo=unity&logoColor=white" alt="Unity 6">
<img src="https://img.shields.io/badge/C%23-239120?style=flat-square&logo=sharp&logoColor=white" alt="C sharp">
<img src="https://img.shields.io/badge/REACT-149ECA?style=flat-square&logo=react&logoColor=white" alt="React">
<img src="https://img.shields.io/badge/TYPESCRIPT-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript">
<img src="https://img.shields.io/badge/VITE-F5A623?style=flat-square&logo=vite&logoColor=white" alt="Vite">
<img src="https://img.shields.io/badge/TAILWIND_CSS-0F766E?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind CSS">
<img src="https://img.shields.io/badge/FLUTTER-02569B?style=flat-square&logo=flutter&logoColor=white" alt="Flutter">
<img src="https://img.shields.io/badge/PYTHON-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/FASTAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
<img src="https://img.shields.io/badge/MONGODB-47A248?style=flat-square&logo=mongodb&logoColor=white" alt="MongoDB">
<img src="https://img.shields.io/badge/MYSQL-00758F?style=flat-square&logo=mysql&logoColor=white" alt="MySQL">

</div>

| Área | Tecnologías documentadas | Uso previsto o reportado |
|---|---|---|
| Videojuego | Unity 6, C# | Juego 2.5D; prototipo parcial reportado. |
| PWA | React, TypeScript, Vite, Tailwind CSS | Producto web complementario; uso efectivo de cada tecnología en el prototipo no confirmado. |
| Aplicación móvil | Flutter, Dart | Aplicación complementaria; desarrollo inicial y pantallas parciales reportadas. |
| Backend | Python, FastAPI | API compartida; prototipo funcional reportado, sin integración total acreditada. |
| Persistencia | MongoDB, MySQL | Distribución de datos prevista; implementación parcial reportada y modelos por validar. |
| Autenticación | JWT, access token y refresh token | Diseño previsto, integración pendiente de confirmar. |
| Desarrollo y despliegue | Docker, Docker Compose, Google Cloud Run | Referencias previstas; no se confirma configuración ni despliegue. |
| Colaboración | Git, GitHub, Jira, SCRUM | Herramientas/metodología mencionadas; el uso operativo no queda acreditado. |

La selección completa y sus límites están en [tecnologías previstas](Docs/proyecto.md#10-tecnologías-previstas) y [arquitectura](Docs/arquitectura/arquitectura.md).

[Volver al índice](#indice)

---

## 13. Roles de usuario

Los diagramas distinguen perfiles que interactuarían con la plataforma. No son cargos del equipo y no demuestran que los permisos estén implementados.

| Perfil representado | Participación propuesta | Límite documentado |
|---|---|---|
| Admin/Dev | Administración o desarrollo del sistema. | Acciones y permisos definitivos no confirmados. |
| Tester/Docente | Pruebas o acompañamiento docente contemplados en los diagramas. | No se acredita un rol docente activo ni pruebas realizadas. |
| Jugador Principal | Perfil de usuario central de la experiencia. | Funciones finales y manejo de cuenta pendientes. |
| Jugador Demo | Perfil de demostración o prueba. | Alcance y permisos por definir. |

<div align="center">

<img src="Docs/recursos/diagramas/Diagrama%20de%20roles%20de%20Cowsmo.png" alt="Diagrama propuesto de roles de usuario de Cowsmo" width="700">

*Roles de usuario propuestos, no organigrama del equipo.*

</div>

Los diagramas pueden consultarse en [recursos de roles](Docs/recursos/diagramas/README.md). Los roles y responsabilidades de personas están separados en [equipo y responsabilidades](Docs/gestion/equipo-y-responsabilidades.md).

[Volver al índice](#indice)

---

## 14. Productos y diseño de interfaces

El proyecto contempla el videojuego, una PWA y una aplicación Flutter. Las imágenes disponibles son referencias visuales compartidas; no hay capturas verificables de cada producto o plataforma en este repositorio.

| Producto | Experiencia contemplada | Estado reportado | Referencia disponible |
|---|---|---|---|
| Unity | Aventura 2.5D para PC/Windows y Android; exploración, misiones y restauración. | Prototipo parcial de un nivel reportado. | [Portada conceptual donde aparece Moo-Ry](Docs/recursos/identidad/Portada%20del%20juego.jpeg); no es captura del juego. |
| PWA | Funciones complementarias como perfil, progreso y contenido. | Navegación, perfil y algunas funciones parciales reportadas. | [Muestras de color asociadas al concepto UI/HUD](Docs/recursos/identidad/referencias-visuales/Interfaz%20de%20Usuario%20%26%20Materiales%20Teatrales%20%28UI%20_%20HUD%29.png); no es una captura de interfaz. |
| Flutter | Experiencia móvil complementaria. | Desarrollo inicial y pantallas parciales; sistema operativo objetivo por confirmar. | La misma paleta conceptual UI/HUD; no es una pantalla específica de Flutter. |

<div align="center">

<img src="Docs/recursos/identidad/referencias-visuales/Interfaz%20de%20Usuario%20%26%20Materiales%20Teatrales%20%28UI%20_%20HUD%29.png" alt="Muestras de color propuestas para el concepto de UI y HUD" width="350">

*La imagen muestra una paleta cromática rotulada para UI/HUD. No contiene pantallas ni materiales de interfaz y no representa una interfaz implementada.*

</div>

El documento [UX y navegación](Docs/producto/ux-y-navegacion.md) describe sketches históricos, pantallas y pendientes. El [GDD](Docs/videojuego/gdd.md) detalla la experiencia del videojuego.

[Volver al índice](#indice)

---

## 15. Business Model Canvas

El Canvas agrupa nueve bloques. La tabla resume el documento de negocio y distingue propuestas de resultados validados.

| Bloque | Síntesis del Canvas | Estado |
|---|---|---|
| Propuesta de valor | Aventura 2.5D que relaciona exploración, recolección y reutilización con cambios visibles del entorno. | Concepto; aceptación e impacto no medidos. |
| Segmentos de clientes y usuarios | Jugadores, posibles compradores adultos y docentes/estudiantes como participantes potenciales. | Segmentación divergente y pendiente de validar. |
| Canales | Demostraciones académicas, builds de prueba y plataformas digitales. | Opciones propuestas; sin publicaciones acreditadas. |
| Relación con usuarios | Tutorial, instrucciones y objetivos claros; comentarios y atención de errores. | Diseño propuesto; no se documenta servicio activo. |
| Fuentes de ingresos | Alternativas gratuitas, pago único, cosméticos, publicidad y otras hipótesis. | Sin modelo aprobado ni ingresos documentados. |
| Recursos clave | Diseño, personajes, arte, software, equipo y financiación. | Disponibilidad, derechos y financiación por confirmar. |
| Actividades clave | Diseño, desarrollo, integración, pruebas y producción de contenido. | Avance parcial reportado; MVP pendiente. |
| Socios clave | Posibles colaboradores creativos y participantes u orientadores de pruebas. | No hay alianzas confirmadas. |
| Estructura de costos | Estimación de desarrollo y lanzamiento de $350,000 MXN. | Estimación de trabajo, no presupuesto aprobado; operación anual aparte. |

<div align="center">

<img src="Docs/recursos/diagramas/Business%20Model%20Canvas.jpg" alt="Business Model Canvas visual de Cowsmo" width="880">

*Canvas gráfico de referencia conceptual e histórica; sus hipótesis no equivalen a decisiones aprobadas.*

</div>

### Estimación de desarrollo y lanzamiento

| Partida | Importe estimado |
|---|---:|
| Perfiles profesionales | $174,042 MXN |
| Cargas patronales estimadas | $55,693 MXN |
| Equipo físico | $13,744 MXN |
| Licencias y herramientas | $6,676 MXN |
| Infraestructura de desarrollo y pruebas | $7,854 MXN |
| Servicios externos especializados | $30,630 MXN |
| Administración e indirectos | $15,709 MXN |
| **Subtotal antes de contingencia** | **$304,348 MXN** |
| Contingencia estimada, separada | $45,652 MXN |
| **Total estimado** | **$350,000 MXN** |

Es una estimación de trabajo para desarrollo y lanzamiento, expresada antes de IVA; no es cotización aprobada ni gasto ejecutado. Operación y mantenimiento anual quedan fuera y pendientes de estimación. Consulta el [presupuesto detallado](Docs/gestion/presupuesto.md).

Consulta también el [modelo de negocio detallado](Docs/negocio/canvas.md). El Canvas gráfico contiene propuestas que deben reconciliarse con el documento vigente.

[Volver al índice](#indice)

---

## 16. Evaluación del proyecto

La documentación propone evaluar funcionamiento, integración y usabilidad. No se localizaron resultados que permitan afirmar que las pruebas se hayan ejecutado.

| Área de evaluación propuesta | Qué se plantea revisar | Evidencia disponible |
|---|---|---|
| Videojuego | Controles, mecánicas, progresión, guardado y compatibilidad. | Diseño y casos propuestos; sin resultados de ejecución. |
| PWA y Flutter | Navegación, formularios, perfiles y estados de interfaz. | Sketches y criterios por definir; sin reporte de pruebas con usuarios. |
| Backend y datos | API, persistencia, errores e integridad de información. | Prototipo FastAPI e implementación parcial reportados; no se localizaron resultados de pruebas. |
| Integración | Cuentas, progreso, puntuaciones y sincronización entre productos. | Integración completa pendiente; sin evidencia integrada. |
| Usabilidad y accesibilidad | Tareas priorizadas y criterios acordados antes de evaluar. | Sin protocolos ni informes de sesiones localizados. |
| Rendimiento y seguridad | Umbrales y alcance técnico que se definan antes de la prueba. | Sin mediciones ni informe de seguridad localizado. |

Los criterios son propuestas, no una política de aceptación aprobada. Consulta [pruebas y evidencias](Docs/calidad/pruebas-y-evidencias.md). La existencia de partidas presupuestarias para pruebas tampoco significa que se hayan realizado.

[Volver al índice](#indice)

---

## 17. Relación con los ODS

Algunos recursos gráficos mencionan los ODS 12, 13 y 15. Sin embargo, la documentación textual disponible no fundamenta una relación específica entre los objetivos del proyecto y esas metas. Por ello, **Cowsmo no presenta aquí una alineación ODS validada**.

La recolección y recuperación ambiental aparecen como temas de diseño del juego, pero no bastan para afirmar contribución o impacto respecto a un ODS. Cualquier relación deberá justificarse con alcance, metas pertinentes y evidencia apropiada antes de presentarse como alineación del proyecto.

Más contexto en el [catálogo de recursos gráficos](Docs/recursos/catalogo-de-recursos.md) y el [documento general](Docs/proyecto.md).

[Volver al índice](#indice)

---

## 18. Estado del proyecto y próximos pasos

Cowsmo permanece en desarrollo. El estado de la tabla procede de documentación; no se revalidaron builds ni código ejecutable durante esta actualización.

| Área | Estado documentado |
|---|---|
| Videojuego | Prototipo parcial de un nivel reportado; no acredita los cinco macro niveles del GDD. |
| PWA | Navegación, perfil y algunas funciones parciales reportadas. |
| Flutter | Desarrollo inicial y pantallas parciales; sistema operativo objetivo sin confirmar. |
| FastAPI | Prototipo funcional reportado; no acredita integración total ni despliegue productivo. |
| MongoDB y MySQL | Implementación parcial reportada; modelos y distribución de datos por validar. |
| Integración entre productos | Pendiente; no confirmada. |
| Pruebas con evidencia | No se localizaron resultados de ejecución en la documentación consultada. |
| Lanzamiento | No confirmado. |

### Próximas decisiones documentadas

- Acordar el alcance del MVP y cuáles tres niveles se relacionan con los cinco macro niveles del GDD.
- Unificar el público prioritario y separar jugadores, compradores, docentes y participantes de evaluación.
- Resolver las alternativas de monetización descritas en el GDD y el Canvas.
- Confirmar responsables y actualizar la estructura del equipo, cuyas fuentes discrepan.
- Definir contratos de API, modelos de datos, autenticación y reglas de sincronización.
- Confirmar sistema operativo objetivo de Flutter y criterios de aceptación.
- Ejecutar y registrar pruebas contra builds identificadas.
- Revalidar el horizonte de diez meses y estimar operación y mantenimiento por separado.

### Estructura completa del repositorio

El árbol incluye los documentos especializados, los doce README de carpeta y todos los recursos gráficos presentes en Cowsmo.

<pre>
.
├── README.md
└── Docs/
    ├── README.md
    ├── proyecto.md
    ├── Images/
    │   ├── README.md
    │   └── Diagrama de Arquitectura vigente.drawio.png
    ├── arquitectura/
    │   ├── README.md
    │   └── arquitectura.md
    ├── calidad/
    │   ├── README.md
    │   └── pruebas-y-evidencias.md
    ├── gestion/
    │   ├── README.md
    │   ├── equipo-y-responsabilidades.md
    │   ├── planificacion-y-cronograma.md
    │   └── presupuesto.md
    ├── negocio/
    │   ├── README.md
    │   └── canvas.md
    ├── producto/
    │   ├── README.md
    │   └── ux-y-navegacion.md
    ├── recursos/
    │   ├── README.md
    │   ├── catalogo-de-recursos.md
    │   ├── diagramas/
    │   │   ├── README.md
    │   │   ├── Business Model Canvas.jpg
    │   │   ├── Cronograma del Proyecto.jpg
    │   │   ├── Diagrama de Arquitectura vigente.drawio
    │   │   ├── Diagrama de Arquitectura.jpg
    │   │   ├── Diagrama de roles de Cowsmo.png
    │   │   ├── Diagrama de Roles de Usuario.jpeg
    │   │   └── Estructura Organizacional.jpg
    │   └── identidad/
    │       ├── README.md
    │       ├── GameLogo.png
    │       ├── Logo sin fondo.png
    │       ├── Logo.jpg
    │       ├── Portada del juego.jpeg
    │       └── referencias-visuales/
    │           ├── README.md
    │           ├── Entorno Contaminado & Chatarra (Nébularis _ Dominio Industrial).png
    │           ├── Entorno Limpio & Bio-Bloom (Verdalia _ Planeta Restaurado).png
    │           ├── Interfaz de Usuario & Materiales Teatrales (UI _ HUD).png
    │           └── Protagonista e Identidad (Moo-Ry & Logo).png
    └── videojuego/
        ├── README.md
        └── gdd.md
</pre>

[Documentación por área](Docs/README.md) · [Catálogo de recursos](Docs/recursos/catalogo-de-recursos.md)

[Volver al índice](#indice)

---

## 19. Integrantes del equipo

El documento de equipo recoge tres nombres que aparecen en versiones anteriores del README y fuentes históricas. Las fuentes discrepan en la asignación de responsabilidades y no confirman vigencia, disponibilidad ni participación actual.

| Integrante consignado | Perfil | Asignación en las fuentes |
|---|---|---|
| Mauricio Rosales Gabriel | [@elmau0834x](https://github.com/elmau0834x) | Aparece como Product Owner/Developer en una versión anterior y Líder de Proyecto/Programador Principal en referencias organizacionales. Equivalencia y vigencia por confirmar. |
| Carlos Daniel García Pluma | [@DanielGarciaPluma](https://github.com/DanielGarciaPluma) | Aparece como Scrum Master/Developer en una versión anterior y Diseñador de Niveles 2.5D/Arte y Assets en referencias históricas. Asignación actual por confirmar. |
| Brisa Nallely García Gregorio | [@Brisgregorio](https://github.com/Brisgregorio) | Aparece como Developer en una versión anterior y QA/Pruebas/Documentación/Jira en referencias organizacionales. Asignación actual por confirmar. |

Los nombres y perfiles se conservan como constan en las fuentes, no como confirmación de responsabilidades vigentes. El detalle y las discrepancias están en [equipo y responsabilidades](Docs/gestion/equipo-y-responsabilidades.md).

<div align="center">

<img src="Docs/recursos/identidad/GameLogo.png" alt="Logotipo de Cowsmo: Space Rescue" width="260">

### Cowsmo: Space Rescue

**Explora · recupera · rescata**

*Una aventura artesanal entre mundos que buscan recuperarse.*

**Orbital Create**

</div>

[Volver al índice](#indice)
