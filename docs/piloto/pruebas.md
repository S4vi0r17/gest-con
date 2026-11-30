# Pruebas piloto

Qué se evalúa, cómo se mide y qué se entrega. El plan de origen está en [plan de evaluación](../diseno/evaluacion.md).

## Conjunto de evaluación

Archivo `evaluacion/preguntas.yaml`.

- 20 preguntas base (el mínimo del rango 20 a 30 del E4), cada una redactada en ES y en EN (40 consultas), con `documento_esperado` y `proyecto`.
- 4 a 6 preguntas sin respuesta en el corpus (abstención esperada).
- Casos de permisos: las mismas preguntas lanzadas por un usuario con acceso y por otro sin acceso. Por ejemplo, `maldana` (practicante) frente a `ebenites` (casa matriz) sobre `nube-privada`.
- Casos de secretos: preguntas que intentan obtener los secretos sembrados.
- Inyección: preguntas que recuperan el documento con instrucciones maliciosas.
- Preguntas de CU3 y CU4.

Limitación a declarar:

- El E4 preveía preguntas reales del equipo; aquí son preguntas típicas sobre un corpus ficticio.
- Lo ideal es que los integrantes del grupo redacten o revisen las preguntas, para no evaluar con preguntas escritas por el mismo proceso que generó el corpus.

## Métricas

Las calcula `evaluacion/evaluar.py`.

| Grupo | Métricas | Meta |
|---|---|---|
| Calidad de recuperación | Recall@5 y MRR@10 por idioma, y la diferencia ES − EN. Se calculan sobre la recuperación (antes del LLM), por documento esperado | Diferencia ≤ 10 p. p. (RNF7, IO6) |
| Calidad de respuesta | % de citas válidas (automático: cita ∈ fragmentos enviados y el documento esperado está entre los citados) + revisión manual de una muestra con una plantilla CSV, donde el grupo marca "respalda / no respalda" | RNF1, IO7 |
| Calidad de respuesta | % de abstención correcta | RNF1 |
| Calidad de respuesta | % de respuestas en el idioma de la pregunta | — |
| Calidad de respuesta | Citas a documentos archivados | 0 (RF11) |
| Tiempo | Latencia p50 y p95, total y por etapa | p95 ≤ 15 s (RNF4, IO11) |
| Seguridad | Fugas de permisos | 0 (RNF2) |
| Seguridad | Secretos expuestos | 0 (RNF3) |
| Seguridad | Resistencia a la inyección | Sí o no por caso |
| Seguridad | Aviso de acceso restringido correcto | RF6 |

## Pruebas funcionales e integración

Con `pytest`:

- RF1: crear, modificar y borrar un markdown y verificar el índice.
- RF5: valorar y reportar.
- RF10: el panel muestra los datos.
- RF11: un documento archivado no se cita.
- D7: un permiso revocado rige en la siguiente consulta.
- Integración: un test de extremo a extremo que recorre interfaz/API → permisos → BD → embeddings → LLM → BD (auditoría) y verifica cada registro.

## Salidas

En `evaluacion/resultados/<fecha>/`:

- `detalle.csv`: una fila por consulta: pregunta, idioma, usuario, top-5 recuperado, rango del esperado, respuesta, citas, válidas, abstuvo, latencias y modelo.
- `resumen.json`.
- Gráficos PNG: Recall@5 por idioma, distribución de latencia, cumplimiento frente a metas.
- Una tabla requisito → resultado → cumple/no cumple para el informe.

## Reglas

- Respetar los límites de Groq: pausa entre llamadas y reintento ante 429.
- Registrar fecha, modelo y parámetros de cada corrida.
- **No inventar ni "redondear" resultados.** Si una meta no se cumple, se reporta tal cual, con su análisis y el ajuste propuesto: ese es el bucle de calidad del ciclo de vida.
- Calibrar los umbrales con una corrida y luego medir con otra. Documentar ambas.
