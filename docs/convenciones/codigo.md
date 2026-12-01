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
| `gitlab_simulado.py` | Lee `corpus/gitlab.yaml` en cada llamada: proyectos, usuarios e historial. Enlace de cada documento |
| `corpus.py` | Escribe un markdown en el corpus como un push: archivo, historial y reindexado. Lo usan la subida y la publicación |
| `rutas/` | Un router por recurso: `auth` (login simulado, token firmado y rol de administrador), `consultas` (completa y en streaming), `respuestas` (valorar), `documentos` (subir y reportar), `proyectos` (lista y ruta de lectura), `vacios` (borradores del ciclo SECI) y `admin` (panel) |
| `permisos.py` | `ProveedorPermisos` (usuarios y proyectos que puede leer cada uno, desde `gitlab_simulado.py`) y `SinPermiso`, que la API responde con 403 |
| `indexacion.py` | Encabezado YAML, corte por encabezados, idioma, upsert por hash y glosario |
| `secretos.py` | Reglas, enmascarado y hallazgos |
| `embeddings.py` | BGE-M3 |
| `recuperacion.py` | Densa + léxica + RRF, filtro de permisos, glosario y detección restringida |
| `llm.py` | Cliente compatible con OpenAI: en streaming o completo, reintentos ante 429, sin `<think>` |
| `generacion.py` | Prompts: consulta con las 7 reglas, estado del proyecto, borrador y ruta de lectura |
| `guardarrail.py` | Citas válidas, filtro de secretos y etiqueta de IA |
| `consulta.py` | Orquesta el flujo de consulta, normal y en streaming |
| `ruta_lectura.py` | Ruta de lectura (CU4): orden por regla y justificación del LLM |
| `vacios.py` | Ciclo SECI: vacíos, borrador y publicación |
| `admin.py` | Datos del panel: indexación, hallazgos, reportes y métricas |

## Frontend

Rutas dentro de `frontend/src/`. Sin capas: el negocio vive en el backend; el frontend muestra y pide.

| Carpeta o archivo | Qué va ahí |
|---|---|
| `App.svelte` | Elige la vista según la sesión y la ruta |
| `vistas/` | Una pantalla por archivo: `Login`, `Preguntar`, `Proyectos`, `Subir`, `Panel`, `Borrador` |
| `componentes/` | Piezas propias de las pantallas: `Respuesta` (y `responder`, que la llena desde el streaming), `Fuente`, `Filtros`, `Estrellas`, `Vacio`, `Cabecera`, `Marca`, `SelectorIdioma`, `BotonTema` |
| `lib/components/ui/` | Componentes de shadcn-svelte (lista en [diseño](diseno.md)). Los genera su CLI; se ajustan al sistema, no se reescriben |
| `lib/utils.ts` | `cn()` y tipos que usan los componentes de shadcn |
| `lib/api.ts` | Todas las llamadas a la API y sus tipos |
| `lib/sesion.svelte.ts` | Sesión e idioma de la interfaz |
| `lib/textos.ts` | Textos de la interfaz en español e inglés |
| `lib/markdown.ts` | Markdown seguro con citas clicables |
| `lib/ruta.svelte.ts` | Rutas `/preguntar`, `/proyectos`, `/subir`, `/panel` y `/borradores/{id}` con la Navigation API |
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
