---
tipo: guia
tema: almacenamiento
idioma: en
responsable: cparedes
estado: vigente
proxima_revision: 2027-02-25
reemplazado_por:
---

# Expanding a block volume

How to grow a SAN volume used by a database or a virtual machine without downtime.

## Before you start

- The request must come with a ticket approved by the owner of the system.
- Check the free capacity of the storage pool. Do not go above 80 % usage of the pool.
- Expansions above 2 TB need approval from the project lead.

## Steps

1. Find the volume in the array management console of `st-arr01` by its name, for example `vol-db-facturacion-01`.
2. Check that the volume is replicated to `st-arr02`. Expand the replica first, then the primary.
3. Expand the volume to the new size.
4. On the host, rescan the disks and grow the file system:

   ```bash
   echo 1 > /sys/class/block/sdb/device/rescan
   pvresize /dev/sdb
   lvextend -r -l +100%FREE /dev/vg_datos/lv_datos
   ```

5. Confirm the new size with `df -h` and close the ticket with a screenshot.

## Common errors

- The host does not see the new size: the multipath device also needs a rescan with `multipathd resize map <name>`.
- The expansion is rejected: the pool is above its limit; ask the project lead before freeing space.
