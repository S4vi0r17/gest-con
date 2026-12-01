---
tipo: referencia
tema: spark
idioma: mixto
responsable: jrios
estado: vigente
proxima_revision: 2027-01-27
reemplazado_por:
---

# Troubleshooting de YARN y Spark

Errores frecuentes de los trabajos de Spark sobre YARN en `bd-prod` y cómo resolverlos. Algunas secciones las escribió el equipo de la casa matriz en inglés.

## Container killed por memoria

Mensaje: `Container killed by YARN for exceeding memory limits. 10.4 GB of 10 GB physical memory used`.

- Causa: el ejecutor usa más memoria fuera del heap de la que se reservó.
- Solución: subir `spark.executor.memoryOverhead` a 2g o bajar `spark.executor.memory`.
- No subir `yarn.nodemanager.resource.memory-mb` sin hablar con el líder técnico.

## Application stuck in ACCEPTED

The application stays in `ACCEPTED` state and never starts running.

- Cause: the YARN queue has no free resources, usually because the nightly batch is still running.
- Fix: check the queue in the ResourceManager UI (port 8088). Submit to the `adhoc` queue with `--queue adhoc`, or wait for the batch to finish.

## Executors lost during shuffle

Message: `FetchFailedException: Failed to connect to bd-dn04`.

- Cause: a NodeManager restarted or a disk filled up during the shuffle.
- Fix: check `yarn node -list -all` and the free space in `/data*/yarn/local`. Spark retries the stage; if it fails three times, rerun the job.

## Trabajo lento por pocas particiones

- Síntoma: un trabajo usa solo unos pocos ejecutores aunque haya recursos.
- Solución: subir `spark.sql.shuffle.partitions` (por defecto 200) a 400 para los trabajos de `cdr-datos`.

## Dónde ver los registros

```bash
yarn logs -applicationId application_1730000000000_0042 | less
```

El Spark History Server (puerto 18080) muestra las etapas y tareas de trabajos ya terminados.
