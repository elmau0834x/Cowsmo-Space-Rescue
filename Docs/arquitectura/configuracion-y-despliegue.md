# Configuración y despliegue

Este documento describe los requisitos y comandos de desarrollo local presentes en los manifiestos y README de los proyectos. No define una configuración de producción ni acredita que los comandos se hayan ejecutado.

## Backend FastAPI

### Requisitos declarados

`cowsmo-backend/cowsmo-backend/requirements.txt` declara: FastAPI `>=0.115,<1.0`, Uvicorn `>=0.30,<1.0`, PyMongo `>=4.8,<5.0`, SQLAlchemy `>=2.0,<3.0`, PyMySQL `>=1.1,<2.0`, pydantic-settings `>=2.5,<3.0`, Pydantic Email `>=2.9,<3.0`, PyJWT `>=2.9,<3.0`, pwdlib[argon2] `>=0.2,<1.0` y python-dotenv `>=1.0,<2.0`. El README del backend recomienda Python 3.11+ (3.12 recomendado).

El punto de entrada es `app.main:app`. El README local describe venv e inicio con Uvicorn:

```powershell
cd cowsmo-backend/cowsmo-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

El arranque ejecuta comprobaciones Mongo/MySQL y crea índices Mongo. La URL local de documentación interactiva indicada por el README es `/docs`; disponibilidad depende de que el proceso arranque.

### Variables de entorno

Se leyeron solo nombres, no valores. `app/core/config.py` usa un archivo `.env` ignorado por Git en la carpeta del backend. El ejemplo declara:

| Nombre | Uso deducible del código |
|---|---|
| `APP_NAME`, `APP_ENV`, `API_V1_PREFIX` | Nombre, entorno y prefijo API |
| `SECRET_KEY`, `ACCESS_TOKEN_MINUTES`, `REFRESH_TOKEN_DAYS` | Firma/duración JWT |
| `MONGODB_URI`, `MONGODB_DATABASE` | Conexión y base MongoDB |
| `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` | Conexión MySQL |
| `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_FROM`, `MAIL_USE_TLS` | Configuracion del SMTP real. TLS requerido; el codigo no incluye proveedor por defecto. |
| `APP_PUBLIC_URL` | URL publica de la PWA para construir links de verificacion y recuperacion. |
| `EMAIL_VERIFICATION_MINUTES`, `PASSWORD_RESET_MINUTES` | Vencimiento configurable de tokens de un uso; limites positivos hasta 1440 minutos. |
| `RATE_LIMIT_HMAC_KEY` | Clave privada independiente de al menos 32 caracteres para derivar identificadores HMAC opacos. Obligatoria para las rutas protegidas; sin ella esas solicitudes responden `503`. No reutilizar `SECRET_KEY`. |
| `RATE_LIMIT_POLICIES_JSON` | Objeto JSON opcional para ajustar las ventanas (`window_seconds`) y límites por dimensión de cada operación. Los valores predeterminados están en `app/core/rate_limiter.py`. |
| `TRUSTED_PROXY_CIDRS` | Lista separada por comas de redes CIDR de proxies confiables. Vacío por defecto; se ignora `X-Forwarded-For` si el peer no pertenece a una de estas redes. |

El archivo `.env.example` contiene los nombres de configuracion SMTP y sus duraciones, sin credenciales reales. El proveedor no esta configurado por defecto; define `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_FROM`, `MAIL_USE_TLS=true`, `APP_PUBLIC_URL`, `EMAIL_VERIFICATION_MINUTES` y `PASSWORD_RESET_MINUTES` en el entorno de ejecucion. No se inspecciono `.env` ni se verifico entrega de correo.

### Limitación de intentos

Las rutas de autenticación consumen contadores atómicos de MongoDB en `rate_limit_buckets`; la expiración se limpia mediante un índice TTL. Cada identificador de operación/dimensión se deriva con HMAC y no almacena correos, IP, sesiones ni tokens originales. Se requiere `RATE_LIMIT_HMAC_KEY`; si falta o MongoDB no puede actualizar el contador, la operación protegida falla con `503` (fallo cerrado). Las políticas predeterminadas y el formato de `RATE_LIMIT_POLICIES_JSON` están descritos en [API y endpoints](api-y-endpoints.md).

La IP procede de la conexión. `X-Forwarded-For` se acepta solo si el peer inmediato coincide con `TRUSTED_PROXY_CIDRS`; en ese caso se recorre la cadena desde el proxy más próximo. El proxy debe reemplazar o añadir la cabecera sin aceptar valores del cliente como autoridad. No hay proxies productivos definidos en el repositorio. En IPv6 el límite usa el prefijo `/64`. Las ventanas son fijas y pueden permitir una ráfaga alrededor del cambio de ventana. Todas las instancias deben compartir MongoDB, `RATE_LIMIT_HMAC_KEY` y la política JSON. Cambiar la clave reinicia efectivamente los contadores; deja que el índice TTL elimine los registros antiguos.

### Health checks y dependencias

`GET /health/live` solo confirma que el proceso responde y no consulta servicios externos. `GET /health/ready` devuelve `200` si MongoDB, la inicialización de índices, el almacenamiento del limitador y MySQL están disponibles; en otro caso devuelve `503` con estados resumidos. `GET /api/v1/health` se conserva como alias de readiness. La respuesta indica si la configuración de correo está completa, pero no prueba conectividad ni entrega SMTP y no afecta readiness porque el correo solo se requiere en algunos flujos de cuenta. Los checks de disponibilidad pueden escribir un único heartbeat con expiración TTL en la colección del limitador.

El proceso inicia aunque MongoDB o MySQL estén temporalmente caídos. Un inicializador de MongoDB reintenta la creación de índices con backoff; readiness permanece en `503` hasta que termina. MongoDB usa timeout de selección/conexión de 3 s y socket de 10 s; MySQL usa conexión y espera de pool de 5 s, `pool_pre_ping` y reciclado cada 30 min. El shutdown cierra el pool SQLAlchemy y el cliente MongoDB. Las consultas afectadas reciben `503` genérico, sin URI ni mensaje interno. Configura las sondas del proveedor de hosting para usar liveness en reinicios y readiness para retirar temporalmente una instancia del tráfico; la plataforma de despliegue aún no está definida.

## PWA React

### Requisitos y comandos

`cowsmo-pwa/cowsmo-pwa/package.json` declara React/React DOM 18.3.1, React Router DOM 6.28.1, Axios 1.7.9, TypeScript 5.6.3, Vite 5.4.14 y Tailwind CSS 3.4.17 (versiones/rangos tal como están fijados en el manifiesto y lockfile). Se requiere Node.js y npm; el README indica Node 20+.

```powershell
cd cowsmo-pwa/cowsmo-pwa
npm install
npm run dev
npm run build
npm run preview
```

Scripts disponibles: `dev` (Vite), `build` (TypeScript y Vite) y `preview` (preview local de compilación). Vite configura el puerto 5173 y proxy de desarrollo para `/api/v1` y `/ws` hacia FastAPI local en puerto 8000.

### Variables PWA

El ejemplo declara `VITE_API_URL` y `VITE_APP_NAME`. El cliente usa `VITE_API_URL`; en ausencia de valor usa proxy `/api/v1` durante desarrollo y una dirección local fallback en compilaciones no dev. No se encontró consumo de `VITE_APP_NAME` en la revisión estática. Valores de Vite se incorporan al cliente y no deben contener secretos.

## Integración y producción

PWA y Flutter incluyen clientes FastAPI; Unity consulta las rutas públicas `GET /health/live` y `GET /api/v1/catalog/levels`. No se probó conectividad end-to-end. Unity no sincroniza progreso o puntuaciones porque aún no implementa autenticación y el contrato actual del juego. La PWA tiene proxy de desarrollo Vite; el backend usa CORS explícito, pero los orígenes productivos no están definidos. No se encontraron archivos Compose ni configuración productiva aprobada. Despliegue, TLS, dominio, secretos, escalado, copias de seguridad y observabilidad: **Pendiente de validación en fase de desarrollo.**

El código Flutter está en `cowsmo-flutter/cowsmo-flutter/cowsmo-flutter/`; el proyecto Unity está en `cowsmo-unity/`. Revisa sus README para requisitos, rutas de configuración y limitaciones.

## Manejo de archivos sensibles

Los proyectos contienen `.env` y `.env.example`; los `.env` efectivos están excluidos por las reglas internas y el `.gitignore` raíz también protege configuraciones locales en la raíz del repositorio. No se imprimieron ni documentaron valores efectivos. Los archivos de producto permanecen sin seguimiento en el estado observado; antes de incorporarlos, vuelve a comprobar `git status` y las reglas de exclusión.

[API y endpoints](api-y-endpoints.md) · [Base de datos](base-de-datos.md)
