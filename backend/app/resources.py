"""Typed application resources shared through FastAPI's lifespan."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Annotated, TypedDict

from fastapi import Depends, Request
from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.core.config import AppConfig
from app.modules.academic_calendar.application.use_cases import (
    CreateAcademicYearUseCase,
    CreateSemesterUseCase,
    DeleteAcademicYearUseCase,
    DeleteSemesterUseCase,
    GetAcademicYearUseCase,
    GetSemesterUseCase,
    ListAcademicYearsUseCase,
    ListSemestersUseCase,
    UpdateAcademicYearUseCase,
    UpdateSemesterUseCase,
)
from app.modules.auth.application.use_cases import (
    AuthenticateUseCase,
    ChangePasswordUseCase,
    CreateUserUseCase,
    GetUserUseCase,
    ListUsersUseCase,
    LoginUseCase,
    LogoutUseCase,
    ResetUserPasswordUseCase,
    UpdateUserUseCase,
)
from app.modules.course.application.use_cases import (
    AddCoursePrerequisiteUseCase,
    CreateCourseUseCase,
    DeleteCourseUseCase,
    GetCourseUseCase,
    ListCoursePrerequisitesUseCase,
    ListCoursesUseCase,
    RemoveCoursePrerequisiteUseCase,
    UpdateCoursePrerequisiteUseCase,
    UpdateCourseUseCase,
)
from app.modules.curriculum.application.use_cases import (
    AddCurriculumCourseUseCase,
    CreateCurriculumUseCase,
    DeleteCurriculumUseCase,
    GetCurriculumUseCase,
    ListCurriculumCoursesUseCase,
    ListCurriculumsUseCase,
    RemoveCurriculumCourseUseCase,
    UpdateCurriculumCourseUseCase,
    UpdateCurriculumUseCase,
)


@dataclass(frozen=True, slots=True)
class AuthUseCases:
    login: LoginUseCase
    authenticate: AuthenticateUseCase
    change_password: ChangePasswordUseCase
    create_user: CreateUserUseCase
    get_user: GetUserUseCase
    list_users: ListUsersUseCase
    logout: LogoutUseCase
    reset_user_password: ResetUserPasswordUseCase
    update_user: UpdateUserUseCase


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


@dataclass(frozen=True, slots=True)
class AppResources:
    config: AppConfig
    database_engine: Engine
    auth_use_cases: Callable[[Session], AuthUseCases]
    curriculum_use_cases: Callable[[Session], CurriculumUseCases]
    calendar_use_cases: Callable[[Session], AcademicCalendarUseCases]
    course_use_cases: Callable[[Session], CourseUseCases]


class LifespanState(TypedDict):
    resources: AppResources


def get_resources(request: Request) -> AppResources:
    resources = request.scope.get("state", {}).get("resources")
    if not isinstance(resources, AppResources):
        raise TypeError(
            "Expected initialized AppResources from the application lifespan"
        )
    return resources


ResourcesDependency = Annotated[AppResources, Depends(get_resources)]


def get_session(resources: ResourcesDependency) -> Iterator[Session]:
    with Session(resources.database_engine) as session:
        yield session
