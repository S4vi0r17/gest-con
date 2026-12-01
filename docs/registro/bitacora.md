# Bitácora

Una línea por avance. Lo más nuevo arriba, también dentro de cada día.

## Para retomar

Estado al cierre del 2026-12-01. Una sesión nueva empieza aquí y en [tareas](../plan/tareas.md).

- **Funciona de punta a punta.** `docker compose up -d` levanta `db` (PostgreSQL 19 + pgvector), `api` (FastAPI, Python 3.14) y `web` (Svelte en `localhost:5173`).
- **Qué hace hoy:** todo el alcance salvo las pruebas piloto: entrar, preguntar con streaming y citas, aviso de acceso restringido, abstención, secretos, valorar, reportar, subir markdown, estado del proyecto (CU3), ruta de lectura (CU4), panel del administrador y ciclo SECI completo.
- **Calidad:** 95 pruebas; `scripts/verificar.sh` termina en `Todo en orden.`; `svelte-check` sin errores ni advertencias.
- **Hecho:** tareas 1 a 4 y 6, el rediseño, la revisión del repo contra las convenciones y una revisión de UX y diseño de todas las pantallas en el Chrome del equipo (claro, oscuro, ES y EN).
- **Diseño:** las reglas nuevas están en [diseño](../convenciones/diseno.md): nada pasa por debajo de otra cosa, nada recto dentro de lo redondo, sin barras dentro de cajas, sin desenfoques, texto de la interfaz no seleccionable y botones deshabilitados con colores `muted`.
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
- **Base de desarrollo:** tiene consultas y borradores de prueba («hola», «kafaa», el borrador del certificado TLS). Para la demo conviene partir de una base limpia: `docker compose down -v` (con confirmación), `up -d` y reindexar.
- **Pendiente del equipo:** [preguntas abiertas](preguntas-abiertas.md).

## 2026-12-01

- Sin desenfoques ni desvanecidos (probado en el Chrome del equipo). Editor: se probaron una tarjeta fija con desvanecido, una barra superior y una franja sólida; todas rebanaban el contenido o perdían lo redondo. Quedó la tarjeta quieta arriba y dos ventanas redondas que se desplazan por dentro sin barra, elegidas por el equipo. El cambio de idioma sube los textos en ola sin desenfoque. El texto de la interfaz ya no se selecciona, salvo campos, respuestas, código, fragmentos y rutas.
- Revisión de «nada recto dentro de lo redondo» en todas las pantallas, pedida por el equipo: la caja del editor chocaba en recto contra la tarjeta fija (ahora se desvanece bajo una franja que tapa también su anillo); los marcadores y códigos de dos líneas se cortaban en recto (`box-decoration-clone`); la pregunta y el fragmento de una fuente tenían scroll dentro de su caja (ahora crecen); las tablas del panel y los bloques de código se deslizan sin barra. Bien desde antes: lista de Entrar, Select, barra de avance y citas.
- Un solo desplazamiento en el editor (probado en el Chrome del equipo): el texto y la vista previa crecen, la tarjeta de avance y «Publicar» queda fija arriba con una franja de fondo, e «Ir al siguiente» lleva la página al marcador. Las barras vuelven a ser las nativas.
- Panel en línea con el resto: tarjetas y tablas entran con resorte y escalonadas; mientras la IA redacta un borrador, la tarjeta muestra un esqueleto.
- Editor de borradores más expresivo, con las piezas del sistema (probado en el Chrome del equipo, ES y EN):
  - La pregunta es el título; arriba, una tarjeta con la barra de avance, el guardado, «Ir al siguiente marcador» y «Publicar». Ya no hace falta una barra fija.
  - La barra crece con resorte y el número salta; al terminar, «✓ Listo para publicar» y «Publicar» late una vez.
  - «Ir al siguiente» lleva también la vista previa al marcador y lo hace latir. Error corregido: enfocar la caja desplazaba la página y el botón se iba.
  - Publicar cambia como una pantalla (`conTransicion`), con el ✓ rosa que salta.
  - `latiendo` es una sola pieza para la fuente, el marcador y «Publicar». Barras de desplazamiento finas con los colores del tema.
- Recorrido completo en el Chrome del equipo (extensión de Claude), en claro, oscuro, ES y EN: Entrar, Preguntar, Proyectos, Subir, Panel y editor. Sin errores en la consola.
  - Editor: la barra de «Publicar» era fija y semitransparente y tapaba el final de los paneles; se veía el borde de la caja a través. Ahora va debajo en pantallas anchas, y fija y opaca solo en el celular.
  - El título de la pestaña y el `lang` del documento siguen el idioma, también al recargar.
  - No se pudo achicar esa ventana a celular: el celular se revisó con `captura.mjs` a 390 px.
- Editor de borradores revisado tras la prueba del equipo:
  - Guardado automático en vez de «Guardar»; el estado dice «Se guarda solo», «Guardando…», «Guardado a las 09:37» o el error con «Reintentar». Probado: el texto llegó a la base sin apretar nada.
  - El encabezado YAML se ve como etiquetas sobre la vista previa: el marcador de `tema` ya no queda escondido.
  - «ir al siguiente» selecciona el próximo marcador y lleva la vista hasta él.
  - Un borrador publicado que se vuelve a abrir muestra su documento y «Hacer la pregunta de nuevo»; si el documento se retiró, lo dice.
  - Panel: la sección Indexación explica qué es cada ejecución; el proyecto por defecto de un vacío no supone que existe Big Data.
- Revisión de diseño tras la prueba del equipo, en claro y oscuro, computador y celular:
  - La pastilla de la navegación se veía cuadrada al rebotar en el primer y el último enlace: un `overflow` la recortaba. Sin él, y con etiquetas cortas en el celular, los cuatro enlaces caben en 390 px en ES y EN sin desplazar la página. «Salir» es un ícono en el celular.
  - Botones deshabilitados legibles: «Publicar» pasó de cerca de 2:1 a cerca de 5,7:1 (claro) y 7:1 (oscuro).
  - Editor de borrador: dos paneles del alto de la pantalla, cada uno con su desplazamiento, y la barra de acciones debajo.
  - El cursor de escritura sigue a la última palabra; antes caía en una línea aparte.
  - Error corregido, con prueba: si el documento publicado de un vacío se borra o se archiva, el vacío vuelve a quedar abierto.
  - No se pudo probar con la extensión de Chrome: no estaba conectada. Se revisó con `captura.mjs`, congelando las animaciones a mitad del rebote.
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
