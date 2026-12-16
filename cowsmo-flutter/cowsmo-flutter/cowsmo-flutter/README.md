# Cowsmo para Android

La aplicación Flutter incluye acceso, registro y navegación por rol. Ofrece perfil, Social, progreso, ranking, logros, Wiki, favoritos, actividad y secciones administrativas. Social permite crear y editar publicaciones, dar me gusta, guardar u ocultar publicaciones, reportarlas, comentar y responder. Administración permite gestionar cuentas, puntuaciones, publicaciones y reportes, crear artículos Wiki, temporadas y anuncios. Las credenciales se guardan en almacenamiento seguro y se renuevan con la API.

Las pantallas reciben avisos WebSocket y vuelven a consultar datos autorizados; el token se envía en el primer mensaje de aplicación, no en la URL. Si se pierde la conexión, se reconectan y sincronizan. Las listas también se pueden actualizar arrastrando hacia abajo. El servidor gestiona conexiones en memoria: múltiples procesos requieren mensajería compartida, y los cambios directos en las bases de datos no generan avisos. La edición de configuración no se sobrescribe durante la sincronización.

La interfaz comparte la paleta, los recursos oficiales, el menú y el resumen de inicio de la PWA. La Wiki muestra también los campos específicos de cada categoría.

La Wiki guarda el catálogo público por servidor en el almacenamiento privado de la aplicación después de consultarlo con conexión. Las imágenes locales incluidas en la aplicación siguen disponibles sin Internet. Las imágenes alojadas externamente necesitan conexión. La copia no incluye datos privados ni permite restaurar una sesión después de reiniciar sin conexión.

Actividad guarda una copia privada y separada por servidor y cuenta. Si ya se cargó estando conectado, se puede consultar sin conexión mientras la sesión siga activa. Marcar una notificación como leída sin conexión deja una acción pendiente en el dispositivo; al volver a abrir o actualizar Actividad se intenta sincronizarla. También se puede reintentar manualmente. Los rechazos permanentes del servidor quedan señalados para revisión y no se reportan como sincronizados. No se garantiza sincronización en segundo plano.

El tema de la cuenta se aplica en Flutter al iniciar sesión y al guardar las preferencias. La opción Sistema sigue el tema del dispositivo.

Todavía no hay paridad completa con la PWA: faltan la selección local de imágenes y algunas opciones de Social y de configuración.

El registro espera la verificación por correo y no inicia sesión automáticamente. Flutter no incluye pantallas para verificar o reenviar el correo ni para recuperar/restablecer la contraseña; completa la verificación desde el enlace recibido y usa la PWA para recuperación de cuenta. Las operaciones que la aplicación no presenta no se simulan.

## Preparación

Se requiere Flutter y el SDK de Android con `cmdline-tools` y licencias aceptadas. Comprueba la instalación con `flutter doctor` y configura el ejecutable de Flutter en el `PATH` del entorno local.

Desde esta carpeta:

```powershell
flutter pub get
flutter run
```

Inicia el backend por separado. En el emulador Android se utiliza por defecto `http://10.0.2.2:8000/api/v1`, que apunta al servidor de la computadora. Para un dispositivo físico, especifica una URL accesible desde él:

```powershell
flutter run --dart-define=COWSMO_API_URL=http://DIRECCION_DEL_SERVIDOR:8000/api/v1
```

Si utilizas una dirección de red local, configura el backend y el firewall para permitir esa conexión únicamente en una red confiable. HTTP solo está permitido en compilaciones de depuración y no cifra contraseñas ni tokens.

Las compilaciones de producción requieren una URL HTTPS configurada mediante `COWSMO_API_URL`, así como firma de distribución propia. No uses las credenciales de demostración ni el servidor de desarrollo en producción.

### APK para Appetize

Appetize ejecuta Android fuera de esta computadora: `10.0.2.2` no apunta al
backend local. La API y sus WebSocket necesitan una URL HTTPS pública
accesible desde Appetize. Con una URL de pruebas disponible, compila:

```powershell
flutter build apk --release --dart-define=COWSMO_API_URL=https://SERVIDOR_PUBLICO/api/v1
```

El APK se genera en `build\app\outputs\flutter-apk\app-release.apk`. Esta
configuración de Android usa una clave de depuración para firmarlo; es para
pruebas, no para publicar en una tienda.

Un túnel temporal requiere que el host donde se ejecutan el backend y sus bases
de datos permanezca disponible. Si cambia la URL, vuelve a compilar y subir
el APK. Expón únicamente datos de prueba: el backend de desarrollo no está
preparado para producción. La URL y la configuración del túnel no son una
solución de alojamiento permanente.

## Comprobaciones

```powershell
flutter analyze
flutter test
```
