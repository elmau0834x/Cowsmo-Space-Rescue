# Videojuego Unity — Cowsmo: Space Rescue

[README principal](../README.md) · [Documentación del videojuego](../Docs/videojuego/README.md) · [Arquitectura](../Docs/arquitectura/arquitectura.md)

## Proyecto

Esta carpeta contiene un proyecto Unity real. La versión declarada es Unity `6000.6.2f1` en `ProjectSettings/ProjectVersion.txt`; los paquetes están en `Packages/manifest.json`. El proyecto incluye escenas, scripts de juego, recursos gráficos y un paquete Unity Test Framework. El contenido visible del código incluye movimiento/combate 3D, inventario, recolección, salud, objetivos de nivel, menú y máquina Bio-Bloom. El diseño general del producto se describe como una aventura 2.5D; no se verificó que todas las escenas y mecánicas estén completas.

## Abrir y ejecutar

Instala la versión de Unity indicada por `ProjectSettings/ProjectVersion.txt` mediante Unity Hub y abre esta carpeta como proyecto. La escena de menú está en `Assets/_Cowsmo/Scenes/Menu/Menu.unity` y la escena de demostración en `Assets/_Cowsmo/Scenes/Levels/Demo.unity`. Revisa Build Profiles y las escenas habilitadas en el Editor antes de crear una build. No hay una build distribuible incluida.

## Comunicación con el Backend

`Assets/_Cowsmo/Scripts/Networking/ApiClient.cs` consulta `GET /health/live` y `GET /api/v1/catalog/levels`. Configura el host de FastAPI en el Inspector del componente `ApiClient`; el valor local predeterminado no sirve para un dispositivo Android ni para producción. Estas rutas son consultas públicas y el código no añade autenticación.

El progreso no está integrado. El Backend requiere una sesión autenticada y el contrato versionado de `PUT /api/v1/game/progress`. El `ApiSender` se conserva por compatibilidad de scripts, pero no envía datos: no existen en Unity un flujo de login ni la implementación de ese contrato. Las puntuaciones requieren además validación competitiva. No se debe presentar el antiguo ejemplo local como una partida real.

En producción, usa HTTPS/WSS y un host accesible; el juego no implementa actualmente una gestión segura de sesiones ni de tokens para su API.

## Comprobaciones

El manifiesto incluye Unity Test Framework, pero no se localizaron suites de pruebas propias del juego. Abre el proyecto con la versión indicada y verifica errores/importación en Unity Editor antes de ejecutar o compilar. No se reporta una compilación aprobada en esta revisión.

## Documentación relacionada

- [Game Design Document](../Docs/videojuego/gdd.md)
- [Estado de pruebas](../Docs/calidad/estado-de-pruebas.md)
- [API y endpoints](../Docs/arquitectura/api-y-endpoints.md)
