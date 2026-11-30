# Requisitos

Diseño de los entregables 1 a 5. No se contradice: un cambio en el piloto va a [adaptaciones](../piloto/adaptaciones.md).

## Funcionales

| ID | Requisito |
|---|---|
| RF1 | Indexar todos los markdown de los proyectos accesibles y actualizar el índice cuando se crean, modifican o borran |
| RF2 | Búsqueda semántica con igual desempeño en ES y EN, sin traducir la pregunta ni los documentos |
| RF3 | Responder en el idioma del usuario con cita de documento, sección, enlace, fecha de modificación, autor original y último editor |
| RF4 | Respetar permisos: cada usuario ve solo lo que GitLab le autoriza, verificado en cada consulta |
| RF5 | Valorar respuestas (1 a 5) y reportar documentos desactualizados |
| RF6 | Avisar cuando exista información relevante en un proyecto sin acceso, sin revelar el contenido (solo el nombre del proyecto; supuesto S8) |
| RF7 | Detectar secretos al indexar, enmascararlos, impedir que se muestren y notificar al líder del proyecto |
| RF8 | Resumir estado y bloqueos de un proyecto (CU3) |
| RF9 | Sugerir ruta de lectura (CU4) |
| RF10 | Panel del administrador: estado de indexación, hallazgos de secretos, reportes, métricas de calidad y preguntas sin evidencia |
| RF11 | Excluir del índice y de las respuestas los documentos archivados o reemplazados |

## No funcionales

Metas iniciales.

| ID | Requisito | Meta |
|---|---|---|
| RNF1 | No inventar; toda afirmación con cita; sin evidencia, decirlo | ≥ 95 % de respuestas con citas que respaldan lo afirmado |
| RNF2 | Nunca entregar fragmentos de proyectos sin permiso | 0 incidentes |
| RNF3 | No exponer secretos | 0 secretos expuestos con secretos sembrados |
| RNF4 | Tiempo de respuesta | Percentil 95 ≤ 15 s |
| RNF5 | Disponibilidad en horario del piloto | ≥ 95 % |
| RNF6 | Usuarios concurrentes | 20 |
| RNF7 | Calidad equivalente entre idiomas | Diferencia de Recall@5 ES vs EN ≤ 10 p. p. |
| RNF8 | Escalabilidad | Alta de un proyecto solo por configuración |
| RNF9 | Trazabilidad | 100 % de consultas registradas |
| RNF10 | Privacidad | Sin envío a servicios externos a Huawei Cloud (ver [adaptaciones](../piloto/adaptaciones.md)) |
