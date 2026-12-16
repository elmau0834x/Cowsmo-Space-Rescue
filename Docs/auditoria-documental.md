# Informe de auditoría documental — Cowsmo: Space Rescue

> **Vigencia:** 15 de diciembre de 2026. Este archivo conserva auditorías y actualizaciones previas en orden histórico. Las afirmaciones de cada etapa deben leerse según su fecha y alcance; la revisión final al pie sustituye las afirmaciones anteriores sobre fuentes e integración.

## Estado vigente y límites de esta auditoría

El repositorio contiene proyectos fuente de Backend FastAPI, PWA React/TypeScript, Flutter/Dart y Unity/C#. PWA y Flutter implementan clientes FastAPI; Unity consulta health y catálogo, pero no sincroniza progreso/puntuaciones. Estas rutas se inspeccionaron estáticamente y no constituyen una prueba end-to-end. Los resultados ejecutados y bloqueos están resumidos al pie y en [estado de pruebas](calidad/estado-de-pruebas.md).

Current MySQL installation sources are `cowsmo-backend/cowsmo-backend/db/init_mysql.sql` followed by `cowsmo-backend/cowsmo-backend/db/seeds/seed_mysql.sql`. The root `dbCowsmo.sql` is a reference dump containing DROP and is unsafe for existing data. The latest Phase 12 update below supersedes the earlier authority statement.

| Tema | Estado vigente | Referencia |
|---|---|---|
| Documentación del proyecto | Organizada por áreas; conserva decisiones y dudas abiertas. | [Índice documental](README.md) |
| Backend y PWA | Código fuente incorporado; esta auditoría no acredita ejecución. | [Backend](../cowsmo-backend/README.md) · [PWA](../cowsmo-pwa/README.md) |
| Flutter y Unity | Proyectos fuente incorporados; no se verificaron builds de producción. | [Flutter](../cowsmo-flutter/README.md) · [Unity](../cowsmo-unity/README.md) |
| Pruebas | PWA: 4 tests de protocolo aprobados; TypeScript aprobado. Backend y Flutter bloqueados; Unity no se compiló. | [Estado de pruebas](calidad/estado-de-pruebas.md) |
| Gestión y negocio | Permanecen decisiones pendientes sobre calendario, MVP, presupuesto, monetización y responsabilidades. | [Proyecto](proyecto.md) · [Gestión](gestion/README.md) · [Negocio](negocio/README.md) |

## Historial de auditorías

Las secciones siguientes forman el registro histórico. Se conserva su contenido para trazabilidad; cuando una sección temprana contradiga el estado actual, aplica la fecha y aclaración de la actualización posterior correspondiente.

### Informe inicial — 11 de diciembre de 2026

> Alcance de esa etapa: documentación general disponible en el repositorio. No se inspeccionaron ni ejecutaron proyectos de desarrollo.

#### Resultado inicial

La documentación general está organizada por áreas y cubre proyecto, producto, arquitectura, calidad, negocio, gestión y recursos. Se precisó el estado de integración siguiendo las decisiones confirmadas por el responsable: PWA y Flutter se comunican con FastAPI; Unity no está integrado y queda pendiente. Esa confirmación no se presenta como una prueba de funcionamiento.

La documentación puede considerarse **organizada y utilizable como base documental**, pero **no cerrada**: faltan validaciones de desarrollo y aclaraciones de negocio y gestión. No se encontró `dbCowsmo.sql`, por lo que no fue posible documentar el esquema MySQL real.

## 2. Archivos revisados

Se revisaron el README principal y todos los Markdown existentes bajo `Docs/`:

- `README.md`.
- `Docs/README.md` y `Docs/proyecto.md`.
- `Docs/arquitectura/README.md` y `arquitectura.md`.
- `Docs/calidad/README.md` y `pruebas-y-evidencias.md`.
- `Docs/gestion/README.md`, `equipo-y-responsabilidades.md`, `planificacion-y-cronograma.md` y `presupuesto.md`.
- `Docs/negocio/README.md` y `canvas.md`.
- `Docs/producto/README.md` y `ux-y-navegacion.md`.
- `Docs/recursos/README.md`, `catalogo-de-recursos.md`, y los índices de `diagramas/`, `identidad/` y `referencias-visuales/`.
- `Docs/Images/README.md` y `Docs/videojuego/README.md`, `gdd.md`.

También se revisaron los diagramas y recursos gráficos existentes, incluido el Draw.io de arquitectura editable, su PNG de consulta, los diagramas históricos de arquitectura, cronograma, roles, organización y Canvas, así como referencias visuales e identidad. No se modificaron imágenes originales.

## 3. Archivos modificados

- `README.md`: tabla de integración, tecnología de almacenamiento y estado de pruebas.
- `Docs/proyecto.md`: integración confirmada, uso de MongoDB Atlas y límites de validación.
- `Docs/arquitectura/arquitectura.md`: diagrama Mermaid lógico, comunicación por producto, Atlas y pendientes de validación.
- Diagrama editable y PNG: estados de integración representados y relaciones de bases marcadas como pendientes de validar.
- `Docs/producto/ux-y-navegacion.md`: nota de estado de integración sin confundir sketches con implementación.
- `Docs/auditoria-documental.md`: este informe.

## 4. Archivos nuevos

- `Docs/auditoria-documental.md`.

No se creó un documento de esquema MySQL porque no se encontró el archivo SQL ni otra fuente autorizada que describa tablas y relaciones.

## 5. Hallazgos e inconsistencias

### Arquitectura e integración

- El estado confirmado por el responsable es: PWA → FastAPI y Flutter → FastAPI; Unity carece de integración con el backend y su integración está pendiente.
- La comunicación de PWA y Flutter se documenta como confirmación del responsable, no como resultado de pruebas de código. Detalles técnicos de los flujos: **Pendiente de validación en fase de desarrollo.**
- El Draw.io y el PNG se actualizaron para representar por separado las comunicaciones PWA/Flutter confirmadas por el responsable, la integración Unity pendiente y los accesos a datos por validar.
- Las rutas, contratos, protocolo, responsabilidades exactas de persistencia, sincronización y ciclo de vida JWT no están especificados. No se agregaron endpoints, colecciones o configuraciones.
- MongoDB Atlas es la base documental; no se utiliza MongoDB local. La estructura Atlas requiere revisión del backend.

### Base de datos

- **Observación histórica, superada:** en la auditoría documental inicial no estaba disponible `dbCowsmo.sql` ni el código del backend. Tras incorporarse esas fuentes, se documentaron el esquema MySQL oficial y las colecciones observadas en [bases de datos](arquitectura/base-de-datos.md). La selección oficial del SQL se confirmó posteriormente en el apartado de actualización de este informe.

### Producto y UX

- El GDD contiene la narrativa y mecánicas de Moo-Ry, Verdalia, Nébularis, Rey Malkor y Reina Veyra, así como recuperación ambiental, recolección, reciclaje, reparación y rescate; se mantuvo como fuente de detalle del videojuego.
- Los sketches de UX siguen descritos como referencias visuales, no como pantallas funcionales. Los estados reportados de producto no se verificaron contra código.
- Se conserva pendiente identificar cuáles tres de los cinco macro niveles generales corresponden al MVP; el recuento confirmado no implica implementación. También siguen pendientes el sistema operativo objetivo de Flutter y criterios de navegación, accesibilidad y estados de interfaz.

### Calidad y pruebas

- `Docs/calidad/pruebas-y-evidencias.md` distingue estrategia, casos propuestos, evidencias disponibles y ejecución. No se localizaron resultados de pruebas, cobertura, builds, reportes, encuestas o métricas; no se declaran resultados.
- Las pruebas de integración Unity/API y la validación de las comunicaciones PWA/API y Flutter/API quedan pendientes de ejecución técnica.

### Gestión y negocio

- Permanecen decisiones abiertas sobre monetización, la selección nominal de los tres macro niveles del MVP y la relación entre la ejecución oficial de cuatro meses (septiembre–diciembre, año no confirmado) y el horizonte presupuestario relativo de diez meses. La segmentación 8–17/18–25 se considera interna al público general confirmado de 8–25 años.
- Las fuentes discrepan en roles y responsabilidades del equipo. Se conservan nombres y atribuciones como históricas/reportadas y su vigencia queda por confirmar.
- El presupuesto distingue una estimación de $350,000 MXN para desarrollo y lanzamiento de la operación anual, aún no estimada. No se alteraron cifras.

## 6. Información pendiente de fase de desarrollo

- Validar técnicamente la comunicación reportada de PWA y Flutter con FastAPI y documentar los contratos reales.
- Integrar Unity con el backend y verificar el flujo cuando se incorpore el proyecto.
- Revisar el backend para documentar colecciones MongoDB Atlas, sus campos y su responsabilidad.
- Obtener `dbCowsmo.sql` o el esquema vigente para documentar el modelo MySQL real.
- Validar conexiones de FastAPI a ambos almacenes, autenticación JWT y reglas de sincronización.
- Aportar builds y evidencia para pruebas funcionales, de integración, seguridad, accesibilidad y rendimiento.
- Resolver decisiones pendientes de MVP, equipo, público, modelo de negocio, cronograma y destino móvil de Flutter.

## 7. Enlaces, diagramas y validaciones

- Se comprobaron rutas relativas Markdown e imágenes referenciadas desde Markdown contra el árbol de archivos disponible; no se encontraron destinos locales faltantes.
- Se revisaron los bloques Mermaid presentes y su sintaxis textual. El diagrama de arquitectura integrado en `arquitectura.md` expresa las relaciones PWA/FastAPI y Flutter/FastAPI reportadas y la integración Unity pendiente.
- Se comprobó que el archivo fuente Draw.io es XML bien formado y que el PNG se regeneró a partir de sus geometrías, colores y etiquetas; se incorporó una copia de la fuente en los metadatos PNG para facilitar la verificación de correspondencia. No hay una instalación local de Draw.io y el intento de exportación con Chrome headless no produjo archivo; por ello, la exportación nativa desde diagrams.net queda pendiente de realizar cuando ese ejecutable esté disponible.
- Se ejecutó `git diff --check` para revisar whitespace y marcadores de conflicto.
- Se revisó el estado de Git para confirmar que los cambios de esta tarea se limitan a archivos Markdown. No se modificó código, configuración, carpetas de proyectos, SQL ni recursos gráficos.
- Se revisaron los documentos editados para detectar credenciales y secretos; no se introdujeron credenciales, tokens ni archivos `.env`.
- No se ejecutaron pruebas de software: en esta fase no hay proyectos de desarrollo disponibles y la tarea se limitó a documentación.

## 8. Criterio de cierre

La auditoría documental está registrada y la documentación general ofrece una base coherente para incorporar los proyectos posteriormente. El cierre global queda **pendiente** hasta resolver o aceptar formalmente las decisiones de gestión y negocio. La documentación técnica del backend, esquemas de datos e integración solo podrá completarse cuando los proyectos de desarrollo estén disponibles. En esos puntos aplica: **Pendiente de validación en fase de desarrollo.**

## Actualización tras la incorporación de fuentes de desarrollo

El inventario de este informe corresponde a la fase documental anterior, cuando los proyectos aún no estaban incorporados. En la revisión técnica actual se encontraron `cowsmo-backend/cowsmo-backend/`, `cowsmo-pwa/cowsmo-pwa/` y el archivo raíz `dbCowsmo.sql`. Por tanto, las afirmaciones previas de que no había esquema MySQL o fuentes para inspeccionar Mongo deben leerse como históricas, no como estado actual.

La API, las colecciones Mongo declaradas, el modelo relacional raíz, la PWA y las pruebas presentes se documentan ahora en:

- [API y endpoints](arquitectura/api-y-endpoints.md)
- [Bases de datos](arquitectura/base-de-datos.md)
- [Configuración y despliegue](arquitectura/configuracion-y-despliegue.md)
- [PWA](producto/pwa.md)
- [Estado de pruebas](calidad/estado-de-pruebas.md)

No se ejecutaron las pruebas ni se comprobó conectividad. Permanecen la reconciliación del SQL raíz con los scripts MySQL del backend, la divergencia entre MongoDB Atlas y los ejemplos locales, y la documentación basada en código Flutter/Unity cuando dichos proyectos estén incorporados.

## Consolidación documental vigente

Las decisiones posteriores del responsable y la revisión de coherencia actualizaron el estado que describen las secciones históricas anteriores. Para alcance y gestión, la referencia actual es: cinco macro niveles en el alcance general y tres en el MVP inicial; el público objetivo es de 8 a 25 años; y el periodo oficial de ejecución es septiembre–diciembre durante cuatro meses, sin año confirmado. El presupuesto conserva su estimación relativa de diez meses. Las fuentes no explican la diferencia entre los periodos, por lo que requiere decisión del responsable. También permanece pendiente nombrar los tres macro niveles del MVP.

La revisión de responsabilidades conserva las atribuciones encontradas en README, organigrama, planificación y documentos del equipo. Se incorporó en [equipo y responsabilidades](gestion/equipo-y-responsabilidades.md) una propuesta comparativa para discusión; no constituye una asignación aprobada. Las variantes narrativas y de nombres se registran en el [GDD](videojuego/gdd.md), con formas provisionales y ambigüedades abiertas.

Se retiraron credenciales literales de demostración de los README Markdown de PWA y seeds y se sustituyeron por instrucciones para preparar cuentas locales. No se leyeron ni modificaron archivos `.env`; tampoco se modificaron seeds ni código. `cowsmo-backend/cowsmo-backend/scripts/seed_mongodb.py` conserva datos de cuentas de demostración; requiere revisión separada antes de distribuirlo. No se reproduce ningún valor aquí. La decisión de usar MongoDB Atlas se mantiene; la URI de ejemplo local en `.env.example` no fue modificada y debe sustituirse por la configuración Atlas del entorno correspondiente. No se afirma que Atlas esté desplegado ni que la conectividad se haya probado.

### Archivos Markdown modificados en la consolidación

- `README.md`
- `Docs/auditoria-documental.md`
- `Docs/proyecto.md`
- `Docs/videojuego/gdd.md`
- `Docs/negocio/canvas.md`
- `Docs/gestion/planificacion-y-cronograma.md`
- `Docs/gestion/presupuesto.md`
- `Docs/gestion/equipo-y-responsabilidades.md`
- `Docs/calidad/pruebas-y-evidencias.md`
- `Docs/producto/ux-y-navegacion.md`
- `Docs/recursos/catalogo-de-recursos.md`
- `Docs/arquitectura/configuracion-y-despliegue.md`
- `cowsmo-pwa/cowsmo-pwa/README.md`
- `cowsmo-backend/cowsmo-backend/README_SEEDS.md`

No se modificaron código fuente, SQL, `.env`, `.env.example`, `.gitignore`, dependencias ni recursos gráficos durante esta consolidación.

Revisión de seguridad documental: `.env` está excluido por los `.gitignore` internos y actualmente también existe un `.gitignore` raíz. Las credenciales literales de demostración se retiraron de los README de seeds y PWA; la existencia de valores de demostración en scripts de semillas requiere revisión separada antes de distribuir el código. Los valores efectivos de `.env` no se leyeron.

## Actualización de auditoría: consistencia de configuración, SQL y seguridad

Esta actualización complementa la auditoría anterior, que registró como pendientes las referencias locales de MongoDB y la comparación de fuentes MySQL.

### MongoDB Atlas

- Se corrigieron las instrucciones Markdown en `cowsmo-backend/cowsmo-backend/README.md`, `README_SEEDS.md` y `cowsmo-pwa/cowsmo-pwa/README.md` para describir Atlas como servicio configurado para el backend.
- El diagrama vigente ya identifica MongoDB Atlas como servicio externo y no contiene URI ni instalación local.
- No se modificó `cowsmo-backend/cowsmo-backend/.env.example`: su `MONGODB_URI` sigue siendo una muestra local. El código recibe la URI por configuración y acepta cualquier URI; no fuerza Atlas. Debe reemplazarse por la URI privada de Atlas antes de ejecutar backend o seeds. Los `.env` efectivos no se leyeron.
- Con esto se resuelve la contradicción de las instrucciones Markdown. La discrepancia residual entre el `.env.example` local y la decisión Atlas queda documentada y requiere que quien prepara el entorno sobrescriba el ejemplo.

### Reconciliación MySQL

- `dbCowsmo.sql` es un dump de MySQL 8.0.44 con DDL e inserts; `db/init_mysql.sql` crea la base y las mismas 12 tablas; `db/seeds/seed_mysql.sql` define tuplas para esas tablas, sin DDL.
- Los nombres y conjuntos de columnas coinciden. Se registraron diferencias: collation `utf8mb4_0900_ai_ci` en las tablas del dump frente a `utf8mb4_unicode_ci` en la base inicializada; `created_at` de `worlds`, `levels` y `seasons` permite NULL explícito en el dump y omite esa declaración en init; campos opcionales explicitan `DEFAULT NULL` solo en el dump; y la escritura de PK/defaults difiere en forma, aunque es semánticamente equivalente en esos casos.
- Los inserts no son equivalentes. Las tuplas por tabla y los tipos de datos/constraints están detallados en [base-de-datos](arquitectura/base-de-datos.md). **Actualización posterior:** el responsable confirmó expresamente `dbCowsmo.sql` como fuente oficial. La incertidumbre sobre la autoridad del esquema queda resuelta; las diferencias entre las tres fuentes y la decisión de alinear los recursos operativos siguen pendientes.

### Revisión documental de seguridad

| Hallazgo | Clasificación | Resultado |
|---|---|---|
| Credenciales de demostración que aparecían en README de seeds y README PWA | Valores de demostración retirados de esos documentos | Se reemplazaron por instrucciones locales sin literales; no se puede determinar si cuentas creadas por una semilla existen en una base concreta. Los scripts de semilla conservan datos que requieren revisión separada. |
| URI Mongo local, usuario MySQL de desarrollo y otros valores de `.env.example` | Valor de configuración de ejemplo | No son URI privada de Atlas ni secreto real; el URI local no corresponde a la decisión del ecosistema y debe sobrescribirse. |
| Clave secreta de ejemplo vacía/placeholder | Valor de configuración de ejemplo | No se detectó una clave real en los ejemplos revisados. |
| Valores de los archivos `.env` efectivos | No se puede determinar | No se leyeron ni reprodujeron. `.env` está excluido por los `.gitignore` internos; el `.gitignore` raíz complementa las reglas para archivos locales en la raíz. Git no lista esos `.env` como archivos seguidos. |
| Tokens o URI privada en los README/semillas revisados | No se puede determinar | La inspección no encontró valores de token ni URI privada en esas fuentes; no se revisó el contenido de `.env`. |

### Pruebas e integración

El inventario vigente registra 13 archivos backend `test_*.py`, uno vacío (`test_google_auth.py`); los demás usan `unittest`. No se ejecutaron pruebas, seeds, builds ni conexiones a servicios. PWA/FastAPI y Flutter/FastAPI siguen siendo estados confirmados por el responsable; solo el código PWA y backend está disponible para inspección estática. Unity continúa sin integración.

### Archivos documentales modificados en esta actualización

- `cowsmo-backend/cowsmo-backend/README.md`
- `cowsmo-backend/cowsmo-backend/README_SEEDS.md`
- `cowsmo-pwa/cowsmo-pwa/README.md`
- `Docs/arquitectura/base-de-datos.md`
- `Docs/arquitectura/configuracion-y-despliegue.md`
- `Docs/arquitectura/arquitectura.md`
- `Docs/proyecto.md`
- `Docs/auditoria-documental.md`

No se modificaron `.env`, `.env.example`, código fuente ni archivos SQL.

## Actualización: fuente oficial MySQL confirmada

El responsable del proyecto confirmó que `dbCowsmo.sql` es el volcado oficial para describir el esquema y los datos actuales de MySQL. La jerarquía documental vigente es:

1. `dbCowsmo.sql`: fuente oficial del esquema y los datos actuales.
2. `cowsmo-backend/db/init_mysql.sql`: recurso operativo para inicializar la base del backend.
3. `cowsmo-backend/db/seeds/seed_mysql.sql`: recurso operativo de datos iniciales del backend.

Esta confirmación resuelve la selección de la fuente oficial, pero no hace equivalentes los scripts. La comparación registrada en [base-de-datos](arquitectura/base-de-datos.md) conserva las diferencias de collation, nulabilidad/defaults y datos iniciales. El dump oficial contiene 12 tablas y, por tabla, las cantidades de tuplas son: `characters` 4, `game_achievements` 3, `game_items` 3, `game_missions` 5, `level_characters` 4, `level_items` 3, `level_requirements` 5, `levels` 7, `planets` 2, `seasons` 1, `world_planets` 2 y `worlds` 1. El seed operativo contiene cantidades distintas; no se ejecutó ninguno de los SQL ni se sincronizaron sus contenidos.

El diagrama ER de `base-de-datos.md` se construye exclusivamente a partir de las tablas y claves foráneas declaradas en el dump oficial. La persistencia y los scripts no se validaron mediante ejecución; permanece pendiente comprobar la alineación operativa en la fase correspondiente.

### Archivos Markdown actualizados

- `Docs/arquitectura/base-de-datos.md`
- `Docs/arquitectura/arquitectura.md`
- `Docs/arquitectura/README.md`
- `Docs/README.md`
- `Docs/proyecto.md`
- `README.md`
- `Docs/auditoria-documental.md`

No se modificaron archivos SQL, código, configuración ni datos; tampoco se ejecutaron migraciones o pruebas.


## Actualizacion de Fase 12

La inspeccion de los SQL y consultas del Backend determino que `db/init_mysql.sql` y `db/seeds/seed_mysql.sql` son las fuentes operativas canonicas para instalaciones nuevas. La confirmacion historica de `dbCowsmo.sql` como dump oficial se conserva como antecedente, pero no como instruccion de instalacion: contiene `DROP TABLE IF EXISTS`. El inicializador y seed fueron alineados estaticamente; no se ejecutaron en MySQL. El detalle vigente esta en [bases de datos](arquitectura/base-de-datos.md).

## Revisión final — 15 de diciembre de 2026

El inventario verificó proyectos fuente en `cowsmo-unity/` (Unity 6000.6.2f1) y `cowsmo-flutter/cowsmo-flutter/cowsmo-flutter/` (Flutter/Dart y configuración Android), además de Backend y PWA. La anidación de Flutter se conserva para evitar romper referencias y recursos.

La auditoría detectó y corrigió documentación que decía que Unity/Flutter no tenían fuente. También ajustó el cliente WebSocket Flutter y su test para mandar el JWT en el primer mensaje de aplicación, y retiró el envío sintético/obsoleto de `ApiSender`; el componente se conserva sin enviar datos. Las consultas Unity se alinearon con las rutas públicas actuales. Unity no tiene login ni sincronización de progreso/puntuaciones.

La PWA completó 4 tests del protocolo y `tsc -b`; el build Vite sigue bloqueado por `spawn EPERM`. Backend pasó sintaxis estática de 50 archivos, pero la importación de tests falló por `PyJWT` ausente. Flutter no produjo salida desde el launcher y tiene dependencias locales del cache inaccesibles. No se probó Unity porque la versión instalada difiere de la declarada. No se conectó a MongoDB/MySQL ni se ejecutó SQL.

Se comprobaron 42 documentos Markdown y no se hallaron destinos locales faltantes. No se borraron archivos ni artefactos, no se modificó `.env` y no se alteró el historial Git. Los pendientes técnicos se detallan en [estado de pruebas](calidad/estado-de-pruebas.md), [arquitectura](arquitectura/arquitectura.md) y los README de plataforma.
