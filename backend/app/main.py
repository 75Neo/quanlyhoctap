"""Composition root for the FastAPI application and its runtime resources."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import Session
from starlette.concurrency import run_in_threadpool
from starlette.middleware.cors import CORSMiddleware

from app.container import AppContainer, LifespanState
from app.core.config import AppConfig, app_config
from app.core.database import create_database_engine
from app.core.redis import create_redis_client
from app.modules.academic.module import (
    build_calendar_commands,
    build_calendar_queries,
    build_course_commands,
    build_course_queries,
    build_curriculum_commands,
    build_curriculum_queries,
)
from app.modules.academic.presentation.http import (
    academic_year_router,
    course_router,
    curriculum_router,
    semester_router,
)
from app.modules.auth.infrastructure.adapters import (
    Argon2PasswordService,
    RedisSessionStore,
)
from app.modules.auth.module import (
    build_auth_commands,
    build_auth_queries,
    build_lecturer_profile_commands,
    build_lecturer_profile_queries,
    build_recovery_commands,
    build_recovery_queries,
    build_student_curriculum_usage,
    build_student_profile_commands,
    build_student_profile_queries,
)
from app.modules.auth.presentation.http import (
    auth_router,
    lecturer_router,
    recovery_router,
    student_router,
)
from app.modules.course_class.module import (
    build_attendance_commands,
    build_attendance_queries,
    build_class_schedule_commands,
    build_class_schedule_queries,
    build_class_session_commands,
    build_class_session_queries,
    build_course_class_commands,
    build_course_class_queries,
    build_exam_schedule_commands,
    build_exam_schedule_queries,
    build_lesson_period_commands,
    build_lesson_period_queries,
    build_room_commands,
    build_room_queries,
    build_teaching_assignment_commands,
    build_teaching_assignment_queries,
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
from app.modules.enrollment.module import (
    build_enrollment_commands,
    build_enrollment_queries,
    build_registration_period_commands,
    build_registration_period_queries,
)
from app.modules.enrollment.presentation.http import (
    enrollment_router,
    registration_period_router,
    student_enrollment_router,
)
from app.modules.grading.module import (
    build_grade_commands,
    build_grade_component_commands,
    build_grade_component_queries,
    build_grade_import_commands,
    build_grade_import_queries,
    build_grade_queries,
)
from app.modules.grading.presentation.http import (
    grade_component_router,
    grade_router,
    import_router,
)
from app.modules.notification.module import (
    build_notification_commands,
    build_notification_queries,
)
from app.modules.notification.presentation.http import notification_router
from app.modules.student_portal.module import build_student_portal_queries
from app.modules.student_portal.presentation.http import (
    lecturer_schedule_router,
    roster_export_router,
    student_portal_router,
)


def create_app(config: AppConfig | None = None) -> FastAPI:
    settings = config if config is not None else app_config

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncGenerator[LifespanState]:
        engine = create_database_engine(str(settings.database_url))
        redis_client = create_redis_client(str(settings.redis_url))
        try:
            passwords = await run_in_threadpool(Argon2PasswordService)
            sessions = RedisSessionStore(redis_client)

            # Cross-module collaborators are wired here, so no module builds another.
            def lecturer_get(session: Session):
                return build_lecturer_profile_queries(session).get

            def semester_get(session: Session):
                return build_calendar_queries(session).get_semester

            yield {
                "container": AppContainer(
                    config=settings,
                    database_engine=engine,
                    redis_client=redis_client,
                    curriculum_commands=lambda session: build_curriculum_commands(
                        session, build_student_curriculum_usage(session)
                    ),
                    curriculum_queries=build_curriculum_queries,
                    course_commands=build_course_commands,
                    course_queries=build_course_queries,
                    academic_calendar_commands=build_calendar_commands,
                    academic_calendar_queries=build_calendar_queries,
                    student_profile_commands=lambda session: (
                        build_student_profile_commands(
                            session, build_curriculum_queries(session).get_curriculum
                        )
                    ),
                    student_profile_queries=build_student_profile_queries,
                    lecturer_profile_commands=build_lecturer_profile_commands,
                    lecturer_profile_queries=build_lecturer_profile_queries,
                    auth_commands=lambda session: build_auth_commands(
                        session, sessions, passwords, settings
                    ),
                    auth_queries=lambda session: build_auth_queries(session, sessions),
                    recovery_commands=lambda session: build_recovery_commands(
                        session, sessions, passwords
                    ),
                    recovery_queries=lambda _session: build_recovery_queries(sessions),
                    room_commands=build_room_commands,
                    room_queries=build_room_queries,
                    course_class_commands=lambda session: build_course_class_commands(
                        session,
                        build_course_queries(session).get_course,
                        semester_get(session),
                        lecturer_get(session),
                    ),
                    course_class_queries=build_course_class_queries,
                    teaching_assignment_commands=lambda session: (
                        build_teaching_assignment_commands(
                            session, lecturer_get(session)
                        )
                    ),
                    teaching_assignment_queries=build_teaching_assignment_queries,
                    lesson_period_commands=build_lesson_period_commands,
                    lesson_period_queries=build_lesson_period_queries,
                    class_schedule_commands=build_class_schedule_commands,
                    class_schedule_queries=build_class_schedule_queries,
                    class_session_commands=lambda session: build_class_session_commands(
                        session, lecturer_get(session)
                    ),
                    class_session_queries=build_class_session_queries,
                    exam_schedule_commands=build_exam_schedule_commands,
                    exam_schedule_queries=build_exam_schedule_queries,
                    attendance_commands=lambda session: build_attendance_commands(
                        session,
                        build_enrollment_queries(session).get,
                        lecturer_get(session),
                    ),
                    attendance_queries=build_attendance_queries,
                    registration_period_commands=lambda session: (
                        build_registration_period_commands(
                            session, semester_get(session)
                        )
                    ),
                    registration_period_queries=build_registration_period_queries,
                    enrollment_commands=build_enrollment_commands,
                    enrollment_queries=build_enrollment_queries,
                    grade_component_commands=build_grade_component_commands,
                    grade_component_queries=build_grade_component_queries,
                    grade_commands=build_grade_commands,
                    grade_queries=build_grade_queries,
                    notification_commands=build_notification_commands,
                    notification_queries=build_notification_queries,
                    student_portal_queries=build_student_portal_queries,
                    grade_import_commands=lambda session: build_grade_import_commands(
                        session, redis_client
                    ),
                    grade_import_queries=lambda session: build_grade_import_queries(
                        session, redis_client
                    ),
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
    return application


app = create_app()
