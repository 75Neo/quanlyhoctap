# Repository guidance

- For backend work, read `backend/AGENTS.md`; for frontend work, read `frontend/AGENTS.md`.
- Two workspaces: uv owns `backend/`; pnpm owns `frontend/`. Run `just setup` to create the `.env` files, then `just bootstrap` to install both workspaces, start the database, migrate, and seed the admin.
- Root `.env` configures Compose. PostgreSQL 18 and password-protected Redis 8 are provided by Compose; the override exposes ports 5432 and 6379.
- For domain/use-case alignment, use `docs/er-diagram.mmd` and `docs/usecase-diagram.mmd`. Edit Mermaid only unless asked otherwise; leave PNG/Draw.io files unchanged and keep Mermaid free of `%%` comments.
- Backend tests live in `backend/tests` and are configured in `backend/pyproject.toml`; run `uv run pytest` from `backend/`. Add frontend tests only when explicitly requested; otherwise use focused lint, type, build, and import checks.
