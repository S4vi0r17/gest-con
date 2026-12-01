---
name: nueva-funcion
description: Construye una función del alcance de punta a punta (especificación, prueba, código y documentación). Usar al empezar cualquier tarea de docs/plan/tareas.md que agregue o cambie comportamiento del backend o del frontend.
---

# Nueva función

1. Leer `AGENTS.md`, la tarea en `docs/plan/tareas.md`, `docs/registro/bitacora.md` y `docs/registro/preguntas-abiertas.md`.
2. Leer la especificación en `docs/piloto/` y lo que exige el diseño en `docs/diseno/` (requisitos RF y RNF que toca).
3. Si la función no está en `docs/piloto/alcance.md`, detenerse y preguntar.
4. Proponer un plan corto: archivos que cambian, tablas, rutas y pruebas. Esperar la aprobación de la persona.
5. Escribir primero las pruebas del comportamiento en `backend/tests/test_<tema>.py`, nombradas según [codigo.md](../../../docs/convenciones/codigo.md).
6. Escribir el código en el módulo que dice `codigo.md`. Si hace falta un archivo nuevo, agregarlo a su tabla.
7. Si cambió una tabla existente: pedir confirmación a la persona (borra la base), y luego `docker compose down -v`, `docker compose up -d` y reindexar.
8. Actualizar el documento de `docs/piloto/` que describe la función, en el mismo cambio.
9. Cerrar con la skill `cerrar-tarea`.
