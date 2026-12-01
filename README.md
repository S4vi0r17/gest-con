# Asistente de conocimiento para IT Delivery

Prototipo RAG del Entregable 6 de Gestión del Conocimiento (UNMSM, FISI, Grupo 01).
Responde preguntas en español o inglés sobre documentación markdown, con citas a las fuentes y respetando los permisos de cada usuario.
Datos 100 % ficticios.

## Levantar el entorno

Requiere Docker (Docker Desktop en Windows y macOS) y git.

```sh
git clone <repo> && cd gest-con
cp .env.example .env     # poner LLM_API_KEY: clave gratuita de console.groq.com
docker compose up -d
```

- La app: `localhost:5173`.
- API con Swagger: `localhost:8000/docs`.
- PostgreSQL: `localhost:5433` (`gc` / `gc` / `asistente`).
- La primera vez tarda: la imagen descarga PyTorch y el primer uso descarga BGE-M3 a `.cache/` (≈ 4,3 GB).
- Comandos del día a día en [docker.md](docs/convenciones/docker.md).

En Windows, activar el modo de desarrollador y clonar con enlaces simbólicos; si no, Claude Code no ve las skills:

```sh
git clone -c core.symlinks=true <repo>
```

## Más

- [AGENTS.md](AGENTS.md): cómo se trabaja en el repo, para personas y agentes de IA.
- [Documentación](docs/README.md): curso, diseño, especificación del piloto, plan y registro.
