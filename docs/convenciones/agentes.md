# Herramientas de IA

El repo no depende de la herramienta. Claude Code y Codex leen lo mismo.

| Qué | Fuente única | Claude Code | Codex |
|---|---|---|---|
| Instrucciones | `AGENTS.md` | Lo lee | Lo lee |
| Skills | `.agents/skills/` | Por el enlace `.claude/skills` → `../.agents/skills` | Las lee |
| Verificación | `scripts/verificar.sh` | Igual | Igual |

Lo propio de cada herramienta solo apunta a la fuente única. No se crea `CLAUDE.md` ni se copian instrucciones.

## Skills

Una carpeta por skill: `.agents/skills/<nombre>/SKILL.md`, con `name` (igual a la carpeta) y `description` (qué hace y cuándo usarla).
Se invocan por nombre: `/cerrar-tarea` en Claude Code, `$cerrar-tarea` en Codex, o pidiéndolo con palabras.

| Skill | Para qué |
|---|---|
| `nueva-funcion` | Una función del alcance de punta a punta: especificación, prueba, código y documentación |
| `cerrar-tarea` | Verificar, registrar y, si se pide, commitear |
| `documentar` | Crear o revisar un documento según la convención |
| `evaluar` | Correr la evaluación piloto y registrar sus resultados sin redondear |

Una skill dice los pasos y enlaza a la convención. No la copia.
Una skill se agrega para una tarea que se repite, no antes.

Supuesto: en Windows, git necesita `core.symlinks=true` para el enlace `.claude/skills`. Sin él, Codex sigue funcionando; Claude Code no ve las skills.

## Memoria

Ninguna herramienta guarda contexto en su memoria propia. Lo que haya que recordar va a `docs/registro/` y a `docs/plan/tareas.md`.

## Límites

- Piden confirmación: `git push`, `git reset --hard`, `git clean`, `rm -rf` y `docker compose down -v`.
- El `.env` se puede leer, pero su clave nunca se copia a otro archivo, a un commit ni a un mensaje.
- El corpus es ficticio. No se agregan datos reales de Huawei, de operadoras ni de personas.
