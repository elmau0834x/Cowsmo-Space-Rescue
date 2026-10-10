# Catálogo de recursos gráficos — Cowsmo: Space Rescue

## 1. Introducción

Este catálogo registra 16 archivos gráficos relacionados: los 15 recursos existentes en `Docs/recursos/` —14 imágenes y un diagrama editable de Draw.io— y la imagen PNG de consulta en `Docs/Images/`. El PNG y el archivo editable representan la misma arquitectura lógica e incluyen el stack PWA completo, incluido Tailwind CSS. La paleta y el tratamiento visual del PNG difieren de los del archivo editable. El catálogo describe el contenido observable y distingue entre referencias visuales, propuestas conceptuales y material histórico; la inspección de una imagen no acredita que su contenido esté aprobado, implementado o vigente.

La arquitectura descrita en el documento de [arquitectura técnica](../arquitectura/arquitectura.md) es la referencia textual actual para FastAPI, MongoDB y MySQL. Las imágenes no sustituyen esa documentación. La identidad visual general del proyecto y su estado se resumen en el [documento del proyecto](../proyecto.md).

No se encontraron datos documentales suficientes para atribuir autoría, fecha de creación, versión o licencia a los archivos gráficos; por tanto, el catálogo no infiere esos datos.

## 2. Identidad visual

| Recurso | Ubicación | Propósito y contenido observable | Estado |
|---|---|---|---|
| [GameLogo.png](identidad/GameLogo.png) | `Docs/recursos/identidad/` | Logotipo con el nombre Cowsmo: Space Rescue y elementos planetarios y vegetales. | Recurso de identidad del videojuego disponible. No se especifican versión, autoría ni licencia. |
| [Logo sin fondo.png](identidad/Logo%20sin%20fondo.png) | `Docs/recursos/identidad/` | Imagen con la marca Orbital Create. El nombre del archivo la identifica como una variante “sin fondo”. | Recurso de identidad del estudio disponible. Conviene verificar transparencia y uso previsto antes de incorporarlo a piezas finales. |
| [Logo.jpg](identidad/Logo.jpg) | `Docs/recursos/identidad/` | Muestra la marca Orbital Create sobre un fondo oscuro texturizado. Se identifica como recurso gráfico asociado al estudio por su contenido visual. | No se confirma que sea una variante oficial ni su relación de uso con `Logo sin fondo.png`. No se le atribuye una función en la interfaz del videojuego. |
| [Portada del juego.jpeg](identidad/Portada%20del%20juego.jpeg) | `Docs/recursos/identidad/` | Ilustración de Moo-ry en un entorno de cartón que contrasta áreas verdes y contaminadas, con el título del juego. | Referencia de portada o concepto visual. No acredita que sea una portada final ni una imagen de una build. |

## 3. Referencias visuales

Estas imágenes contienen paletas y motivos visuales asociados a escenarios, interfaz y protagonista. Son referencias gráficas; no constituyen una guía completa de estilo ni prueban que los colores estén implementados.

| Recurso | Ubicación | Propósito y contenido observable | Estado |
|---|---|---|---|
| [Entorno Contaminado & Chatarra (Nébularis _ Dominio Industrial).png](identidad/referencias-visuales/Entorno%20Contaminado%20%26%20Chatarra%20%28N%C3%A9bularis%20_%20Dominio%20Industrial%29.png) | `Docs/recursos/identidad/referencias-visuales/` | Muestra cuatro franjas cromáticas asociadas en el rótulo a Nébularis y al dominio industrial. Incluye una muestra morada. | Referencia de paleta conceptual. No define colores finales de interfaz ni autoriza que el morado sea dominante. |
| [Entorno Limpio & Bio-Bloom (Verdalia _ Planeta Restaurado).png](identidad/referencias-visuales/Entorno%20Limpio%20%26%20Bio-Bloom%20%28Verdalia%20_%20Planeta%20Restaurado%29.png) | `Docs/recursos/identidad/referencias-visuales/` | Presenta cuatro muestras cromáticas vinculadas en el rótulo con Verdalia y la restauración del planeta. | Referencia de paleta conceptual; no equivale a tokens de color aprobados. |
| [Interfaz de Usuario & Materiales Teatrales (UI _ HUD).png](identidad/referencias-visuales/Interfaz%20de%20Usuario%20%26%20Materiales%20Teatrales%20%28UI%20_%20HUD%29.png) | `Docs/recursos/identidad/referencias-visuales/` | Presenta muestras de color bajo un rótulo referido a interfaz y HUD. | Referencia visual; no especifica una interfaz final, estados, contraste o componentes implementados. |
| [Protagonista e Identidad (Moo-Ry & Logo).png](identidad/referencias-visuales/Protagonista%20e%20Identidad%20%28Moo-Ry%20%26%20Logo%29.png) | `Docs/recursos/identidad/referencias-visuales/` | Paleta gráfica asociada con Moo-ry y la identidad del juego. | Referencia visual de personaje e identidad; no reemplaza el diseño narrativo del GDD ni una guía de arte completa. |

## 4. Diagramas

| Recurso | Ubicación | Propósito y contenido observable | Estado |
|---|---|---|---|
| [Business Model Canvas.jpg](diagramas/Business%20Model%20Canvas.jpg) | `Docs/recursos/diagramas/` | Canvas gráfico con nueve bloques; incluye hipótesis de público, tres niveles, alternativas comerciales y menciones a ODS 12, 13 y 15. | Referencia conceptual e histórica. No representa un modelo comercial aprobado, un MVP confirmado ni una validación de mercado. La relación con los ODS es una alineación propuesta pendiente de fundamentación textual. Véase el [modelo de negocio](../negocio/canvas.md). |
| [Cronograma del Proyecto.jpg](diagramas/Cronograma%20del%20Proyecto.jpg) | `Docs/recursos/diagramas/` | Cuadrícula de tareas distribuida entre septiembre, octubre, noviembre y diciembre. No indica año ni incorpora una leyenda para las celdas resaltadas; algunas tareas aparecen repetidas. También menciona revisar el enfoque ODS. | Referencia histórica de planificación, no línea base aprobada ni evidencia de tareas completadas. La mención de ODS es una alineación propuesta pendiente de fundamentación. Véase [planificación y cronograma](../gestion/planificacion-y-cronograma.md). |
| [Diagrama de Arquitectura vigente.drawio](diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) | `Docs/recursos/diagramas/` | Archivo editable de la arquitectura lógica objetivo documentada: clientes Unity, PWA y Flutter; servicios FastAPI con autenticación JWT prevista; MongoDB y MySQL; e infraestructura local y de despliegue prevista. Su [PNG de consulta](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) presenta el mismo diagrama. | Representa la arquitectura objetivo, no una integración terminada. Las líneas discontinuas indican relaciones previstas, no verificadas. Los estados de avance son reportados y no equivalen a validación técnica. Docker Compose y Google Cloud Run son referencias previstas, no evidencia de configuración o despliegue. |
| [Diagrama de Arquitectura vigente.drawio.png](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) | `Docs/Images/` | Representación PNG de consulta de la misma arquitectura lógica prevista que el [archivo editable Draw.io](diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio). | Coincide con el editable en componentes, tecnologías, relaciones y estados, incluido Tailwind CSS. La paleta y el tratamiento visual difieren; no es evidencia de integración o despliegue. |
| [Diagrama de Arquitectura.jpg](diagramas/Diagrama%20de%20Arquitectura.jpg) | `Docs/recursos/diagramas/` | Representa un ecosistema con Unity, React/Vite y Flutter; muestra backend Node.js, Keycloak, Redis, MongoDB, MySQL, Docker y opciones de nube, además de referencias a ODS 12, 13 y 15. | Referencia histórica desactualizada; no es la arquitectura vigente. Node.js, Keycloak y Redis reflejan tecnologías y decisiones anteriores. La referencia textual actual para FastAPI, MongoDB y MySQL es [arquitectura técnica](../arquitectura/arquitectura.md). La alineación con ODS queda propuesta y pendiente de fundamentación. |
| [Diagrama de roles de Cowsmo.png](diagramas/Diagrama%20de%20roles%20de%20Cowsmo.png) | `Docs/recursos/diagramas/` | Presenta categorías como Admin/Dev, Tester/Docente, Jugador Principal y Jugador Demo, con acciones asociadas. | Propuesta de roles de usuario; no representa puestos del equipo ni confirma permisos implementados. Las menciones a ODS son una alineación propuesta pendiente de fundamentación. |
| [Diagrama de Roles de Usuario.jpeg](diagramas/Diagrama%20de%20Roles%20de%20Usuario.jpeg) | `Docs/recursos/diagramas/` | Presenta Admin/Dev, Tester/Docente, Jugador Principal y Jugador Demo, con una descripción gráfica de sus funciones. | Propuesta funcional de perfiles de usuario; no representa puestos laborales, una matriz de equipo ni control de acceso implementado. Las menciones a ODS son una alineación propuesta pendiente de fundamentación. |
| [Estructura Organizacional.jpg](diagramas/Estructura%20Organizacional.jpg) | `Docs/recursos/diagramas/` | Asocia nombres de integrantes con liderazgo/programación, QA/documentación y diseño de niveles/arte. | Referencia histórica de asignaciones. No confirma la estructura actual ni responsabilidades vigentes. Véase [equipo y responsabilidades](../gestion/equipo-y-responsabilidades.md). |

## 5. Recursos históricos o pendientes de actualización

- **Arquitectura:** el [archivo editable vigente](diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) y su [PNG de consulta](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) coinciden en contenido arquitectónico, incluido el stack PWA con Tailwind CSS, aunque difieren en paleta y tratamiento visual. Las conexiones discontinuas del editable son previstas y no confirman integraciones; sus estados parciales son reportados, no validados. Docker Compose y Google Cloud Run son referencias previstas, no evidencia de configuración o despliegue. [Diagrama de Arquitectura.jpg](diagramas/Diagrama%20de%20Arquitectura.jpg) se conserva como referencia histórica con Node.js, Keycloak y Redis; no debe presentarse como arquitectura vigente. La [arquitectura textual](../arquitectura/arquitectura.md) es la referencia documental actual.
- **ODS:** las referencias a los Objetivos de Desarrollo Sostenible 12, 13 y 15 aparecen en varios gráficos —incluidos el Canvas, la arquitectura, los diagramas de roles y el cronograma—, pero no están justificadas todavía en la documentación textual. Se clasifican como **alineación propuesta pendiente de fundamentación**, no como una relación validada.
- **Cronograma:** el gráfico no especifica año ni significado de sus marcas. Sus cuatro meses no constituyen una línea base aprobada ni sustituyen la planificación relativa descrita en el documento de gestión.
- **Canvas:** sus bloques contienen hipótesis de audiencia, alcance y monetización. Deben consultarse junto con el [documento de negocio vigente](../negocio/canvas.md), que mantiene esas opciones como pendientes, no como acuerdos.
- **Roles:** los diagramas de usuario describen perfiles de una experiencia o plataforma. No deben confundirse con cargos, integrantes o responsabilidades del equipo. La estructura organizacional y las asignaciones históricas requieren confirmación.
- **Logo.jpg:** su función como variante oficial de identidad no está confirmada; no se presupone que reemplace a `Logo sin fondo.png` ni que deba usarse en publicaciones.
- **Paletas:** los boards de color no acreditan una guía aprobada ni su implementación. En particular, una muestra de color morado en una referencia no implica que deba dominar la interfaz.
- **Metadatos:** no se atribuyen autores, fechas, versiones o licencias que no estén documentados. Su ausencia impide confirmar procedencia y condiciones de uso.

## 6. Recomendaciones de mantenimiento

1. Conservar los originales y registrar en futuras actualizaciones fuente, responsable, fecha, versión y licencia únicamente cuando esos datos se confirmen.
2. Etiquetar visualmente cada diagrama como vigente, conceptual o histórico y mantener esa clasificación alineada con los documentos textuales.
3. Mantener el diagrama editable de arquitectura sincronizado con la arquitectura textual. Conservar el JPG como histórico y mantener visible su advertencia; no reclasificarlo como vigente.
4. Si se establece una línea base de cronograma, indicar año, leyenda, estados verificables y relación con el plan aprobado; no reinterpretar las marcas actuales como avance.
5. Fundamentar textualmente cualquier correspondencia con los ODS 12, 13 y 15 antes de presentarla como alineación del proyecto.
6. Confirmar el uso de `Logo.jpg` y comprobar las propiedades de transparencia de `Logo sin fondo.png` antes de seleccionar una variante para materiales oficiales.
7. Mantener separados los roles de usuario de la estructura del equipo y actualizar esta última solo tras confirmar las asignaciones.
