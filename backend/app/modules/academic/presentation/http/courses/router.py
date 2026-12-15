from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.academic.application.commands.courses.add_course_prerequisite import (
    AddCoursePrerequisite,
)
from app.modules.academic.application.commands.courses.create_course import CreateCourse
from app.modules.academic.application.commands.courses.delete_course import DeleteCourse
from app.modules.academic.application.commands.courses.remove_course_prerequisite import (
    RemoveCoursePrerequisite,
)
from app.modules.academic.application.commands.courses.update_course import UpdateCourse
from app.modules.academic.application.commands.courses.update_course_prerequisite import (
    UpdateCoursePrerequisite,
)
from app.modules.academic.application.queries.courses.get_course import GetCourse
from app.modules.academic.application.queries.courses.list_course_prerequisites import (
    ListCoursePrerequisites,
)
from app.modules.academic.application.queries.courses.list_courses import ListCourses
from app.modules.academic.domain.types import CourseStatus
from app.modules.academic.presentation.http.courses.errors import unwrap_result
from app.modules.academic.presentation.http.courses.schemas import (
    AddCoursePrerequisiteBody,
    CourseListResponse,
    CoursePrerequisiteResponse,
    CourseResponse,
    CreateCourseBody,
    UpdateCourseBody,
    UpdateCoursePrerequisiteBody,
)
from app.modules.academic.presentation.http.dependencies import (
    CourseCommandsDependency,
    CourseQueriesDependency,
)
from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    get_current_user,
    require_roles,
    verify_request_origin,
)

course_router = APIRouter(
    prefix="/courses",
    tags=["Courses"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)

_write_dependencies = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@course_router.post(
    "",
    response_model=CourseResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def create_course(
    body: CreateCourseBody, commands: CourseCommandsDependency
) -> CourseResponse:
    course = unwrap_result(
        commands.create_course.handle(CreateCourse(**body.model_dump()))
    )
    return CourseResponse.model_validate(course)


@course_router.get("", response_model=CourseListResponse)
def list_courses(
    queries: CourseQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[CourseStatus | None, Query(alias="status")] = None,
    search: str | None = Query(default=None, max_length=200),
) -> CourseListResponse:
    listed = queries.list_courses.handle(
        ListCourses(page, limit, status_filter, search)
    )
    return CourseListResponse(
        items=[CourseResponse.model_validate(course) for course in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@course_router.get("/{course_id}", response_model=CourseResponse)
def get_course(course_id: UUID, queries: CourseQueriesDependency) -> CourseResponse:
    course = unwrap_result(queries.get_course.handle(GetCourse(str(course_id))))
    return CourseResponse.model_validate(course)


@course_router.patch(
    "/{course_id}", response_model=CourseResponse, dependencies=_write_dependencies
)
def update_course(
    course_id: UUID, body: UpdateCourseBody, commands: CourseCommandsDependency
) -> CourseResponse:
    course = unwrap_result(
        commands.update_course.handle(
            UpdateCourse(id=str(course_id), **body.model_dump(exclude_unset=True))
        )
    )
    return CourseResponse.model_validate(course)


@course_router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def delete_course(course_id: UUID, commands: CourseCommandsDependency) -> Response:
    unwrap_result(commands.delete_course.handle(DeleteCourse(str(course_id))))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@course_router.get(
    "/{course_id}/prerequisites", response_model=list[CoursePrerequisiteResponse]
)
def list_course_prerequisites(
    course_id: UUID, queries: CourseQueriesDependency
) -> list[CoursePrerequisiteResponse]:
    prerequisites = unwrap_result(
        queries.list_prerequisites.handle(ListCoursePrerequisites(str(course_id)))
    )
    return [CoursePrerequisiteResponse.model_validate(item) for item in prerequisites]


@course_router.post(
    "/{course_id}/prerequisites",
    response_model=CoursePrerequisiteResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def add_course_prerequisite(
    course_id: UUID,
    body: AddCoursePrerequisiteBody,
    commands: CourseCommandsDependency,
) -> CoursePrerequisiteResponse:
    prerequisite = unwrap_result(
        commands.add_prerequisite.handle(
            AddCoursePrerequisite(
                str(course_id), str(body.prerequisite_course_id), body.minimum_grade
            )
        )
    )
    return CoursePrerequisiteResponse.model_validate(prerequisite)


@course_router.patch(
    "/{course_id}/prerequisites/{prerequisite_id}",
    response_model=CoursePrerequisiteResponse,
    dependencies=_write_dependencies,
)
def update_course_prerequisite(
    course_id: UUID,
    prerequisite_id: UUID,
    body: UpdateCoursePrerequisiteBody,
    commands: CourseCommandsDependency,
) -> CoursePrerequisiteResponse:
    prerequisite = unwrap_result(
        commands.update_prerequisite.handle(
            UpdateCoursePrerequisite(
                str(course_id), str(prerequisite_id), body.minimum_grade
            )
        )
    )
    return CoursePrerequisiteResponse.model_validate(prerequisite)


@course_router.delete(
    "/{course_id}/prerequisites/{prerequisite_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def remove_course_prerequisite(
    course_id: UUID, prerequisite_id: UUID, commands: CourseCommandsDependency
) -> Response:
    unwrap_result(
        commands.remove_prerequisite.handle(
            RemoveCoursePrerequisite(str(course_id), str(prerequisite_id))
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
