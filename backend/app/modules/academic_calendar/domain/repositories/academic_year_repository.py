from abc import ABC, abstractmethod

from app.modules.academic_calendar.domain.entities import AcademicYear


class AcademicYearRepository(ABC):
    @abstractmethod
    def get_by_id(self, academic_year_id: str) -> AcademicYear | None:
        pass

    @abstractmethod
    def get_by_code(self, code: str) -> AcademicYear | None:
        pass

    @abstractmethod
    def add(self, academic_year: AcademicYear) -> AcademicYear:
        pass

    @abstractmethod
    def update(self, academic_year: AcademicYear) -> AcademicYear:
        pass

    @abstractmethod
    def remove(self, academic_year: AcademicYear) -> AcademicYear:
        pass
