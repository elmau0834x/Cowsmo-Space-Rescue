# Arquitectura técnica del ecosistema Cowsmo: Space Rescue

> Estado: arquitectura lógica y de implementación observada. Los proyectos PWA, Flutter y Unity están presentes. Las llamadas API se inspeccionaron estáticamente; no se validó una sesión integrada de extremo a extremo.

## 1. Introducción y propósito

Este documento describe la arquitectura técnica prevista para Cowsmo: Space Rescue a partir del README vigente, los documentos generales y las fuentes técnicas históricas. Distingue las referencias actuales de las propuestas históricas y registra las decisiones que aún requieren definición.

La arquitectura combina implementación observada y decisiones de diseño. El código presente no demuestra por sí solo que los componentes se ejecuten o estén integrados end-to-end.

El Backend expone rutas HTTP bajo `/api/v1` y WebSockets `/ws` y `/ws/public`; el inventario y los contratos observados están en [API y endpoints](api-y-endpoints.md). Las capacidades offline del cliente no implican sincronización de progreso del videojuego.

## 2. Alcance de la arquitectura

El alcance comprende:

- Videojuego Unity para PC/Windows y Android.
- PWA con stack seleccionado de React, TypeScript, Vite y Tailwind CSS.
- Aplicación móvil Flutter; el sistema operativo de destino no está especificado.
- Backend central basado en Python/FastAPI.
- MongoDB Atlas como base documental externa y MySQL como base relacional del videojuego.
- Autenticación prevista con JWT, Access Token y Refresh Token.
- Entorno local previsto con Docker Compose y destino de despliegue contemplado en Google Cloud Run.

El código fuente incorporado define endpoints y colecciones; los inventarios están en los documentos técnicos enlazados al final. Los protocolos de sincronización entre productos y el despliegue productivo siguen pendientes de validación.

## 3. Visión general del ecosistema

MongoDB Atlas is the document store and MySQL the game relational store. New MySQL installations use `db/init_mysql.sql` and `db/seeds/seed_mysql.sql`; `dbCowsmo.sql` is a reference dump with destructive DROP statements, not a safe installer. See [database docs](base-de-datos.md).

```mermaid
flowchart LR
    subgraph Clientes["Clientes previstos"]
        Unity["Videojuego Unity"]
        PWA["PWA React · TypeScript · Vite · Tailwind CSS"]
        Flutter["Aplicación Flutter"]
    end

    API["Backend / API FastAPI"]
    Mongo[("MongoDB Atlas<br/>Base documental · servicio externo")]
    MySQL[("MySQL<br/>Base relacional del videojuego")]

    PWA -->|Comunicación reportada; no probada en esta auditoría| API
    Flutter -->|Cliente HTTP y WebSocket en fuente| API
    Unity -->|Health y catálogo público; progreso no integrado| API
    API -.->|Acceso configurado en código; ejecución no probada| Mongo
    API -.->|Acceso configurado en código; ejecución no probada| MySQL
```

Las flechas indican clientes o conexiones presentes en el código, no pruebas end-to-end. Flutter contiene llamadas FastAPI y WebSocket; Unity consulta health y catálogo, pero no envía progreso ni puntuaciones. Las conexiones de FastAPI con MongoDB y MySQL no se validaron en ejecución. MongoDB Atlas es el almacén documental y MySQL el relacional del videojuego.

## 4. Arquitectura por componentes

### 4.1 Videojuego Unity

El videojuego es el cliente interactivo de la aventura 2.5D. El proyecto fuente Unity 6/C# está en `cowsmo-unity/`; incluye escenas y scripts de juego. La integración API es parcial: `ApiClient` consulta `GET /health/live` y `/api/v1/catalog/levels`. No implementa autenticación ni sincronización de progreso/puntuaciones. `ApiSender` se conserva, pero no envía datos.

El GDD documenta mecánicas y escenarios; el contrato de progreso del backend requiere Access Token, campos versionados y una relación de catálogo válida. Unity aún no implementa ese flujo. El proyecto incluye Unity Test Framework, pero no se localizaron pruebas propias del juego ni se verificó una compilación.

### 4.2 PWA React, TypeScript, Vite y Tailwind CSS

El stack seleccionado para la PWA es React, TypeScript, Vite y Tailwind CSS. El responsable confirma comunicación de la PWA con FastAPI; esta auditoría no verificó las tecnologías del prototipo ni probó la comunicación. El estado reportado de producto incluye navegación, perfil y algunas funciones parciales.

La PWA incorporada implementa pantallas para cuentas, perfiles, progreso, social, Wiki y clasificaciones mediante el cliente Axios y contextos React. El Service Worker cachea el shell; no hay sincronización offline completa. El build y la integración no se verificaron en esta auditoría.

Las rutas y el cliente observados se describen en los documentos de API y PWA; la ejecución end-to-end requiere validación.

### 4.3 Aplicación móvil Flutter

El código Flutter está en `cowsmo-flutter/cowsmo-flutter/cowsmo-flutter/` e incluye pantallas de cuenta, perfil, social, progreso, ranking, logros, Wiki, actividad y administración. `pubspec.yaml` declara Android y dependencias Flutter; no se infiere soporte para otras plataformas.

`lib/api.dart` implementa llamadas HTTP, almacenamiento seguro de tokens, renovación, WebSocket y caché local de Wiki/Actividad. En esta revisión se corrigió el WebSocket para enviar autenticación en el primer mensaje y no en la URL. Cuenta compartida, compatibilidad de contratos y ejecución siguen pendientes de validación.

### 4.4 Backend FastAPI

El README vigente contempla un backend central en Python/FastAPI para exponer la API. No define el protocolo como REST ni especifica endpoints, cuerpos de solicitud, códigos de respuesta o contratos versionados. El README del repositorio histórico sí mencionaba una API REST junto con FastAPI/Node.js; esa referencia pertenece a una propuesta anterior y no establece el protocolo actual.

El backend presente define routers y contratos para cuentas, perfiles, catálogos, progreso, puntuaciones, rankings y social. PWA y Flutter contienen clientes HTTP; Unity solo consulta health y catálogo. No se ejecutó una integración contra Backend y bases de datos en esta revisión.

### 4.5 MongoDB Atlas

El backend incorporado utiliza las colecciones listadas en el documento de bases de datos. Sus campos y reglas se construyen en handlers; no se afirma conexión validada en ejecución.

### 4.6 MySQL

MySQL stores relational game data. `db/init_mysql.sql` creates the aligned schema for a new database and `db/seeds/seed_mysql.sql` inserts catalog rows without updating existing records. The root `dbCowsmo.sql` dump contains DROP and must not be used where data must be preserved.

## 5. Comunicación entre componentes

El estado de comunicación confirmado es el siguiente:

| Producto | Estado de integración con FastAPI | Alcance de esta afirmación |
|---|---|---|
| PWA | Cliente API HTTP y WebSocket presente. | Contratos inspeccionados; build e integración end-to-end no validados. |
| Flutter | Cliente API HTTP y WebSocket presente. | Token WebSocket ajustado al protocolo del Backend; pruebas e integración no ejecutadas. |
| Unity | Consultas de health y catálogo presentes. | Rutas ajustadas; progreso y puntuaciones no integrados por falta de autenticación/contrato cliente. |

La asignación de operaciones, rutas, métodos, cargas, errores y protocolo debe consultarse en [API y endpoints](api-y-endpoints.md). El código configura conexiones al almacén documental y al relacional, consulta catálogos/temporadas en MySQL y persiste usuarios/progreso/puntuaciones en MongoDB; la disponibilidad de servicios y estas operaciones requiere validación en fase de desarrollo.

El README describe la API sin detallar contratos; el código incorporado sí define rutas y métodos, inventariados en el documento de API. La política de versión y despliegue sigue pendiente.

## Disponibilidad operativa

FastAPI ofrece liveness independiente de bases de datos y readiness que requiere MongoDB, índices, almacenamiento del rate limiter y MySQL. SMTP no es una dependencia global. El arranque reintenta la inicialización de índices MongoDB sin fingir readiness; el despliegue y la validación con servicios reales siguen pendientes.

## 6. Arquitectura de autenticación y autorización JWT

El backend incorpora JWT con Access Token y Refresh Token. PWA y Flutter consumen autenticación y renovación; Flutter guarda tokens con `flutter_secure_storage`, mientras que PWA los conserva en `localStorage`. Unity no implementa autenticación. La equivalencia de cuentas entre clientes no se validó en integración.

El Backend implementa verificación y recuperación con tokens de un solo uso; requieren SMTP configurado y no se verificó entrega real. El cambio de contraseña incrementa `auth_version`, invalida access tokens y revoca sesiones refresh. La autorización por roles `user`/`admin` existe en el Backend y se consume en Flutter/PWA; Unity no incorpora sesión. La gestión de emisor/audiencia y rotación operativa de claves no está configurada en el código observado.

## 7. Gestión de cuentas y perfiles

El backend implementa registro, login, verificación de correo, recuperación, cambio de contraseña, sesiones y perfiles. PWA y Flutter llaman esos endpoints; las pruebas de backend y Flutter no se pudieron ejecutar en esta revisión.

El backend incorporado implementa usuarios y perfiles en MongoDB; los campos y operaciones observados se describen en los documentos de API y bases de datos. Las reglas de producto y privacidad deben contrastarse con el responsable.

## 8. Gestión de puntuaciones y clasificaciones

El backend guarda puntuaciones declaradas por el cliente como `pending`; un administrador puede marcarlas como `validated`. Solo estas últimas entran en rankings. La consulta conserva la mejor puntuación por jugador/nivel y usa la menor duración para desempatar; el ranking de temporada suma las mejores puntuaciones de nivel y sus tiempos. Esta validación es administrativa, no prueba criptográfica de partida. El progreso sincronizado y los logros basados en niveles conservan la marca `client_declared`; el logro secreto no se otorga desde una declaración del cliente. Ninguna de estas marcas habilita insignias de perfil. Unity no implementa aún autenticación ni sincronización del contrato; la verificación de partidas y objetivos secretos sigue pendiente.

## 9. Persistencia y distribución de datos

La distribución de alto nivel confirmada es MongoDB Atlas como base documental y MySQL como base relacional del videojuego. Las conexiones concretas desde los servicios a cada almacén requieren validación:

| Almacén | Uso contemplado | Definición pendiente |
|---|---|---|
| MongoDB Atlas | Base documental de cuentas, perfiles, sesiones y operaciones de API | Colecciones e índices se enumeran en [bases de datos](base-de-datos.md); conexión y retención no se validaron. |
| MySQL | Catálogos de mundos, niveles, temporadas y otros datos estructurados del juego | DDL operativo alineado estáticamente; conexión/ejecución no probadas. `dbCowsmo.sql` es dump con DROP. |
| Almacenamiento local | El README vigente plantea progreso y sincronización, pero no especifica guardado local. | Confirmar si habrá datos locales y definir su contenido, protección, caducidad y reconciliación con datos remotos. |
| Almacenamiento en nube | Persistencia remota y sincronización como objetivo del ecosistema. | Servicios, regiones, respaldos, retención y configuración concreta. |

La separación MongoDB/MySQL es una decisión de alto nivel; no sustituye un modelo de datos ni determina automáticamente qué sistema debe contener cada campo.

## 10. Sincronización del progreso

El diseño plantea continuidad de progreso entre productos. Flutter conserva Wiki y actividad en archivos locales; la PWA cachea el shell. Unity no tiene cliente de cuenta ni sincronización de partidas, y no se encontró una implementación de sincronización de progreso entre los productos.

No se especifican frecuencia, disparadores, estrategia sin conexión, resolución de cambios simultáneos, manejo de fallos, versiones de datos ni recuperación ante pérdida de conexión. La compatibilidad entre el progreso local y la persistencia remota requiere diseño y pruebas.

## 11. Infraestructura y despliegue

- **Entorno local:** Docker Compose está previsto para orquestar servicios de desarrollo. El README indica que los comandos Compose aplican cuando exista un archivo de configuración; no se encontró evidencia de un archivo Compose configurado en las fuentes técnicas consultadas.
- **Destino de despliegue:** Google Cloud Run está contemplado para servicios contenerizados. No se afirma que exista un despliegue productivo.
- **Entornos:** las configuraciones de desarrollo, pruebas y producción, sus redes, dominios y variables no están definidas en las fuentes consultadas.

El diagrama antiguo menciona Docker, Docker Compose y proveedores alternativos de nube/VPS. No debe utilizarse como especificación vigente de despliegue.

## 12. Seguridad

El backend incorpora JWT access/refresh con expiraciones configurables y rotación del refresh token; la PWA los conserva en `localStorage` y Flutter usa `flutter_secure_storage`. El WebSocket privado requiere el primer mensaje de autenticación. La seguridad, operación y despliegue no se han probado en ambiente real.

Antes de una integración o despliegue deberán definirse, como mínimo, las políticas de ciclo de vida de tokens, permisos, protección de credenciales y secretos, transporte seguro, tratamiento de datos personales, registros, respaldos y respuesta ante incidentes. Esta lista identifica decisiones pendientes; no afirma que esos controles estén implementados.

## 13. Tecnologías y dependencias

| Área | Referencia tecnológica actual | Estado o límite |
|---|---|---|
| Videojuego | Unity 6000.6.2f1 y C# | Fuente incorporada; consultas de catálogo presentes; build no verificada. |
| PWA | React, TypeScript, Vite y Tailwind CSS | Fuentes presentes; build e integración no verificados. |
| Aplicación móvil | Flutter y Dart | Fuentes, `pubspec.yaml` y pruebas presentes; análisis y pruebas no verificados. |
| Backend | Python y FastAPI | Prototipo funcional reportado; no acredita integración completa ni producción. |
| Base documental | MongoDB Atlas | Decisión confirmada; backend declara colecciones e índices, documentados en bases-de-datos.md; conexión no probada. |
| Game data | MySQL | New installation: `db/init_mysql.sql` followed by `db/seeds/seed_mysql.sql`. Reference dump: `dbCowsmo.sql`, unsafe for existing data. |
| Autenticación | JWT con Access Token y Refresh Token | Implementación observada en backend; validación de ejecución y seguridad pendiente. |
| Entorno local | Docker Compose | Previsto; configuración no verificada en las fuentes consultadas. |
| Despliegue | Google Cloud Run | Destino contemplado; no se reporta despliegue productivo. |

El repositorio contiene manifests de Backend, PWA, Flutter y Unity. No se encontró configuración Docker Compose ni artefacto de despliegue en las ubicaciones inspeccionadas.

## 14. Estado actual de implementación

El repositorio contiene proyectos fuente de Unity, PWA, Flutter y Backend. El código observable implementa juego, interfaces móviles/web y endpoints, pero la cobertura funcional y el estado de compilación no se validaron completamente. Unity solo tiene consultas limitadas al Backend; PWA y Flutter incluyen clientes más amplios.

Este estado se basa en inspección del código y manifests; no demuestra integración en ejecución. No se encontró despliegue productivo.

## 15. Riesgos técnicos y decisiones pendientes

- Mantener sincronizados este documento y el [diagrama editable vigente](../recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio). Su exportación [PNG](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png) es anterior a la revisión final y requiere regeneración. El [JPG histórico](../recursos/diagramas/Diagrama%20de%20Arquitectura.jpg) se conserva como referencia anterior.
- Confirmar las responsabilidades exactas de cada cliente y qué operaciones requieren conectividad.
- Validar contratos entre las tres aplicaciones cliente y FastAPI con pruebas end-to-end; el inventario de rutas está en la documentación de API.
- Keep the MySQL new-install schema and catalog seed aligned with Backend queries; the root dump contains DROP and is not a safe update path.
- Definir el ciclo de vida de Access Token y Refresh Token, los permisos y las responsabilidades de autorización.
- Diseñar la sincronización local/remota y resolver conflictos y fallos de conectividad.
- Confirmar la configuración de Docker Compose y preparar el destino Cloud Run sin presentarlo como ya desplegado.
- Precisar políticas de seguridad, manejo de secretos, protección de datos, respaldo, monitoreo y recuperación.
- Validar técnicamente en fase de desarrollo la comunicación reportada de PWA y Flutter con FastAPI, la conexión de FastAPI con ambos almacenes y completar la integración pendiente de Unity.
- Añadir evidencias de pruebas antes de afirmar compatibilidad, seguridad o funcionamiento integral.

### Fuentes técnicas consultadas

- [README actual](../../README.md), como referencia tecnológica vigente del repositorio.
- [Documento general del proyecto](../proyecto.md) y [GDD](../videojuego/gdd.md), para alcance y clientes del ecosistema.
- [Diagrama editable de arquitectura vigente](../recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) y [PNG de consulta](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png), que representan la arquitectura lógica prevista y no acreditan integración.
- [Diagrama de Arquitectura.jpg](../recursos/diagramas/Diagrama%20de%20Arquitectura.jpg), conservado como referencia histórica con tecnologías anteriores.
- README y documentación técnica del repositorio histórico, que contienen alternativas previas pero no incluyen código/configuración de backend o infraestructura verificable.

## Implementación observada en el repositorio

Esta sección complementa las descripciones de diseño con las fuentes incorporadas. El backend presente contiene una aplicación FastAPI con routers para autenticación, perfiles, contenido público, videojuego, rankings, administración y comunidad. Tiene endpoints HTTP y WebSockets; el inventario está en [API y endpoints](api-y-endpoints.md). La PWA presente usa React Router, Axios, contextos de sesión/tiempo real y Service Worker; Flutter usa Dart, HTTP, almacenamiento seguro y WebSocket; el detalle está en [producto PWA](../producto/pwa.md) y en los README de plataforma.

La configuración del backend declara conectores PyMongo y SQLAlchemy/PyMySQL, variables de conexión para Mongo y MySQL, comprobaciones de conectividad al iniciar e índices Mongo. Esto acredita código de configuración, no conexión exitosa en ejecución. Las colecciones encontradas y el esquema SQL raíz se documentan en [bases de datos](base-de-datos.md).

The current MySQL new-install flow uses the aligned initializer and seed; the root dump contains DROP and is a reference only. See [database docs](base-de-datos.md).

El backend implementa emisión JWT access/refresh, autenticación bearer, renovación y roles `user`/`admin`. La PWA conserva los tokens en `localStorage` y Flutter los guarda en almacenamiento seguro. El código backend acepta identificadores Unity para puntuación, pero Unity no implementa autenticación ni envío de resultados.

Requisitos, variables y comandos locales están en [configuración y despliegue](configuracion-y-despliegue.md). Las pruebas encontradas y su estado se registran en [estado de pruebas](../calidad/estado-de-pruebas.md). PWA pasó TypeScript y los tests de protocolo; los demás bloqueos y la ausencia de conexiones reales están registrados allí.
