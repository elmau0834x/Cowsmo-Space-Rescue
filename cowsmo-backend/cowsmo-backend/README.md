# Cowsmo: Space Rescue – Backend

[Entrada del producto](../README.md) · [README principal](../../README.md)

Backend FastAPI de desarrollo con MongoDB Atlas y MySQL. La aplicación obtiene la URI de MongoDB desde `.env`; MySQL se prepara según el esquema local descrito más abajo. Docker queda fuera de esta configuración.

## Mapa de arquitectura interna

El punto de entrada de FastAPI está en `app/main.py`; los módulos se organizan por rutas, servicios compartidos y acceso a datos:

| Ruta | Responsabilidad y módulos observados |
|---|---|
| `app/api/v1/` | Routers HTTP agrupados por dominio: `auth.py` autenticación; `profiles.py` perfiles; `public.py` Wiki y catálogos públicos; `game.py` progreso y puntuaciones; `rankings.py` clasificaciones; `social.py` comunidad, favoritos, notificaciones y actividad; `admin.py` operaciones administrativas. Los métodos y rutas completos están en [API y endpoints](../../Docs/arquitectura/api-y-endpoints.md). |
| `app/core/` | Servicios transversales: `config.py` configuración; `dependencies.py` dependencias comunes; `security.py` seguridad y tokens; `keycloak.py` integración relacionada con Keycloak; `websocket_manager.py` gestión de conexiones WebSocket; `realtime_updates.py` avisos de tiempo real; y módulos de moderación, visibilidad, reputación, ubicación, personalización y eventos de usuario. |
| `app/database/` | Conectores de persistencia: `mongodb.py` para MongoDB Atlas y `mysql.py` para MySQL. |
| `db/` | Recursos SQL operativos del backend, incluido `init_mysql.sql`. |
| `db/seeds/` | Semilla MySQL y datos/scripts relacionados con Wiki y MongoDB. Su ejecución se explica en [README_SEEDS.md](README_SEEDS.md). |
| `scripts/` | Comandos auxiliares para cargar datos iniciales, incluidos los scripts de semillas MongoDB y Wiki. |
| `tests/` | Pruebas automatizadas organizadas por áreas como Wiki, rankings, logros, autenticación, actividad social, tiempo real y moderación. Su inventario y estado están en [estado de pruebas](../../Docs/calidad/estado-de-pruebas.md). |

### MySQL installation sources

`db/init_mysql.sql` and `db/seeds/seed_mysql.sql` are the operational sources for a new installation. They create the schema and insert catalog rows without updating existing records. `dbCowsmo.sql` is a reference dump with DROP instructions; do not run it against data to preserve. See [database docs](../../Docs/arquitectura/base-de-datos.md).

### Documentación técnica del repositorio

- [API y endpoints](../../Docs/arquitectura/api-y-endpoints.md)
- [Bases de datos](../../Docs/arquitectura/base-de-datos.md)
- [Configuración y despliegue](../../Docs/arquitectura/configuracion-y-despliegue.md)
- [Estado de pruebas](../../Docs/calidad/estado-de-pruebas.md)

## Roles y permisos

- Visitante (guest): acceso anónimo a endpoints públicos. No es una cuenta almacenada.
- Usuario (user): cuenta registrada y autenticada.
- Administrador (admin): cuenta autenticada con permisos administrativos.

El registro público siempre crea usuarios con rol `user`. Para desarrollo local, el seed crea cuentas de demostración de jugador y administrador; para otras cuentas, el rol `admin` se asigna manualmente mediante MongoDB.

## Requisitos

- Python 3.11 o superior (recomendado 3.12).
- Una base MongoDB Atlas accesible desde el entorno donde se ejecuta el backend.
- MySQL Server ejecutándose localmente.
- MongoDB Compass y MySQL Workbench son clientes gráficos; Compass no sustituye el servicio MongoDB Atlas ni Workbench el servidor MySQL.

## 1. Preparar MongoDB Atlas

Configura `MONGODB_URI` con la URI privada del proyecto en MongoDB Atlas y `MONGODB_DATABASE` con la base asignada. No uses una instancia MongoDB local para este ecosistema. Asegura que el entorno de desarrollo tenga acceso al servicio Atlas. La API crea los índices declarados al iniciar.

## 2. Preparar MySQL

Abre MySQL Workbench y ejecuta el contenido de `db/init_mysql.sql`.
Esto crea la base `cowsmo_game` y las tablas del catálogo.

The initializer is statically aligned with the dump's 12 tables. `CREATE TABLE IF NOT EXISTS` is for new installations and does not migrate existing tables. Back up an existing database and prepare a reviewed migration. Do not run `dbCowsmo.sql`, which contains `DROP TABLE`. Then run `db/seeds/seed_mysql.sql` to insert missing catalog rows only.

### Correo de verificacion y recuperacion

Registro, verificacion y recuperacion requieren un servidor SMTP real con TLS y una URL publica de la PWA. Configura `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_FROM`, `MAIL_USE_TLS`, `APP_PUBLIC_URL`, `EMAIL_VERIFICATION_MINUTES` y `PASSWORD_RESET_MINUTES`. Sin esa configuracion el registro responde 503 y no crea una cuenta; las operaciones publicas de recuperacion no envian correo ni confirman si existe el usuario. La configuracion se muestra como nombres vacios en `.env.example`; no hay proveedor preconfigurado ni entrega comprobada.

### Limitacion de intentos

Las rutas de autenticacion y WebSocket usan contadores compartidos de MongoDB. Configura `RATE_LIMIT_HMAC_KEY` con una clave aleatoria independiente de al menos 32 caracteres; si falta, el limitador responde `503`. `RATE_LIMIT_POLICIES_JSON` permite ajustar las cuotas y `TRUSTED_PROXY_CIDRS` solo debe incluir proxies controlados. El procedimiento y los valores iniciales están en `Docs/arquitectura/api-y-endpoints.md`.

## 3. Configurar variables

Copia `.env.example` a `.env` y configura la contraseña real de MySQL y una clave secreta aleatoria de al menos 32 caracteres.

PowerShell:

```powershell
Copy-Item .env.example .env
```

No subas `.env` a Git. Genera una clave con `python -c "import secrets; print(secrets.token_urlsafe(48))"` y colócala en `SECRET_KEY`.

## 4. Instalar dependencias

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Iniciar API

Desde la raíz `cowsmo-backend`:

```powershell
uvicorn app.main:app --reload
```

Documentación interactiva: http://127.0.0.1:8000/docs

Liveness: http://127.0.0.1:8000/health/live

Readiness (MongoDB, índices, limitador y MySQL): http://127.0.0.1:8000/health/ready. La ruta anterior `/api/v1/health` se conserva como alias.

## 6. Crear primer administrador

Primero registra una cuenta desde `/docs` usando `POST /api/v1/auth/register`.
Después abre MongoDB Compass conectado a Atlas, selecciona la base indicada por `MONGODB_DATABASE` y la colección `users`, localiza esa cuenta y cambia `role` de `user` a `admin`.

Hazlo únicamente para la cuenta administradora de confianza. Nunca habilites un endpoint público para asignar administradores.

## Endpoints incluidos

- Auth: registro, login, refresh, logout y sesión actual.
- Profiles: consulta y actualización del perfil propio.
- Público: Wiki publicada y catálogos de mundos/niveles.
- Game: consulta/actualización de progreso y envío de puntuaciones.
- Rankings: global, temporadas y clasificación por temporada.
- Social: feed de publicaciones publicadas, favoritos, notificaciones, historial y logros del usuario.
- Admin: usuarios, roles, estado de cuentas, artículos Wiki, temporadas y validación de puntuaciones.
- Administración Social: crear, editar, publicar, ocultar y eliminar publicaciones; solo cuentas `admin`.
- Moderación Social: el backend bloquea una lista inicial de lenguaje ofensivo y amenazas directas al crear, editar o publicar; no sustituye la revisión humana.
- Privacidad Social: cada publicación puede ser pública o privada; las privadas solo son accesibles por su autor, también frente a administradores. Las publicaciones antiguas sin privacidad explícita permanecen públicas. Los reportes creados anteriormente conservan sus datos y las imágenes alojadas en URL externas dependen de la privacidad de su proveedor.
- Tiempo real: `/ws` requiere autenticación y envía avisos de cambios personales, sociales o administrativos según corresponda. `/ws/public` solo comunica cambios públicos, también a visitantes. La PWA vuelve a consultar los datos autorizados y se sincroniza al reconectarse; los avisos no incluyen datos privados. Las conexiones se gestionan en memoria, por lo que todas las sesiones deben usar el mismo proceso de API; varios procesos o servidores requieren un mecanismo compartido de mensajería. Los cambios directos en las bases de datos no generan estos avisos.

## Notas de seguridad y alcance

Este proyecto es una base funcional de desarrollo, no una implementación lista para producción.
Antes de publicar en Internet deben configurarse y comprobarse un proveedor SMTP y la URL publica de la PWA; el codigo incluye verificacion de correo y recuperacion, pero la entrega no se ha comprobado. También deben verificarse las cuotas y los proxies de confianza del rate limiter, la política de CORS de producción, el almacenamiento seguro de tokens en cada cliente, la validación antifraude de puntuaciones y las pruebas automatizadas. Unity solo consulta health y catálogo; su autenticación y sincronización de partidas no están implementadas.
El token de acceso es JWT; el refresh token se almacena como hash y rota al renovarse.
Las puntuaciones se reciben inicialmente como `pending`; un administrador debe validarlas antes de que entren al ranking.
El ranking usa la mejor puntuación por usuario y nivel, suma esos máximos y desempata por menor suma de duración de las partidas que consiguieron esos máximos.

## Scripts de datos iniciales

Consulta `README_SEEDS.md` para ejecutar `db/seeds/seed_mysql.sql` y `python -m scripts.seed_mongodb`. El seed de MongoDB crea cuentas de demostración para desarrollo; están documentadas allí. No ejecutes ese seed en producción.

## Endpoints añadidos para la PWA corregida

- `GET /api/v1/catalog/planets`
- `GET /api/v1/catalog/characters`
- `GET /api/v1/admin/scores/pending` (solo admin)
- `GET /api/v1/social/posts` (feed autenticado)
- `GET` y `POST /api/v1/admin/social/posts` (solo admin)
- `PATCH` y `DELETE /api/v1/admin/social/posts/{post_id}` (solo admin)

Las respuestas de favoritos, notificaciones y artículos Wiki incluyen un campo `id` para que el cliente pueda operar con los recursos sin depender de `_id`.
