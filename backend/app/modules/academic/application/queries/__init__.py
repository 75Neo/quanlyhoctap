"""Queries handled by the academic module, grouped per feature."""

from dataclasses import dataclass

from .calendar import (
    GetAcademicYearHandler,
    GetSemesterHandler,
    ListAcademicYearsHandler,
    ListSemestersHandler,
)
from .courses import (
    GetCourseHandler,
    ListCoursePrerequisitesHandler,
    ListCoursesHandler,
)
from .curriculums import (
    GetCurriculumHandler,
    ListCurriculumCoursesHandler,
    ListCurriculumsHandler,
)


@dataclass(frozen=True, slots=True)
class CurriculumQueries:
    get_curriculum: GetCurriculumHandler
    list_curriculums: ListCurriculumsHandler
    list_courses: ListCurriculumCoursesHandler


@dataclass(frozen=True, slots=True)
class CourseQueries:
    get_course: GetCourseHandler
    list_courses: ListCoursesHandler
    list_prerequisites: ListCoursePrerequisitesHandler


@dataclass(frozen=True, slots=True)
class AcademicCalendarQueries:
    get_academic_year: GetAcademicYearHandler
    list_academic_years: ListAcademicYearsHandler
    get_semester: GetSemesterHandler
    list_semesters: ListSemestersHandler


__all__ = ["AcademicCalendarQueries", "CourseQueries", "CurriculumQueries"]
