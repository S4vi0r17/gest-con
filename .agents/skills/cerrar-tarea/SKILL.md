---
name: cerrar-tarea
description: Cierra una tarea - formatea, verifica, registra en bitácora, decisiones y tareas, y commitea si se pide. Usar al terminar cualquier cambio, antes de reportar a la persona.
---

# Cerrar tarea

1. Con `docker compose up -d` corriendo: `docker compose exec -T api ruff format .` y `scripts/verificar.sh`. Debe terminar en `Todo en orden.`. Si falla, corregir la causa.
2. Revisar el diff: comentarios solo para un porqué, nombres según [codigo.md](../../../docs/convenciones/codigo.md), sin código muerto.
3. Registrar, como dice `AGENTS.md`, «Al terminar cualquier tarea»:
   - una línea en `docs/registro/bitacora.md`;
   - la tarea marcada en `docs/plan/tareas.md`;
   - decisiones en `docs/registro/decisiones.md` y dudas en `docs/registro/preguntas-abiertas.md`;
   - documentos nuevos enlazados en `docs/README.md`.
4. Si la persona pidió commitear: commits según [commits.md](../../../docs/convenciones/commits.md), un cambio por commit, sin atribución de IA. Push solo si se pidió.
5. Reportar breve: qué se hizo, qué se verificó y cómo, y qué no se pudo comprobar.
