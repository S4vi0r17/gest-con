# Bitácora

Una línea por avance. Lo más nuevo arriba.

## 2026-11-30

- Alcance acordado en [alcance.md](../piloto/alcance.md).
- Base del repo: `compose.yaml` con `db` y `api`, `Dockerfile` de la API, `.env.example`, `schema.sql` (14 tablas), `GET /api/salud` con su prueba y `scripts/verificar.sh`. Verificado: `docker compose up -d` levanta todo y `verificar.sh` termina en `Todo en orden.`.
- `AGENTS.md` como guía única y documentación separada por temas en `docs/`. Convenciones en `docs/convenciones/`. Skills en `.agents/skills/`.
- Próximo paso: corpus ficticio, glosario y `corpus/gitlab.yaml` (tarea 1, día 2).
