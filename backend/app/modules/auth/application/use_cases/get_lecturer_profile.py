"""Simple operations for lecturer."""

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)
from app.shared.resource_errors import (
    ResourceError,
    ResourceNotFound,
)
from app.shared.result import Err, Ok, Result


class GetLecturerProfileUseCase:
    def __init__(self, repository: LecturerProfileRepository) -> None:
        self.repository = repository

    def execute(self, key: tuple[str, ...]) -> Result[Lecturer, ResourceError]:
        entity = self.repository.get_by_user_id(key[0])
        return Ok(entity) if entity is not None else Err(ResourceNotFound("Lecturer"))
