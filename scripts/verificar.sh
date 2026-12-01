#!/usr/bin/env bash
# Formato, lint, pruebas y build dentro de los contenedores. Requiere `docker compose up -d`.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

fallo=0

# paso <nombre> <servicio> <comando...>
paso() {
  local nombre=$1 servicio=$2 salida
  shift 2
  if salida=$(docker compose exec -T "$servicio" "$@" 2>&1); then
    printf '  ✓ %s\n' "$nombre"
  else
    printf '  ✗ %s\n' "$nombre" >&2
    printf '%s\n' "$salida" >&2
    fallo=1
  fi
}

echo "Backend"
paso "Formato" api ruff format --check .
paso "Lint" api ruff check .
paso "Pruebas" api pytest -q

echo "Frontend"
paso "Tipos y Svelte" web pnpm check
paso "Build" web pnpm build

if [ "$fallo" -eq 0 ]; then
  echo "Todo en orden."
else
  echo "Hay errores." >&2
  exit 1
fi
