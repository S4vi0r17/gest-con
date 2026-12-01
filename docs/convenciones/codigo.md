# Código

Cómo se escribe el código del backend, del frontend y de las pruebas. Leer antes de tocar código.

## Principios

- Simple y minimalista. La solución más simple que resuelve bien el problema.
- Autoexplicativo. Si hace falta un comentario para entender qué hace, se renombra.
- Robusto. Lo que entra de afuera se valida al entrar. Los errores se manejan donde se pueden resolver y llegan al usuario con un mensaje claro.
- Breve. Sin código muerto ni abstracciones por si acaso.
- Primero lo que trae la herramienta (FastAPI, PostgreSQL, Svelte), después lo propio.
- Versiones al día: la más nueva que soporten todas las dependencias. Si lo moderno complica, gana lo simple.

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
| `rutas/` | Un router por recurso: `auth` (login simulado y token firmado), `consultas` (completa y en streaming), `respuestas` (valorar), `documentos` (subir y reportar), `proyectos`; `vacios` y `admin` llegan en la tarea 6 |
| `permisos.py` | `ProveedorPermisos` (usuarios y proyectos que puede leer cada uno, desde `gitlab_simulado.py`) y `SinPermiso`, que la API responde con 403 |
| `indexacion.py` | Encabezado YAML, corte por encabezados, idioma, upsert por hash y glosario |
| `secretos.py` | Reglas, enmascarado y hallazgos |
| `embeddings.py` | BGE-M3 |
| `recuperacion.py` | Densa + léxica + RRF, filtro de permisos, glosario y detección restringida |
| `llm.py` | Cliente compatible con OpenAI: reintentos ante 429, sin `<think>` |
| `generacion.py` | Prompt con las 7 reglas y parseo de `[F#]` |
| `guardarrail.py` | Citas válidas, filtro de secretos y etiqueta de IA |
| `consulta.py` | Orquesta el flujo de consulta, normal y en streaming |
| `vacios.py` | Ciclo SECI: vacíos, borrador y publicación (tarea 6) |
| `admin.py` | Datos del panel (tarea 6) |

## Frontend

Rutas dentro de `frontend/src/`. Sin capas: el negocio vive en el backend; el frontend muestra y pide.

| Carpeta o archivo | Qué va ahí |
|---|---|
| `App.svelte` | Elige la vista según la sesión y la ruta |
| `vistas/` | Una pantalla por archivo: `Login`, `Preguntar`, `Subir` |
| `componentes/` | Piezas propias de las pantallas: `Respuesta`, `Fuente`, `Filtros`, `Estrellas`, `Cabecera`, `Marca`, `SelectorIdioma`, `BotonTema` |
| `lib/components/ui/` | Componentes de shadcn-svelte (lista en [diseño](diseno.md)). Los genera su CLI; se ajustan al sistema, no se reescriben |
| `lib/utils.ts` | `cn()` y tipos que usan los componentes de shadcn |
| `lib/api.ts` | Todas las llamadas a la API y sus tipos |
| `lib/sesion.svelte.ts` | Sesión e idioma de la interfaz |
| `lib/textos.ts` | Textos de la interfaz en español e inglés |
| `lib/markdown.ts` | Markdown seguro con citas clicables |
| `lib/ruta.svelte.ts` | Rutas `/preguntar` y `/subir` con la Navigation API |
| `lib/transicion.ts` | Cambio de pantalla, entrar y salir con View Transitions |

- Svelte 5 con runas (`$state`, `$derived`, `$props`) y TypeScript estricto.
- Componentes en `PascalCase`; lo demás, en minúsculas.
- Excepción de nombres: `lib/components/ui/` sigue la convención de shadcn-svelte, en inglés, con su formato (tabulaciones y comillas dobles).
- Importaciones de shadcn con el alias `$lib`: `import { Button } from '$lib/components/ui/button'`.
- `pnpm check` (svelte-check) sin errores ni advertencias.

## Pruebas

- `backend/tests/test_<tema>.py`, con `pytest`, contra la base real del contenedor.
- El nombre dice el comportamiento: `test_no_cita_documentos_archivados`.
- Cada requisito clave tiene su prueba. Cada error corregido deja una prueba que lo reproduce.
- Lo externo (el LLM) se reemplaza por un doble en las pruebas funcionales. La evaluación piloto usa el real.
