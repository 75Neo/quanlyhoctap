"""HTTP routes for the schedule module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.presentation.http.schedules_schemas_class_schedule import (
    ClassScheduleListResponse,
    ClassScheduleResponse,
    CreateClassScheduleBody,
    UpdateClassScheduleBody,
)
from app.modules.course_class.presentation.http.schedules_schemas_class_session import (
    ClassSessionListResponse,
    ClassSessionResponse,
    CreateClassSessionBody,
    UpdateClassSessionBody,
)
from app.modules.course_class.presentation.http.schedules_schemas_exam_schedule import (
    CreateExamScheduleBody,
    ExamScheduleListResponse,
    ExamScheduleResponse,
    UpdateExamScheduleBody,
)
from app.modules.course_class.presentation.http.schedules_schemas_lesson_period import (
    CreateLessonPeriodBody,
    LessonPeriodListResponse,
    LessonPeriodResponse,
    UpdateLessonPeriodBody,
)
from app.resources import (
    ClassScheduleOperations,
    ClassSessionOperations,
    ExamScheduleOperations,
    LessonPeriodOperations,
    ResourcesDependency,
    get_session,
)
from app.shared.resource_http import unwrap_resource

class_schedule_router = APIRouter(
    prefix="/class-schedules",
    tags=["ClassSchedule"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
class_schedule_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_class_schedule_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> ClassScheduleOperations:
    return resources.class_schedule_use_cases(session)


ClassScheduleDependency = Annotated[
    ClassScheduleOperations, Depends(get_class_schedule_service)
]


@class_schedule_router.post(
    "",
    response_model=ClassScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=class_schedule_write_access,
)
def create_class_schedule(
    body: CreateClassScheduleBody, service: ClassScheduleDependency
) -> ClassScheduleResponse:
    return ClassScheduleResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@class_schedule_router.get("", response_model=ClassScheduleListResponse)
def list_class_schedule(
    service: ClassScheduleDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> ClassScheduleListResponse:
    items, total = service.list_page.execute(page, limit)
    return ClassScheduleListResponse(
        items=[ClassScheduleResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@class_schedule_router.get("/{id}", response_model=ClassScheduleResponse)
def get_class_schedule(
    id: UUID, service: ClassScheduleDependency
) -> ClassScheduleResponse:
    return ClassScheduleResponse.model_validate(
        unwrap_resource(service.get.execute((str(id),)))
    )


@class_schedule_router.patch(
    "/{id}",
    response_model=ClassScheduleResponse,
    dependencies=class_schedule_write_access,
)
def update_class_schedule(
    id: UUID, body: UpdateClassScheduleBody, service: ClassScheduleDependency
) -> ClassScheduleResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return ClassScheduleResponse.model_validate(unwrap_resource(result))


@class_schedule_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=class_schedule_write_access,
)
def delete_class_schedule(id: UUID, service: ClassScheduleDependency) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)


class_session_router = APIRouter(
    prefix="/class-sessions",
    tags=["ClassSession"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
class_session_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_class_session_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> ClassSessionOperations:
    return resources.class_session_use_cases(session)


ClassSessionDependency = Annotated[
    ClassSessionOperations, Depends(get_class_session_service)
]


@class_session_router.post(
    "",
    response_model=ClassSessionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=class_session_write_access,
)
def create_class_session(
    body: CreateClassSessionBody, service: ClassSessionDependency
) -> ClassSessionResponse:
    return ClassSessionResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@class_session_router.get("", response_model=ClassSessionListResponse)
def list_class_session(
    service: ClassSessionDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> ClassSessionListResponse:
    items, total = service.list_page.execute(page, limit)
    return ClassSessionListResponse(
        items=[ClassSessionResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@class_session_router.get("/{id}", response_model=ClassSessionResponse)
def get_class_session(
    id: UUID, service: ClassSessionDependency
) -> ClassSessionResponse:
    return ClassSessionResponse.model_validate(
        unwrap_resource(service.get.execute((str(id),)))
    )


@class_session_router.patch(
    "/{id}",
    response_model=ClassSessionResponse,
    dependencies=class_session_write_access,
)
def update_class_session(
    id: UUID, body: UpdateClassSessionBody, service: ClassSessionDependency
) -> ClassSessionResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return ClassSessionResponse.model_validate(unwrap_resource(result))


@class_session_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=class_session_write_access,
)
def delete_class_session(id: UUID, service: ClassSessionDependency) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)


exam_schedule_router = APIRouter(
    prefix="/exam-schedules",
    tags=["ExamSchedule"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
exam_schedule_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_exam_schedule_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> ExamScheduleOperations:
    return resources.exam_schedule_use_cases(session)


ExamScheduleDependency = Annotated[
    ExamScheduleOperations, Depends(get_exam_schedule_service)
]


@exam_schedule_router.post(
    "",
    response_model=ExamScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=exam_schedule_write_access,
)
def create_exam_schedule(
    body: CreateExamScheduleBody, service: ExamScheduleDependency
) -> ExamScheduleResponse:
    return ExamScheduleResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@exam_schedule_router.get("", response_model=ExamScheduleListResponse)
def list_exam_schedule(
    service: ExamScheduleDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> ExamScheduleListResponse:
    items, total = service.list_page.execute(page, limit)
    return ExamScheduleListResponse(
        items=[ExamScheduleResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@exam_schedule_router.get("/{id}", response_model=ExamScheduleResponse)
def get_exam_schedule(
    id: UUID, service: ExamScheduleDependency
) -> ExamScheduleResponse:
    return ExamScheduleResponse.model_validate(
        unwrap_resource(service.get.execute((str(id),)))
    )


@exam_schedule_router.patch(
    "/{id}",
    response_model=ExamScheduleResponse,
    dependencies=exam_schedule_write_access,
)
def update_exam_schedule(
    id: UUID, body: UpdateExamScheduleBody, service: ExamScheduleDependency
) -> ExamScheduleResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return ExamScheduleResponse.model_validate(unwrap_resource(result))


@exam_schedule_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=exam_schedule_write_access,
)
def delete_exam_schedule(id: UUID, service: ExamScheduleDependency) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)


lesson_period_router = APIRouter(
    prefix="/lesson-periods",
    tags=["LessonPeriod"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
lesson_period_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_lesson_period_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> LessonPeriodOperations:
    return resources.lesson_period_use_cases(session)


LessonPeriodDependency = Annotated[
    LessonPeriodOperations, Depends(get_lesson_period_service)
]


@lesson_period_router.post(
    "",
    response_model=LessonPeriodResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=lesson_period_write_access,
)
def create_lesson_period(
    body: CreateLessonPeriodBody, service: LessonPeriodDependency
) -> LessonPeriodResponse:
    return LessonPeriodResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@lesson_period_router.get("", response_model=LessonPeriodListResponse)
def list_lesson_period(
    service: LessonPeriodDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> LessonPeriodListResponse:
    items, total = service.list_page.execute(page, limit)
    return LessonPeriodListResponse(
        items=[LessonPeriodResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@lesson_period_router.get("/{period_no}", response_model=LessonPeriodResponse)
def get_lesson_period(
    period_no: int, service: LessonPeriodDependency
) -> LessonPeriodResponse:
    return LessonPeriodResponse.model_validate(
        unwrap_resource(service.get.execute((str(period_no),)))
    )


@lesson_period_router.patch(
    "/{period_no}",
    response_model=LessonPeriodResponse,
    dependencies=lesson_period_write_access,
)
def update_lesson_period(
    period_no: int, body: UpdateLessonPeriodBody, service: LessonPeriodDependency
) -> LessonPeriodResponse:
    result = service.update.execute(
        (str(period_no),), body.model_dump(exclude_unset=True)
    )
    return LessonPeriodResponse.model_validate(unwrap_resource(result))


@lesson_period_router.delete(
    "/{period_no}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=lesson_period_write_access,
)
def delete_lesson_period(period_no: int, service: LessonPeriodDependency) -> Response:
    unwrap_resource(service.delete.execute((str(period_no),)))
    return Response(status_code=204)
