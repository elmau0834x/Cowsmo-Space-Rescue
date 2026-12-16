<div align="center">

<img src="Docs/recursos/identidad/Logo%20sin%20fondo.png" alt="Logotipo de Orbital Create" width="90">
<img src="Docs/recursos/identidad/GameLogo.png" alt="Logotipo de Cowsmo: Space Rescue" width="280">

# Cowsmo: Space Rescue

### Aventura espacial · rescate · restauración ambiental

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=20232A)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![MongoDB Atlas](https://img.shields.io/badge/MongoDB-Atlas-47A248?logo=mongodb&logoColor=white)

[Documentación](Docs/README.md) · [Videojuego](cowsmo-unity/README.md) · [PWA](cowsmo-pwa/README.md) · [Flutter](cowsmo-flutter/README.md) · [Backend](cowsmo-backend/README.md)

</div>

<div align="center">

<img src="Docs/recursos/identidad/referencias-visuales/Protagonista%20e%20Identidad%20%28Moo-Ry%20%26%20Logo%29.png" alt="Referencia visual de Moo-Ry y la identidad de Cowsmo" width="460">

*Referencia conceptual de identidad y color; no es una captura de una versión ejecutable.*

</div>

> **Estado:** proyecto en desarrollo. La documentación diferencia el diseño, los avances reportados y la validación pendiente. Una descripción funcional no acredita por sí sola que esté implementada o probada.

<a id="indice"></a>

## Índice

- [Proyecto](#proyecto)
- [Objetivos y características](#objetivos-y-características)
- [Arquitectura y tecnologías](#arquitectura-y-tecnologías)
- [Productos y estado de las fuentes](#productos-y-estado-de-las-fuentes)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Documentación](#documentación)
- [Instalación, ejecución y pruebas](#instalación-ejecución-y-pruebas)
- [Estado y equipo](#estado-y-equipo)

## Proyecto

**Cowsmo: Space Rescue** es una propuesta de aventura de plataformas 2.5D protagonizada por Moo-Ry. El diseño combina exploración espacial, rescate de personajes, recolección y reutilización de materiales, y recuperación visible de entornos. El videojuego es el producto central de un ecosistema que contempla además una PWA y una aplicación móvil.

La identidad visual original del proyecto usa escenarios de apariencia artesanal, cartón y papel. Las imágenes del repositorio son referencias de diseño y recursos de producto; cada imagen se describe en el [catálogo gráfico](Docs/recursos/catalogo-de-recursos.md).

Consulta la [descripción y alcance del proyecto](Docs/proyecto.md) y el [Game Design Document](Docs/videojuego/gdd.md) para el detalle narrativo y jugable.

## Objetivos y características

El proyecto busca desarrollar una aventura ambiental multiplataforma, acompañada de productos digitales y servicios compartidos. Entre las características descritas en el diseño se encuentran:

- Explorar mundos y niveles como Moo-Ry.
- Recuperar materiales y rescatar personajes.
- Representar la restauración ambiental mediante cambios en los escenarios.
- Ofrecer contenido complementario mediante productos web y móviles.
- Gestionar perfiles, progreso y contenido mediante servicios compartidos, con integración aún pendiente de validación técnica.

El alcance, los objetivos y las decisiones pendientes se mantienen en la [documentación general](Docs/proyecto.md). Las características de diseño no se presentan como funcionalidades verificadas.

## Arquitectura y tecnologías

La arquitectura documentada conserva estos componentes:

| Área | Tecnología o producto | Estado de la fuente |
|---|---|---|
| Videojuego | Unity 6, C# | Proyecto fuente incorporado; compilación y ejecución no verificadas. |
| PWA | React, TypeScript, Vite | Proyecto fuente incorporado. |
| Aplicación móvil | Flutter, Dart | Proyecto fuente incorporado en `cowsmo-flutter/cowsmo-flutter/cowsmo-flutter`; análisis y ejecución no verificados. |
| API | Python y FastAPI | Proyecto fuente incorporado. |
| Persistencia | MongoDB Atlas y MySQL | Fuentes de configuración disponibles; conexiones requieren validación en el entorno. |

La PWA y Flutter contienen clientes FastAPI; sus integraciones no se han probado de extremo a extremo. Unity contiene una consulta pública de salud y catálogo, corregida a las rutas actuales; el envío de progreso permanece deshabilitado porque el cliente aún no implementa autenticación ni el contrato versionado del Backend.

```mermaid
flowchart LR
    PWA["PWA<br/>React + TypeScript"] -->|"comunicación reportada"| API["API<br/>FastAPI"]
    Flutter["Aplicación Flutter<br/>fuente incorporada"] -->|"cliente de API presente; validar"| API
    Unity["Videojuego Unity<br/>fuente incorporada"] -->|"health y catálogo; progreso pendiente"| API
    API --> Mongo["MongoDB Atlas"]
    API --> MySQL["MySQL"]
```

El diagrama resume estados documentados; no acredita conectividad o ejecución. Consulta [arquitectura](Docs/arquitectura/arquitectura.md), [API](Docs/arquitectura/api-y-endpoints.md) y [bases de datos](Docs/arquitectura/base-de-datos.md).

## Productos y estado de las fuentes

| Producto | Entrada | Estado |
|---|---|---|
| Videojuego Unity 2.5D | [README de Unity](cowsmo-unity/README.md) · [GDD](Docs/videojuego/gdd.md) | Proyecto fuente y escenas incorporados; compilación y pruebas pendientes. |
| PWA | [README de PWA](cowsmo-pwa/README.md) · [Documentación de producto](Docs/producto/pwa.md) | Código fuente disponible; ejecución e integración no verificadas aquí. |
| Aplicación móvil Flutter | [README de Flutter](cowsmo-flutter/README.md) | Proyecto Flutter incorporado dentro de dos carpetas anidadas; cliente API y pruebas presentes. |
| Backend FastAPI | [README de Backend](cowsmo-backend/README.md) | Código y pruebas disponibles; ejecución y conexiones no verificadas aquí. |

## Estructura del repositorio

```text
Cowsmo-Space-Rescue/
├── README.md
├── Docs/                  # Documentación central, diagramas e identidad visual
├── cowsmo-backend/
│   ├── README.md
│   └── cowsmo-backend/    # Código FastAPI, datos, scripts y pruebas
├── cowsmo-pwa/
│   ├── README.md
│   └── cowsmo-pwa/        # Código React, configuración y recursos de la PWA
├── cowsmo-flutter/        # README organizativo
│   └── cowsmo-flutter/cowsmo-flutter/ # Proyecto Flutter (lib/, test/, pubspec.yaml)
├── cowsmo-unity/          # Proyecto Unity (Assets/, Packages/, ProjectSettings/)
└── dbCowsmo.sql           # Dump de referencia con DROP (no usar para instalacion segura)
```

Los directorios internos conservan los nombres recibidos. Los artefactos locales como `node_modules/`, `.venv/` y `dist/` no forman parte de esta guía estructural.

## Documentación

El [índice de documentación](Docs/README.md) organiza el material por área:

- [Arquitectura y configuración](Docs/arquitectura/README.md)
- [Calidad y estado de pruebas](Docs/calidad/README.md)
- [Gestión y planificación](Docs/gestion/README.md)
- [Modelo de negocio](Docs/negocio/README.md)
- [Producto, UX y navegación](Docs/producto/README.md)
- [Diseño del videojuego](Docs/videojuego/README.md)
- [Recursos gráficos](Docs/recursos/README.md)
- [Auditoría documental](Docs/auditoria-documental.md)

## Instalación, ejecución y pruebas

Cada producto tiene requisitos y pasos propios. Sigue sus instrucciones para no mezclar configuraciones:

- [Backend: entorno, bases de datos y ejecución local](cowsmo-backend/cowsmo-backend/README.md)
- [PWA: instalación, configuración, desarrollo y compilación](cowsmo-pwa/cowsmo-pwa/README.md)
- [Configuración y despliegue del ecosistema](Docs/arquitectura/configuracion-y-despliegue.md)

En el Backend, PWA, Flutter y Unity hay pruebas, scripts o proyectos disponibles según cada módulo; revisa sus guías antes de ejecutar. La PWA declara `npm run build`, Flutter declara `flutter analyze` y `flutter test`, y Unity contiene el Test Framework. No se afirma que todas estas comprobaciones hayan pasado; consulta el [estado de pruebas](Docs/calidad/estado-de-pruebas.md) para los resultados y bloqueos verificados.

## Estado y equipo

El proyecto continúa en desarrollo. Se reportan avances parciales en los componentes disponibles; la integración completa, la ejecución reproducible y los resultados de calidad siguen requiriendo validación. Consulta el [estado de pruebas](Docs/calidad/estado-de-pruebas.md) y las [decisiones abiertas del proyecto](Docs/proyecto.md).

La documentación registra nombres y atribuciones históricas del equipo, pero las responsabilidades vigentes requieren confirmación. Consulta [equipo y responsabilidades](Docs/gestion/equipo-y-responsabilidades.md). No se encontró una licencia, guía de contribución o contacto oficial confirmado en los archivos revisados.

[Volver al índice](#indice)
