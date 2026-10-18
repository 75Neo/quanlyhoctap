deps:
  pnpm install
  uv sync --all-packages

docker-up:
  docker compose --env-file .env up -d

docker-down:
  docker compose down -v

migrate:
  #!/usr/bin/env bash
  set -euo pipefail
  cd backend
  for module in auth academic room course_class schedule registration enrollment attendance grading; do
    if ! compgen -G "app/modules/${module}/infrastructure/migrations/versions/*.py" >/dev/null; then
      echo "Missing migration revision for ${module}" >&2
      exit 1
    fi
    echo "Migrating ${module}..."
    uv run alembic --name "module_${module}" upgrade head
  done

generate-api-types:
  pnpm --filter frontend generate:api-types

check-python:
  uv run ruff check
  uv run ty check

fix-python:
  uv run ruff check --fix

format-python:
  uv run ruff format

clean-pycache:
  find backend -type d -name __pycache__ -prune -exec rm -rf -- {} +
