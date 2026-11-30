#!/usr/bin/env bash
# Formato, lint y pruebas dentro del contenedor de la API. Requiere `docker compose up -d`.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

fallo=0

# paso <nombre> <comando...>
paso() {
  local nombre=$1 salida
  shift
  if salida=$(docker compose exec -T api "$@" 2>&1); then
    printf '  ✓ %s\n' "$nombre"
  else
    printf '  ✗ %s\n' "$nombre" >&2
    printf '%s\n' "$salida" >&2
    fallo=1
  fi
}

echo "Backend"
paso "Formato" ruff format --check .
paso "Lint" ruff check .
paso "Pruebas" pytest -q

if [ "$fallo" -eq 0 ]; then
  echo "Todo en orden."
else
  echo "Hay errores." >&2
  exit 1
fi
