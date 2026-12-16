# Game Design Document — Cowsmo: Space Rescue

> Documento de diseño del videojuego.
> Fuente principal: GDD original de 2026.
> Estado de este documento: consolidación del diseño disponible; no certifica implementación.

Este GDD consolida el diseño del videojuego a partir del documento original, el README, los recursos de diseño y el documento general del proyecto. Las mecánicas y escenarios descritos representan diseño documentado, salvo donde se indique expresamente un prototipo reportado. Los datos no especificados en las fuentes se mantienen como pendientes.

Para la descripción del ecosistema, la arquitectura general y sus decisiones transversales, consulta el [documento general del proyecto](../proyecto.md).

## 1. Información general del videojuego

| Elemento | Información documentada |
|---|---|
| Título | Cowsmo: Space Rescue |
| Género | Plataformas 2.5D; el GDD también lo describe como arcade de limpieza y recolección sostenible (*Eco-Collectathon*). |
| Motor previsto | Unity 6, según la portada del GDD. |
| Plataformas del videojuego | PC/Windows y Android, de acuerdo con el GDD y el README. |
| Público definido en el GDD | Jugadores casuales de 8 a 25 años, con interés en plataformas, humor, recolección y temas ambientales. Es una definición de diseño, no una segmentación validada. |
| Estado de diseño | El GDD presenta una propuesta conceptual y técnica de 2026. El proyecto reporta un prototipo parcial de un nivel; ese estado no se verificó contra el código en esta consolidación. |

El GDD menciona entradas de teclado y controles táctiles, pero no especifica sistemas operativos móviles, requisitos mínimos de hardware, resolución, frecuencia de cuadros ni asignación concreta de botones.

## 2. Concepto y descripción

Cowsmo: Space Rescue es una aventura de plataformas 2.5D protagonizada por Moo-Ry. La persona que juega avanza por escenarios industriales contaminados, recolecta residuos electrónicos mediante la Pistola o Imán de Succión, limpia zonas y repara sistemas. Los materiales recuperados sirven, dentro del diseño, para construir el cohete Cowsmo-1 y continuar la misión de rescate.

La cámara se describe sobre rieles: los escenarios combinan perspectiva tridimensional con desplazamiento en un plano 2D. La limpieza tiene una representación visual mediante el medidor de limpieza y el efecto Bio-Bloom. El GDD plantea que las acciones de reciclaje y restauración formen parte de la progresión, en lugar de limitarse a mensajes externos al juego.

## 3. Objetivos y experiencia del jugador

### Objetivos de diseño

- Guiar a Moo-Ry por la estructura narrativa de Verdalia y Nébularis.
- Enseñar mediante el juego la recolección y reutilización de residuos electrónicos descritas en el GDD.
- Hacer que la limpieza y reparación de sistemas se reflejen en el estado visual del entorno.
- Usar los materiales recuperados para avanzar en la construcción del Cowsmo-1.
- Desarrollar una aventura de plataformas, exploración y desafíos ambientales para PC y Android.

Estos son objetivos de diseño; no hay resultados de aprendizaje o impacto ambiental medidos.

### Ciclo de juego descrito

1. Explorar el escenario 2.5D.
2. Atraer o aspirar E-Waste y limpiar residuos o derrames.
3. Desactivar fuentes de contaminación y reparar sistemas cuando el nivel lo plantea.
4. Elevar el medidor de limpieza y mostrar la transformación Bio-Bloom.
5. Clasificar y reutilizar materiales en el taller para avanzar la construcción del Cowsmo-1.

La secuencia resume la dinámica del GDD; no define tiempos, cantidades ni condiciones numéricas para completar cada paso.

## 4. Historia y universo narrativo

El GDD organiza la historia en once actos. La siguiente síntesis conserva su secuencia sin ampliar escenas, diálogos ni motivaciones no descritas:

1. **El planeta verde — Verdalia:** Moo-Ry vive en un planeta cuyos habitantes reciclan, reutilizan tecnología y emplean energías limpias.
2. **Los visitantes de Nébularis:** el rey Malkor y la reina Veyra, tras agotar recursos en Nébularis, empiezan a enviar chatarra tecnológica a Verdalia.
3. **Los amigos desaparecidos:** los gobernantes secuestran a recicladores e ingenieros de Verdalia, entre ellos amigos de Moo-Ry. Al investigar una nave oculta, Moo-Ry activa un sistema de absorción y es capturada con sus compañeros.
4. **El planeta de los Nebulinos:** durante el transporte, Moo-Ry y sus compañeros reciben trajes y herramientas para clasificar residuos. La expulsión accidental de carga deja a Moo-Ry en Nébularis.
5. **El laboratorio destruido:** Moo-Ry aprende a usar la Pistola de Succión, recupera componentes, repara máquinas y encuentra información sobre la Base Central de Lanzamiento.
6. **El gran lago contaminado:** repara sistemas de filtración, cierra tuberías y recupera componentes para la propulsión.
7. **La Base Central y Recon-X:** Moo-Ry enfrenta al guardián Recon-X y descubre que sus amigos serán trasladados al Carguero Central.
8. **Construyendo el Cowsmo-1:** reutiliza materiales y procesa residuos para construir su nave.
9. **La estación central:** atraviesa áreas con plasma y torretas para liberar a sus amigos y a los Nebulinos atrapados.
10. **El colapso del Carguero:** desactiva el núcleo energético y escapa con los liberados antes del colapso.
11. **Regreso a Verdalia y final:** los habitantes de Verdalia ayudan a los Nebulinos a limpiar Nébularis. El final plantea que la misión de Moo-Ry continuará con la restauración de la galaxia.

Esta síntesis no añade escenas ni diálogos. Las fuentes consultadas no contienen un guion dialogado; la secuencia narrativa definitiva y cualquier diálogo deberán documentarse en futuras revisiones del GDD. *(GDD, pp. 7–8.)*

## 5. Personajes principales y secundarios

| Personaje o grupo | Función descrita en las fuentes | Límites de la información disponible |
|---|---|---|
| **Moo-Ry** | Protagonista y heroína de Verdalia; aventurera e ingeniosa. Utiliza traje espacial, jetpack con módulo de propulsión y Pistola/Imán de Succión. | Se adopta “Moo-Ry” como forma provisional, coherente con la denominación confirmada del proyecto; la fuente GDD también presenta “Moo-ry”. No se especifican estadísticas, atributos numéricos ni progresión de habilidades. |
| **Rey Malkor** | Gobernante de Nébularis y antagonista de la historia; se le describe como un gato interesado en la tecnología y los recursos. | La entrada de “Enemigos” del GDD usa la variante “Malkore”. No se describen patrones de combate. |
| **Reina Veyra** | Gobernante de Nébularis; controla la producción y los sistemas industriales y energéticos. | No se describen patrones de combate ni una confrontación jugable específica. |
| **Nebulinos** | Habitantes nativos pequeños, descritos como pacíficos y sometidos a trabajos forzados. | Aunque aparecen bajo el encabezado “Enemigos” del GDD, la descripción no los presenta como adversarios hostiles. |
| **Nebulos** | Variante de mayor tamaño y fuerza de los habitantes de Nébularis, obligada a realizar trabajos pesados. | No se especifican acciones hostiles ni mecánicas de combate propias. |
| **Recon-X** | Dron o robot guardián defectuoso que ataca a Moo-Ry y puede convertirse en E-Waste recuperable. | El GDD lo llama “enemigo básico” en la p. 12 y lo presenta como primera gran batalla contra un jefe en la p. 13. Su clasificación requiere resolución. |
| **Amigos de Moo-Ry** | Recicladores e ingenieros capturados y trasladados; su rescate impulsa la trama. | No se proporcionan nombres ni diseños individuales en el texto consultado. |

### Nomenclatura provisional y ambigüedades

| Elemento | Forma provisional de referencia | Variante o ambigüedad registrada | Estado |
|---|---|---|---|
| Protagonista | Moo-Ry | El GDD y el dump MySQL contienen también `Moo-ry`. | Se usa Moo-Ry en la prosa documental; no se modifican fuentes originales. |
| Rey antagonista | Malkor | El GDD contiene la variante `Malkore`. | Malkor es la forma predominante; confirmar antes de cerrar la nomenclatura. |
| Nave | Cowsmo-1 | Un encabezado del GDD escribe `Cosmo1`. | Cowsmo-1 es la forma predominante; confirmar la forma canónica. |
| Recon-X | Dron/robot guardián antagonista | El GDD lo denomina enemigo básico y también lo presenta como jefe. | La clasificación funcional está pendiente. |
| Ubicación final | Estación Central (título del macro nivel) | El relato también menciona Carguero Central. | No se determina si son nombres del mismo sitio o entidades diferentes. |

Las imágenes de personajes del GDD son referencias de diseño. Su presencia no demuestra que estén implementadas como personajes jugables.

## 6. Mundos y escenarios

| Mundo o escenario | Descripción según el GDD |
|---|---|
| **Verdalia** | Planeta de origen de Moo-Ry, descrito como verde y organizado alrededor de reciclaje, reutilización y energías limpias. |
| **Nébularis** | Planeta de los Nebulinos y Nebulos, transformado por la explotación de recursos, minas, fábricas y residuos tecnológicos. |
| **Laboratorio Destruido** | Instalaciones abandonadas donde Moo-Ry aprende sobre la Pistola de Succión, recupera piezas, repara maquinaria y encuentra registros de la base de lanzamiento. |
| **Lago Contaminado** | Zona industrial con aceite y sustancias tóxicas; plantea reparar filtros y cerrar tuberías. |
| **Base Central** | Instalación industrial con cintas transportadoras, prensas y almacenes de chatarra; allí se obtienen componentes y aparece Recon-X. |
| **Taller de construcción** | Espacio entre niveles dedicado a clasificar materiales y ensamblar el Cowsmo-1. |
| **Estación Central / Carguero Central** | Escenario de rescate con torretas, barreras de plasma, jaulas de energía y un núcleo central. El GDD emplea ambos nombres; la relación y denominación canónica quedan pendientes. |

## 7. Estructura de niveles y progresión

El diseño general contempla **cinco macro niveles** que organizan la progresión del videojuego. La decisión vigente establece que **tres de esos cinco macro niveles corresponden al MVP inicial** y que los otros dos pertenecen al alcance general, fuera del MVP inicial. Las fuentes disponibles no nombran cuáles tres se incluyen; su selección concreta sigue pendiente de confirmación. La numeración de estos macro niveles no debe confundirse con actos narrativos, niveles jugables internos ni con la cantidad de niveles que se ofrecería en una propuesta comercial.

| Orden | Macro nivel del alcance general | Propósito y desafíos descritos | Relación con MVP inicial |
|---:|---|---|
| 1 | **Laboratorio Destruido** | Tutorial y exploración inicial. Moo-Ry aprende la Pistola de Succión, recoge las primeras piezas de E-Waste, repara maquinaria y obtiene registros sobre la Base Central de Lanzamiento. | Parte de los cinco; inclusión en MVP por confirmar. |
| 2 | **Lago Contaminado** | Plataformas y puzles ambientales en una zona industrial. Evitar sustancias peligrosas, cerrar tuberías y reparar filtros para aumentar el medidor de limpieza y activar Bio-Bloom. | Parte de los cinco; inclusión en MVP por confirmar. |
| 3 | **Base Central** | Cintas transportadoras, prensas y almacenes de chatarra. Recuperar componentes del cohete y enfrentar a Recon-X utilizando el entorno contra sus embestidas y ataques de área. | Parte de los cinco; inclusión en MVP por confirmar. |
| 4 | **Construcción del Cowsmo-1** | Nivel de taller e internivel para clasificar materiales, procesar residuos y ensamblar la nave. El encabezado del GDD escribe “Construcción Cosmo1”; la forma “Cowsmo-1” aparece en otras páginas. | Parte de los cinco; inclusión en MVP por confirmar. |
| 5 | **Estación Central** | Rescate a bordo del Carguero Central: esquivar torretas y barreras de plasma, liberar a los cautivos y desactivar el núcleo antes del colapso. | Parte de los cinco; inclusión en MVP por confirmar. |

### Relación con el MVP

La decisión del responsable confirma el alcance de tres macro niveles para el MVP inicial, dentro de los cinco del videojuego. Falta asignar esos tres al listado anterior. Hasta esa selección, los cinco permanecen como alcance general de diseño y ninguno debe presentarse como completo o implementado. El documento también contiene una secuencia de hitos narrativos; no la clasifica como una estructura de actos aprobada.

El GDD también propone, en su apartado de monetización, una descarga móvil con dos niveles iniciales gratuitos y el desbloqueo de los restantes. Es una propuesta comercial distinta del alcance del MVP de tres macro niveles y no define qué macro niveles se incluyen técnicamente. *(GDD, pp. 13, 18–19; Canvas profesional.)*

## 8. Mecánicas principales

| Mecánica | Diseño documentado | Lo que no está especificado |
|---|---|---|
| Exploración 2.5D | Desplazamiento en un plano 2D con perspectiva 3D y cámara sobre rieles. | Velocidad, límites de cámara, saltos o reglas físicas detalladas. |
| Succión y recolección | La Pistola/Imán de Succión atrae basura electrónica y permite aspirar residuos. | Alcance, capacidad, consumo, mejoras o tipos de interacción cuantificados. |
| Limpieza | Limpiar derrames que dañan o frenan a Moo-Ry; retirar fuentes de contaminación. | Daño, ralentización, tolerancia y condiciones de fallo. |
| Reparación ambiental | Desactivar trampas de gas o aceite, cerrar tuberías y reparar filtros o maquinaria en los escenarios que lo requieren. | Secuencias de interacción y reglas completas de reparación. |
| Restauración Bio-Bloom | El medidor de limpieza aumenta y el entorno cambia visualmente de gris/tóxico a verde/limpio. | Fórmula, umbrales, ritmo y consecuencias exactas del porcentaje. |
| Eco-Crafting | Clasificar y reutilizar materiales en el taller para ensamblar componentes del cohete y procesar residuos para combustible. | Recetas, cantidades, interfaz y requisitos de cada componente. |
| Topetazo contra Recon-X | El GDD describe que un topetazo puede derribar al dron; después queda como bloque de E-Waste aspirables. | Alcance, animación, frecuencia de uso y balance de combate. |

Las mecánicas son parte del diseño escrito; no se afirma que todas estén implementadas. *(GDD, pp. 5, 12–13.)*

## 9. Controles y sistema de interacción

El GDD plantea controles para teclado y para interfaces táctiles, con desplazamiento 2.5D y cámara sobre rieles. Describe acciones de succión, limpieza, reparación y el topetazo utilizado contra Recon-X.

No se proporciona un mapa de botones, gestos táctiles, combinaciones, configuración de accesibilidad ni diferencias de control por plataforma. Esos elementos deben definirse antes de presentar los controles como especificación lista para producción. La descripción de controles ágiles e intuitivos es una intención del GDD, no un resultado de pruebas de usabilidad. *(GDD, pp. 4–5, 12.)*

## 10. Objetos, herramientas y recursos

| Elemento | Uso descrito |
|---|---|
| Traje espacial | Permite a Moo-Ry desenvolverse en Nébularis, según la historia. |
| Jetpack con módulo de propulsión | Equipo de Moo-Ry; el GDD no detalla controles, combustible ni especificaciones. |
| Pistola/Imán de Succión | Atraer o aspirar chatarra electrónica y otros residuos. |
| E-Waste | Residuos electrónicos recolectables; el GDD describe que Recon-X derrotado se convierte en un bloque aspirable. |
| Metal, baterías y polímeros | Materiales que se clasifican y reutilizan en Eco-Crafting. |
| Combustible ecológico | Resultado descrito del procesamiento de residuos para la nave. |
| Componentes del Cowsmo-1 | Piezas recuperadas y ensambladas para construir la nave y avanzar la historia. |

El GDD no especifica capacidades de inventario, pesos, rareza, cantidades por nivel ni valores de intercambio. *(GDD, pp. 5, 7–9, 12–13.)*

## 11. Enemigos y desafíos

### Enemigos y personajes antagonistas

- **Recon-X:** dron chatarrero/robot guardián defectuoso. El relato le atribuye embestidas y disparos; la descripción del enemigo indica que vuela y expulsa pequeñas chispas contaminantes. Al recibir un topetazo cae y se convierte en E-Waste recolectable. Su papel como enemigo básico o jefe está pendiente de unificación.
- **Malkor y Veyra:** antagonistas de la historia vinculados con la explotación de Nébularis. No se especifican IA, patrones de ataque ni combates directos.
- **Nebulinos y Nebulos:** habitantes sometidos, descritos como pacíficos o forzados a trabajos peligrosos. No se les asignan mecánicas hostiles en la descripción; su clasificación bajo “Enemigos” requiere revisión editorial.

### Peligros ambientales y obstáculos

El GDD menciona derrames de aceite y tóxicos que dañan o frenan a Moo-Ry, trampas de gas o aceite, tuberías de emisión, filtros de agua, cintas transportadoras, prensas, torretas de gas, barreras de plasma, jaulas de energía y un núcleo central. Se describen como elementos de niveles; no se detallan sus reglas completas, daño ni condiciones de derrota.

## 12. Sistema de puntuación y progreso

- El **Medidor de Limpieza (%)** representa el avance de limpieza y está asociado con la transformación visual Bio-Bloom.
- La recolección de materiales contribuye a la construcción del cohete. El bloque de Recon-X convertido en E-Waste puede aspirarse para sumar puntos y materiales.
- La progresión narrativa recorre los cinco macro niveles descritos en el apartado 7; la selección de niveles para el MVP continúa pendiente.
- El README vigente menciona puntuaciones y clasificaciones como capacidades del ecosistema, pero no define sus reglas de cálculo. Las fuentes consultadas no establecen como decisión aprobada conservar la mejor puntuación por nivel, sumar puntuaciones ni resolver empates por tiempo; cualquier fórmula y su relación con el videojuego requieren definición.

No se especifican valores de puntos, fórmula total, temporizadores, rangos, recompensas ni umbrales de limpieza. *(GDD original, pp. 5 y 12.)*

## 13. Dirección artística y diseño visual

El proyecto define una dirección artesanal inspirada en cartón corrugado, papel kraft, elementos construidos en capas y personajes caricaturescos. El README describe una presentación espacial tipo maqueta/stop-motion y distingue visualmente los entornos contaminados de los restaurados. Los recursos gráficos disponibles son referencias de identidad y paleta, no una especificación de renderizado final.

El GDD contiene hojas conceptuales de Moo-Ry, habitantes y enemigos, además de storyboards para los cinco macro niveles. Los diagramas son materiales de diseño, no evidencia de escenas terminadas. Recursos visuales relacionados:

- [Moo-Ry e identidad](../recursos/identidad/referencias-visuales/Protagonista%20e%20Identidad%20%28Moo-Ry%20%26%20Logo%29.png)
- [Verdalia y Bio-Bloom](../recursos/identidad/referencias-visuales/Entorno%20Limpio%20%26%20Bio-Bloom%20%28Verdalia%20_%20Planeta%20Restaurado%29.png)
- [Nébularis y chatarra](../recursos/identidad/referencias-visuales/Entorno%20Contaminado%20%26%20Chatarra%20%28N%C3%A9bularis%20_%20Dominio%20Industrial%29.png)
- [Concepto de interfaz y materiales](../recursos/identidad/referencias-visuales/Interfaz%20de%20Usuario%20%26%20Materiales%20Teatrales%20%28UI%20_%20HUD%29.png)

Las referencias cromáticas conservan la identidad existente; no constituyen una guía completa de color, iluminación, animación o efectos.

## 14. Diseño de audio

El GDD consultado no especifica música, efectos, voz, ambiente sonoro ni criterios de mezcla. No se define un diseño de audio en este documento; su tratamiento queda pendiente de fuentes y decisiones futuras.

## 15. Interfaz y experiencia de usuario

El elemento de interfaz de juego mencionado explícitamente en el GDD es el Medidor de Limpieza (%). No se describen pantallas de menú, HUD completo, inventario, pausa, tutorial visual ni accesibilidad.

Existe un diagrama de sketches que agrupa pantallas del videojuego y de otras plataformas. Debe usarse como referencia conceptual de navegación; no confirma que esas pantallas estén implementadas ni sustituye una especificación de interfaz del videojuego. Las referencias de pantallas y navegación compartida se organizan en el [documento de UX y navegación](../producto/ux-y-navegacion.md); los detalles de interfaz específicos del videojuego que aún no estén definidos permanecen pendientes.

## 16. Plataformas y requisitos técnicos

| Aspecto | Información respaldada | Pendiente |
|---|---|---|
| Motor y lenguaje | Unity 6, según el GDD; C# figura como lenguaje del videojuego en el README. | Configuración exacta del proyecto y versiones. |
| Presentación | Plataformas 2.5D, con perspectiva tridimensional y desplazamiento 2D sobre rieles. | Cámara, resolución y requisitos de rendimiento. |
| Plataformas del videojuego | PC/Windows y Android, según el GDD y el README. | Versiones mínimas de sistema operativo y dispositivos compatibles. |
| Entrada | Teclado y pantalla táctil se mencionan como modalidades previstas. | Asignación de controles y comportamiento por dispositivo. |
| Requisitos de hardware | No se encontraron especificaciones mínimas o recomendadas en las fuentes consultadas. | CPU, GPU, memoria, almacenamiento y requisitos de conectividad. |

La aplicación Flutter y la PWA pertenecen al ecosistema, pero no son plataformas de ejecución del videojuego. El sistema operativo concreto de la aplicación Flutter no queda definido por este GDD.

## 17. Estado de implementación

El GDD documenta diseño conceptual y visual, no certifica implementación. El estado compartido del proyecto reporta un prototipo jugable parcial del videojuego con un nivel. Ese reporte no se verificó contra el código fuente durante esta redacción; no se afirma que los cinco macro niveles, las mecánicas, el audio, las pruebas o una publicación estén completos. El alcance aprobado para el MVP es de tres macro niveles; la selección nominal está pendiente.

Las ilustraciones, storyboards y menciones de herramientas describen el diseño. Para actualizar este estado se requiere contrastarlo con el proyecto ejecutable y registrar qué mecánicas y escenas están realmente disponibles.

## 18. Pruebas y aspectos pendientes

El GDD y el README proponen áreas de prueba, pero las fuentes consultadas no aportan resultados, métricas ni informes de pruebas ejecutadas. Quedan pendientes:

- Seleccionar, entre los cinco macro niveles, cuáles tres corresponden al MVP inicial.
- Confirmar la clasificación de Recon-X como enemigo básico, jefe o ambas cosas en fases distintas.
- Confirmar las formas canónicas “Malkor” frente a “Malkore” y “Cowsmo-1” frente a “Cosmo1”; se usa “Moo-Ry” como forma provisional conforme a la denominación del proyecto, aunque el GDD también contiene “Moo-ry”.
- Aclarar la relación entre Estación Central y Carguero Central.
- Especificar controles por plataforma, HUD, inventario, fórmulas de puntuación y umbrales del Medidor de Limpieza.
- Definir recetas, cantidades y reglas de Eco-Crafting, además de los patrones de enemigos y peligros.
- Determinar requisitos de hardware y sistemas operativos, así como diseño de audio si se decide incluirlo.
- Ejecutar y documentar pruebas de controles, mecánicas, progresión, rendimiento y compatibilidad; no se reportan resultados actuales.
- Resolver la estrategia comercial: el GDD presenta alternativas de distribución y monetización, no decisiones aprobadas ni ventas confirmadas.

Hasta cerrar estas decisiones, este documento conserva el diseño existente y no amplía el alcance con mecánicas o requisitos supuestos.
