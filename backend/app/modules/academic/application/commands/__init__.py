"""Commands handled by the academic module, grouped per feature."""

from dataclasses import dataclass

from .calendar import (
    CreateAcademicYearHandler,
    CreateSemesterHandler,
    DeleteAcademicYearHandler,
    DeleteSemesterHandler,
    UpdateAcademicYearHandler,
    UpdateSemesterHandler,
)
from .courses import (
    AddCoursePrerequisiteHandler,
    CreateCourseHandler,
    DeleteCourseHandler,
    RemoveCoursePrerequisiteHandler,
    UpdateCourseHandler,
    UpdateCoursePrerequisiteHandler,
)
from .curriculums import (
    AddCurriculumCourseHandler,
    CreateCurriculumHandler,
    DeleteCurriculumHandler,
    RemoveCurriculumCourseHandler,
    UpdateCurriculumCourseHandler,
    UpdateCurriculumHandler,
)


@dataclass(frozen=True, slots=True)
class CurriculumCommands:
    create_curriculum: CreateCurriculumHandler
    update_curriculum: UpdateCurriculumHandler
    delete_curriculum: DeleteCurriculumHandler
    add_course: AddCurriculumCourseHandler
    update_course: UpdateCurriculumCourseHandler
    remove_course: RemoveCurriculumCourseHandler


@dataclass(frozen=True, slots=True)
class CourseCommands:
    create_course: CreateCourseHandler
    update_course: UpdateCourseHandler
    delete_course: DeleteCourseHandler
    add_prerequisite: AddCoursePrerequisiteHandler
    remove_prerequisite: RemoveCoursePrerequisiteHandler
    update_prerequisite: UpdateCoursePrerequisiteHandler


@dataclass(frozen=True, slots=True)
class AcademicCalendarCommands:
    create_academic_year: CreateAcademicYearHandler
    update_academic_year: UpdateAcademicYearHandler
    delete_academic_year: DeleteAcademicYearHandler
    create_semester: CreateSemesterHandler
    update_semester: UpdateSemesterHandler
    delete_semester: DeleteSemesterHandler


__all__ = ["AcademicCalendarCommands", "CourseCommands", "CurriculumCommands"]
