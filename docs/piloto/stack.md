# Stack

Herramientas del piloto y variables de entorno.

## Herramientas

| Pieza | Elección |
|---|---|
| Docker | `compose.yaml` levanta `db`, `api` y (cuando exista) `web`. Nadie instala Python, PostgreSQL ni Node en su máquina. Comandos en [docker.md](../convenciones/docker.md) |
| Backend | Python 3.14 con uv (`pyproject.toml` y `uv.lock`), FastAPI, Pydantic, psycopg directo (SQL a mano, sin ORM) y un solo `schema.sql` idempotente que se aplica al arrancar (sin migraciones). Calidad con `ruff` |
| Base de datos | PostgreSQL 19 + pgvector 0.8.7 (imagen `pgvector/pgvector:0.8.7-pg19`) |
| Embeddings | `sentence-transformers` con `BAAI/bge-m3`: vectores normalizados, similitud coseno |
| Búsqueda léxica | `tsvector` de PostgreSQL con configuración `simple` (sirve para ambos idiomas) + índice GIN |
| Fusión | Reciprocal Rank Fusion (k = 60) |
| Idioma | `langdetect`, por fragmento |
| Markdown | Lectura propia del encabezado YAML y corte por encabezados, que conserva bloques de código y tablas |
| Secretos | Reglas regex al estilo gitleaks: claves AWS, tokens `glpat-`, `password=`, claves privadas PEM y cadenas de conexión. Sin entropía. El hallazgo se enmascara antes del embedding |
| LLM | SDK `openai` → Groq, `qwen/qwen3.8-27b` |
| Pruebas | `pytest` para las pruebas funcionales y de seguridad; script de evaluación aparte |

## Frontend

- Node 26 LTS. Svelte 5 + Vite 8 + Tailwind 4 + TypeScript, con pnpm. Sin SvelteKit ni librería de componentes.
- SPA que consume la API de FastAPI con el proxy de Vite. Navegación por hash: `#/preguntar` y `#/subir`.
- Markdown de las respuestas con `marked`, saneado con `DOMPurify`: el texto viene de documentos que no controlamos.
- IBM Plex Sans y Mono, incluidas en el proyecto con `@fontsource`.
- Español e inglés con un selector en la cabecera (`frontend/src/lib/textos.ts`).
- El streaming se consume con `fetch` + `ReadableStream` (SSE).

## Variables de entorno

Están en `.env.example`, que se copia a `.env`. La conexión a la base la pone `compose.yaml`.
