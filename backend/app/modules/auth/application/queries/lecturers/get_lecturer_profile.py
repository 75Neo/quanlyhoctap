"""Simple operations for lecturer."""

from dataclasses import dataclass

from returns.result import Failure, Result, Success

from app.modules.auth.domain.entities import Lecturer
from app.modules.auth.domain.repositories.profile_repositories import (
    LecturerProfileRepository,
)
from app.shared.errors import (
    ResourceError,
    ResourceNotFound,
)


@dataclass(frozen=True, slots=True)
class GetLecturerProfile:
    key: tuple[str, ...]


class GetLecturerProfileHandler:
    def __init__(self, repository: LecturerProfileRepository) -> None:
        self.repository = repository

    def handle(self, query: GetLecturerProfile) -> Result[Lecturer, ResourceError]:
        entity = self.repository.get_by_user_id(query.key[0])
        return (
            Success(entity)
            if entity is not None
            else Failure(ResourceNotFound("Lecturer"))
        )
