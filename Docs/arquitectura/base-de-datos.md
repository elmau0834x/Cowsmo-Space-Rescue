# Bases de datos

## Responsabilidades y estado

La decisión del proyecto asigna MongoDB Atlas a datos documentales y MySQL a datos relacionales del videojuego. El backend lee ambas configuraciones y crea índices Mongo al iniciar; la conexión efectiva depende de credenciales y servicios disponibles. El código Python acepta la URI configurable de `MONGODB_URI` y no fuerza Atlas ni localhost. El `.env.example` actual sí proporciona un URI local de ejemplo; debe sustituirse por la URI Atlas antes de usarlo con este ecosistema. No se ejecutó el backend. La aplicación Flutter y Unity no se conectaron ni se probaron durante esta revisión.

### MongoDB Atlas

El backend configura una URI (`MONGODB_URI`) y una base (`MONGODB_DATABASE`) mediante variables de entorno; el nombre real depende de esa configuración y no se reproduce aquí. El código utiliza estas colecciones:

`users`, `profiles`, `refresh_sessions`, `devices`, `game_progress`, `game_scores`, `user_achievements`, `favorites`, `activity_history`, `notifications`, `wiki_articles`, `social_posts`, `social_reputation_logs`, `social_comments`, `social_likes`, `hidden_social_items`, `social_reports`.

El acceso está definido en los módulos de API y `app/database/mongodb.py`; ese archivo también declara índices, incluidos índices únicos y compuestos. Los documentos Mongo no tienen un esquema relacional SQL central: sus propiedades se construyen/validan en handlers y modelos Pydantic según cada operación. Los detalles completos de campos por colección requieren una revisión específica de contratos y datos reales. MongoDB Atlas es externo; no se documenta instalación local.

| Colección | Responsabilidad observada en las operaciones |
|---|---|
| `users` | Cuenta, autenticación, rol y estado |
| `profiles` | Perfil, preferencias y datos de comunidad/reputación |
| `refresh_sessions` | Sesiones de renovación y hashes de refresh token |
| `devices` | Identificador de dispositivo asociado al usuario |
| `game_progress` | Progreso de juego por usuario y juego |
| `game_scores` | Intentos, puntuación y estado de validación |
| `user_achievements` | Logros/insignias desbloqueados por usuario |
| `favorites` | Referencias favoritas del usuario |
| `activity_history` | Historial de actividad |
| `notifications` | Notificaciones y su lectura |
| `wiki_articles` | Artículos Wiki y estado editorial |
| `social_posts` | Publicaciones, visibilidad y estado |
| `social_reputation_logs` | Registro de ajustes/eventos de reputación |
| `social_comments` | Comentarios y relación con publicación/comentario padre |
| `social_likes` | Likes por usuario/publicación |
| `hidden_social_items` | Contenido o autores ocultos por usuario |
| `social_reports` | Reportes de publicaciones/perfiles y su resolución |

La tabla resume el uso visible en consultas y escrituras del código, no un esquema contractual exhaustivo. MongoDB no tiene clases de modelo persistente centralizadas: para cerrar campos, opcionalidad y tipos de cada documento hay que extraerlos de cada escritura/lectura del backend y validar contra datos reales.

### MySQL: schema, initialization, and catalog data

The Backend queries a 12-table MySQL catalog. For new installations, the canonical operational sources are `cowsmo-backend/cowsmo-backend/db/init_mysql.sql` (schema) and `cowsmo-backend/cowsmo-backend/db/seeds/seed_mysql.sql` (initial catalog). `dbCowsmo.sql` is a comprehensive reference dump, not a safe initializer: it contains `DROP TABLE IF EXISTS` and must not be run against a database containing data to preserve. Structural matching was checked statically; no SQL was executed.

The initializer creates `cowsmo_game` if absent and creates missing tables. For a new installation, its schema is aligned with the dump's 12 tables and columns: types, lengths, PKs, FKs, unique keys, indexes, `CHECK`, InnoDB, and `utf8mb4_0900_ai_ci` collation. It makes explicit the `DEFAULT NULL` and `TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP` declarations from the dump. No Backend query was found to reference a missing column.

| Element | `dbCowsmo.sql` | `db/init_mysql.sql` | `db/seeds/seed_mysql.sql` | Backend use | Difference / decision |
|---|---|---|---|---|---|
| Tables and columns | 12 tables and columns | Same 12 tables and columns | No DDL | `worlds`, `levels`, `planets`, `characters`, `game_achievements`, `seasons`, and catalog relations | Installation DDL statically aligned |
| Types and lengths | `CHAR(36)`, `VARCHAR`, `TEXT`, `INT`, `ENUM`, `DATETIME`, `TIMESTAMP` | Same types and lengths | Uses initializer schema | Queries use declared IDs, states, names, and dates | No structural type difference found |
| Nullability and defaults | Nullable columns; nullable timestamps default to current time | Same declarations made explicit | Omits optional values to use defaults | Reads declared columns | Initializer aligned |
| PK, FK, UNIQUE, indexes | Simple/composite PKs, relations and indexes; season date CHECK | Same constraint set | Inserts in dependency order | Queries validate level/world and season | Initializer aligned statically; names reviewed |
| Charset, collation, engine | InnoDB, `utf8mb4_0900_ai_ci` per table | InnoDB and same charset/collation on tables and new database | Inherited | Driver requests `utf8mb4` | Aligned; server version unchanged |
| Catalog / IDs | Snapshot: 1 world, 7 levels, 2 planets, 4 characters, 3 items, 3 achievements, 5 missions, 5 requirements, 1 season and relations | Schema only | Same base IDs; additionally includes `cowsmo-ach-hidden-champion` | Backend reads active achievements and catalog; hidden ID retained in seed | Hidden achievement only in seed; retained as project data |
| Existing row updates | Dump inserts replace full contents during import | No catalog inserts | Previously overwrote rows and closed active seasons | Admin manages seasons | Seed now inserts missing rows without changing existing fields or closing other seasons |
| Safety | Has `DROP TABLE IF EXISTS` and temporarily disables checks | `CREATE DATABASE/TABLE IF NOT EXISTS`; no DROP/ALTER | Idempotent INSERTs; no DELETE/TRUNCATE | N/A | Dump is for controlled destructive restore/reference; operational files for new installation |

Junction tables (`world_planets`, `level_characters`, `level_items`) use composite primary keys. Foreign keys do not declare cascades. The seed inserts catalog rows in dependency order and preserves existing records: an existing ID is not updated. A conflict with a different row on a unique key (for example, another world with the same `order_index`) should raise a key error instead of replacing that row. The seed does not insert progress, scores, or personal data.

Seed catalog data matches the dump except for the additional existing hidden achievement `cowsmo-ach-hidden-champion`. Dump timestamps are captured values; the seed omits `created_at`, so the schema default supplies it. No versioned migration system was found; `CREATE TABLE IF NOT EXISTS` does not repair existing tables.

Backend SQL access reviewed: `public.py` reads worlds, levels, planets, characters; `game.py` reads achievements, worlds, levels, seasons; `rankings.py` reads levels and seasons; `social.py` checks active character/planet IDs; `admin.py` closes seasons and inserts seasons. User progress, score attempts, and user achievements are stored in MongoDB, not these MySQL tables.

**New installation:** create/use an empty database, run `db/init_mysql.sql`, then `db/seeds/seed_mysql.sql`, in that order. Both scripts target `cowsmo_game`; confirm this is a local/test database first. **Existing installation:** do not run the dump or assume `IF NOT EXISTS` aligns the schema. Back up, compare `SHOW CREATE TABLE` with the initializer, and prepare/review a specific migration before changing structure or data. No migration tool was found and no migration was run.

```mermaid
erDiagram
    WORLDS ||--o{ LEVELS : contains
    LEVELS ||--o{ GAME_MISSIONS : has
    LEVELS ||--o{ LEVEL_REQUIREMENTS : requires
    LEVELS ||--o{ LEVEL_CHARACTERS : features
    CHARACTERS ||--o{ LEVEL_CHARACTERS : appears_in
    LEVELS ||--o{ LEVEL_ITEMS : includes
    GAME_ITEMS ||--o{ LEVEL_ITEMS : assigned_to
    WORLDS ||--o{ WORLD_PLANETS : includes
    PLANETS ||--o{ WORLD_PLANETS : assigned_to
    CHARACTERS {
        char36 id PK
        varchar100 name
        text description
        varchar60 character_type
        text image_url
        enum status
    }
    GAME_ACHIEVEMENTS {
        char36 id PK
        varchar120 name
        text description
        varchar60 condition_type
        int condition_value
        text image_url
        enum status
    }
    GAME_ITEMS {
        char36 id PK
        varchar100 name
        text description
        varchar60 item_type
        text image_url
        enum status
    }
    GAME_MISSIONS {
        char36 id PK
        char36 level_id FK
        varchar120 title
        text description
        text reward_description
        enum status
    }
    LEVEL_CHARACTERS {
        char36 level_id PK, FK
        char36 character_id PK, FK
    }
    LEVEL_ITEMS {
        char36 level_id PK, FK
        char36 item_id PK, FK
    }
    LEVEL_REQUIREMENTS {
        char36 id PK
        char36 level_id FK
        varchar60 requirement_type
        int required_value
    }
    LEVELS {
        char36 id PK
        char36 world_id FK
        varchar100 name
        text description
        int order_index
        enum status
        timestamp created_at
    }
    PLANETS {
        char36 id PK
        varchar100 name
        text description
        varchar60 environmental_state
        text image_url
        enum status
    }
    SEASONS {
        char36 id PK
        varchar100 name
        text description
        datetime start_date
        datetime end_date
        enum status
        timestamp created_at
    }
    WORLD_PLANETS {
        char36 world_id PK, FK
        char36 planet_id PK, FK
    }
    WORLDS {
        char36 id PK
        varchar100 name
        text description
        int order_index
        enum status
        timestamp created_at
    }
```

The diagram represents the 12 tables and FKs in both the reference dump and the aligned initializer. Las tablas sin relaciones declaradas (`game_achievements`, `seasons`) quedan aisladas. El propósito se deduce de nombres de entidades y columnas, no sustituye una definición funcional aprobada.

### Responsabilidad funcional inferida de las entidades oficiales

| Grupo | Entidades | Responsabilidad deducible del esquema |
|---|---|---|
| Catálogo de universo | `worlds`, `planets`, `world_planets`, `levels` | Organiza mundos, planetas y niveles; la tabla puente asocia mundos con planetas. |
| Contenido de nivel | `characters`, `game_items`, `level_characters`, `level_items` | Catálogo de personajes y objetos y sus asignaciones a niveles. |
| Diseño de objetivos | `game_missions`, `level_requirements`, `game_achievements` | Misiones asociadas a niveles, requisitos cuantificados y catálogo de logros con condición. |
| Temporadas | `seasons` | Periodos con fecha de inicio/fin y estado, usados por el backend en la consulta de temporadas. |

La tabla no atribuye tablas para progreso de usuario o resultados de partida: en el código actual esos datos se gestionan mediante colecciones MongoDB.

### Datos iniciales

El dump y el seed declaran filas para las 12 tablas. La inspeccion estatica de las tuplas muestra el siguiente conteo:

| Table | Dump | Backend seed |
|---|---:|---:|
| `characters` | 4 | 4 |
| `game_achievements` | 3 | 4 |
| `game_items` | 3 | 3 |
| `game_missions` | 5 | 5 |
| `level_characters` | 4 | 4 |
| `level_items` | 3 | 3 |
| `level_requirements` | 5 | 5 |
| `levels` | 7 | 7 |
| `planets` | 2 | 2 |
| `seasons` | 1 | 1 |
| `world_planets` | 2 | 2 |
| `worlds` | 1 | 1 |

The only catalog-row difference is `cowsmo-ach-hidden-champion`, which exists in the seed but not in the dump. The Backend queries active game achievements, so the seed retains this existing ID. The seed omits `created_at` values and optional `image_url` values; defaults/nullability supply these on a new schema. The dump has captured timestamps, so newly seeded timestamps naturally differ.

The seed preserves catalog rows already present. It does not close other active seasons and does not write user progress, scores, or personal data. It contains 12 INSERT statements, including the season row; no mass season UPDATE remains.

## Contraste con GDD y backend

The dump and seed both contain one world, seven levels, two planets, four characters, three items, five missions, five requirements, one season, and the same relation rows. The seed adds only the existing hidden achievement ID `cowsmo-ach-hidden-champion`. Catalog naming and narrative meaning should be confirmed against the current GDD; SQL does not define all game mechanics or user progress. Progress, scores, and user achievements are stored in MongoDB; catalog and seasons queried by the API are in MySQL.

**Pendiente de validación en fase de desarrollo.**

[API y endpoints](api-y-endpoints.md) · [Arquitectura](arquitectura.md)
