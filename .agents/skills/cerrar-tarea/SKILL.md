---
name: cerrar-tarea
description: Cierra una tarea - formatea, verifica, registra en bitácora, decisiones y tareas, y commitea si se pide. Usar al terminar cualquier cambio, antes de reportar a la persona.
---

# Cerrar tarea

1. Con `docker compose up -d` corriendo: `docker compose exec -T api ruff format .` y `scripts/verificar.sh`. Debe terminar en `Todo en orden.`. Si falla, corregir la causa.
2. Revisar el diff: comentarios solo para un porqué, nombres según [codigo.md](../../../docs/convenciones/codigo.md), sin código muerto.
3. Registrar lo que pide «Al terminar cualquier tarea» de [AGENTS.md](../../../AGENTS.md): bitácora, tareas, decisiones, preguntas abiertas e índice de `docs/`.
4. Si la persona pidió commitear: commits según [commits.md](../../../docs/convenciones/commits.md), un cambio por commit, sin atribución de IA. Push solo si se pidió.
5. Reportar breve: qué se hizo, qué se verificó y cómo, y qué no se pudo comprobar.
