# Documentación de Cowsmo: Space Rescue

<a id="indice"></a>

Este índice organiza la documentación del proyecto por área. Los documentos especializados conservan sus detalles técnicos, funcionales y de gestión; este archivo sirve como mapa de navegación.

## Entrada general

| Documento | Contenido |
|---|---|
| [Proyecto](proyecto.md) | Propósito, alcance, público, estado y decisiones abiertas. |
| [Auditoría documental](auditoria-documental.md) | Hallazgos de auditoría, historial de revisiones y asuntos pendientes. |
| [README principal](../README.md) | Portal del repositorio, resumen de módulos y accesos rápidos. |

## Arquitectura y datos

| Documento | Contenido |
|---|---|
| [Arquitectura técnica](arquitectura/arquitectura.md) | Componentes, relaciones y estado reportado de integración. |
| [API y endpoints](arquitectura/api-y-endpoints.md) | Rutas HTTP y WebSocket observadas en FastAPI. |
| [Bases de datos](arquitectura/base-de-datos.md) | Colecciones Mongo, esquema MySQL de nueva instalacion, catalogo y uso seguro de los SQL. |
| [Configuración y despliegue](arquitectura/configuracion-y-despliegue.md) | Requisitos, variables y ejecución local documentada. |
| [Diagramas de arquitectura](Images/README.md) | Lámina PNG de consulta; las fuentes editables están en recursos. |
| [Índice de arquitectura](arquitectura/README.md) | Mapa del área y recursos relacionados. |

`dbCowsmo.sql` es un dump de referencia con DROP. Para instalar MySQL desde cero, ejecuta `cowsmo-backend/cowsmo-backend/db/init_mysql.sql` y despues `cowsmo-backend/cowsmo-backend/db/seeds/seed_mysql.sql`. La comparacion es estatica; no prueba conexiones ni ejecucion.

## Producto y videojuego

| Área | Índice o documento | Contenido principal |
|---|---|---|
| Producto | [Producto, UX y navegación](producto/README.md) | [UX y navegación](producto/ux-y-navegacion.md), interfaces y [documentación de la PWA](producto/pwa.md). |
| Videojuego | [Diseño del videojuego](videojuego/README.md) | [Game Design Document](videojuego/gdd.md), narrativa, niveles y mecánicas. |
| Productos fuente | [Backend](../cowsmo-backend/README.md) · [PWA](../cowsmo-pwa/README.md) · [Flutter](../cowsmo-flutter/README.md) · [Unity](../cowsmo-unity/README.md) | Guías y estado de las fuentes disponibles por módulo. |

## Gestión, negocio y calidad

| Área | Índice | Documentos |
|---|---|---|
| Gestión | [Gestión del proyecto](gestion/README.md) | Equipo y responsabilidades, planificación y presupuesto. Las atribuciones y periodos pendientes se identifican en cada documento. |
| Negocio | [Modelo de negocio](negocio/README.md) | Canvas y supuestos comerciales por validar. |
| Calidad | [Calidad y pruebas](calidad/README.md) | Estrategia, evidencias disponibles y [estado del inventario de pruebas](calidad/estado-de-pruebas.md). |

## Recursos gráficos

| Índice | Contenido |
|---|---|
| [Recursos](recursos/README.md) | Catálogo de materiales gráficos y enlaces a subcarpetas. |
| [Diagramas](recursos/diagramas/README.md) | Fuentes editables y recursos gráficos de arquitectura, negocio y gestión. |
| [Identidad visual](recursos/identidad/README.md) | Logotipos, paletas y referencias de marca de Cowsmo. |
| [Imágenes de consulta](Images/README.md) | PNG presentado en documentos para facilitar su lectura. |

## Criterio de lectura

Los documentos distinguen entre diseño, implementación observada, avance reportado y validación pendiente. La presencia de una tecnología, archivo o descripción funcional no confirma que el sistema se haya ejecutado o probado.

[Volver al README principal](../README.md) · [Volver al índice](#indice)
