---
tipo: guia
tema: almacenamiento
idioma: mixto
responsable: cparedes
estado: vigente
proxima_revision: 2027-01-14
reemplazado_por:
---

# Migración de carpetas NFS al arreglo nuevo

Migración de las carpetas compartidas del servidor NFS antiguo `nfs-old01` al arreglo `st-arr01`. La parte técnica la escribió la casa matriz en inglés.

## Alcance

- 14 carpetas compartidas, 22 TB en total.
- Se migra una carpeta por ventana de mantenimiento, los sábados de 22:00 a 02:00.
- Avance al 2026-10-14: 9 de 14 carpetas migradas.

## Migration steps

1. Create the new NFS share on `st-arr01` with the same name and export options.
2. Run a first copy while the old share is still in use:

   ```bash
   rsync -aHAX --info=progress2 /mnt/nfs-old01/reportes/ /mnt/st-arr01/reportes/
   ```

3. During the maintenance window, stop the applications, run `rsync` again with `--delete`, and compare file counts.
4. Change the mount point on the clients to the new share and start the applications.

## Rollback

If the applications fail after the switch, point the clients back to `nfs-old01`. The old share stays read-only for 30 days after each migration.

## Pendientes

- Coordinar con el equipo de reportes las 5 carpetas que faltan.
- Apagar `nfs-old01` cuando pasen 30 días desde la última migración.
