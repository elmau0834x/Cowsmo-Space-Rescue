# Integración PWA con Cowsmo Backend

> Registro histórico de cambios y limitaciones comunicados durante una etapa anterior de integración. No es la guía vigente de instalación ni la fuente actual de contratos. Consulta el [README principal de la PWA](README.md) y la [documentación técnica de PWA](../../Docs/producto/pwa.md) para la navegación actual.

## Cambios de esta versión

- Wiki-Cowsmo queda disponible sin iniciar sesión, igual que los endpoints públicos del backend.
- Favoritos y notificaciones ahora reciben un campo `id` estable desde MongoDB y la PWA puede eliminarlos/marcarlos como leídos.
- Se corrigieron las respuestas de Wiki para incluir `id` sin exponer `_id`.
- Se agregó vista de rankings globales y por temporada.
- Se agregaron catálogos públicos de planetas y personajes.
- Se agregó consulta administrativa de puntuaciones pendientes para poder validarlas.
- Se agregó panel administrativo para consultar usuarios, cambiar rol/estado, crear artículos Wiki y crear temporadas.
- Se incorporó Tailwind CSS al proyecto Vite y se conserva la hoja visual existente.
- Se mantienen los contratos de registro, login, refresh, perfil y progreso del backend.

## Limitaciones reales del backend

- No existen endpoints para recuperar/restablecer contraseña ni para desbloqueo autónomo; las pantallas informativas no simulan esas operaciones.
- Los catálogos de planetas y personajes se agregaron en esta versión del backend; los detalles ampliados pueden crecer a partir de estos datos.
- La PWA no crea usuarios administradores. El rol se asigna de forma segura desde una cuenta admin existente o directamente en la base de datos durante la configuración local.
- Los detalles de planetas/personajes se muestran solo cuando los datos provienen de catálogos disponibles; el backend aún no expone endpoints específicos de detalle.

## Ejecución

```bash
cp .env.example .env
npm install
npm run dev
```

Configura `VITE_API_URL=/api/v1` para usar el proxy de desarrollo de Vite hacia el backend local. Consulta `README.md` para el acceso desde la red y la configuración de producción.
