deps:
  pnpm install
  uv sync --all-packages

docker-up:
  docker compose --env-file .env up -d

docker-down:
  docker compose down -v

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
