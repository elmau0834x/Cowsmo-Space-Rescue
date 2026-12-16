# Cowsmo: Space Rescue — PWA

[Entrada del producto](../README.md) · [README principal](../../README.md)

Aplicación web progresiva desarrollada con **React + Vite + TypeScript**, preparada para consumir el backend de Cowsmo construido con FastAPI.

## Requisitos

- Node.js 20 LTS o superior (recomendado).
- npm.
- Backend Cowsmo ejecutándose en `http://127.0.0.1:8000`.
- Backend configurado con acceso a MongoDB Atlas y MySQL disponible para sus operaciones de catálogo.

> MongoDB Compass y MySQL Workbench son clientes gráficos; la PWA no se conecta directamente a las bases de datos. Toda comunicación de datos pasa por FastAPI.

## Instalación en Windows (PowerShell)

Abre PowerShell en la carpeta `cowsmo-pwa`:

```powershell
npm install
Copy-Item .env.example .env
npm run dev
```

Abre `http://localhost:5173` en esta computadora. Para acceder desde otro dispositivo de la misma red, usa la dirección `Network` que muestra Vite y permite el puerto 5173 en el firewall si es necesario.

## Configuración de API

En `.env`:

```env
VITE_API_URL=/api/v1
VITE_APP_NAME=Cowsmo: Space Rescue
```

En desarrollo, Vite reenvía `/api/v1` y `/ws` al backend local. Mantén FastAPI en `127.0.0.1:8000`; no es necesario abrir su puerto ni cambiar CORS para acceder a través de Vite. Reinicia Vite después de modificar `.env`.

El proxy solo funciona con `npm run dev`. Para `npm run preview` o producción, configura un proxy equivalente en el servidor o establece `VITE_API_URL` con una URL accesible y configura CORS en FastAPI.

La conexión HTTP de desarrollo no cifra contraseñas ni tokens. Úsala solo en una red confiable; no expongas el servidor de desarrollo a Internet.

## Compilar

```powershell
npm run build
npm run preview
```

La compilación genera `dist/`.

## Cuentas locales de prueba

Para preparar cuentas de demostración, ejecuta `python -m scripts.seed_mongodb` desde `cowsmo-backend` en un entorno local aislado. Las credenciales no se publican en este README; confirma el estado de las cuentas en la base local y configura credenciales propias para pruebas. No reutilices valores de demostración en producción ni expongas el backend a Internet.

## Pantallas incluidas

| Código | Pantalla | Ruta |
|---|---|---|
| PWA-01 | Splash / entrada | `/` (redirige según sesión) |
| PWA-02 | Loading | Estado de carga compartido |
| PWA-03 | Login | `/login` |
| PWA-04a | Verificar correo | `/verify-email` |
| PWA-04b | Reenviar verificacion | `/verify-email/resend` |
| PWA-04c | Restablecer contrasena | `/reset-password` |
| PWA-04 | Recuperacion de contrasena | `/recovery` |
| PWA-05 | Cuenta bloqueada | `/lock-account` |
| PWA-06 | Ayuda de cuenta bloqueada; no existe desbloqueo por codigo | `/unlock-account` |
| PWA-07 | Acerca del software | `/about-software` |
| PWA-08 | Acerca del equipo | `/about-team` |
| PWA-09 | Inicio | `/home` |
| PWA-10 | Registro | `/register` |
| PWA-11 | Perfil y datos | `/profile` |
| PWA-12 | Progreso | `/progress` (`/rankings` redirige aquí; no es una vista separada) |
| PWA-13 | Logros | `/achievements` |
| PWA-14 | Wiki-Cowsmo | `/wiki` |
| PWA-15 | Configuración | `/settings` |
| PWA-17 | Detalle de personaje o planeta | `/detail?type=planet&id=...&name=...` |
| PWA-18 | Historial de actividad | `/activity` |
| PWA-19 | Favoritos | `/favorites` |
| PWA-20 | Notificaciones | `/notifications` |
| Social | Comunidades ambientales y gamer | `/social` |

La secuencia de identificadores no incluye **PWA-16**. No se asigna una pantalla a ese código porque no se encontró una definición asociada en la documentación revisada.

## Navegación por rol

Las cuentas `admin` ven Administración, gestión de publicaciones Social, perfil, Wiki, actividad, notificaciones y configuración. Las pantallas de jugador (Inicio, feed Social, Progreso y rankings, Logros, Favoritos y detalle de catálogo) se ocultan y sus rutas redirigen al panel administrativo. Los usuarios conservan la navegación de jugador y no pueden abrir las rutas administrativas.

La pantalla de progreso es de consulta: el videojuego sincroniza el progreso mediante la API.

## Integración actual con FastAPI

La PWA consume los endpoints existentes:

- `POST /auth/register`
- `POST /auth/email-verification`
- `POST /auth/email-verification/resend`
- `POST /auth/password-recovery`
- `POST /auth/password-reset`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`
- `GET /profiles/me`
- `PATCH /profiles/me`
- `GET /game/progress`
- `GET /achievements`
- `GET /wiki/articles`
- `GET /wiki/articles/{slug}`
- `GET /favorites`
- `POST /favorites`
- `DELETE /favorites/{favorite_id}`
- `GET /activity`
- `GET /notifications`
- `PATCH /notifications/{notification_id}/read`
- `GET /social/posts`
- `GET /admin/social/posts`
- `POST /admin/social/posts`
- `PATCH /admin/social/posts/{post_id}`
- `DELETE /admin/social/posts/{post_id}`

La PWA almacena access token y refresh token en `localStorage` y aplica una rotación del refresh token ante `401` (un único reintento coordinado). Los errores `429` muestran el tiempo de espera recibido en `Retry-After` y no generan reintentos automáticos.

### Módulo Social

La ruta `/social` es exclusiva para cuentas de jugador y requiere completar las preferencias de comunidad en **Configuración**. Allí se define zona inicial, país, región e idioma; esas preferencias se guardan únicamente en el navegador y no se sincronizan entre plataformas. El feed carga publicaciones `published` desde FastAPI/MongoDB. Si el endpoint no está disponible (sin conexión o respuesta `404`), muestra datos ficticios señalados como demostración. Las cuentas administradoras gestionan las publicaciones desde `/admin/social`: pueden crear, editar, publicar, ocultar o eliminar. Likes y comentarios siguen siendo locales y temporales; todavía no hay endpoints para persistirlos ni para que los jugadores creen publicaciones.

### Wiki-Cowsmo

La Wiki organiza los artículos publicados en Mundos, Personajes, Insignias, Niveles, Mapas e Historia. Los artículos antiguos de Lugares aparecen en Mundos y los de Universo u otras categorías en Historia. La búsqueda filtra la categoría seleccionada y cada ficha conserva el enlace al artículo y a favoritos. Tanto la Wiki como sus artículos siguen siendo públicos; al iniciar sesión muestran el menú de navegación correspondiente al rol.

El endpoint administrativo `POST /admin/wiki/articles` acepta opcionalmente `details`, con los campos definidos en `WikiDetails` del backend (textos, `image_url` y `gallery`, una lista de URL). El listado público incluye el contenido y estos datos para construir las fichas. Los campos ausentes se indican como no publicados; `entry_status` y `obtained_at` son datos editoriales, no reflejan automáticamente el progreso de cada jugador. El formulario administrativo existente crea artículos de texto y no edita todavía estos campos adicionales.

## Alcance real y funcionalidades pendientes en backend

La interfaz incluye las pantallas correspondientes a las 20 vistas, pero no se deben confundir pantallas diseñadas con endpoints ya implementados.

1. **Cuenta:** registro y recuperación requieren el SMTP real configurado en Backend. La PWA no afirma entrega del correo; los enlaces se validan mediante endpoints de un solo uso. No existe desbloqueo de cuentas desactivadas: el usuario debe contactar al equipo administrador.
2. **Bloqueo:** el backend puede devolver `403` para cuentas no activas; el flujo de soporte/desbloqueo debe definirse e implementarse.
3. **Detalle de personajes y planetas:** el backend actual no expone endpoints GET para consultar esos catálogos. La pantalla de detalle muestra los datos que reciba por URL y explica la limitación.
4. **Logros:** se muestran los logros que ya estén registrados en `user_achievements`. El backend no implementa aún el motor que evalúa y desbloquea logros.
5. **Contenido:** Wiki, notificaciones, actividad, catálogos y logros pueden aparecer vacíos hasta que existan registros en las bases de datos.
6. **Rankings:** la API dispone de endpoints de ranking global y por temporada. No hay una vista independiente en las 20 vistas; `/rankings` redirige a la vista de progreso.

## PWA y funcionamiento offline

- Incluye `manifest.webmanifest`, icono SVG y Service Worker.
- Cachea el shell y recursos GET del mismo origen.
- Devuelve la aplicación base cuando se abre una ruta navegable sin conexión.
- No cachea ni simula respuestas privadas de la API.
- Las funciones que requieren FastAPI no estarán disponibles sin conexión.

## Estructura

```text
cowsmo-pwa/
├── public/
│   ├── cowsmo-icon.svg
│   ├── manifest.webmanifest
│   └── sw.js
├── src/
│   ├── components/
│   ├── context/
│   ├── lib/
│   ├── pages/
│   ├── App.tsx
│   ├── main.tsx
│   ├── styles.css
│   └── types.ts
├── .env.example
├── index.html
├── package.json
└── vite.config.ts
```

### Mapa de responsabilidades

| Ruta | Responsabilidad y submódulos observados |
|---|---|
| `src/components/` | Piezas compartidas de interfaz y navegación: `Layout`, `PublicPagesLayout`, `RouteGuards`, componentes de composición/edición Social, campos de ubicación y elementos UI. |
| `src/context/` | Estado transversal de sesión y tiempo real. `AuthContext` gestiona el estado de autenticación; `RealtimeContext` establece y distribuye estado/eventos WebSocket a consumidores. |
| `src/lib/` | Integración y utilidades: `api.ts` configura Axios y manejo de tokens; `socialService.ts` agrupa operaciones Social; `googleAuth.ts` contiene el módulo relacionado con autenticación Google; `i18n.ts` contiene utilidades de internacionalización. |
| `src/pages/` | Vistas de producto agrupadas por dominio: `AuthPages`, `InfoPages`, `AppPages`, `WikiExplorer`, `SocialPage`, páginas administrativas, perfil/progreso y centro de actividad. `App.tsx` declara rutas y composición de proveedores. |
| `public/assets/` | Recursos estáticos. Incluye `brand/`, `cowsmo-cardboard/`, `cowsmo-ui/` (familias como botones, paneles, iconos y progreso), `cowsmo_navigation_assets/` y `cowsmo_recommended_assets/` (subcarpetas numeradas por tipo de recurso). `public/` también contiene el manifest y el Service Worker. |

Consulta el [índice de recursos de la PWA](public/assets/README.md) para ubicar sus familias visuales y los índices específicos de navegación y recursos recomendados.

Las páginas consumen servicios/utilidades de `src/lib/` y se componen con elementos de `src/components/`. Los contextos se montan en `App.tsx` para compartir autenticación y eventos entre rutas. Los recursos visuales se sirven desde `public/assets/`; no representan por sí mismos funcionalidades implementadas.

Para la descripción funcional, rutas y limitaciones actuales, consulta la [documentación de la PWA](../../Docs/producto/pwa.md). La [documentación general](../../Docs/proyecto.md) resume el ecosistema y la [documentación de API](../../Docs/arquitectura/api-y-endpoints.md) describe los contratos observados en FastAPI.

El [registro de correcciones de integración](README_CORRECCIONES.md) conserva cambios históricos y limitaciones de una etapa anterior; no sustituye las instrucciones vigentes de este README.

La [guía de contenido de Wiki](GUIA_CONTENIDO_WIKI.md) organiza el trabajo editorial de esas fichas y sus recursos visuales.

## Seguridad antes de producción

- No publicar el backend con CORS abierto.
- Para producción, revisar almacenamiento de refresh tokens en navegador; preferir cookies `HttpOnly`, `Secure` y `SameSite` cuando la arquitectura de autenticación lo permita.
- Implementar CSP, HTTPS, rate limiting, verificación de correo y recuperación segura.
- Implementar pruebas de integración y de interfaz.

## Nota de diseño

La interfaz utiliza una identidad visual espacial y artesanal inspirada en el universo Cowsmo. Los avatares, nombres, fotografías y descripciones definitivas del equipo deben sustituirse por los recursos oficiales aprobados del proyecto.
