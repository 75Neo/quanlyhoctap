"""Answers whether any student follows a curriculum; academic uses it before deleting one."""

from app.modules.auth.domain.repositories.student_repository import StudentRepository


class StudentCurriculumUsageReader:
    def __init__(self, students: StudentRepository) -> None:
        self.students = students

    def has_students_in_curriculum(self, curriculum_id: str) -> bool:
        return self.students.has_students_in_curriculum(curriculum_id)
