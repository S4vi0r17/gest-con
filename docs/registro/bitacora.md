# Bitácora

Una línea por avance. Lo más nuevo arriba.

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
- Próximo paso: recuperación híbrida, generación con Groq, guardarraíl y `POST /api/consultas` (tarea 3). Hace falta `LLM_API_KEY` en `.env`.
