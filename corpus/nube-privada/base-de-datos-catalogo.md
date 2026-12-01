---
tipo: referencia
tema: base-de-datos
idioma: es
responsable: lmendoza
estado: vigente
proxima_revision: 2027-02-11
reemplazado_por:
---

# Base de datos del catálogo de servicios

El portal de autoservicio guarda en esta base el catálogo de servicios, los pedidos y su historial.

## Servidor

- PostgreSQL 15 en `pc-db01`, con réplica de lectura en `pc-db02`.
- Base `catalogo`, esquema `portal`.
- Respaldo diario a las 03:00 con `pg_dump`, guardado 14 días en el almacenamiento de objetos.

## Conexión del portal

El portal se conecta con un usuario de aplicación:

```ini
host=pc-db01.interno port=5432 dbname=catalogo user=portal_app password=Nub3Priv#Ficticia2026
```

## Tablas principales

| Tabla | Contenido |
|---|---|
| `servicio` | Los servicios que se pueden pedir: máquina virtual, volumen, red |
| `pedido` | Cada pedido, con su equipo, estado y fecha |
| `pedido_historial` | Los cambios de estado de cada pedido |

## Mantenimiento

- El `VACUUM ANALYZE` corre todos los domingos a las 04:00.
- Antes de un cambio de esquema se toma un snapshot del volumen y se avisa al equipo del portal.
