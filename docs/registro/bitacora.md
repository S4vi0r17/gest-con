# Bitácora

Una línea por avance. Lo más nuevo arriba, también dentro de cada día.

## Para retomar

Estado al cierre del 2026-12-01. Una sesión nueva empieza aquí y en [tareas](../plan/tareas.md).

- **Funciona de punta a punta.** `docker compose up -d` levanta `db` (PostgreSQL 19 + pgvector), `api` (FastAPI, Python 3.14) y `web` (Svelte en `localhost:5173`).
- **Qué hace hoy:** todo el alcance salvo las pruebas piloto: entrar, preguntar con streaming y citas, aviso de acceso restringido, abstención, secretos, valorar, reportar, subir markdown, estado del proyecto (CU3), ruta de lectura (CU4), panel del administrador y ciclo SECI completo.
- **Calidad:** 94 pruebas; `scripts/verificar.sh` termina en `Todo en orden.`; `svelte-check` sin errores ni advertencias.
- **Hecho:** tareas 1 a 4 y 6, el rediseño y la revisión del repo contra las convenciones.
- **Siguiente:** tarea 7, pruebas piloto.
  - Crear `evaluacion/` con el conjunto de preguntas (redactadas o revisadas por el equipo), `evaluar.py` y una carpeta de resultados por corrida. Usar la skill `evaluar`.
  - Corrida de calibración: confirma los umbrales (`UMBRAL_EVIDENCIA` 0,55 y `UMBRAL_AVISO_RESTRINGIDO` 0,60). Después, la corrida final y los gráficos.
  - Especificación en [pruebas](../piloto/pruebas.md) y [plan de evaluación](../diseno/evaluacion.md).
- **Después:** tarea 8 (informe .docx y demo). Los mockups los hace el equipo en Excalidraw.
- **Groq:** clave en `LLM_API_KEY` del `.env`. Modelo `qwen/qwen3.8-27b`; 8000 tokens por minuto, unas 3 consultas por minuto. Abrir `/proyectos` gasta dos llamadas (estado y ruta).
- **Tropiezos conocidos:**
  - Subir o publicar escribe en `corpus/`: las pruebas fallan con documentos de más. Volver al corpus original con los pasos del [guion de la demo](../guias/demo.md).
  - En las pruebas, los embeddings falsos reparten las palabras en 1024 casillas: ninguna pregunta queda sin parecido. Para provocar una abstención, el LLM falso responde `SIN_EVIDENCIA`.
  - `docker compose restart` no relee el `.env`: usar `up -d`.
  - Node 26 no trae corepack: pnpm se instala con npm.
  - El `init` de shadcn-svelte se cuelga en Docker: usar `add --yes`.
  - Una tabla cambiada pide `docker compose down -v` (con confirmación) y reindexar.
  - Si el editor marca errores en Svelte o CSS, primero `pnpm check` en `web`: si da 0, es el editor ([docker](../convenciones/docker.md)).
  - Los breakpoints de Tailwind van en rem del navegador (16 px), no del `html` (17 px): `xl` es 1280 px.
- **Mejoras anotadas, sin urgencia:** en [tareas](../plan/tareas.md), bloque «Deuda conocida».
- **Pendiente del equipo:** [preguntas abiertas](preguntas-abiertas.md) y qué hacer con `docs/identidad/prompts-logo.md` (sin commitear).

## 2026-12-01

- Probado a mano por el equipo con Groq real: el ciclo SECI con la pregunta de Grafana, en ES y en EN. Ajustes: las pastillas de fuente muestran la sección (dos fuentes del mismo documento se veían iguales) y el editor ya no muestra la explicación después de publicar.
- Tarea 6 terminada: panel del administrador, CU3, CU4 y ciclo SECI. 29 pruebas nuevas (94 en total).
  - Panel (`/panel`, solo administrador): métricas en total y por idioma, vacíos, indexación con «Reindexar», secretos y reportes.
  - Ciclo SECI: «Redactar borrador» → editor con vista previa y marcadores resaltados → «Publicar», bloqueado mientras quede un `[COMPLETAR` → se indexa → «Hacer la pregunta de nuevo». Con Groq real, el borrador de «¿Cómo renuevo el certificado TLS…?» salió con 18 marcadores y sin datos inventados.
  - Proyectos (`/proyectos`): estado del proyecto en streaming con fuentes (CU3) y ruta de lectura con el porqué de cada paso (CU4). Revisado con Groq real.
  - `corpus.py` une subida y publicación; `gitlab.yaml` ya no se escribe con anclas `&id`.
  - Revisado con capturas: computador y celular, claro y oscuro. La navegación del celular se desplaza hasta el enlace activo.
- `corpus/big-data/prompts-logo.md` (subida de prueba) salió del corpus: rompía dos pruebas.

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
