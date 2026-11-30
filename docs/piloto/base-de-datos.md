# Base de datos

Tablas e índices del piloto. Implementado en `backend/app/schema.sql`.

## Tablas

14 tablas.

| Tabla | Qué guarda |
|---|---|
| `proyecto` | Repositorios del GitLab simulado |
| `documento` | Markdown con sus metadatos. `tipo` y `tema` son columnas: no hay tabla de etiquetas |
| `fragmento` | `embedding vector(1024)`, `tsv tsvector` generado, `idioma`, `seccion`, `hash_contenido`, `estado_secreto`. `proyecto_id` copiado para filtrar |
| `termino_glosario` | Términos ES ↔ EN |
| `usuario` | Usuarios de prueba |
| `consulta` | Texto, idioma, modo, latencias (total, primer token y por etapa), modelo y tokens |
| `respuesta` | Texto, `con_evidencia`, `aviso_restringido`, `proyectos_restringidos`, `citas_invalidas`, `secretos_enmascarados` |
| `cita` | Respuesta ↔ fragmento, con su orden |
| `valoracion` | Puntaje de 1 a 5 |
| `reporte_obsoleto` | Reportes de documentos desactualizados |
| `borrador` | Ciclo SECI |
| `hallazgo_secreto` | Secretos encontrados al indexar |
| `evento_auditoria` | Auditoría |
| `ejecucion_indexacion` | Ejecuciones de indexación, para el panel |

## Vacíos de conocimiento

- No tienen tabla: se calculan agrupando las respuestas sin evidencia por pregunta normalizada.
- Un vacío queda resuelto cuando un borrador suyo se publica.

## Índices

- HNSW sobre `embedding` con `vector_cosine_ops`.
- GIN sobre `tsv`.
- B-tree sobre `proyecto_id` y `estado`.

## Reglas

- No se guardan tokens de usuario.
- Si cambia una tabla existente: `docker compose down -v` y reindexar.
