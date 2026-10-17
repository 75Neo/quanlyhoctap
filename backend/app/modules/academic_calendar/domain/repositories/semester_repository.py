from abc import ABC, abstractmethod

from app.modules.academic_calendar.domain.entities import Semester


class SemesterRepository(ABC):
    @abstractmethod
    def get_by_id(self, semester_id: str) -> Semester | None:
        pass

    @abstractmethod
    def get_by_academic_year_and_number(
        self, academic_year_id: str, semester_no: int
    ) -> Semester | None:
        pass

    @abstractmethod
    def add(self, semester: Semester) -> Semester:
        pass

    @abstractmethod
    def update(self, semester: Semester) -> Semester:
        pass

    @abstractmethod
    def remove(self, semester: Semester) -> Semester:
        pass
