# Cowsmo: Space Rescue

> Documento general de referencia del proyecto.
> Actualizado: 11 de diciembre de 2026.

Este documento consolida la información general disponible sobre Cowsmo: Space Rescue. Distingue entre diseño documentado, tecnologías previstas, estado reportado y decisiones pendientes. La descripción de una función no implica que esté implementada ni validada.

## 1. Información general

| Elemento | Descripción |
|---|---|
| Nombre | Cowsmo: Space Rescue |
| Estudio | Orbital Create |
| Tipo de producto | Ecosistema de entretenimiento digital y educación ambiental |
| Categoría | Videojuego de aventura y plataformas 2.5D, acompañado por productos web y móviles |
| Plataformas contempladas | Videojuego: Windows/PC y Android. PWA: navegador web. Aplicación Flutter: dispositivos móviles; las fuentes no confirman si su destino será Android, iOS o ambos. |
| Estado | En desarrollo. Los componentes tienen avances parciales reportados; la integración del ecosistema está pendiente. |

## 2. Descripción del proyecto

**Cowsmo: Space Rescue** propone una aventura 2.5D en la que Moo-ry explora territorios afectados por la contaminación, recupera materiales y busca rescatar a sus amigos. La experiencia integra exploración, recolección y restauración ambiental dentro de la progresión del videojuego.

El proyecto contempla complementar el videojuego con una PWA y una aplicación móvil. Estos productos se plantean como parte de un mismo ecosistema, con servicios compartidos para cuentas, perfiles, progreso y contenido. Su integración completa no está terminada.

## 3. Problemática y oportunidad

Las fuentes del proyecto presentan la contaminación, la acumulación de residuos y la degradación de los ecosistemas como problemáticas que motivan la propuesta. Cowsmo plantea abordarlas mediante una experiencia de entretenimiento que incorpora acciones de recolección, reutilización y recuperación de entornos.

La oportunidad consiste en comunicar esos temas mediante mecánicas y cambios visibles en el mundo del juego, además de ofrecer contenido complementario en los productos web y móviles. Esta es la intención de diseño: no se dispone aquí de estudios, encuestas ni mediciones que demuestren impacto educativo, cambios de conducta o resultados ambientales.

## 4. Objetivo general

Desarrollar un ecosistema multiplataforma compuesto por un videojuego 2.5D, una aplicación móvil y una PWA que combine entretenimiento interactivo con recursos educativos sobre reciclaje, economía circular y conservación ambiental.

## 5. Objetivos específicos

- Diseñar y desarrollar una aventura 2.5D con mecánicas de exploración, recolección de residuos y recuperación de entornos.
- Crear una aplicación móvil complementaria para consultar perfiles, estadísticas, progreso y contenido educativo.
- Crear una PWA para acceder a información del ecosistema, clasificaciones y recursos educativos.
- Definir servicios compartidos de autenticación y gestión de cuentas mediante una API.
- Diseñar el guardado y la sincronización del progreso entre productos.
- Definir y desarrollar reglas para puntuaciones y clasificaciones, sujetas a implementación y validación.
- Validar funcionamiento, integración y usabilidad mediante pruebas cuyos resultados deberán documentarse cuando se realicen.

Estos objetivos describen el propósito del proyecto, no entregables terminados.

## 6. Justificación

**Tecnológica.** El ecosistema permite explorar la interacción entre un videojuego y productos web y móviles con servicios compartidos. La arquitectura distribuida y la sincronización son objetivos técnicos; su implementación e integración deben completarse y verificarse.

**Educativa.** La propuesta sitúa temas ambientales en el contexto de la aventura y las mecánicas, con contenido complementario previsto para la PWA y la aplicación móvil. No se afirma que la experiencia haya producido aprendizaje medido.

**Ambiental.** La recolección, reutilización y restauración buscan hacer visible dentro del juego la relación entre las acciones del jugador y el estado del entorno. Se trata de una representación narrativa y de diseño, no de un impacto ambiental directo comprobado.

## 7. Público objetivo

Las fuentes presentan distintos segmentos; el público definitivo aún requiere validación.

| Fuente | Público descrito | Estado |
|---|---|---|
| README vigente | Presenta el proyecto de forma amplia, sin definir un rango de edad prioritario. | No delimita segmentos ni edades. |
| GDD | Jugadores casuales de 8 a 25 años con acceso a PC o dispositivos móviles | Público objetivo documentado en el diseño del videojuego; no es resultado de investigación de mercado. |
| Canvas profesional | Propone como público principal a jugadores de 8 a 17 años y secundario a jóvenes de 18 a 25; también considera docentes y compradores adultos | Propuesta de segmentación pendiente de validación. |

Debe acordarse el rango de edad prioritario y aclararse la diferencia entre jugadores, compradores, docentes y participantes en pruebas. No se dispone de datos de mercado que permitan confirmar tamaño, demanda o disposición de compra.

## 8. Alcance del proyecto

### Alcance conceptual

- Aventura protagonizada por Moo-ry, con exploración de Nébularis, recuperación de materiales y rescate de sus amigos.
- Recuperación ambiental como parte de la progresión y presentación visual del mundo.
- Ecosistema complementario para consultar información, perfiles, progreso y contenidos relacionados.

### Funcionalidades contempladas en el diseño

- **Videojuego:** movimiento y exploración, salto, interacción con el entorno, Pistola de Succión, recolección de residuos, limpieza, Bio-Bloom, Eco-Crafting y construcción de Cowsmo-1.
- **PWA y aplicación móvil:** acceso a perfiles, estadísticas, progreso, puntuaciones o clasificaciones y contenido educativo, según la definición funcional pendiente.
- **Servicios compartidos:** autenticación, cuentas, persistencia y sincronización entre productos.

Estas funciones están descritas en fuentes de diseño o planeación. Su inclusión en este apartado no certifica que estén desarrolladas.

### Límite del alcance

El GDD presenta cinco macro niveles como estructura narrativa completa. El Canvas y el cronograma mencionan integrar tres niveles para el alcance inicial del producto. Esto podría representar una selección de la estructura completa para el MVP, no necesariamente una contradicción. Sin embargo, las fuentes no confirman cuáles serían esos tres niveles ni el tratamiento de los restantes; esa relación y el alcance definitivo del MVP quedan pendientes de validación. Las funciones de la PWA y la aplicación móvil también requieren especificación y priorización.

## 9. Ecosistema del producto

El siguiente estado combina el diagnóstico compartido para el proyecto con el README. No se revalidó cada componente contra su código fuente durante la elaboración de este documento. La rama documental consultada contiene el README y recursos gráficos, por lo que no basta para certificar el estado ejecutable de todas las plataformas.

| Componente | Propósito | Estado reportado |
|---|---|---|
| Videojuego | Aventura 2.5D de exploración, recolección y restauración | Prototipo jugable parcial de un nivel reportado. No acredita despliegue ni validación del producto completo; el alcance del MVP sigue pendiente. |
| PWA | Acceso web a información, perfil y funciones complementarias | Navegación, perfil y algunas funciones parciales reportadas. No se acredita integración validada con el resto del ecosistema. |
| Aplicación móvil Flutter | Experiencia móvil complementaria | Desarrollo inicial y pantallas parciales reportadas. El sistema operativo de destino no está confirmado. |
| Backend y API | Servicios compartidos para clientes y datos | FastAPI reportado como funcional en un prototipo. Esto no demuestra integración completa con el videojuego, la PWA y Flutter ni un despliegue de producción. |
| MongoDB y MySQL | Persistencia de información del ecosistema y del videojuego | Implementación parcial reportada; el modelo y la distribución de datos requieren validación. |
| Integración | Cuentas, autenticación, datos y progreso compartidos | Integración completa entre plataformas pendiente. |

## 10. Tecnologías previstas

La tabla separa la referencia tecnológica documentada, el uso en prototipos reportado y la evidencia de despliegue o validación. El estado de prototipos procede del diagnóstico del proyecto; no se revalidó cada componente contra su código fuente durante esta tarea. No se cuenta aquí con evidencia de despliegues de producción ni de validación integral del ecosistema.

| Área | Selección o referencia vigente | Uso en prototipos reportado | Despliegue o validación |
|---|---|---|---|
| Videojuego | Unity 6 y C#; juego 2.5D; Windows/PC y Android | Prototipo parcial en Unity reportado. | Sin evidencia aquí de despliegue o validación completa. |
| Aplicación móvil | Flutter y Dart; el sistema operativo de destino está por confirmar | Pantallas iniciales reportadas. | Sin evidencia aquí de publicación o integración validada. |
| PWA | Stack seleccionado: React, TypeScript, Vite y Tailwind CSS. | Navegación, perfil y algunas funciones parciales reportadas; no se confirma el uso efectivo de cada tecnología en el prototipo. | Sin evidencia aquí de despliegue o integración validada. |
| Backend y API | Python y FastAPI | FastAPI funcional en un prototipo, según el estado reportado. | No acredita integración completa ni despliegue de producción; no hay evidencia de estos estados en las fuentes consultadas. |
| Autenticación | JWT con access token y refresh token como referencia para servicios compartidos | No se confirma su integración en los prototipos de las tres plataformas. | Integración y validación pendientes; no se afirma despliegue. |
| Datos | MongoDB como base principal de la API y MySQL para información estructurada del videojuego | Implementación parcial reportada; no se confirma el flujo integrado entre servicios. | Modelo, distribución de entidades e integración pendientes de validación. |
| Infraestructura | Docker; Docker Compose para desarrollo local y Google Cloud Run como destino previsto | No se confirma el uso en los prototipos consultados. | No hay evidencia aquí de un despliegue en Cloud Run ni de entornos integrados. |
| Gestión y control de versiones | Git, GitHub, Jira y SCRUM | Documentados en el README como herramientas y metodología de trabajo. | No representan por sí mismos evidencia de despliegue o validación del producto. |

El [diagrama editable vigente](recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) y su [PNG de consulta](Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) representan la arquitectura lógica prevista; no demuestran integraciones implementadas. El [JPG histórico](recursos/diagramas/Diagrama%20de%20Arquitectura.jpg) muestra una propuesta anterior con Node.js, Keycloak, Redis y alternativas de despliegue como AWS, DigitalOcean o Render. Esas tecnologías no deben tratarse como decisiones vigentes; Redis continúa como referencia presupuestaria provisional, pendiente de decisión.

## 11. Identidad y concepto narrativo

La dirección visual de Cowsmo se inspira en cartón corrugado, papel kraft y elementos construidos en capas, con ambientación espacial y personajes de estilo caricaturesco. Las imágenes existentes sirven como referencias visuales; no reemplazan una guía de arte completa.

En el GDD, Moo-ry es una vaca aventurera originaria de Verdalia que llega a Nébularis, un planeta asociado con la explotación industrial de recursos. El rey Malkor y la reina Veyra gobiernan ese entorno; los Nebulinos son sus habitantes y aparecen sometidos a trabajos en instalaciones contaminantes. La misión de Moo-ry incluye escapar, rescatar a sus amigos y contribuir a la recuperación de Verdalia.

La Pistola de Succión permite recoger residuos; Bio-Bloom representa visualmente la restauración de zonas; y Eco-Crafting reutiliza materiales para construir la nave Cowsmo-1. Estos elementos pertenecen al diseño narrativo y mecánico y no se presentan aquí como funcionalidades completamente implementadas. Esta sección ofrece solo una síntesis; la historia completa, la secuencia narrativa y el detalle de personajes se desarrollan en el [GDD del videojuego](./videojuego/gdd.md).

## 12. Estado y limitaciones

El proyecto permanece en desarrollo. Se reportan avances parciales en el prototipo del videojuego, la PWA, la aplicación Flutter, el backend y las bases de datos; la integración total y la validación del ecosistema siguen pendientes. No se incluyen resultados de pruebas, publicaciones, ventas ni mediciones de impacto.

La versión presupuestaria de trabajo presenta una **estimación de $350,000 MXN exclusivamente para desarrollo y lanzamiento**. No constituye una cotización comprobada ni un presupuesto definitivo. La operación anual está separada y queda pendiente de estimación y validación. El Canvas profesional contiene una estimación previa asociada a otro alcance; ambas fuentes deben reconciliarse sin tratar la cifra anterior como vigente.

### Decisiones y contradicciones pendientes

- **Público:** el README vigente presenta el proyecto de forma amplia, sin delimitar edades; el GDD define 8–25 años y el Canvas propone una segmentación de 8–17 y 18–25.
- **Niveles y MVP:** el GDD presenta cinco macro niveles para la estructura narrativa completa; el Canvas y el cronograma mencionan integrar tres en el alcance inicial. Podrían ser tres de los cinco, pero las fuentes no confirman cuáles ni cómo se relacionan. Debe definirse el alcance del MVP sin asumir que existe una contradicción.
- **Calendario:** el cronograma gráfico presenta cuatro meses sin año ni leyenda, mientras el presupuesto usa un horizonte relativo de diez meses. Ninguna referencia constituye una línea base aprobada.
- **Monetización:** las páginas del GDD presentan alternativas de anuncios/cosméticos y pago único; el Canvas propone un MVP gratuito y una etapa comercial sin anuncios con precios aún no validados. No hay un modelo comercial aprobado ni ingresos demostrados.
- **Arquitectura:** la referencia tecnológica actual contempla Unity 2.5D, la PWA con React/TypeScript/Vite/Tailwind CSS, Flutter, Python/FastAPI, MongoDB y MySQL. La selección tecnológica no demuestra su implementación ni la integración completa. El diagrama editable y el PNG muestran la arquitectura lógica prevista; el JPG conserva Node.js, Keycloak, Redis y proveedores de nube alternativos como referencia histórica. Redis no forma parte de la selección actual y sigue pendiente de decisión.
- **ODS:** algunos gráficos mencionan los ODS 12, 13 y 15, pero la documentación textual aún no fundamenta esa alineación. Se mantiene como propuesta pendiente de validación.
- **Presupuesto:** la versión de trabajo estima $350,000 MXN para desarrollo y lanzamiento; no es una cotización ni un presupuesto definitivo. La operación anual no está incluida y requiere estimación y validación. El alcance y las cifras del Canvas anterior deben reconciliarse.
- **Roles:** el README vigente no asigna responsabilidades nominales. La versión anterior del README, el organigrama y las fuentes históricas contienen asignaciones distintas que deben confirmarse; estas deben distinguirse de los perfiles de usuario del diagrama.
- **Narrativa:** este documento mantiene una síntesis. La historia, los actos, los niveles y los personajes se desarrollan en el [GDD vigente](./videojuego/gdd.md); las decisiones pendientes allí registradas requieren validación.
- **Evidencia técnica:** el estado parcial de los componentes es reportado; la rama documental consultada no permite comprobar por sí sola el funcionamiento, las pruebas ni la integración.

## 13. Documentación relacionada

### Fuentes y recursos disponibles

- [README del repositorio](../README.md).
- [Recursos gráficos y diagramas](recursos/).
- [Diagrama editable de arquitectura vigente](recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) y [PNG de consulta](Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) — arquitectura lógica prevista; no acreditan integración implementada.
- [Diagrama de Arquitectura.jpg](recursos/diagramas/Diagrama%20de%20Arquitectura.jpg) — referencia histórica con tecnologías anteriores; no representa la arquitectura vigente.
- [Business Model Canvas gráfico](recursos/diagramas/Business%20Model%20Canvas.jpg) — referencia documental; sus cifras y propuestas comerciales no sustituyen la actualización presupuestaria.
- [Cronograma del proyecto](recursos/diagramas/Cronograma%20del%20Proyecto.jpg) — planeación de referencia, no evidencia de fechas cumplidas.
- [Diagrama de roles de usuario](recursos/diagramas/Diagrama%20de%20Roles%20de%20Usuario.jpeg).
- [Estructura organizacional](recursos/diagramas/Estructura%20Organizacional.jpg).

El GDD original y el Canvas profesional se consultaron en el repositorio histórico; sus versiones documentales vigentes están disponibles en [GDD](./videojuego/gdd.md) y [modelo de negocio](./negocio/canvas.md). El DOCX del presupuesto revisado permanece como fuente de trabajo fuera del repositorio; su síntesis vigente está documentada en [presupuesto](./gestion/presupuesto.md).

### Documentación disponible

| Documento | Ubicación |
|---|---|
| Documento general del proyecto | Este archivo. |
| GDD del videojuego | [videojuego/gdd.md](./videojuego/gdd.md). |
| UX y navegación | [producto/ux-y-navegacion.md](./producto/ux-y-navegacion.md). |
| Arquitectura del ecosistema | [arquitectura/arquitectura.md](./arquitectura/arquitectura.md). |
| Modelo de negocio | [negocio/canvas.md](./negocio/canvas.md). |
| Presupuesto | [gestion/presupuesto.md](./gestion/presupuesto.md). |
| Planificación y cronograma | [gestion/planificacion-y-cronograma.md](./gestion/planificacion-y-cronograma.md). |
| Equipo y responsabilidades | [gestion/equipo-y-responsabilidades.md](./gestion/equipo-y-responsabilidades.md). |
| Calidad, pruebas y evidencias | [calidad/pruebas-y-evidencias.md](./calidad/pruebas-y-evidencias.md). |
| Catálogo de recursos gráficos | [recursos/catalogo-de-recursos.md](./recursos/catalogo-de-recursos.md). |

### Documentación pendiente

- Validar las hipótesis del modelo de negocio y acordar las decisiones pendientes de público, monetización y alcance del MVP.
- Definir una línea base de planificación y confirmar responsabilidades del equipo.
- Estimar por separado los costos de operación y mantenimiento anual.
- Ejecutar y documentar las pruebas propuestas; la documentación de calidad existe, pero no se reportan resultados de ejecución en este documento.
