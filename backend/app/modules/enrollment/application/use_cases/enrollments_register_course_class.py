"""Register the authenticated student in an open course class."""

from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any

from app.modules.enrollment.application.use_cases.enrollments_create_enrollment import (
    CreateEnrollmentUseCase,
)
from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.modules.enrollment.domain.types import EnrollmentStatus
from app.shared.resource_errors import ResourceConflict, ResourceError, StorageConflict
from app.shared.result import Err, Ok, Result


class RegisterCourseClassUseCase:
    def __init__(
        self,
        repository: EnrollmentRepository,
        create: CreateEnrollmentUseCase,
        validate: Callable[[Mapping[str, Any]], str | None],
    ) -> None:
        self.repository = repository
        self.create = create
        self.validate = validate

    def execute(
        self, student_id: str, course_class_id: str, registration_period_id: str
    ) -> Result[Enrollment, ResourceError]:
        existing = self.repository.get_by_student_and_class(student_id, course_class_id)
        if existing is None:
            return self.create.execute(
                {
                    "student_id": student_id,
                    "course_class_id": course_class_id,
                    "registration_period_id": registration_period_id,
                }
            )
        if existing.status != EnrollmentStatus.CANCELLED:
            return Err(ResourceConflict("Student already registered for this class"))
        updated = replace(
            existing,
            registration_period_id=registration_period_id,
            registered_at=datetime.now(UTC),
            status=EnrollmentStatus.REGISTERED,
            cancelled_at=None,
        )
        error = self.validate(vars(updated))
        if error:
            return Err(ResourceConflict(error))
        try:
            return Ok(self.repository.update(updated))
        except StorageConflict:
            return Err(ResourceConflict("Enrollment conflicts with existing data"))
