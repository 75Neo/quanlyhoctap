"""HTTP routes for the schedule module."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.application.commands.schedules.create_class_schedule import (
    CreateClassSchedule,
)
from app.modules.course_class.application.commands.schedules.create_class_session import (
    CreateClassSession,
)
from app.modules.course_class.application.commands.schedules.create_exam_schedule import (
    CreateExamSchedule,
)
from app.modules.course_class.application.commands.schedules.create_lesson_period import (
    CreateLessonPeriod,
)
from app.modules.course_class.application.commands.schedules.delete_class_schedule import (
    DeleteClassSchedule,
)
from app.modules.course_class.application.commands.schedules.delete_class_session import (
    DeleteClassSession,
)
from app.modules.course_class.application.commands.schedules.delete_exam_schedule import (
    DeleteExamSchedule,
)
from app.modules.course_class.application.commands.schedules.delete_lesson_period import (
    DeleteLessonPeriod,
)
from app.modules.course_class.application.commands.schedules.update_class_schedule import (
    UpdateClassSchedule,
)
from app.modules.course_class.application.commands.schedules.update_class_session import (
    UpdateClassSession,
)
from app.modules.course_class.application.commands.schedules.update_exam_schedule import (
    UpdateExamSchedule,
)
from app.modules.course_class.application.commands.schedules.update_lesson_period import (
    UpdateLessonPeriod,
)
from app.modules.course_class.application.queries.schedules.get_class_schedule import (
    GetClassSchedule,
)
from app.modules.course_class.application.queries.schedules.get_class_session import (
    GetClassSession,
)
from app.modules.course_class.application.queries.schedules.get_exam_schedule import (
    GetExamSchedule,
)
from app.modules.course_class.application.queries.schedules.get_lesson_period import (
    GetLessonPeriod,
)
from app.modules.course_class.application.queries.schedules.list_class_schedules import (
    ListClassSchedules,
)
from app.modules.course_class.application.queries.schedules.list_class_sessions import (
    ListClassSessions,
)
from app.modules.course_class.application.queries.schedules.list_exam_schedules import (
    ListExamSchedules,
)
from app.modules.course_class.application.queries.schedules.list_lesson_periods import (
    ListLessonPeriods,
)
from app.modules.course_class.presentation.http.dependencies import (
    ClassScheduleCommandsDependency,
    ClassScheduleQueriesDependency,
    ClassSessionCommandsDependency,
    ClassSessionQueriesDependency,
    ExamScheduleCommandsDependency,
    ExamScheduleQueriesDependency,
    LessonPeriodCommandsDependency,
    LessonPeriodQueriesDependency,
)
from app.modules.course_class.presentation.http.schedules.class_schedule_schemas import (
    ClassScheduleListResponse,
    ClassScheduleResponse,
    CreateClassScheduleBody,
    UpdateClassScheduleBody,
)
from app.modules.course_class.presentation.http.schedules.class_session_schemas import (
    ClassSessionListResponse,
    ClassSessionResponse,
    CreateClassSessionBody,
    UpdateClassSessionBody,
)
from app.modules.course_class.presentation.http.schedules.exam_schedule_schemas import (
    CreateExamScheduleBody,
    ExamScheduleListResponse,
    ExamScheduleResponse,
    UpdateExamScheduleBody,
)
from app.modules.course_class.presentation.http.schedules.lesson_period_schemas import (
    CreateLessonPeriodBody,
    LessonPeriodListResponse,
    LessonPeriodResponse,
    UpdateLessonPeriodBody,
)
from app.shared.http import unwrap_resource

class_schedule_router = APIRouter(
    prefix="/class-schedules",
    tags=["ClassSchedule"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
class_schedule_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@class_schedule_router.post(
    "",
    response_model=ClassScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=class_schedule_write_access,
)
def create_class_schedule(
    body: CreateClassScheduleBody, commands: ClassScheduleCommandsDependency
) -> ClassScheduleResponse:
    return ClassScheduleResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateClassSchedule(body.model_dump())))
    )


@class_schedule_router.get("", response_model=ClassScheduleListResponse)
def list_class_schedule(
    queries: ClassScheduleQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
) -> ClassScheduleListResponse:
    listed = queries.list_page.handle(
        ListClassSchedules(
            page, limit, str(course_class_id) if course_class_id else None
        )
    )
    return ClassScheduleListResponse(
        items=[ClassScheduleResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@class_schedule_router.get("/{id}", response_model=ClassScheduleResponse)
def get_class_schedule(
    id: UUID, queries: ClassScheduleQueriesDependency
) -> ClassScheduleResponse:
    return ClassScheduleResponse.model_validate(
        unwrap_resource(queries.get.handle(GetClassSchedule((str(id),))))
    )


@class_schedule_router.patch(
    "/{id}",
    response_model=ClassScheduleResponse,
    dependencies=class_schedule_write_access,
)
def update_class_schedule(
    id: UUID, body: UpdateClassScheduleBody, commands: ClassScheduleCommandsDependency
) -> ClassScheduleResponse:
    result = commands.update.handle(
        UpdateClassSchedule((str(id),), body.model_dump(exclude_unset=True))
    )
    return ClassScheduleResponse.model_validate(unwrap_resource(result))


@class_schedule_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=class_schedule_write_access,
)
def delete_class_schedule(
    id: UUID, commands: ClassScheduleCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteClassSchedule((str(id),))))
    return Response(status_code=204)


class_session_router = APIRouter(
    prefix="/class-sessions",
    tags=["ClassSession"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
class_session_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@class_session_router.post(
    "",
    response_model=ClassSessionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=class_session_write_access,
)
def create_class_session(
    body: CreateClassSessionBody, commands: ClassSessionCommandsDependency
) -> ClassSessionResponse:
    return ClassSessionResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateClassSession(body.model_dump())))
    )


@class_session_router.get("", response_model=ClassSessionListResponse)
def list_class_session(
    queries: ClassSessionQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
) -> ClassSessionListResponse:
    listed = queries.list_page.handle(
        ListClassSessions(
            page, limit, str(course_class_id) if course_class_id else None
        )
    )
    return ClassSessionListResponse(
        items=[ClassSessionResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@class_session_router.get("/{id}", response_model=ClassSessionResponse)
def get_class_session(
    id: UUID, queries: ClassSessionQueriesDependency
) -> ClassSessionResponse:
    return ClassSessionResponse.model_validate(
        unwrap_resource(queries.get.handle(GetClassSession((str(id),))))
    )


@class_session_router.patch(
    "/{id}",
    response_model=ClassSessionResponse,
    dependencies=class_session_write_access,
)
def update_class_session(
    id: UUID, body: UpdateClassSessionBody, commands: ClassSessionCommandsDependency
) -> ClassSessionResponse:
    result = commands.update.handle(
        UpdateClassSession((str(id),), body.model_dump(exclude_unset=True))
    )
    return ClassSessionResponse.model_validate(unwrap_resource(result))


@class_session_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=class_session_write_access,
)
def delete_class_session(
    id: UUID, commands: ClassSessionCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteClassSession((str(id),))))
    return Response(status_code=204)


exam_schedule_router = APIRouter(
    prefix="/exam-schedules",
    tags=["ExamSchedule"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
exam_schedule_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@exam_schedule_router.post(
    "",
    response_model=ExamScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=exam_schedule_write_access,
)
def create_exam_schedule(
    body: CreateExamScheduleBody, commands: ExamScheduleCommandsDependency
) -> ExamScheduleResponse:
    return ExamScheduleResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateExamSchedule(body.model_dump())))
    )


@exam_schedule_router.get("", response_model=ExamScheduleListResponse)
def list_exam_schedule(
    queries: ExamScheduleQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
) -> ExamScheduleListResponse:
    listed = queries.list_page.handle(
        ListExamSchedules(
            page, limit, str(course_class_id) if course_class_id else None
        )
    )
    return ExamScheduleListResponse(
        items=[ExamScheduleResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@exam_schedule_router.get("/{id}", response_model=ExamScheduleResponse)
def get_exam_schedule(
    id: UUID, queries: ExamScheduleQueriesDependency
) -> ExamScheduleResponse:
    return ExamScheduleResponse.model_validate(
        unwrap_resource(queries.get.handle(GetExamSchedule((str(id),))))
    )


@exam_schedule_router.patch(
    "/{id}",
    response_model=ExamScheduleResponse,
    dependencies=exam_schedule_write_access,
)
def update_exam_schedule(
    id: UUID, body: UpdateExamScheduleBody, commands: ExamScheduleCommandsDependency
) -> ExamScheduleResponse:
    result = commands.update.handle(
        UpdateExamSchedule((str(id),), body.model_dump(exclude_unset=True))
    )
    return ExamScheduleResponse.model_validate(unwrap_resource(result))


@exam_schedule_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=exam_schedule_write_access,
)
def delete_exam_schedule(
    id: UUID, commands: ExamScheduleCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteExamSchedule((str(id),))))
    return Response(status_code=204)


lesson_period_router = APIRouter(
    prefix="/lesson-periods",
    tags=["LessonPeriod"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
lesson_period_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@lesson_period_router.post(
    "",
    response_model=LessonPeriodResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=lesson_period_write_access,
)
def create_lesson_period(
    body: CreateLessonPeriodBody, commands: LessonPeriodCommandsDependency
) -> LessonPeriodResponse:
    return LessonPeriodResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateLessonPeriod(body.model_dump())))
    )


@lesson_period_router.get("", response_model=LessonPeriodListResponse)
def list_lesson_period(
    queries: LessonPeriodQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> LessonPeriodListResponse:
    listed = queries.list_page.handle(ListLessonPeriods(page, limit, search=search))
    return LessonPeriodListResponse(
        items=[LessonPeriodResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@lesson_period_router.get("/{period_no}", response_model=LessonPeriodResponse)
def get_lesson_period(
    period_no: int, queries: LessonPeriodQueriesDependency
) -> LessonPeriodResponse:
    return LessonPeriodResponse.model_validate(
        unwrap_resource(queries.get.handle(GetLessonPeriod((str(period_no),))))
    )


@lesson_period_router.patch(
    "/{period_no}",
    response_model=LessonPeriodResponse,
    dependencies=lesson_period_write_access,
)
def update_lesson_period(
    period_no: int,
    body: UpdateLessonPeriodBody,
    commands: LessonPeriodCommandsDependency,
) -> LessonPeriodResponse:
    result = commands.update.handle(
        UpdateLessonPeriod((str(period_no),), body.model_dump(exclude_unset=True))
    )
    return LessonPeriodResponse.model_validate(unwrap_resource(result))


@lesson_period_router.delete(
    "/{period_no}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=lesson_period_write_access,
)
def delete_lesson_period(
    period_no: int, commands: LessonPeriodCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteLessonPeriod((str(period_no),))))
    return Response(status_code=204)
