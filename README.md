# Cowsmo: Space Rescue

**Orbital Create** · Videojuego y ecosistema de entretenimiento educativo

![Portada conceptual de Cowsmo: Space Rescue](Docs/recursos/identidad/Portada%20del%20juego.jpeg)

> Índice maestro del proyecto. La descripción de una tecnología, función o arquitectura no implica que esté implementada, integrada o validada.

## Índice

1. [Identificación del proyecto](#identificacion)
2. [Descripción general](#descripcion)
3. [Problema y propuesta de solución](#problema)
4. [Objetivos](#objetivos)
5. [Características principales](#caracteristicas)
6. [Ecosistema de productos](#ecosistema)
7. [Tecnologías y herramientas](#tecnologias)
8. [Arquitectura general](#arquitectura)
9. [Estado actual del desarrollo](#estado)
10. [Estructura del repositorio](#estructura)
11. [Documentación del proyecto](#documentacion)
12. [Recursos gráficos y diagramas](#recursos)
13. [Instalación y ejecución](#ejecucion)
14. [Pruebas y validación](#pruebas)
15. [Planificación y próximos pasos](#planificacion)
16. [Licencia](#licencia)
17. [Contacto](#contacto)

<a id="identificacion"></a>
## 1. Identificación del proyecto

| Dato | Descripción |
|---|---|
| Nombre | Cowsmo: Space Rescue |
| Estudio | Orbital Create |
| Tipo | Ecosistema de entretenimiento interactivo y educación ambiental |
| Producto principal | Videojuego de aventura y plataformas 2.5D |
| Estado | En desarrollo; prototipos parciales reportados e integración entre productos pendiente |

<a id="descripcion"></a>
## 2. Descripción general

Cowsmo: Space Rescue propone una aventura protagonizada por Moo-ry, quien explora territorios contaminados, recupera materiales, restaura entornos y busca rescatar a sus amigos. El videojuego se complementa con una PWA y una aplicación móvil Flutter, además de servicios compartidos previstos para cuentas, datos y progreso.

La documentación separa diseño, estado reportado y decisiones pendientes. No presenta impacto educativo, ambiental o comercial como resultado comprobado. Consulta el [documento general del proyecto](Docs/proyecto.md) para el alcance y contexto completo.

<a id="problema"></a>
## 3. Problema y propuesta de solución

El proyecto toma como motivación la contaminación, la acumulación de residuos y la degradación de los ecosistemas. Propone abordar estos temas mediante una experiencia de juego en la que la recolección, reutilización y restauración ambiental se incorporan a la narrativa y a las mecánicas; los productos web y móviles contemplan contenido complementario.

Esta es una propuesta de diseño. Las fuentes disponibles no incluyen estudios que validen la magnitud del problema para el público objetivo, el aprendizaje obtenido o un impacto ambiental directo.

<a id="objetivos"></a>
## 4. Objetivos

- Desarrollar un videojuego 2.5D con exploración, recolección de residuos y recuperación de entornos.
- Complementar el juego con productos web y móviles para perfiles, progreso y contenido educativo, sujeto a especificación.
- Diseñar servicios compartidos para cuentas, puntuaciones y sincronización de progreso.
- Validar funcionamiento, integración y usabilidad mediante pruebas cuyos resultados se documenten cuando se realicen.

Los objetivos detallados están en [Docs/proyecto.md](Docs/proyecto.md); el diseño narrativo y mecánico, en el [GDD](Docs/videojuego/gdd.md).

<a id="caracteristicas"></a>
## 5. Características principales

El diseño del videojuego contempla exploración 2.5D, recuperación de residuos electrónicos con la Pistola o Imán de Succión, limpieza y reparación de sistemas, la transformación visual Bio-Bloom y Eco-Crafting para construir la nave Cowsmo-1. Perfiles, progreso, puntuaciones, clasificaciones y contenido educativo se describen como capacidades del ecosistema, con alcance e integración pendientes.

Las mecánicas, pantallas y servicios descritos son referencias de diseño; no se consideran funcionalidad verificada por aparecer en la documentación. Para el detalle, consulta el [GDD](Docs/videojuego/gdd.md), [UX y navegación](Docs/producto/ux-y-navegacion.md) y [arquitectura](Docs/arquitectura/arquitectura.md).

<a id="ecosistema"></a>
## 6. Ecosistema de productos

| Componente | Propósito contemplado | Plataformas | Estado reportado |
|---|---|---|---|
| Videojuego Unity | Aventura 2.5D de exploración, recolección y restauración ambiental. | PC/Windows y Android. | Prototipo jugable parcial de un nivel. |
| PWA | Funciones web complementarias, como perfil, progreso y contenidos por definir. | Navegador web. | Navegación, perfil y algunas funciones parciales. |
| Aplicación Flutter | Experiencia móvil complementaria. | Dispositivos móviles; el sistema operativo objetivo no está confirmado. | Desarrollo inicial y pantallas parciales. |
| Backend y datos | API y persistencia compartida para los productos. | FastAPI, MongoDB y MySQL previstos. | Prototipo FastAPI funcional e implementación parcial de bases de datos reportados; integración completa pendiente. |

Estos estados proceden de la documentación del proyecto y no se revalidaron contra builds durante esta actualización.

<a id="tecnologias"></a>
## 7. Tecnologías y herramientas

| Área | Referencia tecnológica | Estado y límites |
|---|---|---|
| Videojuego | Unity 6 y C# | Prototipo parcial reportado; no se verifica aquí la compilación. |
| PWA | React, TypeScript, Vite y Tailwind CSS | Stack seleccionado; el uso efectivo de cada tecnología en el prototipo no está confirmado. |
| Aplicación móvil | Flutter y Dart | Desarrollo inicial reportado; sistema operativo objetivo pendiente. |
| Backend/API | Python y FastAPI | Prototipo funcional reportado; no demuestra integración con todos los clientes. |
| Persistencia | MongoDB para datos de API, contenido y clasificaciones; MySQL para datos estructurados del videojuego | Implementación parcial reportada; esquemas y distribución de datos pendientes. |
| Autenticación | JWT con Access Token y Refresh Token | Diseño previsto, no integración terminada. |
| Desarrollo local | Docker Compose | Previsto; no se encontró configuración que permita verificar su uso. |
| Despliegue | Google Cloud Run | Destino contemplado; no se confirma despliegue productivo. |
| Colaboración | Git, GitHub, Jira y SCRUM | Mencionados en el README como herramientas o referencias; el uso operativo actual no está acreditado. |

La arquitectura vigente se detalla en [Docs/arquitectura/arquitectura.md](Docs/arquitectura/arquitectura.md) y se representa visualmente a continuación. El diagrama gráfico histórico conserva alternativas como Node.js, Keycloak y Redis, por lo que no debe leerse como la arquitectura actual.

<a id="arquitectura"></a>
## 8. Arquitectura general

El diseño conecta el videojuego, la PWA y Flutter con una API FastAPI. MongoDB se contempla para datos de API, contenido y clasificaciones; MySQL, para información estructurada del videojuego. JWT, Docker Compose y Google Cloud Run también son referencias previstas.

```mermaid
flowchart LR
    Unity[Videojuego Unity] --> API[API FastAPI]
    PWA[PWA React/TypeScript/Vite/Tailwind CSS] --> API
    Flutter[Aplicación Flutter] --> API
    API --> Mongo[MongoDB]
    API --> MySQL[MySQL]
```

El diagrama representa relaciones previstas, no una integración comprobada. Los contratos de API, esquemas, reglas de sincronización, configuración de seguridad y despliegue requieren definición.

### Diagrama de arquitectura del sistema

![Diagrama de Arquitectura vigente de Cowsmo: Space Rescue](<Docs/Images/Diagrama de Arquitectura vigente.drawio.png>)

El diagrama representa la arquitectura lógica prevista. Sus conexiones no verifican integraciones completas; los avances parciales que muestra son estados reportados, no evidencia de validación técnica. Consulta también el [archivo editable Draw.io](<Docs/recursos/diagramas/Diagrama de Arquitectura vigente.drawio>), que es la referencia editable autoritativa. El PNG y el editable coinciden en componentes, tecnologías, relaciones y estados, incluido Tailwind CSS; su paleta y tratamiento visual difieren.

<a id="estado"></a>
## 9. Estado actual del desarrollo

| Área | Estado documentado |
|---|---|
| Videojuego | Prototipo parcial reportado con un nivel; no acredita los cinco macro niveles completos. |
| PWA | Navegación, perfil y algunas funciones parciales reportadas. |
| Flutter | Desarrollo inicial y pantallas parciales reportadas. |
| FastAPI | Prototipo funcional reportado; integración con todos los clientes no demostrada. |
| MongoDB y MySQL | Implementación parcial reportada; modelos y distribución por validar. |
| Integración entre Unity, PWA, Flutter, API y bases de datos | Pendiente; no se presenta como terminada. |
| Despliegue productivo | No confirmado. |
| Pruebas | Hay áreas y casos propuestos, pero no se localizaron resultados de ejecución con evidencia. |

El GDD conserva **cinco macro niveles** narrativos. El Canvas y el cronograma mencionan **tres niveles** para el MVP, pero las fuentes no confirman cuáles ni cómo se relacionan. La selección definitiva sigue pendiente.

<a id="estructura"></a>
## 10. Estructura del repositorio

El repositorio consultado está organizado en documentación y recursos gráficos; el árbol no muestra proyectos ejecutables o configuraciones de instalación.

```text
.
├── README.md
└── Docs/
    ├── Images/
    │   └── Diagrama de Arquitectura vigente.drawio.png
    ├── proyecto.md
    ├── arquitectura/
    │   └── arquitectura.md
    ├── calidad/
    │   └── pruebas-y-evidencias.md
    ├── gestion/
    │   ├── equipo-y-responsabilidades.md
    │   ├── planificacion-y-cronograma.md
    │   └── presupuesto.md
    ├── negocio/
    │   └── canvas.md
    ├── producto/
    │   └── ux-y-navegacion.md
    ├── recursos/
    │   ├── catalogo-de-recursos.md
    │   ├── diagramas/
    │   │   ├── Business Model Canvas.jpg
    │   │   ├── Cronograma del Proyecto.jpg
    │   │   ├── Diagrama de Arquitectura vigente.drawio
    │   │   ├── Diagrama de Arquitectura.jpg
    │   │   ├── Diagrama de roles de Cowsmo.png
    │   │   ├── Diagrama de Roles de Usuario.jpeg
    │   │   └── Estructura Organizacional.jpg
    │   └── identidad/
    │       ├── GameLogo.png
    │       ├── Logo sin fondo.png
    │       ├── Logo.jpg
    │       ├── Portada del juego.jpeg
    │       └── referencias-visuales/
    │           ├── Entorno Contaminado & Chatarra (Nébularis _ Dominio Industrial).png
    │           ├── Entorno Limpio & Bio-Bloom (Verdalia _ Planeta Restaurado).png
    │           ├── Interfaz de Usuario & Materiales Teatrales (UI _ HUD).png
    │           └── Protagonista e Identidad (Moo-Ry & Logo).png
    └── videojuego/
        └── gdd.md
```

<a id="documentacion"></a>
## 11. Documentación del proyecto

| Área | Documento |
|---|---|
| Información general | [Documento del proyecto](Docs/proyecto.md) |
| Diseño del videojuego | [GDD](Docs/videojuego/gdd.md) |
| Arquitectura técnica | [Arquitectura](Docs/arquitectura/arquitectura.md) |
| Producto y experiencia de usuario | [UX y navegación](Docs/producto/ux-y-navegacion.md) |
| Modelo de negocio | [Canvas](Docs/negocio/canvas.md) |
| Gestión financiera | [Presupuesto](Docs/gestion/presupuesto.md) |
| Planificación | [Planificación y cronograma](Docs/gestion/planificacion-y-cronograma.md) |
| Equipo | [Equipo y responsabilidades](Docs/gestion/equipo-y-responsabilidades.md) |
| Calidad | [Pruebas y evidencias](Docs/calidad/pruebas-y-evidencias.md) |
| Recursos gráficos | [Catálogo de recursos](Docs/recursos/catalogo-de-recursos.md) |

<a id="recursos"></a>
## 12. Recursos gráficos y diagramas

Los archivos son recursos de diseño y referencia; no acreditan implementación o validación.

| Recurso | Enlace |
|---|---|
| Logotipo de Cowsmo: Space Rescue | [GameLogo.png](Docs/recursos/identidad/GameLogo.png) |
| Portada conceptual | [Portada del juego](Docs/recursos/identidad/Portada%20del%20juego.jpeg) |
| Logotipo de Orbital Create | [Logo sin fondo](Docs/recursos/identidad/Logo%20sin%20fondo.png) |
| Referencias visuales y paletas | [Carpeta de identidad](Docs/recursos/identidad/referencias-visuales/) |
| Business Model Canvas | [Canvas gráfico](Docs/recursos/diagramas/Business%20Model%20Canvas.jpg) |
| Cronograma | [Cronograma gráfico](Docs/recursos/diagramas/Cronograma%20del%20Proyecto.jpg) |
| Arquitectura vigente | [PNG](Docs/Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) · [Editable Draw.io](Docs/recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) |
| Arquitectura histórica | [Diagrama de Arquitectura.jpg](Docs/recursos/diagramas/Diagrama%20de%20Arquitectura.jpg) — referencia histórica, no vigente. |
| Roles de usuario | [Diagrama de roles](Docs/recursos/diagramas/Diagrama%20de%20Roles%20de%20Usuario.jpeg) |
| Roles de Cowsmo | [Diagrama de roles de Cowsmo](Docs/recursos/diagramas/Diagrama%20de%20roles%20de%20Cowsmo.png) |
| Organización del equipo | [Estructura organizacional](Docs/recursos/diagramas/Estructura%20Organizacional.jpg) |

La dirección visual de referencia combina cartón corrugado, papel kraft, elementos en capas y ambientación espacial. Las referencias de personajes, entornos e interfaz están en [Docs/recursos/identidad/referencias-visuales](Docs/recursos/identidad/referencias-visuales/).

<a id="ejecucion"></a>
## 13. Instalación y ejecución

No hay instrucciones verificadas de instalación o ejecución ni configuraciones de proyecto ejecutables en el repositorio consultado. No se publican comandos. Este apartado queda pendiente de actualizar cuando los proyectos, dependencias y requisitos de entorno estén disponibles y comprobados.

<a id="pruebas"></a>
## 14. Pruebas y validación

La documentación de [pruebas y evidencias](Docs/calidad/pruebas-y-evidencias.md) propone verificaciones para Unity, PWA, Flutter, backend, bases de datos e integración. No se localizaron scripts, configuraciones de test, builds ni resultados que permitan afirmar pruebas ejecutadas con evidencia. Los casos propuestos no equivalen a resultados ni a aceptación del producto.

<a id="planificacion"></a>
## 15. Planificación y próximos pasos

La planificación de [diez meses](Docs/gestion/planificacion-y-cronograma.md) es una referencia del presupuesto, no un calendario aprobado ni evidencia de avance. Los siguientes aspectos permanecen abiertos:

- Confirmar el alcance del MVP y su relación con los cinco macro niveles y los tres niveles mencionados en otras fuentes.
- Reconciliar público objetivo: público general en el README previo, 8–25 años en el GDD y segmentos distintos en el Canvas.
- Resolver las alternativas de monetización documentadas; no existe un modelo aprobado ni ingresos acreditados.
- Confirmar roles y responsables: el README, organigrama y fuentes históricas discrepan.
- Definir contratos de API, modelos de datos, autenticación JWT y reglas de sincronización.
- Precisar el sistema operativo objetivo de Flutter, criterios de aceptación y pruebas.
- El presupuesto de **$350,000 MXN** es una estimación de trabajo para desarrollo y lanzamiento: subtotal de **$304,348 MXN** y contingencia separada de **$45,652 MXN**. No representa gastos ejecutados ni presupuesto aprobado.
- Estimar por separado los costos de operación y mantenimiento anual; no están incluidos en esa cifra.

<a id="licencia"></a>
## 16. Licencia

La licencia del proyecto no está especificada. No se encontró un archivo `LICENSE` en la raíz del repositorio.

<a id="contacto"></a>
## 17. Contacto

- Repositorio: [elmau0834x/Cowsmo-Space-Rescue](https://github.com/elmau0834x/Cowsmo-Space-Rescue).
- No se documenta una dirección de correo de contacto.
