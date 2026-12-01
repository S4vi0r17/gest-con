---
tipo: referencia
tema: respaldo
idioma: es
responsable: cparedes
estado: vigente
proxima_revision: 2026-12-29
reemplazado_por:
---

# Política de snapshots

Cada cuánto se toman snapshots de los volúmenes y cuánto se guardan.

## Por tipo de volumen

| Tipo de volumen | Frecuencia | Retención | Copia al sitio alterno |
|---|---|---|---|
| Base de datos de producción | Cada 4 horas | 7 días | Sí |
| Máquina virtual de producción | Diaria, 23:00 | 14 días | Sí |
| Desarrollo y pruebas | Diaria, 23:00 | 3 días | No |
| Carpetas NFS | Diaria, 22:00 | 30 días | Sí |

## Reglas

- Un snapshot no reemplaza al respaldo: si se pierde el arreglo, se pierden sus snapshots.
- Antes de un cambio grande en una base de datos se toma un snapshot manual y se anota en el ticket.
- Los snapshots manuales se borran a los 7 días si nadie pide conservarlos.

## Automatización

Los snapshots manuales se piden con el script `snapshot-manual.sh`, que registra el pedido en el repositorio del proyecto en GitLab:

```bash
GITLAB_URL=https://gitlab.interno
GITLAB_TOKEN=glpat-Fk3x9TqLm2Vb7Rw8Zp1N
./snapshot-manual.sh --volumen vol-db-facturacion-01 --motivo "cambio de esquema"
```

## Restaurar desde un snapshot

1. Crear un volumen nuevo a partir del snapshot; nunca sobrescribir el original.
2. Presentarlo al servidor y revisar los datos con el dueño del sistema.
3. Si los datos están bien, cambiar el volumen en una ventana acordada.
