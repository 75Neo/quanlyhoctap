"""Composition of academic use cases with their concrete gateways."""

from sqlmodel import Session

from app.modules.auth.bootstrap import (
    build_student_curriculum_usage_use_case,
)
from app.modules.course_class.infrastructure.adapters.dependency_queries import (
    SqlModelCourseClassDependencies,
)
from app.modules.enrollment.infrastructure.adapters.registration_dependency_queries import (
    SqlModelRegistrationDependencies,
)

from .application.contracts.operations import (
    AcademicCalendarUseCases,
    CourseUseCases,
    CurriculumUseCases,
)
from .application.use_cases import (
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
from .infrastructure.adapters.dependency_queries import SqlModelCourseDependencies
from .infrastructure.persistence.repositories import (
    SqlModelAcademicYearRepository,
    SqlModelCourseRepository,
    SqlModelCurriculumRepository,
    SqlModelSemesterRepository,
)


def build_curriculum_use_cases(session: Session) -> CurriculumUseCases:
    curriculums = SqlModelCurriculumRepository(session)
    courses = SqlModelCourseRepository(session)
    return CurriculumUseCases(
        create_curriculum=CreateCurriculumUseCase(curriculums),
        get_curriculum=GetCurriculumUseCase(curriculums),
        list_curriculums=ListCurriculumsUseCase(curriculums),
        update_curriculum=UpdateCurriculumUseCase(curriculums, courses),
        delete_curriculum=DeleteCurriculumUseCase(
            curriculums, build_student_curriculum_usage_use_case(session)
        ),
        list_courses=ListCurriculumCoursesUseCase(curriculums),
        add_course=AddCurriculumCourseUseCase(curriculums, courses),
        update_course=UpdateCurriculumCourseUseCase(curriculums, courses),
        remove_course=RemoveCurriculumCourseUseCase(curriculums, courses),
    )


def build_course_use_cases(session: Session) -> CourseUseCases:
    courses = SqlModelCourseRepository(session)
    usage = SqlModelCurriculumRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    prerequisites = SqlModelCourseDependencies(session)

    def course_has_dependencies(course_id: str) -> bool:
        return classes.has_course(course_id) or prerequisites.has_prerequisite_link(
            course_id
        )

    return CourseUseCases(
        create_course=CreateCourseUseCase(courses),
        get_course=GetCourseUseCase(courses),
        list_courses=ListCoursesUseCase(courses),
        update_course=UpdateCourseUseCase(courses, usage, course_has_dependencies),
        delete_course=DeleteCourseUseCase(courses, usage, course_has_dependencies),
        add_prerequisite=AddCoursePrerequisiteUseCase(courses),
        list_prerequisites=ListCoursePrerequisitesUseCase(courses),
        remove_prerequisite=RemoveCoursePrerequisiteUseCase(courses),
        update_prerequisite=UpdateCoursePrerequisiteUseCase(courses),
    )


def build_calendar_use_cases(session: Session) -> AcademicCalendarUseCases:
    years = SqlModelAcademicYearRepository(session)
    semesters = SqlModelSemesterRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    registration = SqlModelRegistrationDependencies(session)
    return AcademicCalendarUseCases(
        create_academic_year=CreateAcademicYearUseCase(years),
        get_academic_year=GetAcademicYearUseCase(years),
        list_academic_years=ListAcademicYearsUseCase(years),
        update_academic_year=UpdateAcademicYearUseCase(years, semesters),
        delete_academic_year=DeleteAcademicYearUseCase(years, semesters),
        create_semester=CreateSemesterUseCase(semesters, years),
        get_semester=GetSemesterUseCase(semesters),
        list_semesters=ListSemestersUseCase(semesters),
        update_semester=UpdateSemesterUseCase(semesters, years),
        delete_semester=DeleteSemesterUseCase(
            semesters,
            lambda id: classes.has_semester(id) or registration.has_semester(id),
        ),
    )
