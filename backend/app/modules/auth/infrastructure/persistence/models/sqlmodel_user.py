from datetime import datetime
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlmodel import Enum, Field, SQLModel

from app.modules.auth.domain.types import Role, UserStatus


class SqlModelUser(SQLModel, table=True):
    __tablename__ = "user"
    __table_args__ = (
        sa.Index("uq_user_email_lower", sa.func.lower(sa.column("email")), unique=True),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    role: Role
    email: str = Field(max_length=254)
    password_hash: str = Field(max_length=255)
    full_name: str = Field(max_length=150)
    status: UserStatus = Field(sa_type=Enum(UserStatus, name="user_status"))
    created_at: datetime = Field(
        sa_column=sa.Column(
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        )
    )
    updated_at: datetime = Field(
        sa_column=sa.Column(
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        )
    )
