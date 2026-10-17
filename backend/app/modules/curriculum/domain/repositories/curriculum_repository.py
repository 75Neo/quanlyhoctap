from abc import ABC, abstractmethod

from app.modules.curriculum.domain.entities import Curriculum


class CurriculumRepository(ABC):
    @abstractmethod
    def get_by_code(self, code: str) -> Curriculum | None:
        pass

    @abstractmethod
    def add(self, curriculum: Curriculum) -> Curriculum | None:
        """Persist a curriculum; return None on a duplicate code."""
