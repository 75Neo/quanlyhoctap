"""HTTP routes for the course class module."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.application.commands.classes.create_course_class import (
    CreateCourseClass,
)
from app.modules.course_class.application.commands.classes.create_teaching_assignment import (
    CreateTeachingAssignment,
)
from app.modules.course_class.application.commands.classes.delete_course_class import (
    DeleteCourseClass,
)
from app.modules.course_class.application.commands.classes.delete_teaching_assignment import (
    DeleteTeachingAssignment,
)
from app.modules.course_class.application.commands.classes.update_course_class import (
    UpdateCourseClass,
)
from app.modules.course_class.application.queries.classes.get_course_class import (
    GetCourseClass,
)
from app.modules.course_class.application.queries.classes.get_teaching_assignment import (
    GetTeachingAssignment,
)
from app.modules.course_class.application.queries.classes.list_course_classes import (
    ListCourseClasses,
)
from app.modules.course_class.application.queries.classes.list_teaching_assignments import (
    ListTeachingAssignments,
)
from app.modules.course_class.domain.types import CourseClassStatus
from app.modules.course_class.presentation.http.classes.course_class_schemas import (
    CourseClassListResponse,
    CourseClassResponse,
    CreateCourseClassBody,
    UpdateCourseClassBody,
)
from app.modules.course_class.presentation.http.classes.teaching_assignment_schemas import (
    CreateTeachingAssignmentBody,
    TeachingAssignmentListResponse,
    TeachingAssignmentResponse,
)
from app.modules.course_class.presentation.http.dependencies import (
    CourseClassCommandsDependency,
    CourseClassQueriesDependency,
    TeachingAssignmentCommandsDependency,
    TeachingAssignmentQueriesDependency,
)
from app.shared.http import unwrap_resource

course_class_router = APIRouter(
    prefix="/course-classes",
    tags=["CourseClass"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
course_class_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@course_class_router.post(
    "",
    response_model=CourseClassResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=course_class_write_access,
)
def create_course_class(
    body: CreateCourseClassBody, commands: CourseClassCommandsDependency
) -> CourseClassResponse:
    return CourseClassResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateCourseClass(body.model_dump())))
    )


@course_class_router.get("", response_model=CourseClassListResponse)
def list_course_class(
    queries: CourseClassQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_id: UUID | None = None,
    semester_id: UUID | None = None,
    status: CourseClassStatus | None = None,
    search: str | None = Query(default=None, min_length=1, max_length=100),
) -> CourseClassListResponse:
    listed = queries.list_page.handle(
        ListCourseClasses(
            page,
            limit,
            course_id=str(course_id) if course_id else None,
            semester_id=str(semester_id) if semester_id else None,
            status=status.value if status else None,
            search=search,
        )
    )
    return CourseClassListResponse(
        items=[CourseClassResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@course_class_router.get("/{id}", response_model=CourseClassResponse)
def get_course_class(
    id: UUID, queries: CourseClassQueriesDependency
) -> CourseClassResponse:
    return CourseClassResponse.model_validate(
        unwrap_resource(queries.get.handle(GetCourseClass((str(id),))))
    )


@course_class_router.patch(
    "/{id}", response_model=CourseClassResponse, dependencies=course_class_write_access
)
def update_course_class(
    id: UUID, body: UpdateCourseClassBody, commands: CourseClassCommandsDependency
) -> CourseClassResponse:
    result = commands.update.handle(
        UpdateCourseClass((str(id),), body.model_dump(exclude_unset=True))
    )
    return CourseClassResponse.model_validate(unwrap_resource(result))


@course_class_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=course_class_write_access,
)
def delete_course_class(id: UUID, commands: CourseClassCommandsDependency) -> Response:
    unwrap_resource(commands.delete.handle(DeleteCourseClass((str(id),))))
    return Response(status_code=204)


teaching_assignment_router = APIRouter(
    prefix="/teaching-assignments",
    tags=["TeachingAssignment"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
teaching_assignment_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@teaching_assignment_router.post(
    "",
    response_model=TeachingAssignmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=teaching_assignment_write_access,
)
def create_teaching_assignment(
    body: CreateTeachingAssignmentBody, commands: TeachingAssignmentCommandsDependency
) -> TeachingAssignmentResponse:
    return TeachingAssignmentResponse.model_validate(
        unwrap_resource(
            commands.create.handle(CreateTeachingAssignment(body.model_dump()))
        )
    )


@teaching_assignment_router.get("", response_model=TeachingAssignmentListResponse)
def list_teaching_assignment(
    queries: TeachingAssignmentQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
    lecturer_id: UUID | None = None,
) -> TeachingAssignmentListResponse:
    listed = queries.list_page.handle(
        ListTeachingAssignments(
            page,
            limit,
            course_class_id=str(course_class_id) if course_class_id else None,
            lecturer_id=str(lecturer_id) if lecturer_id else None,
        )
    )
    return TeachingAssignmentListResponse(
        items=[
            TeachingAssignmentResponse.model_validate(item) for item in listed.items
        ],
        page=page,
        limit=limit,
        total=listed.total,
    )


@teaching_assignment_router.get(
    "/{course_class_id}/{lecturer_id}", response_model=TeachingAssignmentResponse
)
def get_teaching_assignment(
    course_class_id: UUID,
    lecturer_id: UUID,
    queries: TeachingAssignmentQueriesDependency,
) -> TeachingAssignmentResponse:
    return TeachingAssignmentResponse.model_validate(
        unwrap_resource(
            queries.get.handle(
                GetTeachingAssignment((str(course_class_id), str(lecturer_id)))
            )
        )
    )


@teaching_assignment_router.delete(
    "/{course_class_id}/{lecturer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=teaching_assignment_write_access,
)
def delete_teaching_assignment(
    course_class_id: UUID,
    lecturer_id: UUID,
    commands: TeachingAssignmentCommandsDependency,
) -> Response:
    unwrap_resource(
        commands.delete.handle(
            DeleteTeachingAssignment((str(course_class_id), str(lecturer_id)))
        )
    )
    return Response(status_code=204)
