# Stack

Herramientas del piloto y variables de entorno.

## Herramientas

| Pieza | Elección |
|---|---|
| Docker | `compose.yaml` levanta `db`, `api` y (cuando exista) `web`. Nadie instala Python, PostgreSQL ni Node en su máquina. Comandos en [docker.md](../convenciones/docker.md) |
| Backend | Python 3.12, FastAPI, Pydantic, psycopg directo (SQL a mano, sin ORM) y un solo `schema.sql` idempotente que se aplica al arrancar (sin migraciones). Calidad con `ruff` |
| Base de datos | PostgreSQL 16 + pgvector (imagen `pgvector/pgvector:pg16`) |
| Embeddings | `sentence-transformers` con `BAAI/bge-m3`: vectores normalizados, similitud coseno |
| Búsqueda léxica | `tsvector` de PostgreSQL con configuración `simple` (sirve para ambos idiomas) + índice GIN |
| Fusión | Reciprocal Rank Fusion (k = 60) |
| Idioma | `lingua-language-detector` o `langdetect`, por fragmento |
| Markdown | `python-frontmatter` + corte propio por encabezados, que conserva bloques de código y tablas |
| Secretos | Reglas regex al estilo gitleaks (claves AWS, tokens tipo `glpat-`, `password=`, claves privadas PEM, cadenas de conexión) + entropía. El hallazgo se enmascara antes del embedding |
| LLM | SDK `openai` → Groq |
| Pruebas | `pytest` para las pruebas funcionales y de seguridad; script de evaluación aparte |

## Frontend

- Svelte 5 + Vite + Tailwind con pnpm.
- SPA que consume la API de FastAPI: en desarrollo, con el proxy de Vite; en la demo, se puede compilar y servir desde FastAPI.
- Limpio y profesional, en español, con un selector ES/EN de la interfaz.
- El streaming se consume con `fetch` + `ReadableStream` (SSE).

## Variables de entorno

- `.env.example` se copia a `.env` (ignorado por git).
- Lleva solo la clave y los parámetros del LLM, de los embeddings y de la recuperación: `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, `LLM_TEMPERATURE`, `EMBED_MODEL`, `EMBED_DIM`, `TOP_K_FUSION`, `TOP_K_LLM`, `UMBRAL_EVIDENCIA`, `UMBRAL_AVISO_RESTRINGIDO` y `MESES_ANTIGUEDAD`.
- La conexión a la base (`DB_URL`) la pone `compose.yaml`.
- El README levanta todo en Windows, macOS y Linux solo con Docker y git.
