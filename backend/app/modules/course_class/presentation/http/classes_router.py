"""HTTP routes for the course class module."""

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
from app.modules.course_class.domain.types import CourseClassStatus
from app.modules.course_class.presentation.http.classes_schemas_course_class import (
    CourseClassListResponse,
    CourseClassResponse,
    CreateCourseClassBody,
    UpdateCourseClassBody,
)
from app.modules.course_class.presentation.http.classes_schemas_teaching_assignment import (
    CreateTeachingAssignmentBody,
    TeachingAssignmentListResponse,
    TeachingAssignmentResponse,
)
from app.resources import (
    CourseClassOperations,
    ResourcesDependency,
    TeachingAssignmentOperations,
    get_session,
)
from app.shared.resource_http import unwrap_resource

course_class_router = APIRouter(
    prefix="/course-classes",
    tags=["CourseClass"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
course_class_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_course_class_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> CourseClassOperations:
    return resources.course_class_use_cases(session)


CourseClassDependency = Annotated[
    CourseClassOperations, Depends(get_course_class_service)
]


@course_class_router.post(
    "",
    response_model=CourseClassResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=course_class_write_access,
)
def create_course_class(
    body: CreateCourseClassBody, service: CourseClassDependency
) -> CourseClassResponse:
    return CourseClassResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@course_class_router.get("", response_model=CourseClassListResponse)
def list_course_class(
    service: CourseClassDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_id: UUID | None = None,
    semester_id: UUID | None = None,
    status: CourseClassStatus | None = None,
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> CourseClassListResponse:
    items, total = service.list_page.execute(
        page,
        limit,
        course_id=str(course_id) if course_id else None,
        semester_id=str(semester_id) if semester_id else None,
        status=status.value if status else None,
        search=search,
    )
    return CourseClassListResponse(
        items=[CourseClassResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@course_class_router.get("/{id}", response_model=CourseClassResponse)
def get_course_class(id: UUID, service: CourseClassDependency) -> CourseClassResponse:
    return CourseClassResponse.model_validate(
        unwrap_resource(service.get.execute((str(id),)))
    )


@course_class_router.patch(
    "/{id}", response_model=CourseClassResponse, dependencies=course_class_write_access
)
def update_course_class(
    id: UUID, body: UpdateCourseClassBody, service: CourseClassDependency
) -> CourseClassResponse:
    result = service.update.execute((str(id),), body.model_dump(exclude_unset=True))
    return CourseClassResponse.model_validate(unwrap_resource(result))


@course_class_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=course_class_write_access,
)
def delete_course_class(id: UUID, service: CourseClassDependency) -> Response:
    unwrap_resource(service.delete.execute((str(id),)))
    return Response(status_code=204)


teaching_assignment_router = APIRouter(
    prefix="/teaching-assignments",
    tags=["TeachingAssignment"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
teaching_assignment_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


def get_teaching_assignment_service(
    resources: ResourcesDependency,
    session: Annotated[Session, Depends(get_session)],
) -> TeachingAssignmentOperations:
    return resources.teaching_assignment_use_cases(session)


TeachingAssignmentDependency = Annotated[
    TeachingAssignmentOperations, Depends(get_teaching_assignment_service)
]


@teaching_assignment_router.post(
    "",
    response_model=TeachingAssignmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=teaching_assignment_write_access,
)
def create_teaching_assignment(
    body: CreateTeachingAssignmentBody, service: TeachingAssignmentDependency
) -> TeachingAssignmentResponse:
    return TeachingAssignmentResponse.model_validate(
        unwrap_resource(service.create.execute(body.model_dump()))
    )


@teaching_assignment_router.get("", response_model=TeachingAssignmentListResponse)
def list_teaching_assignment(
    service: TeachingAssignmentDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
) -> TeachingAssignmentListResponse:
    items, total = service.list_page.execute(page, limit)
    return TeachingAssignmentListResponse(
        items=[TeachingAssignmentResponse.model_validate(item) for item in items],
        page=page,
        limit=limit,
        total=total,
    )


@teaching_assignment_router.get(
    "/{course_class_id}/{lecturer_id}", response_model=TeachingAssignmentResponse
)
def get_teaching_assignment(
    course_class_id: UUID, lecturer_id: UUID, service: TeachingAssignmentDependency
) -> TeachingAssignmentResponse:
    return TeachingAssignmentResponse.model_validate(
        unwrap_resource(service.get.execute((str(course_class_id), str(lecturer_id))))
    )


@teaching_assignment_router.delete(
    "/{course_class_id}/{lecturer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=teaching_assignment_write_access,
)
def delete_teaching_assignment(
    course_class_id: UUID, lecturer_id: UUID, service: TeachingAssignmentDependency
) -> Response:
    unwrap_resource(service.delete.execute((str(course_class_id), str(lecturer_id))))
    return Response(status_code=204)
