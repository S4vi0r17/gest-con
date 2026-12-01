# Decisiones

Formato: fecha, decisión, motivo. Las más nuevas arriba.
Las adaptaciones del diseño del E4 al piloto están en [adaptaciones](../piloto/adaptaciones.md).

## 2026-12-01

- **Sin desenfoques ni desvanecidos en ninguna pantalla.** El cambio de idioma ya no enfoca los textos desde un desenfoque: suben y aparecen en ola (reemplaza la decisión del 2026-11-30). La tarjeta del editor ya no desvanece lo que pasa debajo: ahora no pasa nada por debajo.
  Motivo: pedido del equipo. El desenfoque se veía forzado y no es del estilo expresivo de Google, que pone lo expresivo en la forma, el color y el resorte.
- **El texto de la interfaz no se selecciona; sí lo que se copia** (campos, respuestas, código, fragmentos y rutas).
  Motivo: pedido del equipo. Un doble clic en un botón o una tarjeta pintaba selecciones sin sentido.

- **Nada pasa por debajo de otra cosa y no se ven barras de desplazamiento dentro de cajas.** El editor de borradores, en pantallas anchas, son dos ventanas redondas que se desplazan por dentro sin barra visible, bajo una tarjeta de herramientas quieta. La página usa la barra nativa.
  Motivo: pedido del equipo tras probar tres variantes. Una barra dentro de una caja redonda corta la esquina; una tarjeta fija rebana lo que pasa debajo, con o sin desvanecido; convertirla en barra superior perdía las formas redondas. El equipo eligió las ventanas redondas.

- **El editor de borradores se guarda solo (1,5 s después de la última tecla y al salir); se quita el botón «Guardar».**
  Motivo: pedido del equipo tras probar. Decía «Guardado» sin que nadie hubiera guardado, y salir con cambios los perdía sin aviso. Guardar solo evita las dos cosas sin diálogos del navegador.

- **Si el documento de un vacío resuelto se borra o se archiva, el vacío vuelve a quedar abierto y acepta un borrador nuevo.**
  Motivo: el conocimiento ya no está en el índice. Antes, el vacío quedaba «publicado» sin documento y redactar respondía 409 para siempre.
- **Botón deshabilitado con colores `muted` en vez de 50 % de opacidad; navegación sin `overflow` y con etiquetas cortas en el celular.** Detalle en [diseño](../convenciones/diseno.md).
  Motivo: pedido del equipo tras probar. El 50 % dejaba «Publicar» cerca de 2:1 de contraste, y el `overflow` recortaba la pastilla al rebotar en los extremos.

- **CU4: el orden de la ruta de lectura lo fija una regla; el LLM solo escribe el porqué de cada paso.** Va en [adaptaciones](../piloto/adaptaciones.md).
  Motivo: el mismo orden en cada demo, y la ruta sirve aunque el LLM no responda.
- **El ciclo SECI lo usa solo el administrador, desde su panel.** Va en [adaptaciones](../piloto/adaptaciones.md).
  Motivo: los vacíos están en el panel, que es del administrador; el piloto no tiene un rol de responsable por repositorio.
- **El vacío no tiene tabla: su `id` es el de su consulta más reciente; el proyecto del borrador lo elige el administrador; el `tema` del encabezado empieza como `[COMPLETAR: tema]`.**
  Motivo: no cambia el esquema (no hay que borrar la base) y el humano decide lo que el LLM no sabe.
- **CU3 no busca por similitud: usa los informes de estado del proyecto, del más reciente al más antiguo, sin umbral.**
  Motivo: lo pide el diseño (filtro por tipo, orden por fecha); una pregunta genérica como «¿cómo va el proyecto?» no tiene por qué parecerse al texto del informe.
- **La subida y la publicación escriben en el corpus con una sola función, `corpus.guardar`. Publicar no pisa un documento existente (409); subir sí lo reemplaza.**
  Motivo: un solo camino para «hacer un push»; un borrador nunca debe borrar documentación que ya existe.
- **`gitlab.yaml` se escribe sin anclas `&id`.**
  Motivo: subir un documento el mismo día dejaba `&id001` y `*id001`, porque las dos fechas son el mismo objeto. El archivo se edita a mano y tiene que seguir siendo legible.
- **`corpus/big-data/prompts-logo.md` salió del corpus y quedó en `docs/identidad/`, sin commitear, a la espera de que el equipo decida.**
  Motivo: era una subida de prueba (prompts del logo de un loro): rompía dos pruebas y entraba como documento de Big Data.

## 2026-11-30

- **El repo no nombra universidad, curso, docente ni grupo. Esos datos solo van en la portada del informe, al exportar.** `curso/curso.md` pasa a `curso/cronograma.md`.
  Motivo: pedido del equipo. El proyecto se explica solo; los datos de la entrega no son parte de él.
- **Movimiento expresivo con un inventario cerrado en `diseno.md`: piezas (`entra-resorte`, `salta`, `presionable`, `latido`, `conTransicion`) y dónde va cada una.**
  Motivo: pedido del equipo, expresivo al 100 %. Un solo resorte y una sola lista evitan que cada pantalla invente su animación.
- **El cambio de pantalla anima solo el contenido (`main`); la cabecera queda quieta.**
  Motivo: la pastilla de navegación se desliza sola; si la cabecera también se fundiera, se verían dos pastillas.
- **`SinPermiso` vive en `permisos.py` y la API lo responde con un solo 403 en `main.py`.**
  Motivo: el mensaje estaba copiado en tres rutas.
- **Rutas limpias (`/preguntar`, `/subir`) con la Navigation API, en vez de `#/`.**
  Motivo: pedido del equipo. Sigue siendo una SPA: la Navigation API toma enlaces y botón atrás sin recargar, con menos código que el History API (los enlaces son `<a href>` comunes). Sin ella, los enlaces recargan y todo funciona igual.
- **Al cambiar de idioma, solo los textos que cambian aparecen enfocándose, en ola.** Se comparan los textos antes y después del cambio; sin librerías.
  Motivo: pedido del equipo, para que el idioma se mueva como el resto del sistema expresivo. Animar solo lo que cambia evita desenfocar la pantalla entera.
- **`identidad/prompts-icono.md` ya no nombra otros repos.**
  Motivo: decisión del equipo; la convención dice que otros repos no son referencia.
- **Al presionar, el botón se hunde (95 %) y vuelve con resorte; ya no cambia de radio.**
  Motivo: pedido del equipo. Pasar de redondo a cuadrado y volver se sentía raro y poco nativo, sobre todo en las píldoras. Hundirse rápido y soltar con resorte es lo que hacen iOS y Android.
- **El cambio de tema usa View Transitions: el tema nuevo se abre en círculo desde el botón. Sin librerías.**
  Motivo: pedido del equipo, para que el tema se mueva igual que el resto. Son unas líneas con la API del navegador; una librería no suma nada. `ModeWatcher` va con `synchronousModeChanges` para que la clase cambie dentro de la transición.
- **Select de shadcn en vez del `<select>` nativo; `cursor: pointer` en todo lo que se presiona.**
  Motivo: pedido del equipo. El menú nativo no sigue el sistema ni se anima; Tailwind 4 ya no pone la mano en los botones.
- **Se borraron los artifacts de direcciones y paletas y el volumen `asistente_postgres` de PostgreSQL 16.**
  Motivo: decisión del equipo. Ya no servían: queda solo el sistema elegido y el volumen `postgres19`.
- **En la interfaz va el símbolo Convergencia sin ficha, según el tema: `simbolo-claro.svg` en claro y `simbolo.svg` en oscuro. `marca.py` los copia a `frontend/public/`.**
  Motivo: sobre el fondo de la app la ficha sobra; y el contenedor `web` solo ve `frontend/`, así que el símbolo tiene que estar ahí, generado desde la misma geometría.
- **Símbolo de la marca: Convergencia, en horizontal y con la galleta de M3 Expressive.** La geometría vive en `scripts/marca.py`; los archivos se generan.
  Motivo: elección del equipo entre las pruebas con IA. Cuenta lo propio del proyecto: varios repositorios, una respuesta, solo lo que se puede leer.
- **El ícono no usa el §.**
  Motivo: pedido del equipo. Es un signo genérico, de leyes y normas, y no representa al proyecto. El ícono sale de lo propio: varios repositorios, una respuesta, solo lo que se puede leer.
- **Frontend con el sistema Grafito y rosa sobre shadcn-svelte 1.8 (bits-ui 2), `mode-watcher` y animaciones solo con CSS.**
  Motivo: tokens semánticos con los nombres de shadcn y componentes accesibles ya resueltos; el movimiento con `@starting-style`, `linear()` y View Transitions no suma librerías.
- **Solo cuatro componentes de shadcn (Button, Checkbox, Label, Skeleton); lo propio del asistente se arma con los tokens.** Reemplazada: se sumó Select.
  Motivo: lo mínimo que resuelve bien. Se agregan otros cuando una pantalla los necesite.
- **`components.json` y `utils.ts` se escribieron a mano y los componentes se agregan con `add --yes`.**
  Motivo: el `init` del CLI espera respuestas interactivas y se cuelga dentro de Docker.
- **La casilla de shadcn usa `data-[state=checked]`.**
  Motivo: bits-ui 2 marca la casilla con `data-state="checked"`; la clase generada (`data-checked`) no la pintaba.
- **Se borran las páginas de direcciones y de paletas; queda solo el sistema elegido (`identidad/sistema.html`).**
  Motivo: pedido del equipo. Con la elección hecha eran redundantes; siguen en el historial de git.
- **Lo más actual, salvo que complique: si lo moderno choca con lo simple, gana lo simple.** En `AGENTS.md` y `codigo.md`.
  Motivo: pedido del equipo.
- **Stack al día: Python 3.14 con uv, PostgreSQL 19 con pgvector 0.8.7 y Node 26 LTS.** Reemplaza Python 3.12 con pip, PostgreSQL 16 y Node 24.
  Motivo: pedido del equipo: lo más moderno. Python 3.14 y no 3.15 porque `tokenizers` aún no publica paquetes para 3.15. uv fija versiones exactas en `uv.lock`. Node 26 ya no trae corepack: pnpm se instala con npm.
- **El volumen de la base cambió a `postgres19`; el de la versión 16 no se borró.** Reemplazada: ya se borró.
  Motivo: un cambio de versión mayor de PostgreSQL pide una base nueva, y borrar un volumen pide confirmación.
- **Paleta elegida: Grafito y rosa eléctrico, pulida con las tendencias de 2026.**
  Motivo: elección del equipo, entre seis paletas basadas en las señales de color de 2026.
- **Dirección visual: Expresiva (Material 3 Expressive), con animación.** Forma, letra (Bricolage Grotesque y Figtree) y esquinas de la propuesta; la paleta se eligió aparte entre seis.
  Motivo: elección del equipo. La paleta de la propuesta (coral sobre menta) no convenció.
- **Movimiento: resorte corto en lo que entra, respuesta en streaming, fuentes que saltan una tras otra y botón que cambia de forma al presionarlo. Todo se apaga con «reducir movimiento».** Reemplazada en parte: el botón ya no cambia de forma, se hunde.
  Motivo: M3 Expressive se define también por su movimiento; Google reporta que ayuda a encontrar los elementos clave.
- **Rediseño de la interfaz con el método de direcciones de diseño. Brief en `identidad/brief.md`.**
  Motivo: pedido del equipo: más moderna, en tendencia y sin aspecto genérico de IA, con tokens semánticos. Se permite shadcn-svelte.
- **El modo oscuro entra al alcance.** Reemplaza «modo oscuro» en la lista de lo que no se construye.
  Motivo: decisión del equipo. Con tokens semánticos cuesta poco.
- **Computador primero; el celular es secundario.**
  Motivo: el piloto se usa en oficina y la demo se proyecta desde una laptop.
- **El sistema de diseño se entrega como página HTML y PDF en `docs/identidad/`.**
  Motivo: el PDF sirve como evidencia de diseño en el informe del E6 y en la defensa.
- **Interfaz: IBM Plex Sans y Mono, un solo acento verde petróleo y fuentes con aspecto de referencia de repositorio.** Reemplazada por el sistema Grafito y rosa.
  Motivo: lo que distingue al asistente es que cita de dónde sale cada dato; la monoespaciada marca lo que viene de los repositorios.
- **Filtros por tipo de documento, no por tema.**
  Motivo: así lo muestra el wireframe del E4 (figura 5), que manda sobre la especificación.
- **La abstención no lleva la etiqueta de IA.**
  Motivo: el texto no lo escribe el LLM; la etiqueta sería falsa.
- **El LLM menciona fecha y autores en una sola frase al final.**
  Motivo: los listaba en viñetas y duplicaba la tarjeta de la fuente. La regla 4 se sigue cumpliendo con menos tokens.
- **`scripts/captura.mjs` propio, con Chrome sin ventana y el protocolo de DevTools, sin dependencias.**
  Motivo: el informe pide capturas de cada pantalla y hay que revisar el diseño sin depender de una extensión del navegador.
- **LLM: `qwen/qwen3.8-27b` en Groq, en lugar de `qwen/qwen3-32b`.**
  Motivo: `qwen/qwen3-32b` ya no está en Groq. Es la misma familia Qwen, así que se mantiene la justificación de D2.
- **Una respuesta sin ninguna cita válida se trata como abstención.**
  Motivo: sin cita no hay respaldo (RNF1). Es más estricto que solo quitar las citas inválidas.
- **Umbrales iniciales: evidencia 0,55 y aviso de acceso restringido 0,60.** Ver `piloto/consulta.md`.
  Motivo: separan las 12 preguntas medidas. La corrida de calibración los confirma o los cambia.
- **Login simulado con token firmado (HMAC del usuario), sin sesiones en la base.**
  Motivo: no se guarda ningún token (E4, 3.9), sobrevive a la recarga de la API y se valida en cada petición junto con el usuario en GitLab.
- **BGE-M3 se carga al arrancar la API.**
  Motivo: la primera pregunta tardaba 3,6 s más.
- **Secretos con reglas explícitas, sin medir entropía.**
  Motivo: la entropía marca como secreto los IDs de YARN y los hashes. Las 5 reglas cubren los casos del diseño y los sembrados.
- **El encabezado YAML lo lee una función propia, sin `python-frontmatter`.**
  Motivo: hace falta la línea donde empieza el cuerpo para ubicar cada hallazgo. Son 10 líneas y una dependencia menos.
- **Un documento archivado o reemplazado se guarda con su estado y sin fragmentos.**
  Motivo: no puede recuperarse (RF11), pero el panel sabe que existe y por qué se excluyó.
- **Las pruebas usan la base `asistente_test`, recreada en cada corrida, y embeddings falsos.**
  Motivo: no tocan los datos de desarrollo y corren en segundos. La calidad real de la búsqueda la mide la evaluación con BGE-M3.
- **GitLab simulado con archivos; GitLab CE real en Docker queda como opción si sobra tiempo en la semana 7.**
  Motivo: decisión del equipo. GitLab CE pide unos 4 GB de RAM, tarda en arrancar y suma 2 o 3 días. `ProveedorPermisos` permite agregarlo después sin reescribir.
- **El historial de cada documento (autor original, último editor y fechas) se simula en `corpus/gitlab.yaml`, no en el encabezado del markdown.**
  Motivo: en producción esos datos salen de Git, no del documento. Así los documentos "antiguos" sin encabezado también tienen historial (RF3), y el `git log` de este repo no se confunde con el de GitLab.
- **Sin webhook de GitLab, ni real ni simulado.**
  Motivo: decisión del equipo. Subir un markdown y `reindexar` ya demuestran RF1; es una pieza menos que explicar.
- **Los usuarios de prueba son los integrantes del grupo, con un rol asignado en orden alfabético.** Los autores de los documentos del corpus siguen siendo ficticios.
  Motivo: pedido del equipo. En la demo cada integrante se reconoce en su rol.
- **Cada archivo tiene una función: si otro lo cubre, se borra.** El stack vive solo en `stack.md`, los comandos solo en `docker.md`, y la guía de pantallas de los mockups va dentro de `piloto/mockups.md`.
  Motivo: pedido del equipo. Una sola fuente para cada cosa.
- **`AGENTS.md` es la guía única para Claude Code y Codex. No hay `CLAUDE.md`.**
  Motivo: pedido del equipo. Las dos herramientas leen `AGENTS.md`; una sola fuente, sin copias.
- **La documentación se separa en archivos chicos por tema: `curso/`, `diseno/`, `piloto/`, `convenciones/`, `plan/`, `registro/` y `guias/`.**
  Motivo: pedido del equipo. Un documento, una responsabilidad; cada tarea lee solo lo que necesita.
- **El alcance es [alcance.md](../piloto/alcance.md): minimalista pero robusto, 12 funciones, 2 semanas.**
  Motivo: pedido del equipo. Lo que no está ahí no se construye.
- **Todo corre en Docker: `db` (PostgreSQL 16 + pgvector) y `api` (FastAPI); luego `web` (Svelte).** Las versiones cambiaron: ver «Stack al día».
  Motivo: nadie instala Python ni PostgreSQL. Mismo resultado en Windows, macOS y Linux, y en la laptop de la demo.
- **La imagen de la API lleva solo dependencias; el código llega montado desde el repo.**
  Motivo: la API recarga al guardar sin reconstruir la imagen. El corpus y los resultados se escriben en el repo.
- **PyTorch solo CPU.**
  Motivo: la versión con CUDA pesa varios GB y la laptop no tiene GPU dedicada.
- **Módulos, funciones, tablas y rutas en español, con el vocabulario del E4.**
  Motivo: la API (3.8) y el modelo de datos (3.9) del E4 ya están en español. El informe cita tablas y rutas tal cual.
- **SQL directo con psycopg y un solo `schema.sql`, sin ORM ni migraciones.** El esquema se aplica al arrancar la API. Si cambia una tabla que ya existe: `docker compose down -v` y reindexar.
  Motivo: piloto de 2 semanas y datos reproducibles. Una herramienta menos que explicar.
- **Sin tabla de etiquetas: `tipo` y `tema` son columnas del documento.**
  Motivo: cada documento tiene un tipo y un tema. El etiquetado automático quedó fuera del alcance.
- **Un vacío de conocimiento no tiene tabla: se calcula agrupando las respuestas sin evidencia por pregunta normalizada. El borrador sí tiene tabla.**
  Motivo: una tabla menos y una sola fuente para "preguntas sin evidencia" (IO8).
- **GitLab simulado = carpeta `corpus/`: una subcarpeta por repositorio y `corpus/gitlab.yaml` con proyectos y usuarios.**
  Motivo: GitLab es la fuente de verdad del contenido y de los permisos (E4, 3.9). Agregar un proyecto es una carpeta y una entrada (RNF8).
- **PostgreSQL publicado en el puerto 5433.**
  Motivo: 5432 suele estar ocupado por otra instalación. Solo hace falta para ver las tablas; la API usa la red interna.
