# API y endpoints

## Alcance y fuente

Inventario estático de `cowsmo-backend/cowsmo-backend/app/main.py` y `app/api/v1/`. Los endpoints versionados usan el prefijo configurado por `API_V1_PREFIX` (valor predeterminado del código: `/api/v1`). La tabla describe rutas implementadas en el código, no disponibilidad en un entorno desplegado. No se ejecutaron solicitudes.

## Rutas

Los cuerpos y respuestas se validan principalmente mediante modelos Pydantic de `app/schemas.py`; las respuestas que no tienen un modelo explícito se construyen en cada handler. Los parámetros opcionales y valores límite constan en los handlers.

| Método | Ruta | Acceso según dependencias del código |
|---|---|---|
| GET | `/` | Público; metadatos de la API |
| GET | `/health/live` | Publico; estado del proceso sin consultar dependencias |
| GET | `/health/ready` | Publico; MongoDB, MySQL, indices y limitador; `503` si falta una dependencia |
| GET | `/api/v1/health` | Alias compatible de readiness |

`/health/live` responde `200` sin consultar dependencias. Readiness devuelve `200` solo cuando MongoDB, sus índices, el almacenamiento del limitador y MySQL están disponibles; si no, devuelve `503`. Su campo `status` puede ser `degraded` con HTTP `200` cuando esas dependencias están listas pero falta configuración SMTP. El indicador SMTP solo refleja configuración y no comprueba conexión ni entrega.
| POST | `/api/v1/auth/register` | Publico; crea cuenta no verificada y solicita correo configurado |
| POST | `/api/v1/auth/login` | Publico; emite tokens solo para cuenta activa que no este explicitamente sin verificar |
| POST | `/api/v1/auth/email-verification` | Publico; valida token de un uso y expiracion |
| POST | `/api/v1/auth/email-verification/resend` | Publico; respuesta generica, reenvio si cuenta lo requiere |
| POST | `/api/v1/auth/password-recovery` | Publico; respuesta generica, no confirma si el correo existe |
| POST | `/api/v1/auth/password-reset` | Publico; valida token, cambia auth_version, revoca refresh sessions y WebSockets |
| POST | `/api/v1/auth/change-password` | Usuario autenticado; cambia auth_version, guarda hash y revoca sesiones/WebSockets |
| POST | `/api/v1/auth/refresh` | Refresh token válido |
| POST | `/api/v1/auth/logout` | Refresh token válido |
| GET | `/api/v1/auth/me` | Usuario autenticado |
| GET, PATCH | `/api/v1/profiles/me` | Usuario autenticado; consulta/actualiza perfil propio |
| GET | `/api/v1/profiles/{profile_id}/preview` | Usuario autenticado |
| GET | `/api/v1/profiles/me/social-activity` | Usuario autenticado |
| GET | `/api/v1/wiki/articles`, `/api/v1/wiki/articles/{slug}` | Público; contenido publicado |
| GET | `/api/v1/catalog/worlds`, `/api/v1/catalog/levels`, `/api/v1/catalog/planets`, `/api/v1/catalog/characters` | Público; `world_id` filtra niveles |
| GET, PUT | `/api/v1/game/progress` | Usuario autenticado; consulta/actualiza progreso |
| POST | `/api/v1/game/scores` | Usuario autenticado; envía puntuación pendiente de validación |
| GET | `/api/v1/rankings/global`, `/api/v1/rankings/seasons`, `/api/v1/rankings/seasons/{season_id}` | Público |
| GET | `/api/v1/social/locations` | Público |
| GET, POST | `/api/v1/social/posts` | Lectura según visibilidad; creación requiere rol `user` |
| PATCH | `/api/v1/social/posts/{post_id}` | Autor/usuario autorizado según reglas del handler |
| GET, POST | `/api/v1/social/posts/{post_id}/comments` | Lectura conforme a visibilidad; creación autenticada |
| POST, DELETE | `/api/v1/social/posts/{post_id}/like` | Usuario autenticado |
| POST | `/api/v1/social/posts/{post_id}/hide`, `/api/v1/social/posts/{post_id}/report` | Usuario autenticado |
| GET, POST, DELETE | `/api/v1/favorites`, `/api/v1/favorites/{favorite_id}` | Usuario autenticado |
| GET | `/api/v1/notifications`, `/api/v1/activity`, `/api/v1/activity-center`, `/api/v1/achievements` | Usuario autenticado |
| PATCH | `/api/v1/notifications/{notification_id}/read` | Usuario autenticado |
| GET | `/api/v1/admin/users`, `/api/v1/admin/social/conduct-log`, `/api/v1/admin/scores/pending`, `/api/v1/admin/social/posts`, `/api/v1/admin/social/reports` | Administrador |
| PATCH | `/api/v1/admin/users/{user_id}/role`, `/api/v1/admin/users/{user_id}/status`, `/api/v1/admin/scores/{score_id}/validate`, `/api/v1/admin/social/posts/{post_id}`, `/api/v1/admin/social/reports/{report_id}/resolve` | Administrador |
| POST | `/api/v1/admin/wiki/articles`, `/api/v1/admin/seasons`, `/api/v1/admin/social/posts`, `/api/v1/admin/notifications` | Administrador |
| DELETE | `/api/v1/admin/social/posts/{post_id}` | Administrador |

Los nombres anteriores se basan en decoradores y dependencias de los routers. Las políticas de privacidad/moderación de publicaciones están implementadas en `social.py` y `admin.py`; para detalles de cada parámetro, esquema de respuesta y errores, consultar esos handlers y `schemas.py`. No se documentan rutas que no estén declaradas allí.

### Esquemas de entrada principales

Resumen de modelos de solicitud declarados en `app/schemas.py`; los handlers pueden aceptar además parámetros de consulta o ruta.

| Modelo | Campos y validaciones observadas |
|---|---|
| `RegisterRequest` | `email`, contraseña 10–128 caracteres, `username` 3–30 alfanumérico/guion bajo, `display_name` 1–60 |
| `LoginRequest` | `email`, `password`, `device_id?`, `device_name?`, `platform` limitado a `pwa`, `flutter`, `unity_windows`, `unity_android` |
| `EmailActionRequest` | `email` validado; usada por reenvio y recuperacion |
| `OneTimeTokenRequest` / `PasswordResetRequest` | Token opaco; contrasena nueva de 10-128 caracteres |
| `ChangePasswordRequest` | contraseña actual y nueva (10–128); deben diferir |
| `RefreshRequest` | `refresh_token` |
| `ProfileUpdate` | campos opcionales de presentación, idioma/tema, notificaciones y preferencias sociales; validaciones de región, avatar, marcos e insignias |
| `ProgressUpdate` | IDs actuales y niveles completados contrastados con el catálogo MySQL; tiempo acumulado declarado por el cliente y no negativo; `base_version` no negativa para escritura condicional. Los niveles/objetivos completados siguen siendo declaraciones del cliente. |
| `ScoreSubmission` | IDs de intento/mundo/nivel no vacíos, puntuación no negativa, duración positiva y plataforma Unity Windows/Android. El Backend verifica nivel-mundo activo y temporada activa; guarda la puntuación como `pending`. |
| `FavoriteCreate` | tipo en `character`, `planet`, `article`, `post`; `target_id` |
| `SocialPostCreate` / `SocialPostUpdate` | zona, privacidad, ubicación, idioma, categoría, contenido, media y estado; valores enumerados y validaciones de texto/URL/región |
| `SocialCommentCreate` | texto 1–400 y `parent_comment_id?` |
| `SocialReportCreate` / `SocialReportResolution` | tipo/razón y resolución aprobada/rechazada con ajustes de puntos acotados |
| `RoleUpdate` / `StatusUpdate` | rol `user`/`admin`; estado `active`/`locked`/`disabled` |
| `SeasonCreate` | nombre, descripción opcional, fechas en texto y estado `scheduled`/`active` |
| `WikiCreate` | título, slug validado, categoría, contenido, estado y `details?` |
| `SystemAnnouncement` | título 3–120 y mensaje 1–1000 |

La salida se arma en los handlers y no existe un modelo de respuesta común para todas las rutas; sus claves no están normalizadas en un contrato versionado. FastAPI genera OpenAPI a partir de la aplicación y sus anotaciones cuando se ejecuta; no se generó ni consultó OpenAPI en esta auditoría. La verificación exhaustiva de cada respuesta es una tarea pendiente.

### Integridad del juego

- El progreso pertenece al usuario autenticado y la respuesta lo marca `progress_source="client_declared"`. El Backend comprueba que mundo y nivel actuales sean activos, que el nivel corresponda al mundo indicado y que los niveles declarados existan. Conserva el conjunto de IDs enviados, pero eso no demuestra que se haya completado una partida; el tiempo acumulado también es declarado por el cliente.
- `base_version` se incluye en el filtro de reemplazo atómico. Una versión obsoleta o una escritura concurrente devuelve conflicto `409`; las listas de niveles se acumulan y el tiempo total no disminuye para evitar regresiones por actualizaciones parciales.
- Las puntuaciones son datos declarados por el cliente y se almacenan con `submission_source="client_declared"`. Se comprueba la relación nivel-mundo, los campos no negativos/positivos y la temporada activa. Cada `attempt_id` es idempotente y único; los reintentos concurrentes devuelven el registro ya creado o conflicto si pertenece a otra cuenta.
- Los rankings solo consultan `validation_status="validated"`. La validación actual es una acción administrativa y no una verificación criptográfica de la partida. Por nivel se conserva la mayor puntuación y, en empate, la menor duración; en ranking de temporada se suman esas mejores puntuaciones y sus tiempos.
- Los logros `levels_completed` basados en el progreso se marcan `award_source="client_declared"`; la PWA los presenta como declaraciones, no como partidas verificadas. La aprobación administrativa de una puntuación no concede estos logros porque el contrato de puntuación no prueba que el nivel se completó. Registros históricos sin origen se devuelven como `legacy_unverified`. Ninguna de estas fuentes habilita insignias del perfil, que requieren un origen `server_verified` que todavía no existe. El logro secreto permanece en catálogo y no se otorga desde el campo que declara el cliente.
- No hay integración con Unity ni evidencia de partida firmada por un servidor de juego. Por ello el Backend no presenta el progreso cliente como resultado auténtico ni promete protección antitrampas.
- `level_requirements` contiene actualmente filas de tipo `score` con valor `0`; el código no define una secuencia ni una regla efectiva de desbloqueo entre niveles. El Backend valida existencia y relación de catálogo, sin inferir requisitos adicionales.

## Autenticación y autorización

- El backend utiliza JWT firmado con HS256. El access token incluye sujeto, rol, tipo y tiempos de emisión/expiración; su duración se configura mediante `ACCESS_TOKEN_MINUTES`.
- El refresh token es opaco, se almacena en MongoDB como hash, rota durante la renovación y su duración se configura mediante `REFRESH_TOKEN_DAYS`.
- Las rutas protegidas esperan `Authorization: Bearer <access token>`. Los handlers de renovación y cierre reciben `refresh_token` en el cuerpo.
- Roles encontrados: `user` y `admin`. El registro asigna `user`; las operaciones administrativas requieren `admin`. Las reglas específicas se aplican adicionalmente dentro de los handlers sociales.
- El acceso considera el estado de la cuenta. `get_current_user` rechaza usuarios inexistentes o no activos; endpoints administrativos cambian rol o estado.
- La PWA conserva ambos tokens en `localStorage` y trata de renovar tras una respuesta 401. Esta decisión técnica no equivale a una evaluación de seguridad.

## Registro, verificacion y recuperacion de cuenta

- `POST /api/v1/auth/register`: requiere SMTP y URL publica configurados. Crea la cuenta con `email_verified=false`, guarda solo el hash del token y su vencimiento, y solicita el correo. Si la entrega falla, elimina la cuenta y responde error; una respuesta exitosa solo indica que el servidor SMTP acepto el mensaje, no que llego al buzon.
- `POST /api/v1/auth/email-verification` recibe `{ "token": "..." }`; valida hash y expiracion en una actualizacion atomica, marca la cuenta verificada e invalida el token.
- `POST /api/v1/auth/email-verification/resend` recibe `{ "email": "..." }` y devuelve respuesta generica. `POST /api/v1/auth/password-recovery` usa la misma proteccion contra enumeracion. Sin SMTP configurado, ambos responden `503` global sin consultar la direccion.
- `POST /api/v1/auth/password-reset` recibe `{ "token": "...", "new_password": "..." }`; usa una escritura condicional de un solo uso, guarda el hash Argon2, invalida el token, incrementa `auth_version`, revoca refresh sessions y cierra WebSockets. Los endpoints HTTP rechazan inmediatamente access tokens con version anterior; un enlace valido tambien acredita acceso al correo y marca la cuenta verificada.
- Login, renovacion, dependencias HTTP y WebSockets rechazan usuarios con `email_verified=false`. Documentos historicos sin el campo siguen funcionando para evitar bloqueos masivos. Cambio y restablecimiento de contrasena incrementan `auth_version`, revocan refresh sessions y desconectan WebSockets.
- Los links usan el fragmento URL (`#token=...`), que no se envia al servidor de la PWA; el cliente lo quita de la barra de direcciones y mantiene el token solo en memoria. Los tokens de sesion siguen en `localStorage` como antes.
- Variables SMTP: `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_FROM`, `MAIL_USE_TLS`, `APP_PUBLIC_URL`, `EMAIL_VERIFICATION_MINUTES` y `PASSWORD_RESET_MINUTES`. TLS es obligatorio. No hay proveedor ni entrega real configurados/verificados en este repositorio.

## Limitación de intentos

El middleware limita por IP antes de validar o leer el cuerpo HTTP, por lo que las solicitudes malformadas también consumen la cuota IP. El endpoint añade el contador por cuenta, sesión o token después de validar el esquema. Ambos incrementan contadores MongoDB con `find_one_and_update` y `$inc`, usando un identificador determinista por operación, dimensión y ventana. El `_id` es un HMAC de la clave `RATE_LIMIT_HMAC_KEY`; los valores originales no se guardan. MongoDB debe compartir la misma base entre instancias y disponer del índice TTL creado al iniciar.

| Operación | Ventana | Dimensiones y límites predeterminados |
|---|---:|---|
| Login | 15 min | IP: 120; cuenta: 10 |
| Registro | 1 h | IP: 20 |
| Refresh | 1 h | IP: 120; sesión: 60 |
| Recuperación | 1 h | IP: 30; correo solicitado: 5 |
| Reenvío de verificación | 1 h | IP: 30; correo solicitado: 4 |
| Verificación | 15 min | IP: 60; token: 10 |
| Restablecimiento | 15 min | IP: 30; token: 10 |
| Cambio de contraseña | 15 min | IP: 60; usuario: 10 |
| Logout | 1 h | IP: 120; sesión: 120 |
| Conexión WebSocket privada | 15 min | IP: 60 |
| Conexión WebSocket pública | 15 min | IP: 120 |

Los valores son configurables por operación en `RATE_LIMIT_POLICIES_JSON` (por ejemplo `{"login":{"window_seconds":900,"limits":{"ip":120,"account":10}}}`). Cada solicitud válida consume cuota aunque termine correctamente; esto mantiene la comprobación concurrente sencilla y estricta, pero el límite por cuenta puede pausar temporalmente inicios de sesión repetidos. Los valores iniciales son configurables y deben ajustarse con tráfico real. Se rechaza una solicitud por encima del máximo con HTTP `429`, mensaje genérico y `Retry-After` en segundos. CORS expone ese encabezado a la PWA; Axios lo muestra y bloquea nuevos envíos locales hasta que venza, sin reintentos automáticos. La renovación sigue limitada a un solo reintento ante `401`.

Las direcciones se toman del peer HTTP/WebSocket salvo que este sea miembro de `TRUSTED_PROXY_CIDRS`; solo entonces se usa la cadena `X-Forwarded-For`. El proxy confiable debe reemplazar o añadir esa cabecera de forma segura. IPv6 se agrupa por `/64`. Si falta la clave HMAC o falla MongoDB, las operaciones protegidas responden `503` para no aceptar intentos sin contador; los WebSockets envían error genérico y cierran con código `1013`. El estado es compartido entre instancias que usan la misma base MongoDB; esta propiedad no se probó con infraestructura real. Las ventanas son fijas y permiten una ráfaga alrededor de su frontera.

No hay proxies de producción configurados en el repositorio. Configura únicamente las redes de los proxies controlados por el despliegue; no incluyas rangos de clientes ni redes amplias.

## WebSockets

| Ruta | Acceso | Comportamiento declarado en el código |
|---|---|---|
| `/ws` | Primer mensaje JSON `{"type":"authenticate","token":"<access token>"}`; requiere usuario activo | Espera autenticación antes de suscribir la conexión; confirma con `authenticated`, acepta `ping` y responde `pong` |
| `/ws/public` | Sin autenticación | Acepta `ping` y responde `pong`; recibe eventos públicos del gestor |

El middleware publica actualizaciones para solicitudes exitosas POST, PUT, PATCH y DELETE bajo el prefijo API. Las conexiones se gestionan en memoria. El protocolo de eventos y las limitaciones operativas deben revisarse junto con `app/core/realtime_updates.py` y `websocket_manager.py`; no se afirma una prueba de funcionamiento.

## Integración por producto

PWA y Flutter incluyen clientes FastAPI; Unity consulta health y el catálogo público. En esta auditoría se revisaron sus rutas estáticamente. Flutter ahora envía JWT WebSocket en el primer mensaje; Unity no implementa autenticación ni sincronización de progreso/puntuaciones. No se ejecutó una prueba end-to-end con servidor real.

**Pendiente de validación en fase de desarrollo.**

[Arquitectura general](arquitectura.md) · [Modelo de datos](base-de-datos.md) · [Estado de pruebas](../calidad/estado-de-pruebas.md)
