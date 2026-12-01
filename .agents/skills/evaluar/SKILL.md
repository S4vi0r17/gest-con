---
name: evaluar
description: Corre la evaluación piloto (calibración o final), guarda los resultados con fecha, modelo y parámetros, y los resume sin redondear. Usar para medir calidad, tiempo y seguridad del asistente o para calibrar umbrales.
---

# Evaluar

`evaluacion/` y `evaluar.py` se crean en la tarea 7; antes, esta skill no tiene qué correr.
Reglas en [pruebas piloto](../../../docs/piloto/pruebas.md). Metas en [requisitos](../../../docs/diseno/requisitos.md).

1. Confirmar que el índice está al día: `docker compose exec api python -m app.cli reindexar`.
2. Anotar el tipo de corrida: `calibracion` o `final`. Los umbrales se ajustan solo después de una calibración, nunca con la corrida final.
3. Correr `docker compose exec api python ../evaluacion/evaluar.py`. Respeta los límites de Groq: pausa entre preguntas y reintento ante 429.
4. Revisar `evaluacion/resultados/<AAAA-MM-DD>/`: `detalle.csv`, `resumen.json` y los PNG. Deben decir modelo, parámetros y fecha.
5. Armar la tabla requisito → resultado → cumple o no cumple. Los números van tal cual: nada se redondea a favor ni se omite.
6. Si una meta no se cumple: anotar el análisis y el ajuste propuesto en `docs/registro/bitacora.md`. Si se cambia un umbral, va a `docs/registro/decisiones.md` con los valores anterior y nuevo.
7. Cerrar con la skill `cerrar-tarea`.
