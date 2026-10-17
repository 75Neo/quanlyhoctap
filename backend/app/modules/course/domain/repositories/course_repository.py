from abc import ABC, abstractmethod

from app.modules.course.domain.entities import Course


class CourseRepository(ABC):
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
