"""HTTP routes for the grading module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlmodel import Session

from app.modules.auth.domain.enums import Role
from app.modules.auth.presentation.http.dependencies import (
    CurrentUser,
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.presentation.http.classes.schemas_course_class import (
    CourseClassResponse,
)
from app.resources import (
    GradeComponentOperations,
    GradeOperations,
    ResourcesDependency,
    get_session,
)
from app.shared.resource_http import unwrap_resource

from .schemas_grade import (
    CreateGradeBody,
    GradeListResponse,
    GradeResponse,
    UpdateGradeBody,
)
from .schemas_grade_component import (
    CreateGradeComponentBody,
    GradeComponentListResponse,
    GradeComponentResponse,
    UpdateGradeComponentBody,
)

grade_router = APIRouter(
    prefix="/grades",
    tags=["Grade"],
    dependencies=[
        Depends(verify_request_origin),
        Depends(get_current_user),
        Depends(require_roles(Role.ADMIN, Role.ACADEMIC_AFFAIRS, Role.LECTURER)),
    ],
)
grade_write_access = [Depends(require_roles(Role.LECTURER))]


def get_grade_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> GradeOperations:
    return resources.grade_use_cases(session)


GradeDependency = Annotated[GradeOperations, Depends(get_grade_service)]


@grade_router.post(
    "/classes/{course_class_id}/finalize",
    response_model=CourseClassResponse,
    dependencies=grade_write_access,
)
def finalize_grades(
    course_class_id: UUID, service: GradeDependency, user: CurrentUser
) -> CourseClassResponse:
    result = service.finalize.execute(str(course_class_id), user.id)
    return CourseClassResponse.model_validate(unwrap_resource(result))


@grade_router.post(
    "",
    response_model=GradeResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=grade_write_access,
)
def create_grade(
    body: CreateGradeBody, service: GradeDependency, user: CurrentUser
) -> GradeResponse:
    return GradeResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump(), user.id))
    )


@grade_router.get("", response_model=GradeListResponse)
def list_grade(
    service: GradeDependency,
    user: CurrentUser,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> GradeListResponse:
    lecturer_id = user.id if user.role == Role.LECTURER else None
    items, total = service.list_page.execute(page, limit, lecturer_id)
    return GradeListResponse(
        items=[GradeResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@grade_router.get("/{enrollment_id}/{grade_component_id}", response_model=GradeResponse)
def get_grade(
    enrollment_id: UUID,
    grade_component_id: UUID,
    service: GradeDependency,
    user: CurrentUser,
) -> GradeResponse:
    return GradeResponse.model_validate(
        unwrap_resource(
            service.get.execute(
                (str(enrollment_id), str(grade_component_id)),
                user.id if user.role == Role.LECTURER else None,
            )
        )
    )


@grade_router.patch(
    "/{enrollment_id}/{grade_component_id}",
    response_model=GradeResponse,
    dependencies=grade_write_access,
)
def update_grade(
    enrollment_id: UUID,
    grade_component_id: UUID,
    body: UpdateGradeBody,
    service: GradeDependency,
    user: CurrentUser,
) -> GradeResponse:
    result = service.update.execute(
        (str(enrollment_id), str(grade_component_id)),
        body.model_dump(exclude_unset=True),
        user.id,
    )
    return GradeResponse.model_validate(unwrap_resource(result))


@grade_router.delete(
    "/{enrollment_id}/{grade_component_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=grade_write_access,
)
def delete_grade(
    enrollment_id: UUID,
    grade_component_id: UUID,
    service: GradeDependency,
    user: CurrentUser,
) -> Response:
    unwrap_resource(
        service.delete.execute((str(enrollment_id), str(grade_component_id)), user.id)
    )
    return Response(status_code=204)


grade_component_router = APIRouter(
    prefix="/grade-components",
    tags=["GradeComponent"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
grade_component_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_grade_component_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> GradeComponentOperations:
    return resources.grade_component_use_cases(session)


GradeComponentDependency = Annotated[
    GradeComponentOperations, Depends(get_grade_component_service)
]


@grade_component_router.post(
    "",
    response_model=GradeComponentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=grade_component_write_access,
)
def create_grade_component(
    body: CreateGradeComponentBody, service: GradeComponentDependency
) -> GradeComponentResponse:
    return GradeComponentResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@grade_component_router.get("", response_model=GradeComponentListResponse)
def list_grade_component(
    service: GradeComponentDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
) -> GradeComponentListResponse:
    items, total = service.list_page.execute(
        page, limit, str(course_class_id) if course_class_id is not None else None
    )
    return GradeComponentListResponse(
        items=[GradeComponentResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@grade_component_router.get("/{id}", response_model=GradeComponentResponse)
def get_grade_component(
    id: UUID, service: GradeComponentDependency
) -> GradeComponentResponse:
    return GradeComponentResponse.model_validate(
        unwrap_resource(service.get.execute((str(id),)))
    )


@grade_component_router.patch(
    "/{id}",
    response_model=GradeComponentResponse,
    dependencies=grade_component_write_access,
)
def update_grade_component(
    id: UUID, body: UpdateGradeComponentBody, service: GradeComponentDependency
) -> GradeComponentResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return GradeComponentResponse.model_validate(unwrap_resource(result))


@grade_component_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=grade_component_write_access,
)
def delete_grade_component(id: UUID, service: GradeComponentDependency) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)
