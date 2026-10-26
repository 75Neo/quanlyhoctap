# Quản lý học tập

Academic management system for HUSC. The API is FastAPI with PostgreSQL and
Redis; the web client is Vue 3, Vuetify, and Tailwind CSS.

## Requirements

- Docker with the Compose plugin
- [uv](https://docs.astral.sh/uv/) for the backend workspace
- pnpm 12 for the frontend workspace
- Node 24 (see `mise.toml`; `mise install` or any Node 24 install works)

## Quickstart

```bash
just setup        # create .env from the committed examples
just bootstrap    # install dependencies, start the database, migrate, seed the admin
```

Then run the two development servers in separate terminals:

```bash
just dev-backend   # http://localhost:8000 — Swagger UI at /docs
just dev-frontend  # http://localhost:5173
```

`just setup` never overwrites an existing `.env`. `just bootstrap` is safe to
re-run: migrations and seeding are idempotent.

## Services and ports

| Service | Port | Notes |
| --- | --- | --- |
| API | 8000 | `just dev-backend` |
| Web client | 5173 | `just dev-frontend` |
| PostgreSQL 18 | 5432 | exposed by `compose.override.yml` |
| Redis 8 | 6379 | exposed by `compose.override.yml` |

## Accounts

`just bootstrap` creates the admin from `ADMIN_EMAIL` and `ADMIN_PASSWORD` in
`backend/.env`. Create further accounts from the admin UI at
`/admin/accounts`.

## Without `just`

```bash
# database
docker compose --env-file .env up -d --wait

# migrations, one Alembic environment per module
cd backend && for m in auth academic course_class enrollment grading notification; do
  uv run alembic --name "module_${m}" upgrade head
done

# seeding
cd backend && uv run --package backend python -m scripts.seed_admin

# servers
cd backend && uv run uvicorn app.main:app --reload --port 8000
pnpm --filter frontend dev --port 5173 --strictPort
```

The backend loads `.env` from its working directory, so start it from
`backend/`. The frontend must stay on port 5173 because that origin is the only
one the API trusts by default.

## Configuration

| File | Used by |
| --- | --- |
| `.env` | Compose (database and Redis credentials) |
| `backend/.env` | API: database, Redis, CORS, cookie policy, admin seed |
| `frontend/.env` | Client: `VITE_API_URL`, defaults to `http://localhost:8000` |

The client calls the API directly with cookies, so the API must allow the
client origin in both `CORS_ORIGINS` and `AUTH_TRUSTED_ORIGINS`. When serving a
build from another origin (for example `vite preview` on 4173), add that origin
to both lists and restart the API.

## Database

Each module owns its Alembic environment and version table. Reset a
development database with:

```bash
just docker-down   # drops the volumes
just bootstrap
```

## Checks

```bash
pnpm --filter frontend build        # type check plus production build
pnpm --filter frontend lint
pnpm --filter frontend format:check
just check-python                   # ruff and ty
cd backend && uv run pytest         # backend test suite
just generate-api-types             # after the API surface changes
```

## Troubleshooting

| Symptom | Cause |
| --- | --- |
| `403 {"detail":"Untrusted request origin"}` on every write | The client is not on a trusted origin. Vite falls back to 5174 when 5173 is busy, so keep `--strictPort`. |
| Requests return `401` right after signing in | `AUTH_COOKIE_SECURE=true` while serving the API over plain HTTP. Use `false` for local development. |
| `Can't locate revision identified by ...` | The database predates the current migration layout. Run `just docker-down` and `just bootstrap`. |
| Address already in use | Another process owns 8000 or 5173: `ss -ltnp \| grep -E ':8000\|:5173'`. |
| Startup fails on missing settings | The API was started outside `backend/`, or `.env` is missing. Prefer `just dev-backend`. |

## Layout

```
backend/    FastAPI app: app/modules/<module>/{domain,application,infrastructure,presentation}
            with tests/, scripts/, and alembic.ini (one environment per module)
frontend/   Vue app: src/pages (file-based routes), src/features, src/api (generated types)
docs/       ER and use-case diagrams (Mermaid sources are authoritative)
```
