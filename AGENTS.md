# AGENTS.md

Guía para cualquier persona o agente que trabaje en este repo. Claude Code y Codex leen este archivo.

## Regla principal

Todo lo que se haga, decida o converse sobre el proyecto queda escrito en este repo.
Nada en memorias de agentes ni notas externas.
El repo es todo el contexto: en otra PC, con otra herramienta o con otro modelo se sigue solo con lo escrito aquí.
Otros repos no son referencia.

## Proyecto

Asistente RAG de conocimiento para el área de IT Delivery. Entregable 6: prototipo funcional, integración y pruebas piloto, con su informe en Word.
El repo no nombra universidad, curso, docente ni grupo: esos datos solo van en la portada del informe.

- [Alcance](docs/piloto/alcance.md): qué se construye y qué no. Manda sobre el resto.
- [Contexto](docs/diseno/contexto.md): el proyecto en una página.
- [Tareas](docs/plan/tareas.md): orden de trabajo y estado.
- Ante una duda de diseño manda el Entregable 4 (`docs/fuentes/entregable-4.docx`). Lo que cambia en el piloto se registra como [adaptación](docs/piloto/adaptaciones.md).

## Estructura

| Carpeta | Qué va ahí |
|---|---|
| `README.md` | Qué es y cómo levantarlo. Nada más |
| `docs/` | Toda la documentación. Ningún `.md` de documentación fuera de aquí, salvo `README.md` y `AGENTS.md`. Índice en [`docs/README.md`](docs/README.md) |
| `docs/curso/` | Cronograma, pedido del Entregable 6 y formato del informe |
| `docs/diseno/` | Diseño de los entregables 1 a 5. No se contradice |
| `docs/piloto/` | Especificación de lo que se construye |
| `docs/convenciones/` | Código, documentación, vocabulario, diseño, commits, Docker y agentes |
| `docs/plan/` | `tareas.md`: orden de trabajo y estado |
| `docs/registro/` | `bitacora.md`, `decisiones.md` y `preguntas-abiertas.md` |
| `docs/identidad/` | Identidad visual: brief, investigación, sistema de diseño (página y PDF), marca y prompts del ícono |
| `docs/guias/` | Para personas: guion de la demo |
| `docs/fuentes/` | `entregable-4.docx` y `entregable-5.pdf`. No se editan |
| `backend/` | API. FastAPI, PostgreSQL con pgvector, BGE-M3 y Groq |
| `frontend/` | Interfaz. Svelte 5, Vite y Tailwind |
| `corpus/` | GitLab simulado: una carpeta por repositorio con sus markdown y `gitlab.yaml` con proyectos y usuarios. 100 % ficticio |
| `evaluacion/` | Preguntas de evaluación, `evaluar.py` y una carpeta de resultados por corrida. Se crea en la tarea 7 |
| `mockups/` | `.excalidraw` y sus PNG. Los hace el equipo; se crea con el primero |
| `informe/` | Genera el `.docx` del E6. Se crea en la tarea 8 |
| `scripts/` | `verificar.sh` (formato, lint, pruebas y build), `captura.mjs` (capturas PNG y PDF con Chrome) y `marca.py` (imágenes de la marca) |
| `compose.yaml` | `db`, `api` y `web` en Docker |
| `.agents/skills/` | Skills, una carpeta por skill. Claude Code las lee por `.claude/skills` |

Una carpeta se crea cuando tiene algo que guardar. Cada una agrupa una sola cosa; si algo no calza en ninguna, se crea otra y se agrega a esta tabla.

## Estilo

Vale para todo: código, pruebas, documentación e interfaz.

- Minimalista pero robusto. Pocas piezas, cada una bien hecha, probada y fácil de explicar.
- Lo más actual en tecnología y diseño, salvo que complique: si lo moderno choca con lo simple, gana lo simple.
- Autoexplicativo. Comentarios solo para lo no obvio.
- Consistente. Lo mismo se hace igual en todo el repo.
- Un archivo, una responsabilidad.
- Nombres en español con el vocabulario del E4. Detalle en [codigo.md](docs/convenciones/codigo.md).

## Convenciones

Leer la que aplique antes de tocar algo.

| Convención | Aplica a |
|---|---|
| [codigo.md](docs/convenciones/codigo.md) | Principios, idioma, estilo, comentarios, módulos del backend y pruebas |
| [documentacion.md](docs/convenciones/documentacion.md) | Nombres, estructura y redacción de todo documento |
| [vocabulario.md](docs/convenciones/vocabulario.md) | Las palabras del proyecto y su nombre en el código |
| [diseno.md](docs/convenciones/diseno.md) | Pantallas: color, letra, reglas y capturas |
| [commits.md](docs/convenciones/commits.md) | Todo mensaje de commit |
| [docker.md](docs/convenciones/docker.md) | Servicios, puertos y comandos |
| [agentes.md](docs/convenciones/agentes.md) | Claude Code y Codex, skills, memoria y límites |

## Verificar y commitear

`docker compose up -d` y luego `scripts/verificar.sh`, que debe terminar en `Todo en orden.`.
Commits como `tipo(ámbito): mensaje en español`, sin atribución de IA. Nunca `--no-verify`. Push solo cuando se pide.
La skill `cerrar-tarea` hace todo el cierre.

## Al terminar cualquier tarea

1. Una línea en `docs/registro/bitacora.md` y la tarea marcada en `docs/plan/tareas.md`.
2. Si hubo una decisión: `docs/registro/decisiones.md`, con fecha y motivo. Si cambia el alcance o la especificación, se actualiza su documento en el mismo commit.
3. Si surgió una duda: `docs/registro/preguntas-abiertas.md`.
4. Si se creó un documento: enlazarlo en `docs/README.md`.
5. Si algo queda a medias: la bitácora dice qué falta y el próximo paso. La sesión siguiente empieza leyendo eso.

## Cómo escribir

Un documento, una función. Español, frases cortas, una idea por línea, sin relleno.
Reglas completas en [documentacion.md](docs/convenciones/documentacion.md); la skill `documentar` las aplica.
