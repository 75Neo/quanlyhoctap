from abc import ABC, abstractmethod

from app.modules.academic.domain.entities import Course, CoursePrerequisite


class CourseRepository(ABC):
    @abstractmethod
    def list_page(
        self,
        page: int,
        limit: int,
        status: str | None = None,
        *,
        search: str | None = None,
    ) -> list[Course]:
        pass

    @abstractmethod
    def count(self, status: str | None = None, *, search: str | None = None) -> int:
        pass

    @abstractmethod
    def get_by_id(self, course_id: str) -> Course | None:
        pass

    @abstractmethod
    def get_by_code(self, code: str) -> Course | None:
        pass

    @abstractmethod
    def add(self, course: Course) -> Course:
        pass

    @abstractmethod
    def update(self, course: Course) -> Course:
        pass

    @abstractmethod
    def remove(self, course: Course) -> Course:
        pass

    @abstractmethod
    def list_prerequisites(self, course_id: str) -> list[CoursePrerequisite]:
        pass

    @abstractmethod
    def get_prerequisite(
        self, course_id: str, prerequisite_course_id: str
    ) -> CoursePrerequisite | None:
        pass

    @abstractmethod
    def add_prerequisite(self, prerequisite: CoursePrerequisite) -> CoursePrerequisite:
        pass

    @abstractmethod
    def update_prerequisite(
        self, prerequisite: CoursePrerequisite
    ) -> CoursePrerequisite:
        pass

    @abstractmethod
    def remove_prerequisite(self, prerequisite: CoursePrerequisite) -> None:
        pass
