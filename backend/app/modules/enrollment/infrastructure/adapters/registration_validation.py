from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlmodel import Session, col, select

from app.modules.academic.application.use_cases.calendar_get_semester import (
    GetSemesterUseCase,
)
from app.modules.enrollment.domain.types import RegistrationPeriodStatus
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_enrollment import (
    SqlModelEnrollment,
)
from app.modules.enrollment.infrastructure.persistence.models.sqlmodel_registration_period import (
    SqlModelRegistrationPeriod,
)
from app.shared.result import Ok


def validate_registration_period(
    session: Session, values: Mapping[str, Any], semester_get: GetSemesterUseCase
) -> str | None:
    value = values.get("semester_id")
    if value is not None:
        exists = isinstance(semester_get.execute(str(value)), Ok)
        if not exists:
            return "semester_id references a missing or incompatible semester"
    dates = (values.get("start_at"), values.get("end_at"), values.get("cancel_until"))
    if any(not isinstance(v, datetime) or v.tzinfo is None for v in dates):
        return "registration dates must include a time zone"
    start_at, end_at, cancel_until = dates
    assert (
        isinstance(start_at, datetime)
        and isinstance(end_at, datetime)
        and isinstance(cancel_until, datetime)
    )
    if start_at >= end_at:
        return "start_at must be before end_at"
    if cancel_until < start_at:
        return "cancel_until must not precede start_at"
    if values.get("status") == RegistrationPeriodStatus.OPEN and end_at <= datetime.now(
        UTC
    ):
        return "cannot open an expired registration period"
    if values.get("id") is not None:
        stored = session.get(SqlModelRegistrationPeriod, UUID(str(values["id"])))
        if stored is not None:
            changed = str(values["semester_id"]) != str(stored.semester_id) or any(
                values[name] != getattr(stored, name)
                for name in ("start_at", "end_at", "max_credits")
            )
            if (
                changed
                and session.exec(
                    select(SqlModelEnrollment.id).where(
                        col(SqlModelEnrollment.registration_period_id) == stored.id
                    )
                ).first()
                is not None
            ):
                return (
                    "cannot change semester, dates or credit limit after registrations"
                )
    return None
