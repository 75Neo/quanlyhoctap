# Repository guidance

## Project

Learning management system ("Hệ thống quản lý học tập") for a university: accounts and profiles, academic calendar, courses and curriculums, course classes with schedules, rooms and attendance, course registration, grading with Excel import, in-app notifications and a student portal. The UI is in Vietnamese; code, identifiers and agent docs are in English. Read `backend/AGENTS.md` for backend work and `frontend/AGENTS.md` for frontend work.

## Technology

- Backend (`backend/`, managed by uv): Python 3.14 (manifests allow >= 3.13), FastAPI, SQLModel/SQLAlchemy on PostgreSQL 18 via psycopg, Alembic (one environment per module), Redis 8 for sessions and short-lived state, Argon2 password hashing, `returns` for `Result` values, pydantic-settings, fastexcel for workbook import, pytest. Ruff and ty check the code.
- Frontend (`frontend/`, managed by pnpm): Vue 3 + TypeScript, Vite, Vue Router 5 file-based routing, Pinia and Pinia Colada, VueUse, Vuetify 4 components styled with Tailwind CSS 4, Lucide icons, Valibot validation, `openapi-fetch` with types generated from the backend OpenAPI schema. Oxlint and Oxfmt lint and format; `vue-tsc` type-checks.
- Tooling: `mise.toml` pins Node 24, pnpm 12, Python 3.14 and uv; `Justfile` holds the shared recipes (`setup`, `bootstrap`, `dev-backend`, `dev-frontend`, `migrate`, `seed`, checks); Docker Compose runs PostgreSQL and password-protected Redis.

## Layout

- `backend/app/` application code: `core/` (settings, database, Redis, session tokens), `shared/` (shared kernel), `modules/<module>/` (bounded contexts), `container.py` and `main.py` (composition root). `backend/tests/` holds the pytest suites; `backend/scripts/seed_admin.py` creates the first administrator.
- `frontend/app/` the Vue application; `frontend/shared/types/` framework-free types including the generated `api.d.ts`.
- `docs/` Mermaid diagrams (`er-diagram.mmd`, `usecase-diagram.mmd`) that define the domain and use cases.
- Root `.env` configures Compose; `backend/.env` and `frontend/.env` configure each app (copy the `.env.example` files).

## Architecture

- The SPA talks directly to the API (no Vite proxy). CORS and trusted origins in `backend/.env` must list the frontend origin; authentication is an HttpOnly `auth_session` cookie with `SameSite=Lax`, so both apps run on `localhost` in development.
- The backend is a modular monolith with CQRS. Every module owns its tables and Alembic history; modules talk to each other only through their public `api.py`/`http_api.py`, with IDs instead of cross-module foreign keys, and `app/main.py` wires cross-module collaborators.
- Commands and queries are frozen dataclasses handled by one handler each; handlers return `returns.Result` values that the HTTP layer maps to status codes. List queries return a `Page`.
- Sessions live in Redis and are bound to a fingerprint of the password hash, so a password change ends every session. Account status: ACTIVE acts normally; LOCKED can sign in and read its own account but every other action returns 403 `Account locked`, and the UI only shows the dashboard notice; DISABLED cannot sign in.
- The frontend's API types come from the backend's OpenAPI schema; regenerate them whenever backend routes or schemas change.

## Rules

- First run: `just setup` creates the three `.env` files without overwriting, then `just bootstrap` installs both workspaces (`just deps`), starts Compose and waits for its health checks, migrates every module (`just migrate`) and seeds the admin (`just seed`); it is safe to re-run. Develop with `just dev-backend` (port 8000) and `just dev-frontend` (port 5173, `--strictPort`, because 5173 is the only trusted origin by default). Compose override exposes PostgreSQL on 5432 and Redis on 6379; `just docker-down` also drops the volumes.
- Keep HTTP behaviour stable unless a change is requested; after backend API changes run `just generate-api-types` and commit the regenerated `frontend/shared/types/api.d.ts`.
- Use `docs/er-diagram.mmd` and `docs/usecase-diagram.mmd` for domain alignment. Edit Mermaid only unless asked otherwise; leave PNG/Draw.io files unchanged and keep Mermaid free of `%%` comments.
- Backend pytest suites live in `backend/tests/` and are configured in `backend/pyproject.toml`; run `uv run pytest` from `backend/`. Add new tests only when explicitly requested. Otherwise verify with focused lint, type, build and import checks.
- Use current library documentation (Context7) for library or framework APIs rather than memory.
- `README.md` at the root is the only README; keep it in Vietnamese and in sync with setup changes.
