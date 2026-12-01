# Proyecto Almacenamiento

Almacenamiento centralizado de la operadora: los arreglos de discos que usan las bases de datos, las máquinas virtuales y los respaldos de los demás proyectos.

## Qué administra el proyecto

| Servicio | Para qué | Quién lo usa |
|---|---|---|
| Bloques (SAN) | Volúmenes para bases de datos y máquinas virtuales | Nube privada, sistemas del cliente |
| Archivos (NFS) | Carpetas compartidas | Aplicaciones de reportes |
| Objetos (compatible con S3) | Respaldos | Big Data y nube privada |

Hay dos arreglos: `st-arr01` en el centro de datos principal y `st-arr02` en el alterno, con replicación asíncrona cada 15 minutos.

## Por dónde empezar

1. Leer este documento.
2. `ampliacion-volumenes.md`: el pedido más común.
3. `politica-snapshots.md`: qué se protege y por cuánto tiempo.
4. `migracion-nfs.md`: la migración en curso.
5. El último `status-AAAA-MM.md`: en qué va el proyecto.

## Contactos

- Líder del proyecto: `cparedes`.
- Casa matriz: `dlee`.
