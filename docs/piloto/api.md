# API

Rutas que implementa el piloto. Parte de la [API diseñada](../diseno/arquitectura.md) y suma las que necesita el piloto.

## Rutas

| Método y ruta | Qué hace |
|---|---|
| `POST /api/auth/login` | Login simulado: elige un usuario de prueba y devuelve una sesión |
| `GET /api/me` | Usuario de la sesión |
| `GET /api/proyectos` | Proyectos del usuario: solo los autorizados |
| `POST /api/consultas` | Pregunta → respuesta, fuentes y aviso de acceso restringido. Sin streaming, para los tests y la evaluación |
| `POST /api/consultas/stream` | La misma consulta en SSE (ver [consulta](consulta.md)) |
| `GET /api/documentos/{id}` | Metadatos de un documento citado: ruta, fechas, autor, último editor, enlace |
| `POST /api/documentos` | Subir un markdown y indexarlo: requisito "cargar documentos Markdown" |
| `POST /api/documentos/{id}/reportes` | Reportar documento desactualizado |
| `POST /api/respuestas/{id}/valoracion` | Valoración 1 a 5 |
| `GET /api/proyectos/{id}/ruta-lectura` | Ruta de lectura (CU4) |
| `POST /api/vacios/{id}/borrador` | Ciclo SECI: genera el borrador |
| `PUT /api/borradores/{id}` | Ciclo SECI: guarda la edición |
| `POST /api/borradores/{id}/publicar` | Ciclo SECI: valida que no queden `[COMPLETAR`, publica e indexa |
| `GET /api/admin/estado` | Estado de indexación |
| `GET /api/admin/hallazgos` | Hallazgos de secretos |
| `GET /api/admin/reportes` | Reportes de documentos desactualizados |
| `GET /api/admin/metricas` | Métricas del panel |
| `GET /api/admin/sin-evidencia` | Vacíos de conocimiento |
| `POST /api/admin/reindexar` | Reindexa el corpus |
| `POST /webhooks/gitlab` | Eventos push, validados con token secreto. En el piloto es simulado (ver [adaptaciones](adaptaciones.md)) |

## Reglas

- `/api/admin/*` solo con el rol de administrador.
- La API se documenta con Swagger (`/docs`), que sirve como evidencia de integración.
