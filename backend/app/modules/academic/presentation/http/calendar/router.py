from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.academic.application.commands.calendar.create_academic_year import (
    CreateAcademicYear,
)
from app.modules.academic.application.commands.calendar.create_semester import (
    CreateSemester,
)
from app.modules.academic.application.commands.calendar.delete_academic_year import (
    DeleteAcademicYear,
)
from app.modules.academic.application.commands.calendar.delete_semester import (
    DeleteSemester,
)
from app.modules.academic.application.commands.calendar.update_academic_year import (
    UpdateAcademicYear,
)
from app.modules.academic.application.commands.calendar.update_semester import (
    UpdateSemester,
)
from app.modules.academic.application.queries.calendar.get_academic_year import (
    GetAcademicYear,
)
from app.modules.academic.application.queries.calendar.get_semester import GetSemester
from app.modules.academic.application.queries.calendar.list_academic_years import (
    ListAcademicYears,
)
from app.modules.academic.application.queries.calendar.list_semesters import (
    ListSemesters,
)
from app.modules.academic.domain.types import (
    AcademicYearStatus,
    SemesterStatus,
)
from app.modules.academic.presentation.http.calendar.errors import unwrap_result
from app.modules.academic.presentation.http.calendar.schemas import (
    AcademicYearListResponse,
    AcademicYearResponse,
    CreateAcademicYearBody,
    CreateSemesterBody,
    SemesterListResponse,
    SemesterResponse,
    UpdateAcademicYearBody,
    UpdateSemesterBody,
)
from app.modules.academic.presentation.http.dependencies import (
    AcademicCalendarCommandsDependency,
    AcademicCalendarQueriesDependency,
)
from app.modules.auth.api import Role
from app.modules.auth.http_api import (
    get_current_user,
    require_roles,
    verify_request_origin,
)

_read_dependencies = [Depends(verify_request_origin), Depends(get_current_user)]
_write_dependencies = [Depends(require_roles(Role.ACADEMIC_AFFAIRS))]

academic_year_router = APIRouter(
    prefix="/academic-years", tags=["Academic years"], dependencies=_read_dependencies
)
semester_router = APIRouter(
    prefix="/semesters", tags=["Semesters"], dependencies=_read_dependencies
)


@academic_year_router.post(
    "",
    response_model=AcademicYearResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def create_academic_year(
    body: CreateAcademicYearBody, commands: AcademicCalendarCommandsDependency
) -> AcademicYearResponse:
    year = unwrap_result(
        commands.create_academic_year.handle(CreateAcademicYear(**body.model_dump()))
    )
    return AcademicYearResponse.model_validate(year)


@academic_year_router.get("", response_model=AcademicYearListResponse)
def list_academic_years(
    queries: AcademicCalendarQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[AcademicYearStatus | None, Query(alias="status")] = None,
    search: str | None = Query(default=None, max_length=200),
) -> AcademicYearListResponse:
    listed = queries.list_academic_years.handle(
        ListAcademicYears(page, limit, status_filter, search)
    )
    return AcademicYearListResponse(
        items=[AcademicYearResponse.model_validate(year) for year in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@academic_year_router.get("/{year_id}", response_model=AcademicYearResponse)
def get_academic_year(
    year_id: UUID, queries: AcademicCalendarQueriesDependency
) -> AcademicYearResponse:
    year = unwrap_result(
        queries.get_academic_year.handle(GetAcademicYear(str(year_id)))
    )
    return AcademicYearResponse.model_validate(year)


@academic_year_router.patch(
    "/{year_id}", response_model=AcademicYearResponse, dependencies=_write_dependencies
)
def update_academic_year(
    year_id: UUID,
    body: UpdateAcademicYearBody,
    commands: AcademicCalendarCommandsDependency,
) -> AcademicYearResponse:
    year = unwrap_result(
        commands.update_academic_year.handle(
            UpdateAcademicYear(id=str(year_id), **body.model_dump(exclude_unset=True))
        )
    )
    return AcademicYearResponse.model_validate(year)


@academic_year_router.delete(
    "/{year_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def delete_academic_year(
    year_id: UUID, commands: AcademicCalendarCommandsDependency
) -> Response:
    unwrap_result(
        commands.delete_academic_year.handle(DeleteAcademicYear(str(year_id)))
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@semester_router.post(
    "",
    response_model=SemesterResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def create_semester(
    body: CreateSemesterBody, commands: AcademicCalendarCommandsDependency
) -> SemesterResponse:
    semester = unwrap_result(
        commands.create_semester.handle(
            CreateSemester(
                academic_year_id=str(body.academic_year_id),
                semester_no=body.semester_no,
                name=body.name,
                start_date=body.start_date,
                end_date=body.end_date,
            )
        )
    )
    return SemesterResponse.model_validate(semester)


@semester_router.get("", response_model=SemesterListResponse)
def list_semesters(
    queries: AcademicCalendarQueriesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    academic_year_id: UUID | None = None,
    status_filter: Annotated[SemesterStatus | None, Query(alias="status")] = None,
    search: str | None = Query(default=None, max_length=200),
) -> SemesterListResponse:
    listed = queries.list_semesters.handle(
        ListSemesters(
            page,
            limit,
            str(academic_year_id) if academic_year_id is not None else None,
            status_filter,
            search,
        )
    )
    return SemesterListResponse(
        items=[SemesterResponse.model_validate(semester) for semester in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@semester_router.get("/{semester_id}", response_model=SemesterResponse)
def get_semester(
    semester_id: UUID, queries: AcademicCalendarQueriesDependency
) -> SemesterResponse:
    semester = unwrap_result(queries.get_semester.handle(GetSemester(str(semester_id))))
    return SemesterResponse.model_validate(semester)


@semester_router.patch(
    "/{semester_id}", response_model=SemesterResponse, dependencies=_write_dependencies
)
def update_semester(
    semester_id: UUID,
    body: UpdateSemesterBody,
    commands: AcademicCalendarCommandsDependency,
) -> SemesterResponse:
    semester = unwrap_result(
        commands.update_semester.handle(
            UpdateSemester(id=str(semester_id), **body.model_dump(exclude_unset=True))
        )
    )
    return SemesterResponse.model_validate(semester)


@semester_router.delete(
    "/{semester_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def delete_semester(
    semester_id: UUID, commands: AcademicCalendarCommandsDependency
) -> Response:
    unwrap_result(commands.delete_semester.handle(DeleteSemester(str(semester_id))))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
