from abc import ABC, abstractmethod

from app.modules.auth.domain.entities import Lecturer


class LecturerRepository(ABC):
    @abstractmethod
    def get_lecturers(self, page: int, limit: int) -> list[Lecturer]:
        pass

    @abstractmethod
    def add_lecturer(self, lecturer: Lecturer) -> Lecturer:
        pass

    @abstractmethod
    def remove_lecturer(self, lecturer: Lecturer) -> Lecturer:
        pass

    @abstractmethod
    def update_lecturer(self, lecturer: Lecturer) -> Lecturer:
        pass

    @abstractmethod
    def get_lecturer(self, user_id: str) -> Lecturer:
        pass
