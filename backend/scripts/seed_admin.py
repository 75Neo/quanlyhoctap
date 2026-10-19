"""Create an admin from backend/.env without changing existing accounts.

Run from backend/: uv run --package backend python -m scripts.seed_admin
Apply auth migrations before running this script.
"""

import sys
from datetime import UTC, datetime
from uuid import uuid4

from app.core.config import app_config
from app.core.database import create_database_engine
from app.modules.auth.domain.entities import User
from app.modules.auth.domain.types import Role, UserStatus
from app.modules.auth.infrastructure.adapters.security_password import hash_password
from app.modules.auth.infrastructure.persistence.repositories import (
    SqlModelUserRepository,
)
from pydantic import EmailStr, SecretStr, TypeAdapter, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session


class SeedAdminConfig(BaseSettings):
    admin_email: str = ""
    admin_password: SecretStr = SecretStr("")

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


def main() -> int:
    config = SeedAdminConfig()
    email = config.admin_email.strip()
    password = config.admin_password.get_secret_value()
    if not email or not password.strip():
        print("Set ADMIN_EMAIL and ADMIN_PASSWORD in backend/.env.", file=sys.stderr)
        return 1
    try:
        email = str(TypeAdapter(EmailStr).validate_python(email))
    except ValidationError:
        print("ADMIN_EMAIL must be a valid email address.", file=sys.stderr)
        return 1
    if len(email) > 254:
        print("ADMIN_EMAIL must not exceed 254 characters.", file=sys.stderr)
        return 1

    engine = create_database_engine(str(app_config.database_url))
    try:
        with Session(engine) as session:
            repository = SqlModelUserRepository(session)
            existing = repository.get_user_by_email(email)
            if existing is not None:
                if existing.role != Role.ADMIN:
                    print("Email belongs to a non-admin account.", file=sys.stderr)
                    return 1
                print("Admin already exists; no changes made.")
                return 0

            password_hash = hash_password(password).match(
                ok=lambda value: value,
                err=lambda _: None,
            )
            if password_hash is None:
                print("Could not hash admin password.", file=sys.stderr)
                return 1

            now = datetime.now(UTC)
            repository.add_user(
                User(
                    id=str(uuid4()),
                    role=Role.ADMIN,
                    email=email,
                    password_hash=password_hash,
                    full_name="Administrator",
                    status=UserStatus.ACTIVE,
                    created_at=now,
                    updated_at=now,
                )
            )
            print("Admin created.")
            return 0
    except SQLAlchemyError:
        print(
            "Could not seed admin. Check DATABASE_URL, database availability, "
            "auth migrations, and concurrent seed runs.",
            file=sys.stderr,
        )
        return 1
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
