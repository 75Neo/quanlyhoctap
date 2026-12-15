from abc import ABC, abstractmethod

from app.modules.academic.domain.entities import Curriculum, CurriculumCourse


class CurriculumRepository(ABC):
    @abstractmethod
    def uses_course(self, course_id: str) -> bool:
        pass

    @abstractmethod
    def get_by_id(self, curriculum_id: str) -> Curriculum | None:
        pass

    @abstractmethod
    def get_by_code(self, code: str) -> Curriculum | None:
        pass

    @abstractmethod
    def list_page(
        self,
        page: int,
        limit: int,
        status: str | None = None,
        *,
        search: str | None = None,
    ) -> list[Curriculum]:
        pass

    @abstractmethod
    def count(self, status: str | None = None, *, search: str | None = None) -> int:
        pass

    @abstractmethod
    def add(self, curriculum: Curriculum) -> Curriculum:
        pass

    @abstractmethod
    def update(self, curriculum: Curriculum) -> Curriculum:
        pass

    @abstractmethod
    def remove(self, curriculum: Curriculum) -> None:
        pass

    @abstractmethod
    def list_courses(self, curriculum_id: str) -> list[CurriculumCourse]:
        pass

    @abstractmethod
    def get_course(self, curriculum_id: str, course_id: str) -> CurriculumCourse | None:
        pass

    @abstractmethod
    def add_course(
        self, course: CurriculumCourse, curriculum: Curriculum
    ) -> CurriculumCourse:
        pass

    @abstractmethod
    def update_course(
        self, course: CurriculumCourse, curriculum: Curriculum
    ) -> CurriculumCourse:
        pass

    @abstractmethod
    def remove_course(self, course: CurriculumCourse, curriculum: Curriculum) -> None:
        pass
