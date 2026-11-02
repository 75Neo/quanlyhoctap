"""Simple operations for enrollment."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.enrollment.domain.entities.enrollment import Enrollment
from app.modules.enrollment.domain.repositories.enrollment_repository import (
    EnrollmentRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetEnrollment:
    key: tuple[str, ...]


class GetEnrollmentHandler:
    def __init__(self, repository: EnrollmentRepository) -> None:
        self.repository = repository

    def handle(self, query: GetEnrollment) -> Result[Enrollment, ResourceError]:
        entity = self.repository.get_by_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Enrollment"))
        )
