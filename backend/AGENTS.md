# Backend guidance

## Commands and environment

- From the repository root: `just check-python` runs Ruff then ty; `just format-python` formats; `just fix-python` applies Ruff fixes. Focused checks: `uv run ruff check <paths>` and `uv run ty check <paths>`.
- From `backend/`: `uv run uvicorn app.main:app --reload --port 8000` for development; `uv run pytest -q` for tests, or `uv run pytest <file>::<test>` for one. Integration tests against local PostgreSQL/Redis run only with `RUN_BACKEND_INTEGRATION=1` and roll back their transactions.
- `uv run --package backend python -m scripts.seed_admin` creates the administrator from `ADMIN_EMAIL`/`ADMIN_PASSWORD` in `backend/.env` without touching existing accounts.
- Settings load `.env` relative to the working directory. Run backend and Alembic commands from `backend/` so they load `backend/.env`, not the root Compose environment. `DATABASE_URL` must match the root Compose credentials; Alembic uses `postgresql+psycopg`, and verification targets PostgreSQL, not SQLite.
- `mise.toml` selects Python 3.14; Python manifests allow >=3.13.

## Modules

- `auth`: users, roles (ADMIN, ACADEMIC_AFFAIRS, LECTURER, STUDENT), sessions, password change, admin password reset, admin-mediated password recovery, student and lecturer profiles.
- `academic`: academic years and semesters, courses and prerequisites, curriculums and their courses.
- `course_class`: course classes, teaching assignments, rooms, lesson periods, class schedules and sessions, exam schedules, attendance.
- `enrollment`: registration periods, enrollments and student self-registration.
- `grading`: grade components, grades, finalization and the Excel import preview/confirm flow (confirmation tokens in Redis).
- `notification`: class, academic and general notifications with per-recipient inboxes.
- `student_portal`: read-only queries over other modules' tables for the signed-in student or lecturer (enrollments, results, GPA, curriculum progress, timetables, class rosters and CSV export); it owns no tables or migrations.

## Module structure

- Modular monolith with CQRS. Each module under `app/modules/<module>/` has `domain/` (dataclass entities, enums, repository protocols), `application/` (`commands/<feature>/`, `queries/<feature>/`, `errors.py`, `ports.py`), `infrastructure/` (SQLModel `persistence/`, `adapters/`, `migrations/`), `presentation/http/<feature>/` (router, schemas, errors) plus `presentation/http/dependencies.py`, and `module.py`, which builds bundles from concrete adapters.
- One file per message: a frozen dataclass (`CreateCourse`, `GetCourse`) and its handler (`CreateCourseHandler.handle(message)`). Commands write; queries only read. Feature packages export both; `application/commands/__init__.py` and `application/queries/__init__.py` define the per-feature bundles (`CourseCommands`, `CourseQueries`) that routers inject. There is no bus. `app/shared/cqrs.py` holds the structural handler protocols.
- Failures are values from `returns` (`Result`, `Success`, `Failure`; `is_successful`, `.unwrap()`, `.failure()`). `bind` cannot widen the error type, so prefer early returns over chains when error types differ. Presentation `unwrap_result` helpers map errors to HTTP. Adapters that must fail under a lock may raise a module exception that the handler turns into `Failure`.
- List queries return `app.shared.pagination.Page` (`items`, `total`); pagination is 1-based.
- `app/container.py` holds runtime resources and one factory per bundle; `app/main.py` is the only composition root and wires cross-module collaborators. Package initializers export only layer-local types; presentation `__init__` exports routers only.
- Other modules import only from `app.modules.<module>.api` (domain types, public queries, persistence models for read-side SQL, usage adapters) or, from presentation code only, `app.modules.<module>.http_api` (auth guards, shared response schemas). Never import another module's internals.
- Cross-module references intentionally use IDs without database foreign keys (e.g. `student.curriculum_id`); validate through the owning module's public interface. Foreign keys within a module are allowed.
- Auth sessions, revocation, and password-reset state belong in Redis by design; do not introduce PostgreSQL tables for them.
- Account status: ACTIVE acts normally, LOCKED may sign in and read `/auth/me` but every other guarded route returns 403 `Account locked` (`CurrentUser`/`require_roles` enforce ACTIVE; `AuthenticatedUser` does not), and DISABLED cannot sign in. Routers declare access with `Depends(verify_request_origin)`, `CurrentUser` and `require_roles(...)`; ADMIN has no implicit bypass.
- Domain IDs are strings; persistence IDs are UUIDs. Keep conversion and field-name differences in `infrastructure/persistence/mappers/`, not repositories.
- Repositories take an injected `Session`, commit writes and roll back failures; missing records raise `LookupError`. Account/profile operations are therefore not automatically one transaction.
- Within domain entities/repository interfaces, import the leaf enum/entity packages rather than the aggregate domain package to avoid circular imports.

## Migrations

- Use named environments, not shared branches. Each module with tables owns `app/modules/<module>/infrastructure/migrations/` and its own version table: `module_auth` (`alembic_version_auth`), `module_academic` (calendars, courses and curriculums, `alembic_version_academic`), `module_course_class`, `module_enrollment`, `module_grading` and `module_notification`. The default `[alembic]` script path is intentionally empty. `just migrate` upgrades every environment.
- From `backend/`, generate only through the CLI: `uv run alembic --name module_auth revision --autogenerate -m "describe change"`. PostgreSQL must be reachable and the database at the module's current head.
- Check the applied revision with `uv run alembic --name module_auth current`; apply only when requested with `uv run alembic --name module_auth upgrade head`.
- Register new models in the explicit tuple in the module's migration `env.py`; each environment copies only owned metadata and filters reflected tables. Preserve that isolation when adding module environments.
- Generate revisions rather than hand-authoring them. Review PostgreSQL enum operations: autogeneration does not handle every enum change or guarantee enum cleanup on downgrade. Revision files are excluded from backend Ruff checks.
