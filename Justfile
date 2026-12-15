deps:
  pnpm install
  uv sync --all-packages

setup:
  cp -n .env.example .env
  cp -n backend/.env.example backend/.env
  cp -n frontend/.env.example frontend/.env
  @echo "Env files ready. Next: just bootstrap"

docker-up:
  docker compose --env-file .env up -d --wait

docker-down:
  docker compose down -v

migrate:
  #!/usr/bin/env bash
  set -euo pipefail
  cd backend
  # Order matters: later modules reference tables created by earlier ones.
  modules=(auth academic course_class enrollment grading notification)
  for section in $(grep -oP '^\[module_\K[^]]+' alembic.ini); do
    if [[ " ${modules[*]} " != *" ${section} "* ]]; then
      echo "alembic.ini configures '${section}' but this recipe does not migrate it" >&2
      exit 1
    fi
  done
  for module in "${modules[@]}"; do
    if ! compgen -G "app/modules/${module}/infrastructure/migrations/versions/*.py" >/dev/null; then
      echo "Missing migration revision for ${module}" >&2
      exit 1
    fi
    echo "Migrating ${module}..."
    uv run alembic --name "module_${module}" upgrade head
  done

seed:
  cd backend && uv run --package backend python -m scripts.seed_admin

seed-data:
  cd backend && uv run --package backend python -m scripts.seed_data --yes

bootstrap: setup deps
  just docker-up
  just migrate
  just seed

dev-backend:
  cd backend && uv run uvicorn app.main:app --reload --port 8000

dev-frontend:
  pnpm --filter frontend dev --port 5173 --strictPort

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

format-frontend:
  pnpm --filter frontend format