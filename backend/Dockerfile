# Solo dependencias: el código llega montado desde el repo
FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /bin/uv

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH=/opt/venv/bin:$PATH

WORKDIR /opt/proyecto
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-cache

EXPOSE 8000
