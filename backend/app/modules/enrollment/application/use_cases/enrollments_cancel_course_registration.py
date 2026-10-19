"""Cancel a student's registration within the permitted window."""

from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.shared.resource_errors import (
    ResourceConflict,
    ResourceError,
    ResourceNotFound,
    StorageConflict,
)
from app.shared.result import Err, Ok, Result


class CancelCourseRegistrationUseCase:
    def __init__(
        self,
        repository: EnrollmentRepository,
        validate: Callable[[str, str], str | None],
    ) -> None:
        self.repository = repository
        self.validate = validate

    def execute(
        self, enrollment_id: str, student_id: str
    ) -> Result[Enrollment, ResourceError]:
        enrollment = self.repository.get_by_id(enrollment_id)
        if enrollment is None or enrollment.student_id != student_id:
            return Err(ResourceNotFound("Enrollment"))
        error = self.validate(enrollment_id, student_id)
        if error:
            return Err(ResourceConflict(error))
        updated = replace(
            enrollment,
            status=EnrollmentStatus.CANCELLED,
            cancelled_at=datetime.now(UTC),
        )
        try:
            return Ok(self.repository.update(updated))
        except StorageConflict:
            return Err(ResourceConflict("Enrollment conflicts with existing data"))
