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
- Próximo paso: ingesta e indexación (tarea 2): corte por encabezados, idioma, secretos, BGE-M3, upsert por hash y `reindexar`.
