"""Simple operations for student."""

from app.modules.auth.domain.entities import Student
from app.modules.auth.domain.repositories.profile_repositories import (
    StudentProfileRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetStudentProfileUseCase:
    def __init__(self, repository: StudentProfileRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[Student, ResourceError]:
        entity = self.repository.get_by_user_id(key[0])
        return Ok(entity) if entity is not None else Err(ResourceNotFound("Student"))
