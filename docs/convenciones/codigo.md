# Código

## Principios

- Simple y minimalista. La solución más simple que resuelve bien el problema.
- Autoexplicativo. Si hace falta un comentario para entender qué hace, se renombra.
- Robusto. Lo que entra de afuera se valida al entrar. Los errores se manejan donde se pueden resolver y llegan al usuario con un mensaje claro.
- Breve. Sin código muerto ni abstracciones por si acaso.
- Primero lo que trae la herramienta (FastAPI, PostgreSQL, Svelte), después lo propio.

## Idioma

| Qué | Idioma |
|---|---|
| Módulos, funciones, variables, tablas, columnas y rutas de la API | Español sin tildes, con el vocabulario del E4: `fragmento`, `consulta`, `/api/consultas` |
| Términos técnicos sin traducción natural | Inglés: `embedding`, `token`, `router`, `stream` |
| Comentarios, docstrings, nombres de pruebas, interfaz y mensajes al usuario | Español |

## Estilo

- Nombres claros y completos: `respuesta`, no `r`.
- `snake_case` en Python y SQL. Archivos y carpetas en minúsculas, sin tildes.
- Un archivo, una responsabilidad.
- Bloques separados por una línea en blanco: imports, constantes, lógica, retorno.
- Lo formatea la herramienta, no la mano: `ruff format`. Comillas simples.

## Comentarios

- Solo para un porqué que el código no dice. Una línea como máximo.
- Docstring de una línea en cada módulo y en la función pública que lo necesite.
- Nada de historia del cambio: eso va al commit.

## Backend

Rutas dentro de `backend/app/`. Un módulo por servicio del diseño ([arquitectura](../diseno/arquitectura.md)).

| Archivo | Qué hace |
|---|---|
| `main.py` | Arranque de FastAPI y routers |
| `config.py` | Variables de entorno |
| `db.py` | Conexión y aplicación del esquema |
| `schema.sql` | Todas las tablas |
| `cli.py` | `init-db`, `reindexar` |
| `auditoria.py` | Una fila de `evento_auditoria` por acción |
| `gitlab_simulado.py` | Lee `corpus/gitlab.yaml` en cada llamada: proyectos, usuarios e historial |
| `rutas/` | Un router por recurso: `auth` (login simulado y token firmado), `consultas` (completa y en streaming), `respuestas` (valorar), `documentos` (subir y reportar), `proyectos`, `vacios`, `admin` |
| `permisos.py` | `ProveedorPermisos`: los proyectos que puede leer un usuario, desde `gitlab_simulado.py` |
| `indexacion.py` | Encabezado YAML, corte por encabezados, idioma, upsert por hash y glosario |
| `secretos.py` | Reglas, enmascarado y hallazgos |
| `embeddings.py` | BGE-M3 |
| `recuperacion.py` | Densa + léxica + RRF, filtro de permisos, glosario y detección restringida |
| `llm.py` | Cliente compatible con OpenAI: reintentos ante 429, sin `<think>` |
| `generacion.py` | Prompt con las 7 reglas y parseo de `[F#]` |
| `guardarrail.py` | Citas válidas, filtro de secretos y etiqueta de IA |
| `consulta.py` | Orquesta el flujo de consulta, normal y en streaming |
| `vacios.py` | Ciclo SECI: vacíos, borrador y publicación |
| `admin.py` | Datos del panel |

## Pruebas

- `backend/tests/test_<tema>.py`, con `pytest`, contra la base real del contenedor.
- El nombre dice el comportamiento: `test_no_cita_documentos_archivados`.
- Cada requisito clave tiene su prueba. Cada error corregido deja una prueba que lo reproduce.
- Lo externo (el LLM) se reemplaza por un doble en las pruebas funcionales. La evaluación piloto usa el real.
