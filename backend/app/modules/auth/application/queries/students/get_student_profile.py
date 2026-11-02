"""Simple operations for student."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetStudentProfile:
    key: tuple[str, ...]


class GetStudentProfileHandler:
    def __init__(self, repository: StudentProfileRepository) -> None:
        self.repository = repository

    def handle(self, query: GetStudentProfile) -> Result[Student, ResourceError]:
        entity = self.repository.get_by_user_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Student"))
        )
