# Backend guidance

## Commands and environment

- From repository root: `just check-python` runs Ruff then ty; `just format-python` formats. Focused checks: `uv run ruff check <paths>` and `uv run ty check <paths>`.
- From `backend/`: run `uv run uvicorn app.main:app --reload --port 8000` for development. Set server host/port via CLI options. The `uv run --package backend python main.py` compatibility entrypoint uses Uvicorn defaults.
- Settings load `.env` relative to the working directory. Run backend/Alembic commands from `backend/` to load `backend/.env`, not the root Compose environment.
- For local Compose services, `DATABASE_URL` must match the root Compose credentials. Database verification targets PostgreSQL, not SQLite; Alembic uses `postgresql+psycopg`.
- `mise.toml` selects Python 3.14; Python manifests allow >=3.13.

## Module boundaries

- Preserve the modular-monolith / clean-architecture design: domain dataclasses and repository interfaces stay separate from SQLModel models, repositories, and data mappers in `infrastructure/persistence/`. Domain and application code stay framework-independent; `app/main.py` composes concrete dependencies. Package initializers export only layer-local types, without importing presentation from module roots.
- Cross-module references intentionally use IDs without database foreign keys (e.g. `student.curriculum_id`); validate through the owning module's public interface. Foreign keys within a module are allowed.
- Auth sessions, revocation, and password-reset state belong in Redis by design; do not introduce PostgreSQL tables for them.
- Domain IDs are strings; persistence IDs are UUIDs. Keep conversion and field-name differences in `infrastructure/persistence/mappers/`, not repositories.
- Existing repositories take an injected `Session`, commit writes and roll back failures; pagination is 1-based and missing records raise `LookupError`. Account/profile operations are therefore not automatically one transaction.
- Expose reusable classes through package `__init__.py` and `__all__`. Within domain entities/repository interfaces, import the leaf enum/entity packages rather than the aggregate domain package to avoid circular imports.

## Migrations

- Use named environments, not shared branches. Auth owns `app/modules/auth/infrastructure/migrations/` and tracks `alembic_version_auth`; the default `[alembic]` script path is intentionally empty.
- Academic uses one `module_academic` environment for calendars, courses, and curriculums, with the `alembic_version_academic` table. `module_enrollment` owns enrollment records and registration periods; `module_course_class` owns classes, schedules, rooms, and attendance. Other modules likewise have their own named environments.
- From `backend/`, generate only through CLI: `uv run alembic --name module_auth revision --autogenerate -m "describe change"`. PostgreSQL must be reachable and the database at the module's current head.
- Check the applied revision with `uv run alembic --name module_auth current`; apply only when requested with `uv run alembic --name module_auth upgrade head`.
- Register new auth models in the explicit tuple in its migration `env.py`; this environment copies only owned metadata and filters reflected tables. Preserve that isolation when adding module environments.
- Generate revisions rather than hand-authoring them. Review PostgreSQL enum operations: autogeneration does not handle every enum change or guarantee enum cleanup on downgrade. Revision files are excluded from backend Ruff checks.
