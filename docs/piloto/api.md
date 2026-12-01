# API

Rutas que implementa el piloto. Parte de la [API diseñada](../diseno/arquitectura.md) y suma las que necesita el piloto.

## Rutas

| Método y ruta | Qué hace |
|---|---|
| `GET /api/salud` | La API llega a PostgreSQL y a pgvector: versiones, tablas y modelos |
| `GET /api/auth/usuarios` | Usuarios del GitLab simulado, para elegir con cuál entrar. No existe en producción |
| `POST /api/auth/login` | Login simulado: elige un usuario de prueba y devuelve un token firmado |
| `GET /api/me` | Usuario de la sesión |
| `GET /api/proyectos` | Proyectos del usuario: solo los autorizados |
| `POST /api/consultas` | Pregunta → respuesta, fuentes y aviso de acceso restringido. Filtros opcionales: `proyectos`, `tipos`, `idiomas`. `modo: estado-proyecto` resume los informes de estado (CU3). Sin streaming, para los tests y la evaluación |
| `POST /api/consultas/stream` | La misma consulta en SSE (ver [consulta](consulta.md)) |
| `POST /api/documentos` | Subir un markdown y indexarlo: requisito "cargar documentos Markdown" |
| `POST /api/documentos/{id}/reportes` | Reportar documento desactualizado |
| `POST /api/respuestas/{id}/valoracion` | Valoración 1 a 5 |
| `GET /api/proyectos/{proyecto}/ruta-lectura` | Ruta de lectura (CU4). `?idioma=es` o `en` para las justificaciones |
| `POST /api/vacios/{id}/borrador` | Ciclo SECI: genera el borrador en el proyecto elegido. El `id` es el de la consulta más reciente del vacío. Si ya hay un borrador pendiente, lo devuelve |
| `GET /api/borradores/{id}` | Ciclo SECI: el borrador para el editor |
| `PUT /api/borradores/{id}` | Ciclo SECI: guarda la edición |
| `POST /api/borradores/{id}/publicar` | Ciclo SECI: valida que no queden `[COMPLETAR` (422), publica e indexa. Si ya existe un documento con ese nombre, 409 |
| `GET /api/admin/estado` | Estado de indexación |
| `GET /api/admin/hallazgos` | Hallazgos de secretos |
| `GET /api/admin/reportes` | Reportes de documentos desactualizados |
| `GET /api/admin/metricas` | Métricas del panel |
| `GET /api/admin/sin-evidencia` | Vacíos de conocimiento |
| `POST /api/admin/reindexar` | Reindexa el corpus |

## Reglas

- `/api/admin/*`, `/api/vacios/*` y `/api/borradores/*` solo con el rol `administrador`; el resto responde 403.
- La API se documenta con Swagger (`/docs`), que sirve como evidencia de integración.
