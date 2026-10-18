"""Composition root for the FastAPI application and its runtime resources."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import Session
from starlette.concurrency import run_in_threadpool
from starlette.middleware.cors import CORSMiddleware

from app.core.config import AppConfig, app_config
from app.core.database import create_database_engine
from app.core.redis import create_redis_client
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
from app.modules.academic_calendar.infrastructure.persistence.repositories import (
    SqlModelAcademicYearRepository,
    SqlModelSemesterRepository,
)
from app.modules.academic_calendar.presentation.http import (
    academic_year_router,
    semester_router,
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
from app.modules.auth.infrastructure.persistence.repositories import (
    SqlModelStudentRepository,
    SqlModelUserRepository,
)
from app.modules.auth.infrastructure.security import Argon2PasswordService
from app.modules.auth.infrastructure.sessions import RedisSessionStore
from app.modules.auth.presentation.http import auth_router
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
from app.modules.course.infrastructure.persistence.repositories import (
    SqlModelCourseRepository,
)
from app.modules.course.presentation.http import course_router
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
from app.modules.curriculum.infrastructure.persistence.repositories import (
    SqlModelCurriculumRepository,
)
from app.modules.curriculum.presentation.http import curriculum_router
from app.resources import (
    AcademicCalendarUseCases,
    AppResources,
    AuthUseCases,
    CourseUseCases,
    CurriculumUseCases,
    LifespanState,
)


def create_app(config: AppConfig | None = None) -> FastAPI:
    settings = config if config is not None else app_config

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[LifespanState]:
        engine = create_database_engine(str(settings.database_url))
        redis_client = create_redis_client(str(settings.redis_url))
        try:
            passwords = await run_in_threadpool(Argon2PasswordService)
            sessions = RedisSessionStore(redis_client)

            def build_auth_use_cases(session: Session) -> AuthUseCases:
                users = SqlModelUserRepository(session)
                return AuthUseCases(
                    login=LoginUseCase(
                        users, sessions, passwords, settings.auth_session_ttl_seconds
                    ),
                    authenticate=AuthenticateUseCase(users, sessions),
                    change_password=ChangePasswordUseCase(users, sessions, passwords),
                    create_user=CreateUserUseCase(users, passwords),
                    get_user=GetUserUseCase(users),
                    list_users=ListUsersUseCase(users),
                    logout=LogoutUseCase(sessions),
                    reset_user_password=ResetUserPasswordUseCase(
                        users, sessions, passwords
                    ),
                    update_user=UpdateUserUseCase(users),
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
                        curriculums, SqlModelStudentRepository(session)
                    ),
                    list_courses=ListCurriculumCoursesUseCase(curriculums),
                    add_course=AddCurriculumCourseUseCase(curriculums, courses),
                    update_course=UpdateCurriculumCourseUseCase(curriculums, courses),
                    remove_course=RemoveCurriculumCourseUseCase(curriculums, courses),
                )

            def build_course_use_cases(session: Session) -> CourseUseCases:
                courses = SqlModelCourseRepository(session)
                usage = SqlModelCurriculumRepository(session)
                return CourseUseCases(
                    create_course=CreateCourseUseCase(courses),
                    get_course=GetCourseUseCase(courses),
                    list_courses=ListCoursesUseCase(courses),
                    update_course=UpdateCourseUseCase(courses, usage),
                    delete_course=DeleteCourseUseCase(courses, usage),
                    add_prerequisite=AddCoursePrerequisiteUseCase(courses),
                    list_prerequisites=ListCoursePrerequisitesUseCase(courses),
                    remove_prerequisite=RemoveCoursePrerequisiteUseCase(courses),
                    update_prerequisite=UpdateCoursePrerequisiteUseCase(courses),
                )

            def build_calendar_use_cases(session: Session) -> AcademicCalendarUseCases:
                years = SqlModelAcademicYearRepository(session)
                semesters = SqlModelSemesterRepository(session)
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
                    delete_semester=DeleteSemesterUseCase(semesters),
                )

            yield {
                "resources": AppResources(
                    config=settings,
                    database_engine=engine,
                    auth_use_cases=build_auth_use_cases,
                    curriculum_use_cases=build_curriculum_use_cases,
                    calendar_use_cases=build_calendar_use_cases,
                    course_use_cases=build_course_use_cases,
                )
            }
        finally:
            try:
                await run_in_threadpool(redis_client.close)
            finally:
                engine.dispose()

    application = FastAPI(lifespan=lifespan)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(auth_router)
    application.include_router(curriculum_router)
    application.include_router(academic_year_router)
    application.include_router(semester_router)
    application.include_router(course_router)
    return application


app = create_app()
