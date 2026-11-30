# Adaptaciones del diseño al piloto

Qué cambia respecto del diseño objetivo y por qué. Cada adaptación se justifica en el informe.

## Principio

- El piloto académico no tiene acceso a Huawei Cloud, al GitLab de la organización ni a datos reales.
- Cada componente se reemplaza por un equivalente que conserva la misma interfaz.
- Así, pasar a producción es un cambio de configuración (RNF8, R5).

## Componentes

| Diseño objetivo | Piloto E6 | Justificación |
|---|---|---|
| Huawei Cloud (CCE/ECS, VPC) | Docker Compose local | Sin cuenta institucional; mismos contenedores |
| CSS (Elasticsearch vectorial) + RDS PostgreSQL | PostgreSQL 16 + pgvector (una sola base) | pgvector ya era la alternativa de D4; búsqueda léxica con `tsvector` |
| Qwen3-30B-A3B en ModelArts MaaS | Qwen3-32B en Groq (capa gratuita) mediante API compatible con OpenAI | Qwen3-32B ya era la alternativa de D2 y S5; misma familia; gratis y sin tarjeta |
| BGE-M3 en contenedor propio | BGE-M3 local (`sentence-transformers`, CPU) | El mismo modelo de D3 (licencia MIT), sin costo |
| OAuth 2.0 de GitLab | GitLab simulado: usuarios de prueba con proyectos asignados, detrás de una interfaz `ProveedorPermisos` | Sin GitLab de la organización; la consulta de permisos se hace igual en cada consulta (D7). Opcional: implementar también `GitLabProvider` real contra GitLab.com |
| Webhook de push + reindexado nocturno | Endpoint `/webhooks/gitlab` simulado + comando `reindexar` + subida de markdown desde la interfaz | Demuestra RF1 (crear, modificar, borrar) |
| Historial de Git (autor, editor, fechas) | Encabezado del corpus o `git log` si el corpus es un repositorio git local | Mismos metadatos |
| Gestor de secretos | Archivo `.env` (nunca se sube al repositorio) | — |
| Log Tank Service | Tabla de auditoría + registros JSON | Latencia y tokens medibles |
| RNF10 (sin servicios externos) | Se incumple de forma controlada: se envían fragmentos a Groq | Mitigación: corpus 100 % ficticio, sin datos de Huawei ni de operadoras. En producción, el LLM vuelve a MaaS |

## Groq: API gratuita recomendada

- Registro en `console.groq.com`, sin tarjeta.
- La clave (empieza con `gsk_`) va en `LLM_API_KEY` del `.env`.
- `base_url = https://api.groq.com/openai/v1`, modelo `qwen/qwen3-32b`.
- Se usa el SDK `openai` de Python con `base_url`: así el cliente sirve igual para ModelArts MaaS, Ollama o Gemini.
- No se usa OpenAI ni se paga nada: `openai` es solo la librería cliente, gratuita; las llamadas van a Groq.

### Límites

- Capa gratuita para este modelo, aproximada: ~30 solicitudes por minuto y un tope diario.
- Verificar los límites actuales en la página de límites de la cuenta.
- Reintento con espera exponencial ante HTTP 429.
- Pausa entre preguntas en la evaluación.

### Razonamiento de Qwen3

- Qwen3 es un modelo de razonamiento: hay que desactivar u ocultar el "thinking".
- En Groq: parámetro `reasoning_effort="none"` o `reasoning_format="hidden"`. Verificar en la documentación de Groq.
- Respaldo: eliminar los bloques `<think>...</think>` de la salida.

### Alternativas

- Configurables por `.env`: `llama-3.3-70b-versatile` (Groq) o Gemini (capa gratuita, endpoint compatible con OpenAI).
- La evaluación registra qué modelo se usó.

### Embeddings

- No se usa una API externa: BGE-M3 local (`BAAI/bge-m3`, ≈ 2,3 GB, 1024 dim.).
- Si la laptop no da: respaldo `intfloat/multilingual-e5-small` (384 dim.), con la dimensión configurable, documentado como limitación.
