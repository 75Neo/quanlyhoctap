"""Ports the grading handlers need from infrastructure."""

from typing import Protocol
from uuid import UUID


class GradeImportGateway(Protocol):
    """Reads class data, stores previews and writes grades.

    Raises LookupError for a missing class, PermissionError for a lecturer who
    does not teach it, GradeImportInvalid for bad rows and
    GradeImportUnavailable when the confirmation store is down.
    """

    def template(self, class_id: UUID, actor_id: str) -> list[dict]: ...

    def preview(self, class_id: UUID, actor_id: str, contents: bytes) -> dict: ...

    def confirm(self, class_id: UUID, actor_id: str, token: str) -> dict: ...
