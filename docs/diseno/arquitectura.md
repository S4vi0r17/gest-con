# Arquitectura

Diseño de los entregables 1 a 5. No se contradice: un cambio en el piloto va a [adaptaciones](../piloto/adaptaciones.md).

## Decisiones

Diseño objetivo.

| ID | Decisión | Elegida | Alternativas |
|---|---|---|---|
| D1 | Nube | Huawei Cloud | Otra nube; servidores propios |
| D2 | LLM | Qwen3-30B-A3B en ModelArts MaaS (API compatible con OpenAI) | Qwen3-32B; DeepSeek |
| D3 | Embeddings | BGE-M3 (1024 dim., multilingüe, denso + léxico) | multilingual-e5-large |
| D4 | Índice vectorial | Cloud Search Service (CSS) | pgvector sobre PostgreSQL |
| D5 | Base relacional | PostgreSQL (RDS) | MySQL |
| D6 | Autenticación | OAuth 2.0 de GitLab | Cuenta de servicio única |
| D7 | Verificación de permisos | En cada consulta | Caché |
| D8 | Actualización del índice | Webhooks de push + reindexado nocturno | Solo periódico |
| D9 | Recuperación | Híbrida (densa + léxica) con fusión de rangos (RRF) | Solo densa |
| D10 | Secretos | Escaneo al indexar + filtro de salida + aviso al líder | Solo filtro de salida |
| D11 | Alcance | Todos los markdown de la rama principal | Solo carpetas de docs |

pgvector (D4) es la alternativa que usa el piloto. El LLM, en [adaptaciones](../piloto/adaptaciones.md).

## Riesgos

| ID | Riesgo | Respuesta |
|---|---|---|
| R1 | Calidad entre idiomas | Medir Recall@5 por idioma temprano |
| R2 | Costo y latencia del LLM | — |
| R4 | Permisos complejos | — |
| R5 | Dependencia del proveedor | Interfaz estándar compatible con OpenAI para cambiar el modelo |

## Servicios

- Autenticación y permisos
- Ingesta
- Indexación
- Consulta
- Guardarraíl
- Retroalimentación
- Interfaz web y panel

## Flujo de consulta

El orden es deliberado.

1. El usuario pregunta; la interfaz envía la pregunta con su sesión.
2. El servicio obtiene de GitLab, con el token del usuario, los proyectos que puede leer.
3. Genera el embedding de la pregunta y hace búsqueda híbrida solo dentro de esos proyectos. El filtro va **antes** de la similitud.
4. Hace una segunda búsqueda que devuelve solo nombres de proyecto, sin contenido, para detectar información relevante fuera de lo autorizado (RF6).
5. El LLM redacta con los fragmentos autorizados; el guardarraíl de salida valida.
6. Se registra la consulta y se devuelve la respuesta, las fuentes y el aviso de acceso restringido, si corresponde.

- El contenido no autorizado **nunca** llega al LLM.
- Los permisos no se guardan: un permiso revocado rige desde la consulta siguiente.

## API diseñada

| Método y ruta | Descripción |
|---|---|
| `POST /api/consultas` | Pregunta → respuesta, fuentes y aviso de acceso restringido |
| `GET /api/documentos/{id}` | Metadatos de un documento citado (ruta, fechas, autor, último editor, enlace) |
| `POST /api/respuestas/{id}/valoracion` | Valoración 1 a 5 |
| `POST /api/documentos/{id}/reportes` | Reportar documento desactualizado |
| `GET /api/proyectos/{id}/ruta-lectura` | Ruta de lectura |
| `GET /api/admin/estado` | Estado de indexación (solo administrador) |
| `GET /api/admin/hallazgos` | Hallazgos de secretos (solo administrador) |
| `POST /webhooks/gitlab` | Eventos push, validados con token secreto |
