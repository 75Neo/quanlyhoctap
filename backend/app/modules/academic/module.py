"""Builds the module's command and query bundles from concrete adapters."""

from sqlmodel import Session

from app.modules.academic.application.commands import (
    AcademicCalendarCommands,
    CourseCommands,
    CurriculumCommands,
)
from app.modules.academic.application.commands.calendar.create_academic_year import (
    CreateAcademicYearHandler,
)
from app.modules.academic.application.commands.calendar.create_semester import (
    CreateSemesterHandler,
)
from app.modules.academic.application.commands.calendar.delete_academic_year import (
    DeleteAcademicYearHandler,
)
from app.modules.academic.application.commands.calendar.delete_semester import (
    DeleteSemesterHandler,
)
from app.modules.academic.application.commands.calendar.update_academic_year import (
    UpdateAcademicYearHandler,
)
from app.modules.academic.application.commands.calendar.update_semester import (
    UpdateSemesterHandler,
)
from app.modules.academic.application.commands.courses.add_course_prerequisite import (
    AddCoursePrerequisiteHandler,
)
from app.modules.academic.application.commands.courses.create_course import (
    CreateCourseHandler,
)
from app.modules.academic.application.commands.courses.delete_course import (
    DeleteCourseHandler,
)
from app.modules.academic.application.commands.courses.remove_course_prerequisite import (
    RemoveCoursePrerequisiteHandler,
)
from app.modules.academic.application.commands.courses.update_course import (
    UpdateCourseHandler,
)
from app.modules.academic.application.commands.courses.update_course_prerequisite import (
    UpdateCoursePrerequisiteHandler,
)
from app.modules.academic.application.commands.curriculums.add_curriculum_course import (
    AddCurriculumCourseHandler,
)
from app.modules.academic.application.commands.curriculums.create_curriculum import (
    CreateCurriculumHandler,
)
from app.modules.academic.application.commands.curriculums.delete_curriculum import (
    DeleteCurriculumHandler,
    StudentCurriculumUsage,
)
from app.modules.academic.application.commands.curriculums.remove_curriculum_course import (
    RemoveCurriculumCourseHandler,
)
from app.modules.academic.application.commands.curriculums.update_curriculum import (
    UpdateCurriculumHandler,
)
from app.modules.academic.application.commands.curriculums.update_curriculum_course import (
    UpdateCurriculumCourseHandler,
)
from app.modules.academic.application.queries import (
    AcademicCalendarQueries,
    CourseQueries,
    CurriculumQueries,
)
from app.modules.academic.application.queries.calendar.get_academic_year import (
    GetAcademicYearHandler,
)
from app.modules.academic.application.queries.calendar.get_semester import (
    GetSemesterHandler,
)
from app.modules.academic.application.queries.calendar.list_academic_years import (
    ListAcademicYearsHandler,
)
from app.modules.academic.application.queries.calendar.list_semesters import (
    ListSemestersHandler,
)
from app.modules.academic.application.queries.courses.get_course import GetCourseHandler
from app.modules.academic.application.queries.courses.list_course_prerequisites import (
    ListCoursePrerequisitesHandler,
)
from app.modules.academic.application.queries.courses.list_courses import (
    ListCoursesHandler,
)
from app.modules.academic.application.queries.curriculums.get_curriculum import (
    GetCurriculumHandler,
)
from app.modules.academic.application.queries.curriculums.list_curriculum_courses import (
    ListCurriculumCoursesHandler,
)
from app.modules.academic.application.queries.curriculums.list_curriculums import (
    ListCurriculumsHandler,
)
from app.modules.course_class.api import SqlModelCourseClassDependencies
from app.modules.enrollment.api import SqlModelRegistrationDependencies

from .infrastructure.adapters.dependency_queries import SqlModelCourseDependencies
from .infrastructure.persistence.repositories import (
    SqlModelAcademicYearRepository,
    SqlModelCourseRepository,
    SqlModelCurriculumRepository,
    SqlModelSemesterRepository,
)


def build_curriculum_commands(
    session: Session, students: StudentCurriculumUsage
) -> CurriculumCommands:
    curriculums = SqlModelCurriculumRepository(session)
    courses = SqlModelCourseRepository(session)
    return CurriculumCommands(
        create_curriculum=CreateCurriculumHandler(curriculums),
        update_curriculum=UpdateCurriculumHandler(curriculums, courses),
        delete_curriculum=DeleteCurriculumHandler(curriculums, students),
        add_course=AddCurriculumCourseHandler(curriculums, courses),
        update_course=UpdateCurriculumCourseHandler(curriculums, courses),
        remove_course=RemoveCurriculumCourseHandler(curriculums, courses),
    )


def build_curriculum_queries(session: Session) -> CurriculumQueries:
    curriculums = SqlModelCurriculumRepository(session)
    return CurriculumQueries(
        get_curriculum=GetCurriculumHandler(curriculums),
        list_curriculums=ListCurriculumsHandler(curriculums),
        list_courses=ListCurriculumCoursesHandler(curriculums),
    )


def build_course_commands(session: Session) -> CourseCommands:
    courses = SqlModelCourseRepository(session)
    usage = SqlModelCurriculumRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    prerequisites = SqlModelCourseDependencies(session)

    def course_has_dependencies(course_id: str) -> bool:
        return classes.has_course(course_id) or prerequisites.has_prerequisite_link(
            course_id
        )

    return CourseCommands(
        create_course=CreateCourseHandler(courses),
        update_course=UpdateCourseHandler(courses, usage, course_has_dependencies),
        delete_course=DeleteCourseHandler(courses, usage, course_has_dependencies),
        add_prerequisite=AddCoursePrerequisiteHandler(courses),
        remove_prerequisite=RemoveCoursePrerequisiteHandler(courses),
        update_prerequisite=UpdateCoursePrerequisiteHandler(courses),
    )


def build_course_queries(session: Session) -> CourseQueries:
    courses = SqlModelCourseRepository(session)

    return CourseQueries(
        get_course=GetCourseHandler(courses),
        list_courses=ListCoursesHandler(courses),
        list_prerequisites=ListCoursePrerequisitesHandler(courses),
    )


def build_calendar_commands(session: Session) -> AcademicCalendarCommands:
    years = SqlModelAcademicYearRepository(session)
    semesters = SqlModelSemesterRepository(session)
    classes = SqlModelCourseClassDependencies(session)
    registration = SqlModelRegistrationDependencies(session)
    return AcademicCalendarCommands(
        create_academic_year=CreateAcademicYearHandler(years),
        update_academic_year=UpdateAcademicYearHandler(years, semesters),
        delete_academic_year=DeleteAcademicYearHandler(years, semesters),
        create_semester=CreateSemesterHandler(semesters, years),
        update_semester=UpdateSemesterHandler(semesters, years),
        delete_semester=DeleteSemesterHandler(
            semesters,
            lambda id: classes.has_semester(id) or registration.has_semester(id),
        ),
    )


def build_calendar_queries(session: Session) -> AcademicCalendarQueries:
    years = SqlModelAcademicYearRepository(session)
    semesters = SqlModelSemesterRepository(session)
    return AcademicCalendarQueries(
        get_academic_year=GetAcademicYearHandler(years),
        list_academic_years=ListAcademicYearsHandler(years),
        get_semester=GetSemesterHandler(semesters),
        list_semesters=ListSemestersHandler(semesters),
    )
