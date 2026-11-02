"""Cancel a student's registration within the permitted window."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime

from returns.result import Failure, Result, Success

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.shared.errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)


@dataclass(frozen=True, slots=True)
class CancelCourseRegistration:
    enrollment_id: str
    student_id: str


class CancelCourseRegistrationHandler:
    def __init__(
        self,
        repository: EnrollmentRepository,
        validate: Callable[[str, str], str | None],
    ) -> None:
        self.repository = repository
        self.validate = validate

    def handle(
        self, command: CancelCourseRegistration
    ) -> Result[Enrollment, ResourceError]:
        enrollment = self.repository.get_by_id(command.enrollment_id)
        if enrollment is None or enrollment.student_id != command.student_id:
            return Failure(ResourceNotFound("Enrollment"))
        error = self.validate(command.enrollment_id, command.student_id)
        if error:
            return Failure(ResourceConflict(error))
        updated = replace(
            enrollment,
            status=EnrollmentStatus.CANCELLED,
            cancelled_at=datetime.now(UTC),
        )
        try:
            return Success(self.repository.update(updated))
        except StorageConflict:
            return Failure(ResourceConflict("Enrollment conflicts with existing data"))
