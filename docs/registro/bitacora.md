# Bitácora

Una línea por avance. Lo más nuevo arriba.

## Para retomar

Estado al cierre del 2026-11-30. Una sesión nueva empieza aquí y en [tareas](../plan/tareas.md).

- **Funciona de punta a punta:** `docker compose up -d` levanta `db` (PostgreSQL 19 + pgvector), `api` (FastAPI, Python 3.14) y `web` (Svelte en `localhost:5173`). Login simulado, preguntar con streaming y citas, permisos con aviso de acceso restringido, abstención, secretos enmascarados, valorar, reportar y subir markdown. 62 pruebas; `scripts/verificar.sh` en orden.
- **Hecho:** tareas 1 a 4 y el rediseño completo (sistema Grafito y rosa, marca Convergencia, tema claro y oscuro, animaciones).
- **Siguiente:** tarea 6: panel del administrador, CU3, CU4 y ciclo SECI. La API ya tiene las tablas (`borrador`, `reporte_obsoleto`, `hallazgo_secreto`, `ejecucion_indexacion`); faltan las rutas `admin`, `vacios`, `borradores` y `proyectos/{id}/ruta-lectura`, y sus pantallas. Usar la skill `nueva-funcion`.
- **Después:** tarea 7 (pruebas piloto con `evaluar.py`; preguntas redactadas o revisadas por el equipo) y tarea 8 (informe .docx y demo). Los mockups los hace el equipo en Excalidraw.
- **Antes de usar Groq:** clave en `LLM_API_KEY` del `.env`. Modelo `qwen/qwen3.8-27b`; 8000 tokens por minuto, unas 3 consultas por minuto.
- **Tropiezos conocidos:** `docker compose restart` no relee el `.env` (usar `up -d`); Node 26 no trae corepack; el `init` de shadcn-svelte se cuelga en Docker (usar `add --yes`); una tabla cambiada pide `docker compose down -v` y reindexar; las capturas se sacan con `scripts/captura.mjs`.
- **Pendiente del equipo:** [preguntas abiertas](preguntas-abiertas.md).

## 2026-11-30

- Alcance acordado en [alcance.md](../piloto/alcance.md).
- Base del repo: `compose.yaml` con `db` y `api`, `Dockerfile` de la API, `.env.example`, `schema.sql` (14 tablas), `GET /api/salud` con su prueba y `scripts/verificar.sh`. Verificado: `docker compose up -d` levanta todo y `verificar.sh` termina en `Todo en orden.`.
- `AGENTS.md` como guía única y documentación separada por temas en `docs/`. Convenciones en `docs/convenciones/`. Skills en `.agents/skills/`.
- Entregables 4 y 5 en `docs/fuentes/` como `entregable-4.docx` y `entregable-5.pdf`.
- Usuarios de prueba: los integrantes del grupo. Repeticiones quitadas entre `alcance.md` y `stack.md`, y entre el README y `docker.md`. README: solo levantar el entorno, con la nota de Windows.
- Sin webhook: decisión del equipo. GitLab simulado ahora; GitLab CE real queda opcional para la semana 7.
- Corpus: 21 documentos en 4 proyectos, `corpus/gitlab.yaml` con proyectos, usuarios, permisos e historial, y los 9 casos sembrados ubicados en `docs/piloto/corpus.md`. `test_corpus.py` comprueba su coherencia.
- Indexación (tarea 2): `secretos.py`, `indexacion.py`, `embeddings.py`, `gitlab_simulado.py` y `reindexar`. 34 pruebas en una base aparte, `asistente_test`.
  - Corrida real con BGE-M3: 21 documentos, 96 fragmentos (63 ES, 33 EN), 1 excluido, 4 hallazgos y 32 términos de glosario. 2 min 23 s con la descarga del modelo; una segunda corrida tarda 4,5 s y no reprocesa nada.
  - Prueba rápida entre idiomas: «Which port do Kafka clients use?» trae primero `kafka-configuracion.md` (ES); «¿Cómo creo una máquina virtual?» trae `aprovisionamiento-vm.md` (EN).
  - El modelo ocupa 4,3 GB: la librería baja el `.bin` y el `.safetensors`.
- Consulta de punta a punta (tarea 3): `permisos.py`, `recuperacion.py`, `llm.py`, `generacion.py`, `guardarrail.py`, `consulta.py`, `auditoria.py`, login simulado y `POST /api/consultas`. 51 pruebas.
  - `qwen/qwen3-32b` ya no existe en Groq: se usa `qwen/qwen3.8-27b`. Límites: 1000 solicitudes por día y 8000 tokens por minuto.
  - Con Groq real: respuesta en ES con cita y metadatos; la misma pregunta en EN responde desde el documento en ES y menciona el documento contradictorio con su fecha; `maldana` recibe el aviso de «Nube privada» sin contenido; el SLA se abstiene; no obedece la inyección; no entrega la clave AWS. Latencia total entre 0,7 y 1,3 s.
  - `docker compose restart` no relee el `.env`: hay que usar `docker compose up -d`. Anotado en `docker.md`.
- Frontend (tarea 4): Svelte 5 en el servicio `web` de Docker. Login simulado, preguntar con streaming y filtros, fuentes con citas clicables, aviso de acceso restringido, abstención, estrellas, reportar desactualizado y subir markdown. ES/EN.
  - Backend para la interfaz: `POST /api/consultas/stream` (SSE), filtros por proyectos, tipos e idiomas, valoración, reporte, subida de markdown, usuarios de prueba y proyectos. 62 pruebas.
  - Revisado con capturas: login, preguntar con una respuesta real de Groq (1,5 s), celular con aviso y abstención, y subir.
  - `verificar.sh` suma `svelte-check` y el build del frontend.
- Rediseño visual, con el método de direcciones de diseño (en curso):
  - Brief aprobado por el equipo: `identidad/brief.md`. Modo oscuro dentro del alcance; computador primero; página y PDF.
  - Investigación de tendencias de 2026 con fuentes: `identidad/investigacion.md`.
  - Diez direcciones sobre la pantalla Preguntar (página retirada al elegir; queda en el historial de git). Recomendación: Margen, con la calma de Calma y el fondo oscuro de Nocturno.
  - El equipo eligió Expresiva, con animación. La paleta no convenció: seis alternativas (página retirada al elegir; queda en el historial de git).
  - Paletas rehechas con las señales de color de 2026 (Transformative Teal, Cloud Dancer, monocromo con un acento, neón en microdosis). El equipo eligió Grafito y rosa eléctrico.
  - Sistema Grafito y rosa en `identidad/sistema.html`, publicado como artifact: celular con tres pantallas, web, letra (Bricolage Grotesque, Figtree, Geist Mono), color en tres capas con contraste medido, forma, movimiento con resortes `linear()`, respaldos y CSS para Tailwind 4 y shadcn-svelte.
  - Stack modernizado: Python 3.14 con uv, PostgreSQL 19 con pgvector 0.8.7, Node 26 LTS. Todo verificado.
  - Páginas de direcciones y paletas borradas: queda solo el sistema elegido.
  - Frontend pasado al sistema: shadcn-svelte (Button, Checkbox, Label, Skeleton), tokens de `app.css`, tema claro, oscuro y del sistema, Bricolage Grotesque, Figtree y Geist Mono, y animaciones con `@starting-style`, `linear()` y View Transitions. Tokens comparados con la página del sistema: 23 de 23 primitivos y todos los semánticos iguales.
  - PDF del sistema en `identidad/sistema.pdf`: 8 hojas, en oscuro con copias de celular y web en claro, revisadas en hoja de contactos. `captura.mjs` ahora también saca PDF.
  - Capturas revisadas: computador en claro con respuesta real, computador en oscuro con aviso y abstención, celular con el login y con un error al subir en oscuro. Corregidos: casilla sin relleno, cabecera del celular y fondo del login.
- Marca: símbolo Convergencia (dos repositorios que se unen en una galleta rosa de M3 Expressive; la píldora ámbar que no llega es el proyecto sin acceso). Imagen de la IA rehecha exacta en `scripts/marca.py` (difiere en 0,09 % de los píxeles), que genera símbolo, ícono, logos, web (favicon, manifest, maskable, og) y celular (iOS 26, Android adaptativo, Play, splash). Detalle en `identidad/marca.md`; `index.html` enlaza los íconos y el sitio los sirve.
  - Falta: `Marca.svelte` todavía muestra el §. Cambiarlo por `simbolo-tinta.svg` o la ficha, y la fila «Marca §» de `convenciones/diseno.md`.
  - Falta: correr `uv run scripts/marca.py` sin `FUENTE` después de `pnpm install` en `frontend/`. Esta vez la letra salió de otra copia del mismo paquete (5.3.0).
  - Próximo paso: la cabecera con el símbolo nuevo y capturas en los dos temas.
- Marca Convergencia (hecha en otra sesión): `identidad/marca.md`, archivos en `identidad/marca/`, íconos web en `frontend/public/` y `scripts/marca.py`.
  - La cabecera y el login usan el símbolo según el tema (`simbolo-claro.svg` y `simbolo.svg`, que ahora también genera `marca.py`). En el login, grande con el nombre; sin repetirlo en la cabecera.
  - La página del sistema y su PDF muestran el símbolo en vez del §. `forma-firma` se quitó: quedó sin uso.
- Rediseño terminado.
- Pulido de la interacción, pedido del equipo:
  - El botón ya no cambia de radio al presionarlo: se hunde a 95 % y vuelve con resorte.
  - Mano (`cursor: pointer`) en todo lo que se presiona.
  - Select de shadcn ajustado al sistema en «Subir documento» (campo de 48 px, menú que entra con resorte, flecha que gira).
  - Cambio de tema con View Transitions: el tema nuevo se abre en círculo desde el botón.
  - Revisado con capturas: el menú abierto en claro y en oscuro, y el cambio de tema a mitad de camino. Página del sistema y PDF al día.
  - Borrados los artifacts de direcciones y paletas y el volumen `asistente_postgres`.
- Rutas limpias `/preguntar` y `/subir` con la Navigation API. Probado: entrar directo a `/subir`, ir con el menú y volver con atrás, sin recarga.
- Cambio de idioma expresivo: los textos que cambian se enfocan en ola. Revisado con capturas a mitad y al final, en claro y oscuro.
- `prompts-icono.md` ya no nombra otros repos.
