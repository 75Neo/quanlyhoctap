deps:
  pnpm install
  uv sync --all-packages

check-python:
  uv run ruff check
  uv run ty check

fix-python:
  uv run ruff check --fix

format-python:
  uv run ruff format