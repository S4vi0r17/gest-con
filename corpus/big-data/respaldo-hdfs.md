---
tipo: guia
tema: respaldo
idioma: es
responsable: aflores
estado: vigente
proxima_revision: 2026-12-30
reemplazado_por:
---

# Respaldo y restauración de HDFS

Qué se respalda del clúster `bd-prod`, cuándo y cómo se restaura.

## Qué se respalda

| Ruta de HDFS | Contenido | Frecuencia | Retención |
|---|---|---|---|
| `/datos/reportes` | Reportes diarios para calidad y facturación | Diaria | 14 días |
| `/datos/hive/warehouse` | Tablas de Hive | Diaria | 14 días |
| `/configuracion` | Copia de la configuración del clúster | Semanal | 8 semanas |

Los datos crudos de `/datos/crudo` no se respaldan: se pueden volver a pedir a la operadora durante 30 días.

## Cómo funciona

1. A la 01:00 se crea un snapshot de cada ruta: `hdfs dfs -createSnapshot /datos/reportes diario-$(date +%F)`.
2. A las 02:00, `distcp` copia el snapshot al almacenamiento de objetos del centro de datos.
3. Un script borra los snapshots y copias que pasan la retención.

## Configuración del destino

El almacenamiento de objetos es compatible con S3. El archivo `/opt/respaldo/s3.conf` de `bd-edge01` tiene:

```ini
endpoint = https://objetos.dc.interno:9000
bucket = respaldo-bigdata
aws_access_key_id = AKIAQ3EGFAKE5KEY9XYZ
aws_secret_access_key = fK8sV2qLm9XpT4wR7zN1cB6yH3jD0gUe5aWiQoZs
```

## Restaurar una ruta

1. Ubicar la copia del día en el bucket `respaldo-bigdata`.
2. Copiarla de vuelta a una ruta temporal:

   ```bash
   hadoop distcp s3a://respaldo-bigdata/reportes/2026-06-29 /tmp/restauracion
   ```

3. Revisar el contenido con el dueño de los datos y recién entonces moverlo a la ruta original.

## Errores frecuentes

- `distcp` falla con `403 Forbidden`: la clave del almacenamiento de objetos venció o cambió.
- El snapshot no se crea: la ruta no está habilitada; ejecutar `hdfs dfsadmin -allowSnapshot <ruta>`.
