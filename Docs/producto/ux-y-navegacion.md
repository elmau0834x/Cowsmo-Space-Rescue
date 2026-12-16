# UX, navegación e interfaces — Cowsmo: Space Rescue

> Estado: documentación de referencias y prototipos visuales; no equivale a especificaciones finales ni certifica interfaces implementadas. PWA y Flutter incluyen clientes API; Unity consulta health y catálogo, pero no sincroniza progreso o puntuaciones. **Pendiente de validación end-to-end.**

## 1. Introducción y propósito

Este documento organiza la información disponible sobre experiencia de usuario, navegación e interfaces del videojuego, la PWA y la aplicación Flutter. Su fuente de pantallas es principalmente el mapa interactivo de sketches de `Practica_07` del repositorio histórico, contrastado con el README vigente, el documento general del proyecto, el GDD, la arquitectura y los recursos visuales.

Los sketches son wireframes, no pantallas terminadas. El mapa histórico advierte que sus conexiones son propuestas derivadas de los nombres y funciones de las pantallas. Por tanto, los títulos, rótulos y enlaces visuales se documentan como referencias de diseño, no como flujos funcionales aprobados.

## 2. Objetivos de experiencia de usuario

La experiencia prevista busca:

- Diferenciar claramente el videojuego y las funciones complementarias de la PWA y Flutter.
- Dar acceso a perfiles, progreso, puntuaciones y contenidos educativos en las plataformas donde estén contemplados.
- Mantener continuidad visual con el universo de Cowsmo, sin presentar la integración entre productos como terminada.
- Hacer legible en el videojuego la relación entre exploración, recolección y restauración descrita en el GDD.
- Ofrecer una organización de pantallas que pueda validarse con usuarios antes de fijar flujos definitivos.

Son objetivos de diseño derivados de las fuentes del proyecto; no hay resultados documentados de pruebas de usabilidad que demuestren que ya se cumplan.

## 3. Principios de diseño e identidad visual

La dirección visual de referencia conserva:

- Estética artesanal de cartón corrugado, papel kraft y componentes construidos en capas.
- Ambientación espacial con fondos azul oscuro, estrellas y planetas.
- Personajes caricaturescos/chibi y el diseño existente de Moo-Ry, como se aprecia en el GDD.
- Contraste temático entre entornos contaminados y restaurados, apoyado por las referencias cromáticas existentes.
- Marcos, tarjetas y superficies que evocan papel y materiales teatrales, presentes en el visor de sketches y la referencia de interfaz.

Los dibujos de las pantallas históricas se muestran en escala de grises; no deben interpretarse como una definición de colores finales. Las paletas de color son referencias, no tokens completos de interfaz. No se propone cambiar el diseño de los personajes ni introducir el morado como color dominante.

Referencias disponibles: [paletas y concepto visual](../recursos/identidad/referencias-visuales/), [Moo-Ry e identidad](../recursos/identidad/referencias-visuales/Protagonista%20e%20Identidad%20%28Moo-Ry%20%26%20Logo%29.png), [entorno restaurado](../recursos/identidad/referencias-visuales/Entorno%20Limpio%20%26%20Bio-Bloom%20%28Verdalia%20_%20Planeta%20Restaurado%29.png), [entorno contaminado](../recursos/identidad/referencias-visuales/Entorno%20Contaminado%20%26%20Chatarra%20%28N%C3%A9bularis%20_%20Dominio%20Industrial%29.png) e [interfaz y materiales](../recursos/identidad/referencias-visuales/Interfaz%20de%20Usuario%20%26%20Materiales%20Teatrales%20%28UI%20_%20HUD%29.png).

## 4. Usuarios y necesidades

| Grupo descrito en las fuentes | Necesidades contempladas | Estado |
|---|---|---|
| Jugadores del videojuego | Acceder a la aventura, niveles, perfil, progreso y resultados que se diseñen. | Público objetivo general confirmado: 8–25 años. El Canvas propone segmentos internos 8–17 y 18–25; su prioridad y validación de mercado no están confirmadas. |
| Usuarios de PWA y Flutter | Consultar perfiles, progreso y contenido contemplados para el ecosistema; los sketches históricos también muestran pantallas de estadísticas y logros. | Los sketches son propuestas, no evidencia de implementación. Las funciones y su prioridad por producto requieren especificación. |
| Administrador | El README de sketches menciona un rol administrador para gestionar niveles, misiones, recompensas y estadísticas. | No hay pantallas administrativas en los catálogos visibles de la PWA o Flutter; el rol y sus interfaces requieren confirmación. |
| Docentes y compradores adultos | Aparecen como segmentos considerados en el Canvas. | No hay necesidades de interfaz ni flujos específicos documentados para ellos. |

Las necesidades de esta tabla son propuestas documentales; no provienen de entrevistas o pruebas con usuarios. El público general de 8–25 años es una decisión de alcance, no un resultado de investigación.

## 5. Arquitectura de información del ecosistema

La arquitectura de información disponible se organiza en tres experiencias separadas:

| Producto | Áreas representadas o contempladas |
|---|---|
| PWA | Inicio de sesión, registro, página de inicio, perfil, progreso y estadísticas, logros, Wiki-Cowsmo, configuración y sincronización. |
| Aplicación Flutter | El mapa histórico presenta el mismo conjunto de nueve áreas en sketches de formato móvil. |
| Videojuego Unity | Cuenta/perfil, introducción y tutorial, selección de niveles, objetivos y misiones, partida, resultados, pausa, Wiki-Cowsmo y sincronización. |

La cuenta y los servicios compartidos se plantean en la arquitectura técnica, pero la navegación entre productos y la transferencia efectiva de estado no están verificadas. La descripción de datos o servicios se mantiene en [arquitectura técnica](../arquitectura/arquitectura.md).

## 6. Navegación de la PWA

El mapa de `Practica_07/index.html` muestra nueve pantallas para la PWA. Entre las conexiones visibles al seleccionar una tarjeta están **Inicio de sesión → Registro** y **Página de inicio → Perfil y datos, Progreso y estadísticas, Logros y Wiki-Cowsmo**. El mapa indica expresamente que estas conexiones son propuestas, no una especificación aprobada.

El sketch de la página de inicio muestra un saludo, avatar, indicador de progreso y rótulos para “Jugar”, “Logros”, “Wiki” y “Config.”; el de perfil muestra avatar, nombre, correo y rótulos para editar perfil y cambiar contraseña. Son elementos visibles en wireframes y no confirman destinos, validaciones ni acciones implementadas. La cifra de progreso que aparece en el boceto tampoco es una regla de producto.

Configuración y Sincronización tienen tarjetas dentro del catálogo, pero no se documentan sus rutas completas, contenido, controles ni estados. El README vigente no especifica disponibilidad de contenido sin conexión. El comportamiento offline y su interfaz quedan pendientes de definición y verificación; la tarjeta del sketch no demuestra que estén implementados.

## 7. Navegación de la aplicación Flutter

El mapa ofrece nueve sketches para Flutter: Inicio de sesión, Registro, Página de inicio, Perfil y datos, Progreso y estadísticas, Logros, Wiki-Cowsmo, Configuración y Sincronización. La categoría compartida muestra las versiones Flutter y PWA una debajo de la otra para comparación.

Las vistas de inicio de sesión y registro tienen wireframes verticales móviles con rótulos como correo, contraseña, nombre, confirmar y crear cuenta. El inicio de sesión también muestra un enlace de recuperación de contraseña. Estos campos y etiquetas documentan el contenido visual propuesto, no un formulario funcional ni reglas de validación.

El mapa comparte propuestas de conexión con la PWA, incluyendo Inicio de sesión → Registro y accesos desde Página de inicio hacia Perfil, Progreso, Logros y Wiki. No se establece un sistema operativo móvil para Flutter ni se define si los diseños se adaptan automáticamente o son implementaciones distintas.

## 8. Interfaz y HUD del videojuego

El GDD menciona el Medidor de Limpieza (%) y describe controles de teclado y táctiles, pero no define un HUD completo ni asignaciones de controles. El sketch **Nivel en juego** del mapa histórico muestra una composición horizontal con Moo-Ry en el escenario, marcadores con forma de corazón, iconos en la zona superior y un símbolo de pausa. El significado exacto de los marcadores e iconos no está especificado.

El sketch **Resultados de partida** incluye el rótulo “¡Nivel completado!”, estrellas, objetos recolectados, tiempo, logros y rótulos “Reintentar” y “Continuar”. Los valores visibles en el wireframe (por ejemplo, 5/5 y 02:15) son contenido ilustrativo, no resultados, reglas de puntuación ni requisitos aprobados.

Las pantallas de pausa, tutorial, objetivos y selección de niveles aparecen en el catálogo, pero sus comportamientos y detalles visuales no se consideran especificados aquí. La definición de mecánicas y progresión corresponde al [GDD](../videojuego/gdd.md).

## 9. Catálogo de pantallas

Las siguientes tablas reflejan títulos del mapa interactivo histórico. La etiqueta **Sketch** indica referencia visual, no pantalla implementada.

### PWA

| Pantalla | Elementos documentados en el sketch | Estado |
|---|---|---|
| Inicio de sesión | Wireframe con correo, contraseña, inicio de sesión y recuperación de contraseña. | Sketch. |
| Registro | Wireframe con nombre, correo, contraseña, confirmación y creación de cuenta. | Sketch. |
| Página de inicio | Saludo, avatar, progreso y accesos rotulados; destino de “Jugar” sin definir. | Sketch. |
| Perfil y datos | Avatar, nombre, correo y rótulos para editar perfil y cambiar contraseña. | Sketch. |
| Progreso y estadísticas | Pantalla identificada por su título; detalle funcional no especificado. | Sketch. |
| Logros | Pantalla identificada por su título; detalle funcional no especificado. | Sketch. |
| Wiki-Cowsmo | Pantalla identificada por su título; estructura de contenidos no especificada. | Sketch. |
| Configuración | Pantalla identificada por su título; preferencias no especificadas. | Sketch. |
| Sincronización | Pantalla identificada por su título; estados y acciones no especificados. | Sketch. |

### Aplicación Flutter

| Pantalla | Evidencia disponible | Estado |
|---|---|---|
| Inicio de sesión | Wireframe vertical; correo, contraseña, inicio y recuperación de contraseña. | Sketch. |
| Registro | Wireframe vertical; nombre, correo, contraseña, confirmación y creación de cuenta. | Sketch. |
| Página de inicio | Sketch móvil comparado con la versión PWA. | Sketch. |
| Perfil y datos | Título y vista comparativa en el mapa compartido. | Sketch; detalle funcional no especificado. |
| Progreso y estadísticas | Título y vista comparativa en el mapa compartido. | Sketch; detalle funcional no especificado. |
| Logros | Título y vista comparativa en el mapa compartido. | Sketch; detalle funcional no especificado. |
| Wiki-Cowsmo | Título y vista comparativa en el mapa compartido. | Sketch; detalle funcional no especificado. |
| Configuración | Título y vista comparativa en el mapa compartido. | Sketch; detalle funcional no especificado. |
| Sincronización | Título y vista comparativa en el mapa compartido. | Sketch; detalle funcional no especificado. |

### Videojuego Unity

| Pantalla | Evidencia disponible | Estado |
|---|---|---|
| Inicio de sesión | Título en el catálogo de videojuego. | Sketch; detalle no especificado aquí. |
| Registro | Título en el catálogo de videojuego. | Sketch; detalle no especificado aquí. |
| Perfil del jugador | Título en el catálogo de videojuego. | Sketch; detalle no especificado aquí. |
| Configuración | Título en el catálogo de videojuego. | Sketch; preferencias no especificadas. |
| Introducción | Título en el catálogo de videojuego. | Sketch; contenido no especificado aquí. |
| Tutorial | Título en el catálogo de videojuego. | Sketch; instrucciones no especificadas aquí. |
| Selección de niveles | Título en el catálogo de videojuego. | Sketch; selección definitiva pendiente en el GDD. |
| Objetivos y misiones | Título en el catálogo de videojuego. | Sketch; reglas y contenido no especificados aquí. |
| Nivel en juego | Escenario horizontal, marcadores, iconos y pausa visibles en el wireframe. | Sketch de HUD; significados y controles pendientes. |
| Resultados de partida | Estrellas, contadores y rótulos de reintento/continuación visibles. | Sketch; valores de muestra no normativos. |
| Menú de pausa | Título en el catálogo y conexión visual desde Nivel en juego. | Sketch; opciones y comportamiento no especificados. |
| Wiki-Cowsmo | Título en el catálogo de videojuego. | Sketch; integración y contenido no especificados aquí. |
| Sincronización | Título en el catálogo de videojuego. | Sketch; comportamiento y estados no especificados. |

## 10. Componentes y patrones de interfaz

| Patrón o componente | Evidencia | Límite |
|---|---|---|
| Superficies de papel/kraft y marcos en capas | Visibles en el visor de sketches y coherentes con la identidad del README. | No hay especificación de materiales, medidas o estilos finales. |
| Tarjetas numeradas y títulos de pantalla | Usados para organizar el mapa de navegación. | La numeración pertenece al prototipo de navegación; no define jerarquía final del producto. |
| Botones, rótulos e iconos | Aparecen en los wireframes de formularios, inicio y HUD. | No se especifican estados, tamaños, acciones accesibles ni reglas de interacción. |
| Avatar e indicador de progreso | Visibles en los sketches de inicio/perfil. | El contenido de muestra no define datos reales ni comportamiento. |
| Estrellas, corazones e iconos de objetos | Visibles en el HUD/resultados del videojuego. | Significado, reglas y persistencia no especificados. |
| Conectores y controles de zoom del mapa | Funciones del visor interactivo de sketches. | Pertenecen al prototipo de documentación, no a las aplicaciones de Cowsmo. |

## 11. Adaptabilidad y diseño multiplataforma

Los sketches representan una PWA en un marco de navegador, una aplicación Flutter en composición vertical móvil y el videojuego en una vista horizontal. El GDD contempla teclado y entrada táctil para el videojuego y el proyecto contempla Windows/PC y Android para ese producto.

Estas referencias no establecen tamaños de pantalla, puntos de quiebre, orientación obligatoria, densidades, resoluciones, reglas de redimensionamiento ni comportamiento en distintos navegadores. Tampoco confirman los sistemas operativos objetivo de Flutter. Esas especificaciones deben definirse antes de certificar adaptación multiplataforma.

## 12. Accesibilidad y usabilidad

Las fuentes no incluyen criterios comprobables de accesibilidad ni resultados de evaluación. Quedan por especificar y validar:

- Navegación por teclado, foco visible y alternativas de entrada.
- Contraste, tamaño de texto, escalado y legibilidad en las plataformas objetivo.
- Etiquetas accesibles para iconos, formularios y controles del HUD.
- Alternativas a la información transmitida solo por color, forma o sonido.
- Subtítulos, ajustes de audio y controles configurables, si corresponden.
- Pruebas de comprensión, facilidad de uso y accesibilidad con usuarios.

El soporte previsto de teclado/táctil descrito por el GDD no reemplaza estos criterios ni constituye una prueba de accesibilidad.

## 13. Estados de interfaz: carga, error, vacío, conexión y sincronización

| Estado | Evidencia actual | Definición pendiente |
|---|---|---|
| Carga | No se identificó un diseño de carga en los sketches revisados. | Indicadores, mensajes y comportamiento durante operaciones. |
| Error | No se identificaron pantallas o mensajes de error. | Errores de acceso, red, validación y recuperación. |
| Vacío | No se identificaron estados vacíos. | Presentación cuando no haya progreso, logros o contenido. |
| Sin conexión | El README vigente no especifica disponibilidad offline; los sketches no demuestran comportamiento implementado. | Definir el alcance de contenido disponible, señalización de conexión y acceso a funciones; verificarlo en el producto. |
| Sincronización | Existe una pantalla titulada “Sincronización” para los tres productos en el mapa. | Estados en curso, completado, pendiente o fallido; resolución de conflictos y mensajes. |

La existencia de una tarjeta con el título de un estado o pantalla no define la respuesta funcional de la interfaz.

## 14. Consistencia visual entre productos

La consistencia debe conservar el universo y los recursos existentes: estética artesanal kraft/cartón, composición por capas, ambientación espacial, paletas del proyecto y personajes como Moo-Ry. La PWA y Flutter comparten categorías de pantalla en el mapa histórico; sus bocetos se comparan por separado y no demuestran que deban compartir idéntica composición.

El videojuego requiere mantener su lectura de juego y HUD sin trasladar automáticamente patrones web o móviles. La guía final de tipografía, iconografía, componentes, contraste, colores por estado y medidas aún no está documentada. Las paletas existentes no autorizan introducir el morado como color dominante.

## 15. Estado de implementación y pendientes

El estado reportado en el documento general indica navegación y perfil parcialmente disponibles en la PWA, desarrollo inicial y pantallas parciales en Flutter, y un prototipo jugable parcial del videojuego con un nivel. No se verificaron las aplicaciones ejecutables ni se presentan los sketches históricos como implementaciones.

Pendientes principales:

- Aprobar los flujos reales de PWA, Flutter y videojuego a partir de las conexiones propuestas.
- Confirmar qué pantallas entran en el MVP y cuáles se priorizan por producto.
- Definir las acciones y comportamientos de formularios, perfil, configuración, Wiki, estadísticas, logros y sincronización.
- Completar especificaciones del HUD y revisar los significados de corazones, iconos y resultados.
- Definir estados de carga, error, vacío, conexión y sincronización.
- Precisar adaptación responsive, sistemas operativos y tamaños objetivo.
- Elaborar criterios de accesibilidad y obtener evidencia de pruebas de usabilidad.
- Acordar el público prioritario, dado que README, GDD y Canvas describen segmentos distintos.
- Distinguir las funciones de jugador de cualquier interfaz administrativa, cuya presencia no está respaldada por el catálogo de pantallas.

### Fuentes consultadas

- [Documento general del proyecto](../proyecto.md), para público, alcance y estados reportados.
- [GDD del videojuego](../videojuego/gdd.md), para HUD mencionado, controles previstos, plataformas y referencias de personajes.
- [Arquitectura técnica](../arquitectura/arquitectura.md), para alcance y estado de integración.
- [README vigente](../../README.md), para identidad visual, funciones y estados de los productos.
- Sketches históricos de `Practica_07/index.html` y su README, incluyendo las categorías PWA, Flutter, pantallas compartidas y Videojuego; las conexiones del mapa se declaran propuestas.
- Recursos gráficos y paletas existentes en [Docs/recursos/identidad/referencias-visuales](../recursos/identidad/referencias-visuales/).
