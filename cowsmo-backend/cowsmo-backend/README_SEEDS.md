# Datos iniciales de Cowsmo

The MySQL seed is repeatable: existing catalog rows are not overwritten. A conflict on an ID or unique key with a different row should fail and require review.

## 1. MySQL

1. Inicia MySQL y crea la base/tablas ejecutando `db/init_mysql.sql`.
2. Ejecuta `db/seeds/seed_mysql.sql` desde MySQL Workbench o consola:

These are the operational commands for a new installation. The root `dbCowsmo.sql` contains `DROP TABLE IF EXISTS`; keep it as a reference dump and do not run it against data to preserve. The seed does not replace existing rows or close seasons. See [database docs](../../Docs/arquitectura/base-de-datos.md).

```bash
mysql -u root -p < db/init_mysql.sql
mysql -u root -p < db/seeds/seed_mysql.sql
```

Se insertan mundos, niveles, planetas, personajes, objetos, logros, misiones, requisitos, relaciones y una temporada activa de desarrollo. Los IDs son estables para que el videojuego pueda referenciarlos.

## 2. MongoDB Atlas

Configura el `.env` del backend con la URI de MongoDB Atlas en `MONGODB_URI` y el nombre de base asignado en `MONGODB_DATABASE`. No apuntes el seed a MongoDB local. Desde la carpeta raíz del backend:

```bash
python -m pip install -r requirements.txt
python -m scripts.seed_mongodb
```

El seed también agrega ocho publicaciones de demostración para Social: cuatro de la Zona Verde y cuatro de la Zona Azul, con ubicaciones e idiomas variados. Sus IDs son estables y se insertan solo si no existen, por lo que ejecutar el seed nuevamente no duplica ni sobrescribe publicaciones.

El script crea índices, artículos publicados de Wiki-Cowsmo y dos cuentas de demostración para el entorno de desarrollo:

Las 52 fichas editoriales de la Wiki también pueden cargarse por separado, sin crear cuentas ni modificar artículos existentes:

```bash
python -m scripts.seed_wiki
```

El comando solo inserta fichas ausentes y conserva los artículos anteriores, aunque puedan tratar temas similares. Insignias, mapas y personajes secundarios señalados como propuestos incluyen una nota de validación. Las imágenes de referencia de terceros no se incluyen.

Las cuentas de demostración se generan para uso local. Sus credenciales no se publican aquí; prepara y verifica una cuenta propia en un entorno aislado. No reutilices valores de demostración en producción.
Úsalas solo en desarrollo; no ejecutes este seed en producción ni expongas estas cuentas a Internet. Las contraseñas se establecen al crear cada cuenta por primera vez. Si la cuenta ya existía, el seed no cambia su contraseña ni su rol.

## 3. Orden recomendado

1. Ejecutar `db/init_mysql.sql`.
2. Ejecutar `db/seeds/seed_mysql.sql`.
3. Configurar `.env` con la conexión a MongoDB Atlas.
4. Ejecutar `python -m scripts.seed_mongodb`.
5. Iniciar FastAPI y después la PWA.

The development season is inserted only if missing. If it exists, the seed preserves its dates and status. Manually confirm an active current season before testing score submissions.

### Datos opcionales ligados a un usuario

Después de registrar una cuenta de prueba, puedes poblar datos adicionales vinculados a ella. En PowerShell, desde la carpeta del backend:

```powershell
$env:SEED_DEMO_USER_ID = "ID_DEL_USUARIO"
python -m scripts.seed_mongodb
```

El script verifica que el usuario exista. No modifica su contraseña ni su rol.

### Crear el primer administrador local

El registro público siempre crea usuarios con rol `user`. Para asignar el rol de administrador a una cuenta local de confianza, utiliza MongoDB Compass o mongosh:

```javascript
db.users.updateOne(
  { email: "[CORREO_DE_LA_CUENTA_PROPIA]" },
  { $set: { role: "admin" } }
)
```

Hazlo únicamente en tu entorno controlado y con una cuenta propia. La PWA no permite que un usuario se otorgue el rol desde el cliente.
