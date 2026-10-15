from abc import ABC, abstractmethod

from app.modules.auth.domain.entities import Student


class StudentRepository(ABC):
    @abstractmethod
    def get_students(self, page: int, limit: int) -> list[Student]:
        pass

    @abstractmethod
    def add_student(self, student: Student) -> Student:
        pass

    @abstractmethod
    def remove_student(self, student: Student) -> Student:
        pass

    @abstractmethod
    def update_student(self, student: Student) -> Student:
        pass

    @abstractmethod
    def get_student(self, user_id: str) -> Student:
        pass
