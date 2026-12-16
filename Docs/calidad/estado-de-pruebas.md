# Estado de pruebas y validaciones

## Alcance

Este documento registra inventarios y ejecuciones observados en la revisión final del 15 de diciembre de 2026. La validación estática, los tests con mocks y las pruebas reales de integración se distinguen expresamente.

## Backend FastAPI

Hay 21 módulos `test_*.py` bajo `cowsmo-backend/cowsmo-backend/tests/`, incluidos los tests añadidos para WebSocket, refresh tokens, límites, integridad de juego, flujos de cuenta y health checks. `test_google_auth.py` está vacío. El código de pruebas utiliza `unittest` y mocks; no todas las suites requieren una base real.

La sintaxis de 50 archivos Python bajo `app/` y `tests/` se validó con `ast.parse`. Se intentó importar `tests.test_health_checks`, pero la colección se detuvo antes de ejecutar tests: falta `PyJWT` (`ModuleNotFoundError: No module named 'jwt'`). No se instaló nada. No se ejecutó el descubrimiento completo porque existe un `.env` en el proyecto y la configuración Python carga ese archivo al importarse; respetando la regla de no leerlo, no se inició una ejecución que pudiera cargarlo. No se usó MongoDB ni MySQL real.

## PWA React

`npm test` ejecutó 4 tests del protocolo WebSocket: URL sin JWT, autenticación como primer mensaje, descarte de eventos privados hasta confirmación y recuperación de autenticación. Resultado: 4 aprobados, 0 fallidos.

`node node_modules/typescript/bin/tsc -b` terminó correctamente. `npm run build` ejecutó TypeScript correctamente y después Vite falló al iniciar esbuild con `spawn EPERM`; por ello el build de producción no está aprobado. Entorno observado: Node `v25.9.0`, npm `11.12.1`. No se instalaron ni actualizaron paquetes. El manifiesto declara los scripts `dev`, `build`, `preview` y `test`.

## Flutter

Hay una suite en `cowsmo-flutter/cowsmo-flutter/cowsmo-flutter/test/widget_test.dart`, con 16 llamadas `test`/`testWidgets`, incluyendo pruebas con un servidor WebSocket local simulado. No equivale a probar con FastAPI real.

`dart --version` responde Dart `3.13.3`. `flutter.bat --version`, `flutter analyze --no-pub` y `flutter test --no-pub` no entregaron salida durante más de un minuto y se detuvieron. La comprobación de formato también quedó bloqueada por permisos al crear el log de telemetría de Dart y avisó que no encontraba `flutter_lints` en una ruta de caché de otro perfil de Windows. No se validaron análisis ni tests Flutter y no se resolvió el bloqueo instalando paquetes.

## Unity

El proyecto declara Unity `6000.6.2f1` y el paquete Unity Test Framework. No se encontraron archivos de tests C# propios del juego fuera de assets externos. El Editor instalado disponible era `6000.3.x`, no la versión declarada; no se abrió el proyecto con una versión distinta para evitar una migración o modificación automática. No se validaron compilación ni ejecución.

## Otras validaciones

| Validación | Resultado | Evidencia / límite |
|---|---|---|
| Enlaces Markdown locales | Validado estáticamente | 45 archivos Markdown revisados; 0 destinos locales faltantes. No se comprobó disponibilidad de enlaces externos ni fragmentos de ancla. |
| SQL/MySQL | Pendiente | No se ejecutaron scripts ni consultas en MySQL real. |
| MongoDB y concurrencia real | Bloqueado por infraestructura | No se conectó a una base de pruebas. |
| `git diff --check` | Validado estáticamente | Sin errores de whitespace reportados; se observaron advertencias de conversión LF/CRLF en documentos preexistentes. |

## Resumen

| Componente | Pruebas automatizadas | Build/análisis | Integración real |
|---|---|---|---|
| Backend | Bloqueadas antes de ejecutar por `PyJWT` ausente | Sintaxis Python validada | No probada |
| PWA | 4 tests aprobados | TypeScript aprobado; Vite bloqueado por `spawn EPERM` | No probada con Backend real |
| Flutter | Bloqueadas por launcher/dependencias locales | Análisis/formato bloqueados por el entorno | No probada con Backend real |
| Unity | No hay suite propia localizada | Bloqueada por no coincidir la versión del Editor | API real no probada |

[Estrategia de calidad](pruebas-y-evidencias.md) · [API](../arquitectura/api-y-endpoints.md)
