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
  for module in auth curriculum academic_calendar course room course_class schedule registration enrollment attendance grading; do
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
