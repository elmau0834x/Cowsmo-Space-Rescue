# Backend de Cowsmo: Space Rescue

[Inicio del repositorio](../README.md) · [Documentación general](../Docs/README.md)

Esta carpeta contiene el producto backend del ecosistema y sirve como punto de entrada para ubicar su proyecto ejecutable. Las instrucciones de instalación y ejecución se mantienen en el README interno para evitar duplicarlas.

## Proyecto ejecutable

El proyecto Python está en [`cowsmo-backend/`](cowsmo-backend/README.md), dentro de esta carpeta contenedora. Utiliza Python y FastAPI, con persistencia en MongoDB Atlas y MySQL. PWA y Flutter contienen clientes API; Unity consulta health y catálogo, pero no sincroniza partidas. Estas relaciones no se han probado end-to-end.

## Estructura

```text
cowsmo-backend/
├── README.md                 # Este punto de entrada
└── cowsmo-backend/           # Proyecto ejecutable y su documentación
    ├── app/
    ├── db/
    ├── scripts/
    ├── tests/
    ├── requirements.txt
    └── README.md
```

## Documentación

- [README interno: instalación, configuración y uso](cowsmo-backend/README.md)
- [Arquitectura general](../Docs/arquitectura/arquitectura.md)
- [API y endpoints](../Docs/arquitectura/api-y-endpoints.md)
- [Bases de datos](../Docs/arquitectura/base-de-datos.md)
- [Configuración y despliegue](../Docs/arquitectura/configuracion-y-despliegue.md)
- [Estado de pruebas](../Docs/calidad/estado-de-pruebas.md)

## Estado conocido

El código FastAPI y sus pruebas están incorporados. PWA y Flutter tienen clientes API; Unity consulta health y catálogo, pero no sincroniza progreso/puntuaciones. La documentación refleja inspección estática y validaciones parciales; no acredita una integración end-to-end ni conexiones reales a bases de datos.
