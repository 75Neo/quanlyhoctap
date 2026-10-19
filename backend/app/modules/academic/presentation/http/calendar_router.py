from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.academic.application.contracts import (
    CreateAcademicYearRequest,
    CreateSemesterRequest,
    UpdateAcademicYearRequest,
    UpdateSemesterRequest,
)
from app.modules.academic.domain.types import (
    AcademicYearStatus,
    SemesterStatus,
)
from app.modules.academic.presentation.http.calendar_dependencies import (
    CalendarUseCasesDependency,
)
from app.modules.academic.presentation.http.calendar_errors import unwrap_result
from app.modules.academic.presentation.http.calendar_schemas import (
    AcademicYearListResponse,
    AcademicYearResponse,
    CreateAcademicYearBody,
    CreateSemesterBody,
    SemesterListResponse,
    SemesterResponse,
    UpdateAcademicYearBody,
    UpdateSemesterBody,
)
from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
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
    body: CreateAcademicYearBody, use_cases: CalendarUseCasesDependency
) -> AcademicYearResponse:
    year = unwrap_result(
        use_cases.create_academic_year.execute(
            CreateAcademicYearRequest(**body.model_dump())
        )
    )
    return AcademicYearResponse.model_validate(year)


@academic_year_router.get("", response_model=AcademicYearListResponse)
def list_academic_years(
    use_cases: CalendarUseCasesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[AcademicYearStatus | None, Query(alias="status")] = None,
) -> AcademicYearListResponse:
    years, total = use_cases.list_academic_years.execute(page, limit, status_filter)
    return AcademicYearListResponse(
        items=[AcademicYearResponse.model_validate(year) for year in years],
        page=page,
        limit=limit,
        total=total,
    )


@academic_year_router.get("/{year_id}", response_model=AcademicYearResponse)
def get_academic_year(
    year_id: UUID, use_cases: CalendarUseCasesDependency
) -> AcademicYearResponse:
    year = unwrap_result(use_cases.get_academic_year.execute(str(year_id)))
    return AcademicYearResponse.model_validate(year)


@academic_year_router.patch(
    "/{year_id}", response_model=AcademicYearResponse, dependencies=_write_dependencies
)
def update_academic_year(
    year_id: UUID,
    body: UpdateAcademicYearBody,
    use_cases: CalendarUseCasesDependency,
) -> AcademicYearResponse:
    year = unwrap_result(
        use_cases.update_academic_year.execute(
            UpdateAcademicYearRequest(
                id=str(year_id), **body.model_dump(exclude_unset=True)
            )
        )
    )
    return AcademicYearResponse.model_validate(year)


@academic_year_router.delete(
    "/{year_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def delete_academic_year(
    year_id: UUID, use_cases: CalendarUseCasesDependency
) -> Response:
    unwrap_result(use_cases.delete_academic_year.execute(str(year_id)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@semester_router.post(
    "",
    response_model=SemesterResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=_write_dependencies,
)
def create_semester(
    body: CreateSemesterBody, use_cases: CalendarUseCasesDependency
) -> SemesterResponse:
    semester = unwrap_result(
        use_cases.create_semester.execute(
            CreateSemesterRequest(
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
    use_cases: CalendarUseCasesDependency,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    academic_year_id: UUID | None = None,
    status_filter: Annotated[SemesterStatus | None, Query(alias="status")] = None,
) -> SemesterListResponse:
    semesters, total = use_cases.list_semesters.execute(
        page,
        limit,
        str(academic_year_id) if academic_year_id is not None else None,
        status_filter,
    )
    return SemesterListResponse(
        items=[SemesterResponse.model_validate(semester) for semester in semesters],
        page=page,
        limit=limit,
        total=total,
    )


@semester_router.get("/{semester_id}", response_model=SemesterResponse)
def get_semester(
    semester_id: UUID, use_cases: CalendarUseCasesDependency
) -> SemesterResponse:
    semester = unwrap_result(use_cases.get_semester.execute(str(semester_id)))
    return SemesterResponse.model_validate(semester)


@semester_router.patch(
    "/{semester_id}", response_model=SemesterResponse, dependencies=_write_dependencies
)
def update_semester(
    semester_id: UUID,
    body: UpdateSemesterBody,
    use_cases: CalendarUseCasesDependency,
) -> SemesterResponse:
    semester = unwrap_result(
        use_cases.update_semester.execute(
            UpdateSemesterRequest(
                id=str(semester_id), **body.model_dump(exclude_unset=True)
            )
        )
    )
    return SemesterResponse.model_validate(semester)


@semester_router.delete(
    "/{semester_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=_write_dependencies,
)
def delete_semester(
    semester_id: UUID, use_cases: CalendarUseCasesDependency
) -> Response:
    unwrap_result(use_cases.delete_semester.execute(str(semester_id)))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
