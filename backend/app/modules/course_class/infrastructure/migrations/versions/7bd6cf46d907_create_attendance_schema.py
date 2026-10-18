"""create attendance schema

Revision ID: 7bd6cf46d907
Revises: f6a6385d1dfc
"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel.sql.sqltypes
from alembic import op

revision: str = "7bd6cf46d907"
down_revision: str | Sequence[str] | None = "f6a6385d1dfc"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    connection = op.get_bind()
    if sa.inspect(connection).has_table("attendance"):
        # Existing installations already applied this revision under the
        # standalone attendance Alembic environment. Keep their rows.
        if not sa.inspect(connection).has_table("alembic_version_attendance"):
            raise RuntimeError(
                "Attendance table exists without its legacy Alembic revision"
            )
        old_revision = connection.execute(
            sa.text("SELECT version_num FROM alembic_version_attendance")
        ).scalar_one()
        if old_revision != revision:
            raise RuntimeError(f"Unexpected legacy attendance revision: {old_revision}")
        return

    op.create_table(
        "attendance",
        sa.Column("class_session_id", sa.Uuid(), nullable=False),
        sa.Column("enrollment_id", sa.Uuid(), nullable=False),
        sa.Column(
            "status",
            sa.Enum("PRESENT", "ABSENT", "LATE", "EXCUSED", name="attendance_status"),
            nullable=False,
        ),
        sa.Column("note", sqlmodel.sql.sqltypes.AutoString(length=255), nullable=False),
        sa.Column("marked_by", sa.Uuid(), nullable=False),
        sa.Column("marked_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("class_session_id", "enrollment_id"),
    )


def downgrade() -> None:
    connection = op.get_bind()
    if sa.inspect(connection).has_table("alembic_version_attendance"):
        old_revision = connection.execute(
            sa.text("SELECT version_num FROM alembic_version_attendance")
        ).scalar_one_or_none()
        if old_revision == revision:
            # The old migration environment still owns this existing data.
            return
    op.drop_table("attendance")
    sa.Enum(name="attendance_status").drop(op.get_bind(), checkfirst=True)
