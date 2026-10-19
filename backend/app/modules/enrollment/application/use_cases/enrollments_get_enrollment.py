"""Simple operations for enrollment."""

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetEnrollmentUseCase:
    def __init__(self, repository: EnrollmentRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[Enrollment, ResourceError]:
        entity = self.repository.get_by_id(key[0])
        return Ok(entity) if entity is not None else Err(ResourceNotFound("Enrollment"))
