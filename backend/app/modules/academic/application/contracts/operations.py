"""Typed operation groups exposed by the academic module."""

from dataclasses import dataclass

from app.modules.academic.application.use_cases import (
    AddCoursePrerequisiteUseCase,
    AddCurriculumCourseUseCase,
    CreateAcademicYearUseCase,
    CreateCourseUseCase,
    CreateCurriculumUseCase,
    CreateSemesterUseCase,
    DeleteAcademicYearUseCase,
    DeleteCourseUseCase,
    DeleteCurriculumUseCase,
    DeleteSemesterUseCase,
    GetAcademicYearUseCase,
    GetCourseUseCase,
    GetCurriculumUseCase,
    GetSemesterUseCase,
    ListAcademicYearsUseCase,
    ListCoursePrerequisitesUseCase,
    ListCoursesUseCase,
    ListCurriculumCoursesUseCase,
    ListCurriculumsUseCase,
    ListSemestersUseCase,
    RemoveCoursePrerequisiteUseCase,
    RemoveCurriculumCourseUseCase,
    UpdateAcademicYearUseCase,
    UpdateCoursePrerequisiteUseCase,
    UpdateCourseUseCase,
    UpdateCurriculumCourseUseCase,
    UpdateCurriculumUseCase,
    UpdateSemesterUseCase,
)


@dataclass(frozen=True, slots=True)
class CurriculumUseCases:
    create_curriculum: CreateCurriculumUseCase
    get_curriculum: GetCurriculumUseCase
    list_curriculums: ListCurriculumsUseCase
    update_curriculum: UpdateCurriculumUseCase
    delete_curriculum: DeleteCurriculumUseCase
    list_courses: ListCurriculumCoursesUseCase
    add_course: AddCurriculumCourseUseCase
    update_course: UpdateCurriculumCourseUseCase
    remove_course: RemoveCurriculumCourseUseCase


@dataclass(frozen=True, slots=True)
class CourseUseCases:
    create_course: CreateCourseUseCase
    get_course: GetCourseUseCase
    list_courses: ListCoursesUseCase
    update_course: UpdateCourseUseCase
    delete_course: DeleteCourseUseCase
    add_prerequisite: AddCoursePrerequisiteUseCase
    list_prerequisites: ListCoursePrerequisitesUseCase
    remove_prerequisite: RemoveCoursePrerequisiteUseCase
    update_prerequisite: UpdateCoursePrerequisiteUseCase


@dataclass(frozen=True, slots=True)
class AcademicCalendarUseCases:
    create_academic_year: CreateAcademicYearUseCase
    get_academic_year: GetAcademicYearUseCase
    list_academic_years: ListAcademicYearsUseCase
    update_academic_year: UpdateAcademicYearUseCase
    delete_academic_year: DeleteAcademicYearUseCase
    create_semester: CreateSemesterUseCase
    get_semester: GetSemesterUseCase
    list_semesters: ListSemestersUseCase
    update_semester: UpdateSemesterUseCase
    delete_semester: DeleteSemesterUseCase
