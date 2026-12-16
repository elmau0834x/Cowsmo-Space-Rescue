# Arquitectura técnica

<a id="indice"></a>

## Propósito

Esta carpeta documenta la arquitectura prevista para el videojuego, la PWA, la aplicación Flutter y los servicios compartidos de Cowsmo.

## Archivos

| Archivo | Descripción |
|---|---|
| [arquitectura.md](arquitectura.md) | Componentes, comunicación, autenticación, persistencia, sincronización, despliegue, seguridad y decisiones técnicas pendientes. |
| [api-y-endpoints.md](api-y-endpoints.md) | Rutas HTTP/WebSocket observadas en FastAPI, acceso y autenticación. |
| [base-de-datos.md](base-de-datos.md) | Colecciones Mongo observadas, esquema MySQL alineado para instalacion nueva, catalogo y riesgos del dump `dbCowsmo.sql`. |
| [configuracion-y-despliegue.md](configuracion-y-despliegue.md) | Requisitos, variables (solo nombres), comandos locales y límites de despliegue. |
| [README.md](README.md) | Este índice de carpeta. |

Los tres clientes fuente están incorporados. PWA y Flutter contienen clientes API; Unity consulta health y catálogo, pero su sincronización de juego está pendiente. Los contratos se inspeccionaron estáticamente; no se aprobó una prueba end-to-end.

## Recursos relacionados

| Recurso | Enlace |
|---|---|
| Imagen PNG del diagrama vigente | [Diagrama de Arquitectura vigente](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) |
| Diagrama vigente editable | [Fuente Draw.io](../recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) |
| Catálogo gráfico | [Recursos del proyecto](../recursos/catalogo-de-recursos.md) |

[README principal](../../README.md) · [Documentación](../README.md) · [Volver al índice](#indice)

[API](api-y-endpoints.md) · [Bases de datos](base-de-datos.md) · [Configuración](configuracion-y-despliegue.md)
