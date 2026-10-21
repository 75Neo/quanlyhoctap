"""Composition root for the FastAPI application and its runtime resources."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.concurrency import run_in_threadpool
from starlette.middleware.cors import CORSMiddleware

from app.core.config import AppConfig, app_config
from app.core.database import create_database_engine
from app.core.redis import create_redis_client
from app.modules.academic.bootstrap import (
    build_calendar_use_cases,
    build_course_use_cases,
    build_curriculum_use_cases,
)
from app.modules.academic.presentation.http import (
    academic_year_router,
    course_router,
    curriculum_router,
    semester_router,
)
from app.modules.auth.bootstrap import (
    build_auth_use_cases,
    build_lecturer_profile_use_cases,
    build_student_profile_use_cases,
)
from app.modules.auth.infrastructure.adapters import (
    Argon2PasswordService,
    RedisSessionStore,
)
from app.modules.auth.presentation.http import (
    auth_router,
    lecturer_router,
    student_router,
)
from app.modules.auth.presentation.http.recovery_router import recovery_router
from app.modules.course_class.bootstrap import (
    build_attendance_use_cases,
    build_class_schedule_use_cases,
    build_class_session_use_cases,
    build_course_class_use_cases,
    build_exam_schedule_use_cases,
    build_lesson_period_use_cases,
    build_room_use_cases,
    build_teaching_assignment_use_cases,
)
from app.modules.course_class.presentation.http import (
    attendance_router,
    class_schedule_router,
    class_session_router,
    course_class_router,
    exam_schedule_router,
    lesson_period_router,
    room_router,
    teaching_assignment_router,
)
from app.modules.enrollment.bootstrap import (
    build_enrollment_use_cases,
    build_registration_period_use_cases,
)
from app.modules.enrollment.presentation.http import (
    enrollment_router,
    registration_period_router,
    student_enrollment_router,
)
from app.modules.grading.bootstrap import (
    build_grade_component_use_cases,
    build_grade_use_cases,
)
from app.modules.grading.presentation.http import grade_component_router, grade_router
from app.modules.grading.presentation.http.import_router import import_router
from app.modules.notification.bootstrap import build_notification_service
from app.modules.notification.presentation.http import notification_router
from app.modules.notification.presentation.http.router import (
    NotificationError,
    notification_error_handler,
)
from app.modules.student_portal.presentation.http.router import (
    lecturer_schedule_router,
    roster_export_router,
    student_portal_router,
)
from app.resources import (
    AppResources,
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

            yield {
                "resources": AppResources(
                    config=settings,
                    database_engine=engine,
                    redis_client=redis_client,
                    room_use_cases=build_room_use_cases,
                    course_class_use_cases=lambda session: build_course_class_use_cases(
                        session,
                        build_course_use_cases(session).get_course,
                        build_calendar_use_cases(session).get_semester,
                        build_lecturer_profile_use_cases(session).get,
                    ),
                    teaching_assignment_use_cases=lambda session: (
                        build_teaching_assignment_use_cases(
                            session, build_lecturer_profile_use_cases(session).get
                        )
                    ),
                    lesson_period_use_cases=build_lesson_period_use_cases,
                    class_schedule_use_cases=build_class_schedule_use_cases,
                    class_session_use_cases=lambda session: (
                        build_class_session_use_cases(
                            session, build_lecturer_profile_use_cases(session).get
                        )
                    ),
                    exam_schedule_use_cases=build_exam_schedule_use_cases,
                    registration_period_use_cases=lambda session: (
                        build_registration_period_use_cases(
                            session, build_calendar_use_cases(session).get_semester
                        )
                    ),
                    enrollment_use_cases=build_enrollment_use_cases,
                    attendance_use_cases=lambda session: build_attendance_use_cases(
                        session,
                        build_enrollment_use_cases(session).get,
                        build_lecturer_profile_use_cases(session).get,
                    ),
                    grade_component_use_cases=build_grade_component_use_cases,
                    grade_use_cases=build_grade_use_cases,
                    notification_use_cases=build_notification_service,
                    student_profile_use_cases=lambda session: (
                        build_student_profile_use_cases(
                            session, build_curriculum_use_cases(session).get_curriculum
                        )
                    ),
                    lecturer_profile_use_cases=build_lecturer_profile_use_cases,
                    auth_use_cases=lambda session: build_auth_use_cases(
                        session, sessions, passwords, settings
                    ),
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
    application.include_router(recovery_router)
    application.include_router(curriculum_router)
    application.include_router(academic_year_router)
    application.include_router(semester_router)
    application.include_router(course_router)
    application.include_router(student_router)
    application.include_router(lecturer_router)
    application.include_router(room_router)
    application.include_router(course_class_router)
    application.include_router(teaching_assignment_router)
    application.include_router(lesson_period_router)
    application.include_router(class_schedule_router)
    application.include_router(class_session_router)
    application.include_router(exam_schedule_router)
    application.include_router(registration_period_router)
    application.include_router(enrollment_router)
    application.include_router(student_enrollment_router)
    application.include_router(attendance_router)
    application.include_router(grade_component_router)
    application.include_router(grade_router)
    application.include_router(import_router)
    application.include_router(notification_router)
    application.include_router(student_portal_router)
    application.include_router(lecturer_schedule_router)
    application.include_router(roster_export_router)
    application.add_exception_handler(NotificationError, notification_error_handler)
    return application


app = create_app()
