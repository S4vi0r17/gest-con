# Bitácora

Una línea por avance. Lo más nuevo arriba, también dentro de cada día.

## Para retomar

Estado al cierre del 2026-11-30. Una sesión nueva empieza aquí y en [tareas](../plan/tareas.md).

- **Funciona de punta a punta.** `docker compose up -d` levanta `db` (PostgreSQL 19 + pgvector), `api` (FastAPI, Python 3.14) y `web` (Svelte en `localhost:5173`).
- **Qué hace hoy:** entrar con un usuario de prueba, preguntar con streaming y citas, aviso de acceso restringido, abstención, secretos enmascarados, valorar, reportar y subir markdown.
- **Calidad:** 65 pruebas; `scripts/verificar.sh` termina en `Todo en orden.`; `svelte-check` sin errores ni advertencias.
- **Hecho:** tareas 1 a 4, el rediseño (Grafito y rosa, marca Convergencia, movimiento expresivo) y una revisión completa del repo contra las convenciones.
- **Siguiente:** tarea 6, panel del administrador, CU3, CU4 y ciclo SECI.
  - Las tablas ya existen: `borrador`, `reporte_obsoleto`, `hallazgo_secreto`, `ejecucion_indexacion`.
  - Faltan las rutas `admin`, `vacios`, `borradores` y `proyectos/{id}/ruta-lectura`, y sus pantallas.
  - Usar la skill `nueva-funcion`. Las pantallas nuevas siguen [diseño](../convenciones/diseno.md), con su tabla de movimiento.
- **Después:** tarea 7 (pruebas piloto con `evaluar.py`; preguntas redactadas o revisadas por el equipo) y tarea 8 (informe .docx y demo). Los mockups los hace el equipo en Excalidraw.
- **Groq:** clave en `LLM_API_KEY` del `.env`. Modelo `qwen/qwen3.8-27b`; 8000 tokens por minuto, unas 3 consultas por minuto.
- **Tropiezos conocidos:**
  - `docker compose restart` no relee el `.env`: usar `up -d`.
  - Node 26 no trae corepack: pnpm se instala con npm.
  - El `init` de shadcn-svelte se cuelga en Docker: usar `add --yes`.
  - Una tabla cambiada pide `docker compose down -v` (con confirmación) y reindexar.
  - Si el editor marca errores en Svelte o CSS, primero `pnpm check` en `web`: si da 0, es el editor ([docker](../convenciones/docker.md)).
- **Mejoras anotadas, sin urgencia:** en [tareas](../plan/tareas.md), bloque «Deuda conocida».
- **Pendiente del equipo:** [preguntas abiertas](preguntas-abiertas.md).

## 2026-11-30

- Revisión completa contra las convenciones, del código a la documentación:
  - Errores corregidos, con prueba: una clave privada a medio escribir podía verse en el streaming; filtrar por un proyecto sin indexar daba 500; un usuario con punto en el nombre no podía entrar; subir un markdown frenaba toda la API.
  - Orden: un solo 403 por permisos (`SinPermiso` en `permisos.py`), usuarios vía `ProveedorPermisos`, constantes con nombre, pruebas separadas por responsabilidad y con su docstring.
  - `captura.mjs` falla claro con un usuario que no existe; `marca.py` limpia su carpeta temporal y genera los mismos píxeles.
  - Documentación al día: datos viejos, nombres de pantallas (Entrar, Preguntar, Subir documento), decisiones reemplazadas marcadas.
  - Sin universidad, curso, docente ni grupo en el repo: `curso.md` pasó a `cronograma.md`; esos datos solo van en la portada del informe.
- Movimiento expresivo en toda la interfaz; inventario en [diseño](../convenciones/diseno.md):
  - Pastillas que se deslizan con resorte: idioma y navegación.
  - Casilla y estrellas que saltan; filtros del celular que se despliegan; zona de arrastre que crece.
  - Cambio de pantalla, entrar y salir: la cabecera queda y el contenido sube con resorte (`lib/transicion.ts`).
  - Mensajes de estado y error que entran con resorte.
- Cambio de idioma: los textos que cambian se enfocan en ola. Revisado a mitad y al final, en los dos temas.
- Rutas limpias `/preguntar` y `/subir` con la Navigation API. Probado: entrar directo a `/subir`, ir con el menú y volver con atrás, sin recarga.
- `prompts-icono.md` ya no nombra otros repos.
- Interacción: el botón se hunde al presionarlo y vuelve con resorte, sin cambiar de forma; mano en todo lo que se presiona; Select de shadcn en «Subir documento»; cambio de tema en círculo desde el botón.
- Borrados los artifacts de direcciones y paletas y el volumen `asistente_postgres`.
- Marca Convergencia en la interfaz: la cabecera y el login usan el símbolo según el tema; la página del sistema y su PDF también. Rediseño terminado.
- Marca: símbolo Convergencia rehecho en `scripts/marca.py` (difiere en 0,09 % de los píxeles de la imagen elegida), con ícono, logos, web y celular. Detalle en `identidad/marca.md`.
- Capturas revisadas del frontend con el sistema: computador y celular, los dos temas, con aviso, abstención y error.
- PDF del sistema en `identidad/sistema.pdf`: 8 hojas, revisadas en hoja de contactos. `captura.mjs` también saca PDF.
- Frontend pasado al sistema Grafito y rosa con shadcn-svelte, `mode-watcher` y animaciones con CSS. Tokens comparados con la página del sistema: 23 de 23 primitivos y todos los semánticos iguales.
- Stack modernizado: Python 3.14 con uv, PostgreSQL 19 con pgvector 0.8.7, Node 26 LTS.
- Identidad visual con el método de direcciones: brief, investigación de 2026, diez direcciones, el equipo eligió Expresiva y la paleta Grafito y rosa. Las páginas descartadas quedan en el historial de git.
- Frontend (tarea 4): entrar, preguntar con streaming y filtros, fuentes con citas clicables, aviso, abstención, estrellas, reportar y subir markdown, en ES y EN. Revisado con capturas y una respuesta real de Groq (1,5 s).
- Backend para la interfaz: `POST /api/consultas/stream` (SSE), filtros, valoración, reporte, subida, usuarios de prueba y proyectos. 62 pruebas.
- Consulta de punta a punta (tarea 3), con Groq real:
  - Responde en ES con cita; la misma pregunta en EN responde desde el documento en ES y menciona el contradictorio.
  - `maldana` recibe el aviso de «Nube privada» sin contenido; el SLA se abstiene; no obedece la inyección; no entrega la clave AWS.
  - Latencia total entre 0,7 y 1,3 s. `qwen/qwen3-32b` ya no existe en Groq: se usa `qwen/qwen3.8-27b`.
- Indexación (tarea 2): 21 documentos, 96 fragmentos (63 ES, 33 EN), 1 excluido, 4 hallazgos y 32 términos de glosario. Una segunda corrida tarda 4,5 s y no reprocesa nada. El modelo ocupa 4,3 GB.
- Corpus: 21 documentos en 4 proyectos, `corpus/gitlab.yaml` con proyectos, usuarios, permisos e historial, y los 9 casos sembrados en `docs/piloto/corpus.md`.
- Sin webhook: decisión del equipo. GitLab simulado; GitLab CE real queda opcional para la semana 7.
- Usuarios de prueba: los integrantes del equipo.
- `AGENTS.md` como guía única; documentación por temas en `docs/`; skills en `.agents/skills/`.
- Base del repo: `compose.yaml`, `schema.sql` (14 tablas), `GET /api/salud` y `scripts/verificar.sh`.
- Alcance acordado en [alcance.md](../piloto/alcance.md).
