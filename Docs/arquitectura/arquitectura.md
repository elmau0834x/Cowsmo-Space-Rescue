# Arquitectura técnica del ecosistema Cowsmo: Space Rescue

> Estado: arquitectura lógica de referencia; no describe un despliegue productivo.

## 1. Introducción y propósito

Este documento describe la arquitectura técnica prevista para Cowsmo: Space Rescue a partir del README vigente, los documentos generales y las fuentes técnicas históricas. Distingue las referencias actuales de las propuestas históricas y registra las decisiones que aún requieren definición.

La arquitectura aquí presentada es una referencia de diseño. No constituye evidencia de que los componentes estén integrados, desplegados o validados.

El README vigente contempla una API FastAPI y servicios compartidos para cuentas, perfiles, puntuaciones y progreso. No especifica que la API use REST ni define modo sin conexión o persistencia local del progreso. Las menciones a esos detalles deben entenderse según la fuente y el alcance indicados en cada sección, no como decisiones de implementación aprobadas.

## 2. Alcance de la arquitectura

El alcance comprende:

- Videojuego Unity para PC/Windows y Android.
- PWA con stack seleccionado de React, TypeScript, Vite y Tailwind CSS.
- Aplicación móvil Flutter; el sistema operativo de destino no está especificado.
- Backend central basado en Python/FastAPI.
- Persistencia prevista con MongoDB y MySQL.
- Autenticación prevista con JWT, Access Token y Refresh Token.
- Entorno local previsto con Docker Compose y destino de despliegue contemplado en Google Cloud Run.

No se definen en este documento endpoints, contratos de API, esquemas de colecciones o tablas, protocolos de sincronización, configuración de seguridad ni topología de despliegue detallada, porque las fuentes no los especifican.

## 3. Visión general del ecosistema

El diseño actual plantea clientes separados para el videojuego, la PWA y la aplicación Flutter, que consumirían una API común. El backend aplicaría la lógica de negocio y accedería a los almacenes correspondientes. La distribución concreta de cada entidad entre MongoDB, MySQL y almacenamiento local sigue pendiente.

```mermaid
flowchart LR
    subgraph Clientes["Clientes previstos"]
        Unity["Videojuego Unity"]
        PWA["PWA React · TypeScript · Vite · Tailwind CSS"]
        Flutter["Aplicación Flutter"]
    end

    API["Backend / API FastAPI"]
    Mongo[("MongoDB<br/>Datos de API, contenido y clasificaciones")]
    MySQL[("MySQL<br/>Datos estructurados del videojuego")]

    Unity --> API
    PWA --> API
    Flutter --> API
    API --> Mongo
    API --> MySQL
```

El diagrama es una vista lógica del diseño descrito en el README. No representa endpoints, flujos de autenticación ni una integración ya operativa.

## 4. Arquitectura por componentes

### 4.1 Videojuego Unity

El videojuego es el cliente interactivo de la aventura 2.5D. El GDD y el README contemplan Unity 6 y C#, plataformas PC/Windows y Android. El README plantea servicios compartidos para puntuaciones y progreso; no especifica el mecanismo de guardado local ni la sincronización desde el videojuego.

El GDD documenta mecánicas y escenarios; no determina la implementación de acceso a la API, el formato de los datos ni el comportamiento ante conflictos de sincronización. El guardado local y su relación con los servicios remotos requieren definición.

### 4.2 PWA React, TypeScript, Vite y Tailwind CSS

El stack seleccionado para la PWA es React, TypeScript, Vite y Tailwind CSS. Esta selección describe la arquitectura prevista y no confirma que todas las tecnologías estén integradas o verificadas en el prototipo. El estado reportado es navegación, perfil y algunas funciones parciales; no se revalidó técnicamente durante esta revisión.

La PWA se plantea como cliente web para consultar información del ecosistema, perfiles, puntuaciones y clasificaciones, además de contenido educativo y Wiki-Cowsmo. El README vigente menciona perfiles, progreso y contenido como funciones complementarias, pero no establece disponibilidad sin conexión. El modo offline, la caché y sus límites quedan pendientes de especificación.

No se documentan sus contratos con la API, las reglas de caché, la estrategia de invalidación ni las operaciones que podrían realizarse sin conexión.

### 4.3 Aplicación móvil Flutter

La aplicación Flutter se plantea como cliente móvil para acceder a funciones complementarias, como perfil, estadísticas, progreso y contenido. Las fuentes no confirman el sistema operativo objetivo ni su arquitectura interna.

Su integración con la cuenta compartida y los servicios del backend permanece pendiente.

### 4.4 Backend FastAPI

El README vigente contempla un backend central en Python/FastAPI para exponer la API. No define el protocolo como REST ni especifica endpoints, cuerpos de solicitud, códigos de respuesta o contratos versionados. El README del repositorio histórico sí mencionaba una API REST junto con FastAPI/Node.js; esa referencia pertenece a una propuesta anterior y no establece el protocolo actual.

El proyecto reporta un prototipo FastAPI funcional. Ese estado no demuestra que la API esté integrada con los tres clientes ni desplegada en producción.

### 4.5 MongoDB

MongoDB se contempla para datos administrados por la API, contenido del ecosistema y clasificaciones. Las fuentes no definen colecciones, documentos, índices, relaciones ni políticas de retención. La asignación de cuentas, perfiles y progreso a este almacén debe confirmarse en el modelo de datos.

### 4.6 MySQL

MySQL se contempla para información estructurada del videojuego. No hay un esquema relacional documentado: no se presuponen tablas, claves, relaciones ni procedimientos de acceso.

## 5. Comunicación entre componentes

La comunicación prevista consiste en que cada cliente solicite servicios al backend común. El backend aplicaría la lógica correspondiente y consultaría MongoDB o MySQL de acuerdo con la distribución de datos que se defina. La respuesta se devolvería al cliente solicitante.

El README vigente contempla una API, pero no especifica REST ni describe rutas, métodos, payloads, errores, límites de servicio o versiones. REST aparece en el README del repositorio histórico, que también enumera alternativas tecnológicas anteriores; no se toma como protocolo aprobado. Tampoco se especifica si las conexiones con las bases de datos se realizan exclusivamente desde FastAPI; esa responsabilidad es la intención de la arquitectura centralizada y deberá confirmarse en el diseño técnico detallado.

## 6. Arquitectura de autenticación y autorización JWT

El diseño previsto contempla JWT con Access Token y Refresh Token y una cuenta compartida entre los productos. La autenticación se realizaría a través de los servicios del backend, no como una integración ya terminada.

Las fuentes no especifican:

- Emisión, renovación, expiración, revocación ni almacenamiento de los tokens.
- Claims, audiencia, emisor o claves de firma.
- Proceso de inicio de sesión, registro, cierre de sesión o recuperación de cuenta.
- Roles, permisos o reglas de autorización por producto.
- Intercambio o renovación de credenciales entre clientes.

Estos aspectos deben resolverse antes de considerar la autenticación implementable o segura.

## 7. Gestión de cuentas y perfiles

El README vigente contempla servicios compartidos para cuentas y perfiles, con la intención de que formen parte del ecosistema. No especifica flujos de registro, inicio de sesión, administración de cuentas ni actualización de perfiles, y no acredita que una cuenta compartida esté implementada.

No se documentan identificadores, modelo de perfil, campos, roles de cuenta, ciclo de vida, reglas de privacidad ni el almacén responsable de cada dato. La arquitectura no asigna esos elementos a colecciones o tablas hasta que exista un modelo de datos aprobado.

## 8. Gestión de puntuaciones y clasificaciones

El README vigente menciona puntuaciones y clasificaciones como capacidades contempladas, sin definir sus reglas. Las fuentes consultadas no especifican como decisión aprobada conservar la mejor puntuación por nivel, sumar puntuaciones, resolver empates por tiempo ni mantener temporadas e historial. Esas reglas, si se consideran, requieren confirmación y diseño.

El README vigente contempla MongoDB para datos de API, contenido y clasificaciones. No se documentan el modelo de persistencia, la frecuencia de actualización, el cálculo de posiciones, los límites de consulta ni los endpoints. La mención de clasificaciones no confirma que el sistema esté implementado o validado.

## 9. Persistencia y distribución de datos

La distribución de alto nivel prevista es:

| Almacén | Uso contemplado | Definición pendiente |
|---|---|---|
| MongoDB | Datos de API, contenido del ecosistema y clasificaciones | Colecciones, documentos, índices, propiedad de cuentas/perfiles y retención. |
| MySQL | Datos estructurados del videojuego | Tablas, relaciones, transacciones y asignación concreta de entidades. |
| Almacenamiento local | El README vigente plantea progreso y sincronización, pero no especifica guardado local. | Confirmar si habrá datos locales y definir su contenido, protección, caducidad y reconciliación con datos remotos. |
| Almacenamiento en nube | Persistencia remota y sincronización como objetivo del ecosistema. | Servicios, regiones, respaldos, retención y configuración concreta. |

La separación MongoDB/MySQL es una decisión de alto nivel; no sustituye un modelo de datos ni determina automáticamente qué sistema debe contener cada campo.

## 10. Sincronización del progreso

El README vigente plantea la sincronización del progreso entre productos. El README del repositorio histórico emplea el término *Cross-Save* para esa intención. Ninguna de esas referencias define el guardado local, la sincronización operativa ni sus reglas; debe entenderse como capacidad prevista, no comprobada.

No se especifican frecuencia, disparadores, estrategia sin conexión, resolución de cambios simultáneos, manejo de fallos, versiones de datos ni recuperación ante pérdida de conexión. La compatibilidad entre el progreso local y la persistencia remota requiere diseño y pruebas.

## 11. Infraestructura y despliegue

- **Entorno local:** Docker Compose está previsto para orquestar servicios de desarrollo. El README indica que los comandos Compose aplican cuando exista un archivo de configuración; no se encontró evidencia de un archivo Compose configurado en las fuentes técnicas consultadas.
- **Destino de despliegue:** Google Cloud Run está contemplado para servicios contenerizados. No se afirma que exista un despliegue productivo.
- **Entornos:** las configuraciones de desarrollo, pruebas y producción, sus redes, dominios y variables no están definidas en las fuentes consultadas.

El diagrama antiguo menciona Docker, Docker Compose y proveedores alternativos de nube/VPS. No debe utilizarse como especificación vigente de despliegue.

## 12. Seguridad

La referencia actual contempla JWT con Access Token y Refresh Token. No hay suficiente detalle para afirmar mecanismos concretos de almacenamiento seguro, cifrado, rotación, protección de secretos, autorización o monitoreo.

Antes de una integración o despliegue deberán definirse, como mínimo, las políticas de ciclo de vida de tokens, permisos, protección de credenciales y secretos, transporte seguro, tratamiento de datos personales, registros, respaldos y respuesta ante incidentes. Esta lista identifica decisiones pendientes; no afirma que esos controles estén implementados.

## 13. Tecnologías y dependencias

| Área | Referencia tecnológica actual | Estado o límite |
|---|---|---|
| Videojuego | Unity 6 y C# | Prototipo parcial reportado; integración con la API pendiente de comprobar. |
| PWA | React, TypeScript, Vite y Tailwind CSS | Stack seleccionado; el uso e integración de cada tecnología en el prototipo no están verificados. Navegación, perfil y funciones parciales son estados reportados. |
| Aplicación móvil | Flutter | Destino de sistema operativo y dependencias internas pendientes. |
| Backend | Python y FastAPI | Prototipo funcional reportado; no acredita integración completa ni producción. |
| Datos de API y contenido | MongoDB | Uso previsto; esquema no documentado. |
| Datos estructurados del videojuego | MySQL | Uso previsto; esquema no documentado. |
| Autenticación | JWT con Access Token y Refresh Token | Diseño previsto; flujos y parámetros pendientes. |
| Entorno local | Docker Compose | Previsto; configuración no verificada en las fuentes consultadas. |
| Despliegue | Google Cloud Run | Destino contemplado; no se reporta despliegue productivo. |

La revisión del repositorio histórico encontró principalmente documentación: su README mezcla FastAPI y Node.js y enumera Keycloak y Redis entre alternativas. No se encontraron manifests de dependencias, código de las aplicaciones, esquemas de base de datos ni configuraciones de Compose que permitan tratar esas alternativas como implementación.

## 14. Estado actual de implementación

El estado reportado para el proyecto es parcial: prototipo jugable Unity de un nivel; navegación, perfil y algunas funciones de PWA; pantallas iniciales Flutter; prototipo FastAPI funcional; implementación parcial de MongoDB y MySQL. La integración completa entre clientes, API y almacenamiento sigue pendiente.

Este estado se basa en el diagnóstico compartido y en la documentación; no se volvió a validar contra proyectos ejecutables en esta tarea. No se encontró evidencia de despliegue productivo en Google Cloud Run ni de integración completa con JWT, puntuaciones, cuentas o sincronización.

## 15. Riesgos técnicos y decisiones pendientes

- Mantener alineados este documento, el [diagrama editable vigente](../recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) y su [PNG de consulta](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png). Ambos diagramas representan arquitectura prevista y no prueban integraciones implementadas. Conservar el [JPG histórico](../recursos/diagramas/Diagrama%20de%20Arquitectura.jpg) como referencia anterior, no como arquitectura vigente.
- Confirmar las responsabilidades exactas de cada cliente y qué operaciones requieren conectividad.
- Definir contratos y versionado de la API sin asumir rutas o payloads antes de su diseño.
- Aprobar el modelo de datos y la distribución de cuentas, perfiles, progreso, puntuaciones y contenido entre MongoDB y MySQL.
- Definir el ciclo de vida de Access Token y Refresh Token, los permisos y las responsabilidades de autorización.
- Diseñar la sincronización local/remota y resolver conflictos y fallos de conectividad.
- Confirmar la configuración de Docker Compose y preparar el destino Cloud Run sin presentarlo como ya desplegado.
- Precisar políticas de seguridad, manejo de secretos, protección de datos, respaldo, monitoreo y recuperación.
- Revalidar la integración de FastAPI con Unity, la PWA (React, TypeScript, Vite y Tailwind CSS), Flutter y ambos almacenes.
- Añadir evidencias de pruebas antes de afirmar compatibilidad, seguridad o funcionamiento integral.

### Fuentes técnicas consultadas

- [README actual](../../README.md), como referencia tecnológica vigente del repositorio.
- [Documento general del proyecto](../proyecto.md) y [GDD](../videojuego/gdd.md), para alcance y clientes del ecosistema.
- [Diagrama editable de arquitectura vigente](../recursos/diagramas/Diagrama%20de%20Arquitectura%20vigente.drawio) y [PNG de consulta](../Images/Diagrama%20de%20Arquitectura%20vigente.drawio.png), que representan la arquitectura lógica prevista y no acreditan integración.
- [Diagrama de Arquitectura.jpg](../recursos/diagramas/Diagrama%20de%20Arquitectura.jpg), conservado como referencia histórica con tecnologías anteriores.
- README y documentación técnica del repositorio histórico, que contienen alternativas previas pero no incluyen código/configuración de backend o infraestructura verificable.
