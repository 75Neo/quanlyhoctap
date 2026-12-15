from abc import ABC, abstractmethod

from app.modules.academic.domain.entities import AcademicYear


class AcademicYearRepository(ABC):
    @abstractmethod
    def list_page(
        self,
        page: int,
        limit: int,
        status: str | None = None,
        *,
        search: str | None = None,
    ) -> list[AcademicYear]:
        pass

    @abstractmethod
    def count(self, status: str | None = None, *, search: str | None = None) -> int:
        pass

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
