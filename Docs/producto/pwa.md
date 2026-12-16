# PWA Cowsmo

## Alcance

Documento de lectura estática del proyecto `cowsmo-pwa/cowsmo-pwa`. El producto usa React, TypeScript, Vite, Tailwind CSS, React Router DOM y Axios. La existencia de componentes no implica que cada función esté validada en ejecución. El responsable confirma comunicación con FastAPI; esta revisión no ejecutó el producto ni probó peticiones.

## Estructura y módulos

| Ubicación | Responsabilidad observada |
|---|---|
| `src/main.tsx`, `src/App.tsx` | Montaje React, registro del Service Worker y definición de rutas |
| `src/pages/` | Vistas de autenticación, contenido, progreso, comunidad y administración |
| `src/components/` | Layouts, guardas de ruta, componentes de interfaz y formularios sociales |
| `src/context/AuthContext.tsx` | Estado de sesión y cuenta |
| `src/context/RealtimeContext.tsx` | Conexión WebSocket, eventos y reconexión |
| `src/lib/api.ts` | Cliente Axios, token store y renovación al recibir 401 |
| `src/lib/socialService.ts`, `i18n.ts` | Servicios auxiliares de comunidad y localización |
| `public/manifest.webmanifest`, `public/sw.js` | Metadatos instalables y estrategia offline |

## Rutas declaradas

Las rutas son las de `src/App.tsx`; las guardas controlan vistas de invitado, usuario autenticado y roles.

| Ruta | Vista / estado |
|---|---|
| `/` | Redirige a `/login` |
| `/login`, `/register`, `/recovery`, `/verify-email`, `/verify-email/resend`, `/reset-password`, `/lock-account`, `/unlock-account` | Formularios de autenticacion conectados a endpoints; desbloqueo por codigo es solo informativo porque no existe endpoint |
| `/wiki`, `/wiki/:slug`, `/about-software`, `/about-team` | Contenido público |
| `/profile`, `/settings`, `/activity`, `/notifications` | Requieren sesión; notificaciones redirige a actividad |
| `/home`, `/social`, `/progress`, `/achievements`, `/favorites`, `/detail` | Rutas protegidas para rol `user` |
| `/rankings` | Redirige a `/progress` |
| `/admin`, `/admin/social`, `/admin/conduct`, `/admin/reports` | Requieren rol `admin` |
| Cualquier otra | Redirige a `/` |

La lista describe enrutamiento presente. La disponibilidad funcional específica de cada operación debe cotejarse con los módulos descritos en [API y endpoints](../arquitectura/api-y-endpoints.md) y no se concluye solo por tener una ruta.

## Integración con FastAPI

Registro requiere SMTP configurado y deja la cuenta sin verificar hasta validar un token de un uso. Recuperacion y reenvio usan respuestas genericas; la PWA no afirma entrega del correo. Tokens de email se entregan en fragmentos URL, se quitan de la barra y se conservan en memoria solo durante la accion. Login y refresh rechazan cuentas marcadas explicitamente como no verificadas; cuentas antiguas sin el campo conservan compatibilidad.

El cliente Axios agrega bearer access token cuando existe. Guarda access y refresh tokens en `localStorage`; ante 401 intenta una solicitud a `/auth/refresh`, actualiza tokens y reintenta una solicitud una sola vez. La URL se toma de `VITE_API_URL` o de los valores fallback declarados en `src/lib/api.ts`.

El contexto de tiempo real abre `/ws` sin credenciales en la URL y envía el access token como primer mensaje JSON. Solo procesa eventos privados después de `authenticated`; ante un rechazo intenta renovar la sesión mediante el flujo Axios existente y reconecta solo si cambia el access token. Los invitados usan `/ws/public` sin autenticación. Ambos canales envían `ping` y reconectan tras cierres recuperables.

## Instalabilidad y funcionamiento sin conexión

El manifest establece nombre, idioma `es-MX`, inicio y ámbito `/`, presentación `standalone` e icono SVG. `main.tsx` registra `/sw.js` solo en producción. El Service Worker precarga shell básico y recursos GET del mismo origen, evita cachear rutas `/api/`, guarda respuestas exitosas y devuelve el shell para navegación sin red. Las solicitudes privadas y respuestas de API no se almacenan mediante esa estrategia. Esto no demuestra que los módulos dependientes de servidor funcionen offline.

## Estado y limitaciones

Hay componentes/rutas para perfil, Wiki, publicaciones, administración, actividad, logros, ranking y favoritos. Los handlers reales de servidor determinan qué datos están disponibles. Recuperación/desbloqueo de cuenta, datos de detalle de catálogo, sincronización entre productos y seguridad de almacenamiento requieren validación de integración. La ruta `/rankings` no muestra un módulo separado: redirige a progreso. No se afirma resultado de build o prueba.

**Pendiente de validación en fase de desarrollo.**

[UX y navegación](ux-y-navegacion.md) · [Configuración](../arquitectura/configuracion-y-despliegue.md) · [Estado de pruebas](../calidad/estado-de-pruebas.md)
