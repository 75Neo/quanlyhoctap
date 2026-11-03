"""HTTP routes for the grading module."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    CurrentUser,
    get_current_user,
    require_roles,
    verify_request_origin,
)
from app.modules.course_class.http_api import CourseClassResponse
from app.modules.grading.application.commands.grade_components.create_grade_component import (
    CreateGradeComponent,
)
from app.modules.grading.application.commands.grade_components.delete_grade_component import (
    DeleteGradeComponent,
)
from app.modules.grading.application.commands.grade_components.update_grade_component import (
    UpdateGradeComponent,
)
from app.modules.grading.application.commands.grades.create_grade import CreateGrade
from app.modules.grading.application.commands.grades.delete_grade import DeleteGrade
from app.modules.grading.application.commands.grades.finalize_grades import (
    FinalizeGrades,
)
from app.modules.grading.application.commands.grades.update_grade import UpdateGrade
from app.modules.grading.application.queries.grade_components.get_grade_component import (
    GetGradeComponent,
)
from app.modules.grading.application.queries.grade_components.list_grade_components import (
    ListGradeComponents,
)
from app.modules.grading.application.queries.grades.get_grade import GetGrade
from app.modules.grading.application.queries.grades.list_grades import ListGrades
from app.modules.grading.presentation.http.dependencies import (
    GradeCommandsDependency,
    GradeComponentCommandsDependency,
    GradeComponentQueriesDependency,
    GradeQueriesDependency,
)
from app.modules.grading.presentation.http.grades.grade_component_schemas import (
    CreateGradeComponentBody,
    GradeComponentListResponse,
    GradeComponentResponse,
    UpdateGradeComponentBody,
)
from app.modules.grading.presentation.http.grades.grade_schemas import (
    CreateGradeBody,
    GradeListResponse,
    GradeResponse,
    UpdateGradeBody,
)
from app.shared.http import unwrap_resource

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


@grade_router.post(
    "/classes/{course_class_id}/finalize",
    response_model=CourseClassResponse,
    dependencies=grade_write_access,
)
def finalize_grades(
    course_class_id: UUID, commands: GradeCommandsDependency, user: CurrentUser
) -> CourseClassResponse:
    result = commands.finalize.handle(FinalizeGrades(str(course_class_id), user.id))
    return CourseClassResponse.model_validate(unwrap_resource(result))


@grade_router.post(
    "",
    response_model=GradeResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=grade_write_access,
)
def create_grade(
    body: CreateGradeBody, commands: GradeCommandsDependency, user: CurrentUser
) -> GradeResponse:
    return GradeResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateGrade(body.model_dump(), user.id)))
    )


@grade_router.get("", response_model=GradeListResponse)
def list_grade(
    queries: GradeQueriesDependency,
    user: CurrentUser,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
) -> GradeListResponse:
    lecturer_id = user.id if user.role == Role.LECTURER else None
    listed = queries.list_page.handle(
        ListGrades(
            page,
            limit,
            lecturer_id,
            str(course_class_id) if course_class_id else None,
        )
    )
    return GradeListResponse(
        items=[GradeResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@grade_router.get("/{enrollment_id}/{grade_component_id}", response_model=GradeResponse)
def get_grade(
    enrollment_id: UUID,
    grade_component_id: UUID,
    queries: GradeQueriesDependency,
    user: CurrentUser,
) -> GradeResponse:
    return GradeResponse.model_validate(
        unwrap_resource(
            queries.get.handle(
                GetGrade(
                    (str(enrollment_id), str(grade_component_id)),
                    user.id if user.role == Role.LECTURER else None,
                )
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
    commands: GradeCommandsDependency,
    user: CurrentUser,
) -> GradeResponse:
    result = commands.update.handle(
        UpdateGrade(
            (str(enrollment_id), str(grade_component_id)),
            body.model_dump(exclude_unset=True),
            user.id,
        )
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
    commands: GradeCommandsDependency,
    user: CurrentUser,
) -> Response:
    unwrap_resource(
        commands.delete.handle(
            DeleteGrade((str(enrollment_id), str(grade_component_id)), user.id)
        )
    )
    return Response(status_code=204)


grade_component_router = APIRouter(
    prefix="/grade-components",
    tags=["GradeComponent"],
    dependencies=[Depends(verify_request_origin), Depends(get_current_user)],
)
grade_component_write_access = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]


@grade_component_router.post(
    "",
    response_model=GradeComponentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=grade_component_write_access,
)
def create_grade_component(
    body: CreateGradeComponentBody, commands: GradeComponentCommandsDependency
) -> GradeComponentResponse:
    return GradeComponentResponse.model_validate(
        unwrap_resource(commands.create.handle(CreateGradeComponent(body.model_dump())))
    )


@grade_component_router.get("", response_model=GradeComponentListResponse)
def list_grade_component(
    queries: GradeComponentQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    course_class_id: UUID | None = None,
) -> GradeComponentListResponse:
    listed = queries.list_page.handle(
        ListGradeComponents(
            page, limit, str(course_class_id) if course_class_id is not None else None
        )
    )
    return GradeComponentListResponse(
        items=[GradeComponentResponse.model_validate(item) for item in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@grade_component_router.get("/{id}", response_model=GradeComponentResponse)
def get_grade_component(
    id: UUID, queries: GradeComponentQueriesDependency
) -> GradeComponentResponse:
    return GradeComponentResponse.model_validate(
        unwrap_resource(queries.get.handle(GetGradeComponent((str(id),))))
    )


@grade_component_router.patch(
    "/{id}",
    response_model=GradeComponentResponse,
    dependencies=grade_component_write_access,
)
def update_grade_component(
    id: UUID, body: UpdateGradeComponentBody, commands: GradeComponentCommandsDependency
) -> GradeComponentResponse:
    result = commands.update.handle(
        UpdateGradeComponent((str(id),), body.model_dump(exclude_unset=True))
    )
    return GradeComponentResponse.model_validate(unwrap_resource(result))


@grade_component_router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=grade_component_write_access,
)
def delete_grade_component(
    id: UUID, commands: GradeComponentCommandsDependency
) -> Response:
    unwrap_resource(commands.delete.handle(DeleteGradeComponent((str(id),))))
    return Response(status_code=204)
