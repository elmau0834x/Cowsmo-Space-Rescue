# Presupuesto de desarrollo y lanzamiento — Cowsmo: Space Rescue

> Estado: estimación revisada de trabajo. No es una cotización formal, un presupuesto aprobado, un contrato ni un registro de gastos ejecutados.

## 1. Introducción

Este documento consolida el desglose económico del archivo `Presupuesto_Cowsmo_Orbital_Create_Actualizado.docx`, disponible fuera del repositorio. La estimación establece **$350,000 MXN exclusivamente para desarrollo y lanzamiento**, con contingencia separada. No incluye el costo anual de operación y mantenimiento, que permanece pendiente de estimación y validación.

Las cifras se presentan como referencias de planeación, no como compromisos de contratación o compra. El presupuesto anterior y las cantidades históricas no se usan como importes vigentes.

Fuentes de contexto:

- [README del repositorio](../../README.md).
- [Documento general del proyecto](../proyecto.md).
- [Modelo de negocio](../negocio/canvas.md).
- [Arquitectura técnica](../arquitectura/arquitectura.md).
- [GDD](../videojuego/gdd.md).
- [UX y navegación](../producto/ux-y-navegacion.md).
- `Presupuesto_Cowsmo_Orbital_Create_Actualizado.docx`, en Descargas.

## 2. Objetivo del presupuesto

Proporcionar una base de estimación para dimensionar recursos de desarrollo y lanzamiento del ecosistema Cowsmo: Space Rescue, identificar las principales categorías de costo y señalar qué supuestos requieren cotización o validación antes de comprometer fondos.

La estimación no confirma que el monto cubra el alcance completo del videojuego, la PWA, la aplicación Flutter y los servicios compartidos. El alcance y las prioridades deben contrastarse con el MVP y la arquitectura antes de tomar decisiones financieras.

## 3. Alcance económico

El monto de **$350,000 MXN** corresponde únicamente a una estimación de desarrollo y lanzamiento. El subtotal antes de contingencia es de **$304,348 MXN** y la contingencia estimada, calculada por separado, es de **$45,652 MXN**.

El presupuesto contempla perfiles profesionales, provisión patronal, equipo, licencias y herramientas, infraestructura de desarrollo y pruebas, servicios externos y costos indirectos. La fuente indica que los importes son estimativos y antes de IVA.

No forman parte del total:

- La operación y el mantenimiento anual posteriores al lanzamiento.
- Costos reales ejecutados o compromisos de compra y contratación.
- Proyecciones de ingresos, punto de equilibrio o recuperación de inversión.
- Un alcance contractual o un calendario de ejecución aprobado.

## 4. Criterios y supuestos de estimación

- Los importes se expresan en pesos mexicanos y corresponden a una distribución estimada de trabajo; no se adjuntan cotizaciones vinculantes.
- La bolsa de perfiles y las cantidades, duraciones y funciones listadas son referencias de dimensionamiento. No acreditan la contratación, disponibilidad, dedicación efectiva ni salarios acordados de las personas.
- La provisión patronal se estima en 32% sobre la bolsa profesional y requiere cálculo legal y fiscal para las condiciones reales de contratación.
- El presupuesto conserva un horizonte relativo de 10 meses (M1–M10) para dimensionar fases y periodos de perfiles en la estimación de desarrollo y lanzamiento. No se presenta como flujo de caja ni como horizonte de operación anual.
- El periodo oficial de ejecución del proyecto es de cuatro meses, septiembre–diciembre, sin año confirmado. Las fuentes no explican cómo se relacionan esos cuatro meses con el horizonte presupuestario de diez meses; ambas referencias se conservan y requieren decisión del responsable. No se ajustan importes, cantidades ni duraciones.
- La contingencia se estima en 15% del subtotal antes de contingencia y se redondea a $45,652 MXN.
- La fuente presenta los importes antes de IVA. El tratamiento fiscal, impuestos, retenciones y efecto en flujo de caja deben confirmarse.
- Las herramientas, servicios cloud, dispositivos y servicios externos son partidas de referencia, no proveedores seleccionados ni servicios contratados.
- El presupuesto técnico incluye una referencia a pruebas/publicación móvil Android/iOS, pero la documentación del proyecto no confirma el sistema operativo objetivo de Flutter. Ese alcance debe definirse.
- La partida de Redis/caché figura como referencia de infraestructura en el presupuesto; la arquitectura actual no lo establece como tecnología seleccionada. Su necesidad y costo deben revisarse antes de incluirlo en una configuración definitiva.

## 5. Desglose del presupuesto

### 5.1 Recursos humanos

La bolsa estimada de perfiles profesionales suma **$174,042 MXN**. La cantidad y los meses indicados son referencias del documento presupuestario, no una plantilla contratada ni una nómina aprobada. Sus meses de referencia forman parte del horizonte estimativo M1–M10; no se prorratean ni se ajustan a los cuatro meses oficiales de ejecución.

| Perfil de referencia | Cantidad ref. | Meses ref. | Bolsa estimada |
|---|---:|---:|---:|
| Project Manager / Product Owner | 1 | 10 | $21,598 MXN |
| Tech Lead / Arquitectura de software | 1 | 8 | $23,562 MXN |
| Backend Python / FastAPI | 2 | 8 | $34,557 MXN |
| Desarrollo Unity 2.5D | 2 | 8 | $31,416 MXN |
| Frontend React / PWA | 1 | 6 | $10,603 MXN |
| Desarrollo Flutter | 1 | 6 | $11,310 MXN |
| Diseño UX/UI | 1 | 4 | $6,597 MXN |
| Arte 2D / Animación | 1 | 6 | $8,953 MXN |
| QA Engineer / Testing | 2 | 4 | $10,995 MXN |
| DevOps / Cloud | 1 | 4 | $9,425 MXN |
| Documentación técnica | 1 | 4 | $5,026 MXN |
| **Total de bolsa profesional estimada** |  |  | **$174,042 MXN** |

La fuente denomina estos importes una bolsa proporcional estimada por perfil. No deben interpretarse como salarios mensuales o anuales, honorarios contratados ni tarifas comprobadas.

### 5.2 Cargas y prestaciones

| Concepto | Base estimada | Importe |
|---|---:|---:|
| Bolsa profesional | $174,042 MXN | $174,042 MXN |
| Provisión patronal estimada, 32% redondeada | $174,042 MXN | $55,693 MXN |
| **Costo laboral estimado** |  | **$229,735 MXN** |

El porcentaje es una provisión aproximada. El cálculo legal y fiscal debe validarse por persona, modalidad y ubicación antes de cualquier contratación.

### 5.3 Equipo de cómputo

| Recurso | Importe estimado |
|---|---:|
| Estaciones de trabajo para desarrollo Unity y arte | $8,836 MXN |
| Dispositivos móviles de prueba | $2,356 MXN |
| Periféricos y accesorios | $1,374 MXN |
| Red, energía y respaldo | $1,178 MXN |
| **Total estimado de equipo físico** | **$13,744 MXN** |

Las especificaciones y cantidades descritas en el presupuesto son referenciales. Debe confirmarse qué equipo ya existe, qué se necesita adquirir y si los dispositivos de prueba deben cubrir Android, iOS u otras configuraciones.

### 5.4 Licencias y herramientas

| Herramienta o servicio de referencia | Importe estimado |
|---|---:|
| Unity Pro | $3,051 MXN |
| Figma Professional | $471 MXN |
| GitHub Team y gestión de repositorios | $707 MXN |
| Jira / gestión de trabajo | $707 MXN |
| Adobe / herramientas de arte | $707 MXN |
| QA y automatización | $707 MXN |
| Certificados, dominios y publicación | $326 MXN |
| **Total estimado de licencias y herramientas** | **$6,676 MXN** |

Planes, número de asientos, elegibilidad para alternativas gratuitas, tarifas de publicación, moneda de cobro e impuestos requieren verificación al momento de contratar. Las marcas son referencias incluidas en la estimación, no proveedores contratados.

### 5.5 Infraestructura tecnológica

| Servicio de referencia | Importe estimado |
|---|---:|
| Cómputo para API y contenedores | $2,160 MXN |
| MySQL administrado | $1,375 MXN |
| MongoDB Atlas | $982 MXN |
| Redis / caché | $471 MXN |
| Almacenamiento de objetos y CDN | $785 MXN |
| Monitoreo y logs | $707 MXN |
| Backups, seguridad y runners de CI | $785 MXN |
| Reserva de tráfico y consumo variable | $589 MXN |
| **Total estimado de infraestructura de desarrollo** | **$7,854 MXN** |

Esta partida representa una reserva para desarrollo y pruebas; no acredita configuración, uso o despliegue. MongoDB y MySQL corresponden a la referencia tecnológica del ecosistema. Redis/caché está incluido únicamente como una línea presupuestaria provisional: su incorporación requiere una decisión de arquitectura. Google Cloud Run es el destino de despliegue contemplado, no una infraestructura productiva confirmada.

### 5.6 Servicios y otros gastos

| Servicio externo de referencia | Importe estimado |
|---|---:|
| Producción de audio y música | $5,890 MXN |
| Prueba externa de seguridad | $4,712 MXN |
| Asesoría legal y privacidad | $3,142 MXN |
| Accesibilidad y localización | $2,356 MXN |
| Pruebas con usuarios y dispositivos | $2,749 MXN |
| Assets y paquetes de producción | $3,142 MXN |
| Campaña de lanzamiento | $8,639 MXN |
| **Total estimado de servicios externos** | **$30,630 MXN** |

Los conceptos describen servicios que podrían requerirse; no se identifican proveedores, contratos, facturas ni cotizaciones aprobadas. La existencia de una partida para pruebas o revisión de seguridad no significa que estas actividades se hayan realizado.

### 5.7 Costos indirectos

| Concepto | Importe estimado |
|---|---:|
| Espacio de trabajo / coworking | $4,713 MXN |
| Internet, telefonía y energía | $1,571 MXN |
| Contabilidad, nómina y administración | $3,927 MXN |
| Reclutamiento y onboarding | $2,356 MXN |
| Seguros y gastos generales | $3,142 MXN |
| **Total estimado de administración e indirectos** | **$15,709 MXN** |

Se trata de importes proporcionales de referencia; deben contrastarse con las necesidades, duración y gastos reales del proyecto.

### 5.8 Contingencia

| Base de cálculo | Porcentaje de referencia | Importe separado |
|---|---:|---:|
| Subtotal antes de contingencia: $304,348 MXN | 15%, redondeado | **$45,652 MXN** |

La contingencia no se distribuye entre las partidas anteriores y no representa un gasto ejecutado. Su utilización requeriría seguimiento y autorización conforme al proceso financiero que se defina.

## 6. Resumen financiero general

| Concepto | Importe estimado |
|---|---:|
| Perfiles profesionales | $174,042 MXN |
| Cargas patronales estimadas | $55,693 MXN |
| Equipo físico | $13,744 MXN |
| Licencias y herramientas | $6,676 MXN |
| Infraestructura de desarrollo y pruebas | $7,854 MXN |
| Servicios externos especializados | $30,630 MXN |
| Administración e indirectos | $15,709 MXN |
| **Subtotal antes de contingencia** | **$304,348 MXN** |
| Contingencia estimada, separada | $45,652 MXN |
| **Total estimado de desarrollo y lanzamiento** | **$350,000 MXN** |

El total es una estimación de trabajo revisada, no un presupuesto aprobado, cotización formal, costo ejecutado ni compromiso de inversión.

## 7. Distribución de costos por concepto

La siguiente distribución calcula la participación de cada concepto respecto al total estimado de $350,000 MXN. Los porcentajes se redondean a dos decimales.

| Concepto | Importe | Porcentaje del total |
|---|---:|---:|
| Perfiles profesionales | $174,042 MXN | 49.73% |
| Cargas patronales estimadas | $55,693 MXN | 15.91% |
| Equipo físico | $13,744 MXN | 3.93% |
| Licencias y herramientas | $6,676 MXN | 1.91% |
| Infraestructura de desarrollo y pruebas | $7,854 MXN | 2.24% |
| Servicios externos especializados | $30,630 MXN | 8.75% |
| Administración e indirectos | $15,709 MXN | 4.49% |
| **Subtotal antes de contingencia** | **$304,348 MXN** | **86.96%** |
| Contingencia separada | $45,652 MXN | 13.04% |
| **Total** | **$350,000 MXN** | **100.00%** |

La contingencia equivale aproximadamente al 15% del subtotal antes de contingencia; su proporción del total es 13.04%. No se deben sumar porcentajes redondeados de subtotales con bases diferentes.

## 8. Consideraciones sobre operación y mantenimiento

Los costos de operación y mantenimiento anual están separados de los $350,000 MXN y permanecen **pendientes de revisión y validación**. El DOCX actualizado los identifica como importes pendientes, sin total mensual ni anual confirmado.

Entre los rubros que deberán estimarse por separado se encuentran personal de soporte y mantenimiento, infraestructura cloud, bases de datos, logs y respaldos, licencias, marketing y comunidad, administración, seguridad, monitoreo y renovaciones. La relación es una lista de categorías por evaluar, no una cifra ni un alcance operativo aprobado.

No se calcula el costo total de propiedad, punto de equilibrio ni plazo de recuperación, ya que faltan costos operativos y supuestos de ingresos validados.

## 9. Riesgos financieros

| Riesgo | Implicación financiera |
|---|---|
| Selección de macro niveles del MVP | El MVP contempla tres de los cinco macro niveles generales; la selección nominal puede modificar el esfuerzo y los entregables incluidos en la estimación. |
| Estimaciones de personal sin contratación ni cotización | La bolsa, cantidad de perfiles, duración y provisión patronal pueden cambiar al definir equipo y modalidad de contratación. |
| Precios, impuestos y tarifas variables | Licencias, publicación, moneda extranjera, IVA, retenciones y cargos de servicio pueden modificar el costo final. |
| Infraestructura no dimensionada | El volumen de usuarios, disponibilidad, almacenamiento, transferencias, respaldos y monitoreo todavía no está definido. |
| Redis no seleccionado en la arquitectura vigente | La partida de Redis/caché puede no corresponder al diseño final y debe confirmarse antes de presupuestar su provisión. |
| Operación anual pendiente | El total de desarrollo y lanzamiento no cubre por sí solo mantenimiento, soporte y operación posterior. |
| Servicios externos no cotizados | Audio, seguridad, asesoría legal, accesibilidad, pruebas, assets y campaña podrían variar o requerir ajuste de alcance. |
| Ingresos no validados | No es posible determinar rentabilidad o recuperación con las alternativas comerciales actuales. |

## 10. Limitaciones de la estimación

- El presupuesto es una estimación de trabajo; no prueba gastos efectuados ni disponibilidad de fondos.
- Los perfiles profesionales y sus bolsas no equivalen a salarios, honorarios ni contratos acordados.
- Las partidas de equipo, herramientas, infraestructura y servicios no están respaldadas por cotizaciones formales en el documento consultado.
- Los importes se presentan antes de IVA; no se calcula un flujo de caja con impuestos, retenciones u otros tratamientos fiscales.
- La relación entre el periodo oficial de ejecución de cuatro meses y el horizonte presupuestario relativo de diez meses debe aclararse; las duraciones y cifras de la estimación no se modifican en este documento.
- Las cantidades de referencia del equipo y el alcance técnico requieren revalidación.
- La cobertura del monto frente a la integración de Unity, la PWA (React, TypeScript, Vite y Tailwind CSS), Flutter, FastAPI, MongoDB y MySQL no está demostrada.
- La mención de una partida para pruebas, seguridad o lanzamiento no acredita que se hayan ejecutado pruebas ni publicado productos.
- No se dispone de ingresos reales, costos anuales validados ni una estrategia comercial aprobada para calcular retorno.

## 11. Conceptos pendientes de cotización o validación

- Perfiles, cantidades, dedicación, duración, modalidad de contratación y cargas fiscales/patronales.
- Existencia, especificación y costo real de estaciones de trabajo y dispositivos de prueba, incluido el alcance Android/iOS.
- Licencias, asientos y alternativas de software, además de dominios, certificados y cuotas de publicación.
- Consumo y configuración de cómputo, MySQL, MongoDB, almacenamiento, CDN, monitoreo, respaldos y runners; decidir si Redis/caché forma parte de la arquitectura.
- Producción de música y efectos, assets, asesoría legal, privacidad, seguridad externa, accesibilidad, localización y pruebas con usuarios.
- Gastos de campaña de lanzamiento y distribución, comisiones de tiendas e impuestos asociados.
- Costos indirectos y administrativos ajustados a la duración y modalidad reales.
- Alcance del MVP y correspondencia entre entregables técnicos y las partidas estimadas.
- Presupuesto independiente de operación y mantenimiento anual, con costos mensuales y anuales validados.

## 12. Conclusiones

La estimación revisada organiza los costos previstos de desarrollo y lanzamiento en un subtotal de **$304,348 MXN**, una contingencia separada de **$45,652 MXN** y un total de **$350,000 MXN**. La operación anual no está incluida y requiere una estimación independiente.

Antes de usar estas cifras para aprobar inversión o iniciar contrataciones, deben validarse el alcance del MVP, los perfiles y modalidades de contratación, las cotizaciones, los impuestos, las partidas técnicas y los costos de operación. Hasta entonces, los importes deben tratarse únicamente como referencias de planeación.
