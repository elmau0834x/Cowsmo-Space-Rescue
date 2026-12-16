# Aplicación móvil Flutter — Cowsmo: Space Rescue

[README principal](../README.md) · [Documentación general](../Docs/README.md)

Esta carpeta es la entrada del producto. El proyecto Flutter ejecutable está en [`cowsmo-flutter/cowsmo-flutter/`](cowsmo-flutter/cowsmo-flutter/), con `pubspec.yaml`, `lib/`, `test/` y configuración Android. La doble anidación se conserva para respetar las rutas existentes.

El proyecto usa Dart/Flutter, HTTP, almacenamiento seguro de credenciales y caché local de Wiki/Actividad. Su cliente consume endpoints FastAPI y cuenta con pruebas Flutter. El flujo WebSocket usa autenticación en el primer mensaje; la compatibilidad se corrigió en esta revisión, pero aún debe validarse ejecutando las pruebas contra una instalación de Flutter disponible.

Consulta el [README interno](cowsmo-flutter/cowsmo-flutter/README.md) para requisitos, configuración, ejecución y comprobaciones. La arquitectura y las capacidades offline se describen en [producto PWA y clientes](../Docs/producto/pwa.md) y [arquitectura](../Docs/arquitectura/arquitectura.md).
