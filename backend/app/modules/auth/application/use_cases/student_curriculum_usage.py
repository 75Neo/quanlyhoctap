"""Public query used when changing an academic curriculum."""

from app.modules.auth.domain.repositories.student_repository import StudentRepository


class StudentCurriculumUsageUseCase:
    def __init__(self, students: StudentRepository) -> None:
        self.students = students

    def has_students_in_curriculum(self, curriculum_id: str) -> bool:
        return self.students.has_students_in_curriculum(curriculum_id)
