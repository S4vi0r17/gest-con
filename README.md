# Asistente de conocimiento para IT Delivery

Prototipo RAG del Entregable 6 de Gestión del Conocimiento (UNMSM, FISI, Grupo 01).
Responde preguntas en español o inglés sobre documentación markdown, con citas a las fuentes y respetando los permisos de cada usuario.
Datos 100 % ficticios.

## Primera vez

Requiere Docker (Docker Desktop en Windows y macOS) y git. Nada más.

```sh
cp .env.example .env     # poner LLM_API_KEY: clave gratuita de console.groq.com
docker compose up -d     # base de datos y API; la primera vez construye la imagen
```

La primera vez tarda: la imagen descarga PyTorch y el primer uso descarga BGE-M3 (≈ 2,3 GB) a `.cache/`.

## Comandos

| Comando                                       | Qué hace                                               |
| --------------------------------------------- | ------------------------------------------------------ |
| `docker compose up -d`                        | Levanta todo. La API aplica el esquema al arrancar     |
| `docker compose logs -f api`                  | Registros de la API                                    |
| `docker compose exec api python -m app.cli`   | Comandos de administración                             |
| `docker compose exec api pytest`              | Pruebas                                                |
| `scripts/verificar.sh`                        | Formato, lint y pruebas. Debe terminar en `Todo en orden.` |
| `docker compose down`                         | Detiene todo. Con `-v` borra también la base           |

| Dirección                    | Qué es                                  |
| ---------------------------- | --------------------------------------- |
| `localhost:8000/docs`        | API con Swagger                         |
| `localhost:5433`             | PostgreSQL (usuario, clave y base: `gc`, `gc`, `asistente`) |

## Más

- [AGENTS.md](AGENTS.md): cómo se trabaja en el repo, para personas y agentes de IA.
- [Documentación](docs/README.md): curso, diseño, especificación del piloto, plan y registro.
