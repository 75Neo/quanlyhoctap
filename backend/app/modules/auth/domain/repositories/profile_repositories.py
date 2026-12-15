from typing import Protocol

from app.modules.auth.domain.entities import Lecturer, Student
from app.modules.auth.domain.types.lecturer_status import LecturerStatus
from app.modules.auth.domain.types.student_status import StudentStatus


class StudentProfileRepository(Protocol):
    def get_by_user_id(self, user_id: str) -> Student | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: StudentStatus | None = None,
        search_accounts: bool = False,
    ) -> list[Student]: ...
    def count(
        self,
        *,
        search: str | None = None,
        status: StudentStatus | None = None,
        search_accounts: bool = False,
    ) -> int: ...
    def add(self, entity: Student) -> Student: ...
    def update(self, entity: Student) -> Student: ...
    def remove(self, entity: Student) -> None: ...


class LecturerProfileRepository(Protocol):
    def get_by_user_id(self, user_id: str) -> Lecturer | None: ...
    def list_page(
        self,
        page: int,
        limit: int,
        *,
        search: str | None = None,
        status: LecturerStatus | None = None,
        search_accounts: bool = False,
    ) -> list[Lecturer]: ...
    def count(
        self,
        *,
        search: str | None = None,
        status: LecturerStatus | None = None,
        search_accounts: bool = False,
    ) -> int: ...
    def add(self, entity: Lecturer) -> Lecturer: ...
    def update(self, entity: Lecturer) -> Lecturer: ...
    def remove(self, entity: Lecturer) -> None: ...
