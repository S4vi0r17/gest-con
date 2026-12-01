# Tareas

Orden de trabajo y estado. Plan de unas 2 semanas.
Cada bloque termina funcionando y probado antes de pasar al siguiente: siempre hay algo demostrable.

## Semana 1: núcleo sólido

1. Días 1-2: base del repo y datos de prueba.
   - [x] Repositorio, `compose.yaml` (db y api), `.env.example`, esquema SQL, README, convenciones, skills y `verificar.sh`.
   - [x] Corpus ficticio + glosario + `corpus/gitlab.yaml` (proyectos, usuarios y permisos).
2. [x] Días 2-3: ingesta e indexación (corte, idioma, secretos, BGE-M3, upsert por hash) + comando `reindexar` idempotente + tests.
3. [x] Días 3-4: recuperación híbrida con filtro de permisos + RRF + glosario + detección de proyectos restringidos + generación con Groq (7 reglas, citas [F#]) + guardarraíl + auditoría. `POST /api/consultas` funcionando de punta a punta.
4. [x] Días 4-5: frontend Svelte: login simulado, chat con streaming, fuentes, aviso, valorar y reportar, subir markdown.
5. [ ] En paralelo (equipo): mockups en Excalidraw con [mockups](../piloto/mockups.md). Deben seguir el sistema Grafito y rosa.

## Rediseño (agregado el 2026-11-30)

- [x] Identidad visual con el método de direcciones: brief, investigación, dirección Expresiva y paleta Grafito y rosa ([sistema](../identidad/sistema.html) y su PDF).
- [x] Stack al día: Python 3.14 con uv, PostgreSQL 19 con pgvector 0.8.7, Node 26.
- [x] Frontend con shadcn-svelte, tokens semánticos, tema claro y oscuro, y animaciones con CSS.
- [x] Movimiento expresivo en toda la interfaz, rutas limpias y revisión completa del repo contra las convenciones.

## Semana 2: extras, pruebas y documentación

6. [ ] Días 6-7: panel del administrador (indexación, secretos, reportes, métricas, vacíos) + CU3/CU4 + ciclo SECI (borrador → editar → publicar). **Siguiente tarea.** Especificación: [api](../piloto/api.md), [interfaz](../piloto/interfaz.md), [ciclo SECI](../piloto/ciclo-seci.md) y [consulta](../piloto/consulta.md) (modos especiales). Pantallas con el sistema Grafito y rosa ([diseño](../convenciones/diseno.md)).
7. [ ] Día 8: `pytest` completo (funcionales, seguridad, integración) + conjunto de evaluación + `evaluar.py` + corrida de calibración y corrida final + gráficos.
8. [ ] Días 9-10: informe .docx del E6 con evidencias reales; pulido visual; README final; ensayo de la demo con el [guion](../guias/demo.md).
   - [x] Marca: símbolo, íconos para web y celular, logos y vista previa ([marca](../identidad/marca.md)).
   - [x] Cambiar el § de la cabecera (`Marca.svelte`) por el símbolo nuevo y actualizar [diseño](../convenciones/diseno.md). `forma-firma` se quitó: quedó sin uso.

## Deuda conocida

Mejoras encontradas en la revisión del 2026-11-30. Ninguna rompe nada; se hacen cuando se toque el archivo.

- [ ] Los permisos se leen de `gitlab.yaml` varias veces por consulta (`usuario_actual`, `validar_filtros`, `flujo`): leer una vez y pasar `autorizados`.
- [ ] Un solo nombre para el streaming: hoy conviven `flujo` (código) y `stream` (ruta).
- [ ] `config.py` mezcla prefijos (`embed_*`, `top_k_*`, `db_url`) con nombres en español (`umbral_*`, `sesion_secreto`).
- [ ] Columnas que nada escribe todavía (`documento.rama`, `commit_sha`, `consulta.modo`, `hallazgo_secreto.notificado`): decir en [base de datos](../piloto/base-de-datos.md) que se guardan por el diseño del E4.
- [ ] La lista de tipos de documento está en `rutas/consultas.py`, `schema.sql` y `test_corpus.py`.
- [ ] «Minimalista pero robusto» se repite en `AGENTS.md`, `alcance.md` y `codigo.md`; puertos y tamaño del modelo, en el README y en `docker.md`.

## Si el tiempo aprieta

Se recorta en este orden, de lo primero a lo último:

1. CU4 ruta de lectura.
2. CU3 estado de proyecto.
3. Streaming (queda la respuesta completa).
4. Métricas del panel.

**Nunca se recortan:** el núcleo RAG, los permisos, los secretos, el ciclo SECI y las pruebas piloto.

## Criterio de listo

Desde una máquina limpia, siguiendo el README, se levanta todo y se pueden hacer en vivo los pasos del [guion de la demo](../guias/demo.md).
