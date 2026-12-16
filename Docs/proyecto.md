# Cowsmo: Space Rescue

> Documento general de referencia del proyecto.
> Actualizado: 15 de diciembre de 2026.

Este documento consolida la información general disponible sobre Cowsmo: Space Rescue. Distingue entre diseño documentado, tecnologías previstas, estado reportado y decisiones pendientes. La descripción de una función no implica que esté implementada ni validada.

## 1. Información general

| Elemento | Descripción |
|---|---|
| Nombre | Cowsmo: Space Rescue |
| Estudio | Orbital Create |
| Tipo de producto | Ecosistema de entretenimiento digital y educación ambiental |
| Categoría | Videojuego de aventura y plataformas 2.5D, acompañado por productos web y móviles |
| Plataformas contempladas | Videojuego: Windows/PC y Android. PWA: navegador web. Flutter incluye configuración Android; otros destinos requieren confirmación. |
| Estado | En desarrollo. Las fuentes PWA, Flutter, Unity y Backend están presentes. Sus clientes API no se validaron end-to-end; Unity aún no sincroniza progreso ni puntuaciones. |

## 2. Descripción del proyecto

**Cowsmo: Space Rescue** propone una aventura 2.5D en la que Moo-Ry explora territorios afectados por la contaminación, recupera materiales y busca rescatar a sus amigos. La experiencia integra exploración, recolección y restauración ambiental dentro de la progresión del videojuego.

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

El público objetivo general confirmado para el proyecto es de personas de **8 a 25 años**. Esta definición de alcance no representa un resultado de investigación de mercado ni valida demanda o disposición de compra.

| Fuente | Público descrito | Estado |
|---|---|---|
| Público general del proyecto | Personas de 8 a 25 años. | Decisión confirmada; no equivale a validación de mercado. |
| Segmentación interna del Canvas | 8–17 como segmento principal y 18–25 como segmento secundario. | División dentro del público general; su finalidad de priorización y validación comercial siguen por confirmar. |
| Otros grupos considerados | Docentes, estudiantes y personas adultas compradoras. | No sustituyen ni amplían por sí solos el público objetivo general de jugadores. |

Debe distinguirse entre jugadores, compradores, docentes y participantes en pruebas. No se dispone de datos de mercado que permitan confirmar tamaño, demanda o disposición de compra.

## 8. Alcance del proyecto

### Alcance conceptual

- Aventura protagonizada por Moo-Ry, con exploración de Nébularis, recuperación de materiales y rescate de sus amigos.
- Recuperación ambiental como parte de la progresión y presentación visual del mundo.
- Ecosistema complementario para consultar información, perfiles, progreso y contenidos relacionados.

### Funcionalidades contempladas en el diseño

- **Videojuego:** movimiento y exploración, salto, interacción con el entorno, Pistola de Succión, recolección de residuos, limpieza, Bio-Bloom, Eco-Crafting y construcción de Cowsmo-1.
- **PWA y aplicación móvil:** acceso a perfiles, estadísticas, progreso, puntuaciones o clasificaciones y contenido educativo, según la definición funcional pendiente.
- **Servicios compartidos:** autenticación, cuentas, persistencia y sincronización entre productos.

Estas funciones están descritas en fuentes de diseño o planeación. Su inclusión en este apartado no certifica que estén desarrolladas.

### Límite del alcance

El alcance general del videojuego contempla cinco macro niveles; la decisión confirmada establece que tres corresponden al MVP inicial y dos quedan fuera de ese MVP, aunque dentro del alcance general. Las fuentes disponibles no identifican cuáles son los tres macro niveles del MVP, por lo que la selección nominal sigue pendiente. Macro niveles, niveles jugables internos y secuencia narrativa no se consideran equivalentes. Las funciones de la PWA y la aplicación móvil también requieren especificación y priorización.

## 9. Ecosistema del producto

El siguiente estado combina decisiones del responsable, documentación e inspección estática de las fuentes de Backend, PWA, Flutter y Unity. No verifica ejecución, servicios ni integración en runtime.

| Componente | Propósito | Estado reportado |
|---|---|---|
| Videojuego | Aventura 2.5D de exploración, recolección y restauración | Proyecto Unity incorporado con escenas y scripts. No acredita despliegue ni validación del producto completo; el alcance del MVP sigue pendiente. |
| PWA | Acceso web a información, perfil y funciones complementarias | Navegación, perfil y algunas funciones parciales reportadas. Comunicación con FastAPI confirmada por el responsable; validación técnica pendiente. |
| Aplicación móvil Flutter | Experiencia móvil complementaria | Proyecto Flutter/Dart incorporado con configuración Android, cliente FastAPI y pruebas. Ejecución y validación técnica pendientes. |
| Backend y API | Servicios compartidos para clientes y datos | Fuentes FastAPI y PWA/Flutter presentes; Unity consulta health y catálogo. El estado técnico requiere validación en ejecución. |
| MongoDB Atlas y MySQL | MongoDB para documentos de cuenta y actividad; MySQL para catalogos y temporadas consultados por la API. | Conectores y consultas presentes en codigo, no ejecutados. Instalacion nueva: inicializador y seed alineados; `dbCowsmo.sql` contiene DROP y es solo un dump de referencia. | Detalles en [bases de datos](arquitectura/base-de-datos.md). |
| Integración | PWA/FastAPI, Flutter/FastAPI y Unity/FastAPI | Clientes API presentes en tres productos, con alcances diferentes. Unity no sincroniza progreso ni puntuaciones; ninguna integración fue probada end-to-end. |

## 10. Tecnologías previstas

La tabla separa la referencia tecnológica, lo que muestran las fuentes incorporadas y la evidencia de validación. La inspección fue estática; no se ejecutaron productos.

| Área | Selección o referencia vigente | Uso en prototipos reportado | Despliegue o validación |
|---|---|---|---|
| Videojuego | Unity 6000.6.2f1 y C#; juego 2.5D; Windows/PC y Android | Proyecto fuente presente; consultas de health y catálogo. | Editor compatible no disponible; build y progreso no verificados. |
| Aplicación móvil | Flutter/Dart; configuración Android presente | Fuentes, cliente API y pruebas presentes. | Launcher/análisis/tests bloqueados; no hay evidencia de publicación. |
| PWA | React, TypeScript, Vite y Tailwind CSS. | Fuentes, cliente API y tests del protocolo presentes. | TypeScript y 4 tests pasaron; build Vite bloqueado por `spawn EPERM`. |
| Backend y API | Python y FastAPI | Fuentes FastAPI presentes; rutas y configuración documentadas estáticamente. | No acredita operación en ejecución, integración completa ni despliegue productivo. |
| Autenticación | JWT con access token y refresh token | Backend implementa emisión y renovación; validación de ejecución/seguridad pendiente. | Sin pruebas de integración ni auditoría de seguridad. |
| Datos | MongoDB Atlas documental y MySQL relacional | Backend consulta catalogos y temporadas MySQL; instalacion nueva usa `init_mysql.sql` y `seed_mysql.sql`. | Sin ejecucion real. `dbCowsmo.sql` contiene DROP; no usar sobre datos existentes. |
| Infraestructura | Docker; Docker Compose para desarrollo local y Google Cloud Run como destino previsto | No se confirma el uso en los prototipos consultados. | No hay evidencia aquí de un despliegue en Cloud Run ni de entornos integrados. |
| Gestión y control de versiones | Git, GitHub, Jira y SCRUM | Documentados en el README como herramientas y metodología de trabajo. | No representan por sí mismos evidencia de despliegue o validación del producto. |

El diagrama editable vigente representa las relaciones observadas en las fuentes; no demuestra funcionamiento. Su exportación PNG es anterior a la revisión final y requiere actualización. El [JPG histórico](recursos/diagramas/Diagrama%20de%20Arquitectura.jpg) conserva Node.js, Keycloak, Redis y alternativas de despliegue anteriores; no son decisiones tecnológicas actuales. Redis permanece como referencia presupuestaria pendiente de decisión.

## 11. Identidad y concepto narrativo

La dirección visual de Cowsmo se inspira en cartón corrugado, papel kraft y elementos construidos en capas, con ambientación espacial y personajes de estilo caricaturesco. Las imágenes existentes sirven como referencias visuales; no reemplazan una guía de arte completa.

En el GDD, Moo-Ry es una vaca aventurera originaria de Verdalia que llega a Nébularis, un planeta asociado con la explotación industrial de recursos. El rey Malkor y la reina Veyra gobiernan ese entorno; los Nebulinos son sus habitantes y aparecen sometidos a trabajos en instalaciones contaminantes. La misión de Moo-Ry incluye escapar, rescatar a sus amigos y contribuir a la recuperación de Verdalia. Se adopta “Moo-Ry” como forma provisional del proyecto; el GDD también contiene la variante “Moo-ry”.

La Pistola de Succión permite recoger residuos; Bio-Bloom representa visualmente la restauración de zonas; y Eco-Crafting reutiliza materiales para construir la nave Cowsmo-1. Estos elementos pertenecen al diseño narrativo y mecánico y no se presentan aquí como funcionalidades completamente implementadas. Esta sección ofrece solo una síntesis; la historia completa, la secuencia narrativa y el detalle de personajes se desarrollan en el [GDD del videojuego](./videojuego/gdd.md).

## 12. Estado y limitaciones

El proyecto permanece en desarrollo. Las fuentes Unity, PWA, Flutter y Backend están incorporadas. La inspección encontró clientes PWA/Flutter y consultas Unity de health/catálogo, pero no validó los clientes contra servicios reales; Unity no implementa autenticación ni sincronización de progreso/puntuaciones. No se incluyen resultados de publicación, ventas ni mediciones de impacto.

La versión presupuestaria de trabajo presenta una **estimación de $350,000 MXN exclusivamente para desarrollo y lanzamiento**. No constituye una cotización comprobada ni un presupuesto definitivo. La operación anual está separada y queda pendiente de estimación y validación. El Canvas profesional contiene una estimación previa asociada a otro alcance; ambas fuentes deben reconciliarse sin tratar la cifra anterior como vigente.

### Decisiones y contradicciones pendientes

- **Público:** el rango general confirmado es 8–25. La segmentación 8–17/18–25 del Canvas se conserva como división interna; su finalidad de priorización comercial no está validada.
- **Niveles y MVP:** el alcance general incluye cinco macro niveles y el MVP inicial incluye tres; dos quedan fuera del MVP inicial. La selección nominal de esos tres requiere confirmación. El prototipo parcial reportado de un nivel no demuestra la implementación de los cinco ni del MVP completo.
- **Calendario y presupuesto:** el periodo oficial de ejecución documentado es de cuatro meses, septiembre–diciembre, sin año confirmado. El presupuesto usa un horizonte relativo de diez meses para dimensionar fases y recursos; las fuentes no explican cómo se relaciona con el periodo oficial. Se conservan ambas referencias y queda pendiente la decisión de reprogramación o justificación.
- **Monetización:** las páginas del GDD presentan alternativas de anuncios/cosméticos y pago único; el Canvas propone un MVP gratuito y una etapa comercial sin anuncios con precios aún no validados. No hay un modelo comercial aprobado ni ingresos demostrados.
- **Arquitectura:** las fuentes incorporan Unity 2.5D, PWA React/TypeScript/Vite/Tailwind CSS, Flutter, Python/FastAPI, MongoDB Atlas y MySQL. Los clientes API fueron inspeccionados estáticamente; no se validó su operación integrada. El diagrama actual refleja las rutas de código y sus límites; el JPG histórico conserva tecnologías alternativas que no son decisiones actuales. Redis sigue pendiente de decisión.
- **ODS:** algunos gráficos mencionan los ODS 12, 13 y 15, pero la documentación textual aún no fundamenta esa alineación. Se mantiene como propuesta pendiente de validación.
- **Presupuesto:** la versión de trabajo estima $350,000 MXN para desarrollo y lanzamiento; no es una cotización ni un presupuesto definitivo. La operación anual no está incluida y requiere estimación y validación. El alcance y las cifras del Canvas anterior deben reconciliarse.
- **Roles:** las atribuciones del README histórico y del organigrama difieren. La propuesta comparativa se mantiene como pendiente de aprobación en [equipo y responsabilidades](gestion/equipo-y-responsabilidades.md); no representa asignaciones definitivas.
- **Narrativa:** este documento mantiene una síntesis. La historia, los actos, los niveles y los personajes se desarrollan en el [GDD vigente](./videojuego/gdd.md); las decisiones pendientes allí registradas requieren validación.
- **Evidencia técnica:** la inspección estática de fuentes permite inventariar implementación, pero no verificar ejecución, resultados de pruebas ni funcionamiento de las integraciones.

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
# Estado de las fuentes de implementación

El repositorio incluye proyectos fuente de Backend FastAPI, PWA React, Flutter/Dart y Unity/C#. Esta inspección confirma estructura, manifests, rutas y algunos clientes API; no equivale a validar compilaciones, servicios ni integración de extremo a extremo. Las ubicaciones de Flutter y Unity y sus límites se describen en los README de cada plataforma.

MongoDB Atlas remains the documented choice. MySQL new installation uses `init_mysql.sql` and `seed_mysql.sql`; `dbCowsmo.sql` is a reference dump containing DROP, not a safe install procedure. See [architecture](arquitectura/arquitectura.md) and [database](arquitectura/base-de-datos.md).
