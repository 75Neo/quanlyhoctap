"""Register the authenticated student in an open course class."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import Any

from returns.result import Failure, Result, Success

from app.modules.enrollment.application.commands.enrollments.create_enrollment import (
    CreateEnrollment,
    CreateEnrollmentHandler,
)
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.shared.errors import ResourceConflict, ResourceError, StorageConflict


@dataclass(frozen=True, slots=True)
class RegisterCourseClass:
    student_id: str
    course_class_id: str
    registration_period_id: str


class RegisterCourseClassHandler:
    def __init__(
        self,
        repository: EnrollmentRepository,
        create: CreateEnrollmentHandler,
        validate: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.create = create
        self.validate = validate

    def handle(self, command: RegisterCourseClass) -> Result[Enrollment, ResourceError]:
        existing = self.repository.get_by_student_and_class(
            command.student_id, command.course_class_id
        )
        if existing is None:
            return self.create.handle(
                CreateEnrollment(
                    {
                        "student_id": command.student_id,
                        "course_class_id": command.course_class_id,
                        "registration_period_id": command.registration_period_id,
                    }
                )
            )
        if existing.status != EnrollmentStatus.CANCELLED:
            return Failure(
                ResourceConflict("Student already registered for this class")
            )
        updated = replace(
            existing,
            registration_period_id=command.registration_period_id,
            registered_at=datetime.now(UTC),
            status=EnrollmentStatus.REGISTERED,
            cancelled_at=None,
        )
        error = self.validate(vars(updated))
        if error:
            return Failure(ResourceConflict(error))
        try:
            return Success(self.repository.update(updated))
        except StorageConflict:
            return Failure(ResourceConflict("Enrollment conflicts with existing data"))
