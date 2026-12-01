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
| CSS (Elasticsearch vectorial) + RDS PostgreSQL | PostgreSQL 19 + pgvector (una sola base) | pgvector ya era la alternativa de D4; búsqueda léxica con `tsvector` |
| Qwen3-30B-A3B en ModelArts MaaS | `qwen/qwen3.8-27b` en Groq (capa gratuita) mediante API compatible con OpenAI | Misma familia Qwen que D2. Qwen3-32B, la alternativa de D2 y S5, ya no está en Groq. Gratis y sin tarjeta |
| BGE-M3 en contenedor propio | BGE-M3 local (`sentence-transformers`, CPU) | El mismo modelo de D3 (licencia MIT), sin costo |
| OAuth 2.0 de GitLab | GitLab simulado: usuarios de prueba con proyectos asignados, detrás de una interfaz `ProveedorPermisos` | Sin GitLab de la organización; la consulta de permisos se hace igual en cada consulta (D7). Opcional: un `ProveedorPermisos` real contra GitLab.com |
| Webhook de push + reindexado nocturno | Comando `reindexar` + subida de markdown desde la interfaz | Demuestra RF1 (crear, modificar, borrar) |
| Historial de Git (autor, editor, fechas) | `historial` de `corpus/gitlab.yaml`; subir un markdown lo actualiza | Mismos metadatos |
| Gestor de secretos | Archivo `.env` (nunca se sube al repositorio) | — |
| Log Tank Service | Tabla de auditoría + registros JSON | Latencia y tokens medibles |
| RNF10 (sin servicios externos) | Se incumple de forma controlada: se envían fragmentos a Groq | Mitigación: corpus 100 % ficticio, sin datos de Huawei ni de operadoras. En producción, el LLM vuelve a MaaS |

## Funciones

| Diseño | Piloto | Justificación |
|---|---|---|
| CU4: el LLM propone el orden de lectura con justificación (diseño, IA) | El orden lo fija una regla (introducción → guías → referencia → estado, y por uso); el LLM solo justifica cada paso | Mismo orden en cada demo y una ruta útil aunque el LLM no responda |
| Ciclo SECI: un ingeniero completa el borrador | Lo hace el administrador del conocimiento, desde su panel | El panel es solo del administrador; el piloto no tiene un rol de responsable por repositorio |

## Groq: API gratuita

- Registro en `console.groq.com`, sin tarjeta. La clave (empieza con `gsk_`) va en `LLM_API_KEY` del `.env`.
- `base_url = https://api.groq.com/openai/v1`, modelo `qwen/qwen3.8-27b`.
- `qwen/qwen3-32b` ya no está en Groq (verificado el 2026-11-30). `qwen/qwen3.8-27b` es de la misma familia Qwen, así que se mantiene la justificación de D2.
- Se usa el SDK `openai` de Python con `base_url`: el mismo cliente sirve para ModelArts MaaS, Ollama o Gemini.
- No se usa OpenAI ni se paga nada: `openai` es solo la librería cliente; las llamadas van a Groq.

### Límites

Leídos de las cabeceras de Groq el 2026-11-30, para `qwen/qwen3.8-27b`:

| Límite | Valor |
|---|---|
| Solicitudes por día | 1000 |
| Tokens por minuto | 8000 |

- Una consulta usa unos 2000 a 3000 tokens: caben unas 3 por minuto. La evaluación hace pausas entre preguntas.
- El SDK reintenta con espera exponencial ante HTTP 429 y respeta `Retry-After` (`max_retries=4`).

### Razonamiento

- `qwen/qwen3.8-27b` en Groq no devuelve razonamiento: no se envían parámetros propios de Groq, para no atar el cliente a un proveedor.
- Respaldo: se eliminan los bloques `<think>...</think>` de la salida.

### Alternativas

- Configurables por `.env`: `openai/gpt-oss-120b` en Groq, o Gemini (capa gratuita, endpoint compatible con OpenAI).
- La evaluación registra qué modelo se usó.

### Embeddings

- No se usa una API externa: BGE-M3 local (`BAAI/bge-m3`, 1024 dim.). Ocupa ≈ 4,3 GB en `.cache/`.
- Si la laptop no da: respaldo `intfloat/multilingual-e5-small` (384 dim.), con la dimensión configurable, documentado como limitación.
