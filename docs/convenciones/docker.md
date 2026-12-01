# Docker

Todo corre en contenedores: nadie instala Python, PostgreSQL ni Node.
La imagen de la API lleva solo dependencias. El código se monta desde el repo: al guardar, la API recarga sin reconstruir.

| Servicio | Qué es | Puerto en la máquina |
|---|---|---|
| `db` | PostgreSQL 19 + pgvector 0.8.7 | `5433` (`gc` / `gc` / `asistente`) |
| `api` | FastAPI. Aplica `schema.sql` al arrancar | `8000` (Swagger en `/docs`) |
| `web` | Svelte con Vite. Recarga al guardar | `5173`: la app |

## Comandos

| Comando | Qué hace |
|---|---|
| `cp .env.example .env` | Una vez por clon. Poner `LLM_API_KEY` |
| `docker compose up -d` | Levanta todo |
| `docker compose up -d` tras cambiar el `.env` | Recrea la API con las variables nuevas. `restart` no relee el `.env` |
| `docker compose logs -f api` | Registros de la API |
| `docker compose exec api python -m app.cli <comando>` | `init-db`, `reindexar` |
| `docker compose exec api pytest` | Pruebas |
| `scripts/verificar.sh` | Formato, lint y pruebas. Debe terminar en `Todo en orden.` |
| `docker compose build api` | Reconstruye la imagen tras cambiar `pyproject.toml`, `uv.lock` o el `Dockerfile` |
| `cd backend && uv add <paquete>` | Agrega una dependencia del backend y actualiza `uv.lock` (requiere uv en la máquina) |
| `docker compose exec web pnpm add <paquete>` | Agrega una dependencia al frontend y actualiza `pnpm-lock.yaml` |
| `docker compose exec web pnpm dlx shadcn-svelte@1.8.2 add <componente> --yes` | Agrega un componente de shadcn-svelte a `src/lib/components/ui/` |
| `docker compose down -v` | Borra la base. Se usa si cambia una tabla existente; luego se reindexa |

## Notas

- El modelo de embeddings se descarga una vez a `.cache/` (≈ 4,3 GB, ignorado por git).
- `node_modules` del frontend vive en un volumen de Docker, no en la carpeta del repo.
- La API y `web` corren con el usuario `1000:1000`: en Linux, lo que escribe en el repo no queda a nombre de root. En Windows y macOS no importa.
- Sin migraciones: `schema.sql` usa `IF NOT EXISTS`. Una columna nueva en una tabla existente pide `down -v`.
- La base vive en el volumen `postgres19`. El volumen `postgres` de la versión 16 quedó sin uso: se borra con `docker volume rm asistente_postgres`.
