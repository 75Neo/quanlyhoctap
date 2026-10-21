"""Import grade workbook through validate/preview and one-time confirm."""

import csv
from io import StringIO
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http import (
    CurrentUser,
    require_roles,
    verify_request_origin,
)
from app.modules.grading.application.grade_import import (
    MAX_BYTES,
    GradeImportInvalid,
    GradeImportUnavailable,
)
from app.modules.grading.infrastructure.adapters.grade_import import GradeImportGateway
from app.resources import ResourcesDependency, get_session

import_router = APIRouter(
    prefix="/grades/classes",
    tags=["GradeImport"],
    dependencies=[
        Depends(verify_request_origin),
        Depends(require_roles(Role.LECTURER)),
    ],
)


class GradeImportConfirmBody(BaseModel):
    confirm_token: str = Field(min_length=43, max_length=43)


def get_gateway(
    resources: ResourcesDependency, session: Annotated[Session, Depends(get_session)]
) -> GradeImportGateway:
    return GradeImportGateway(session, resources.redis_client)


Gateway = Annotated[GradeImportGateway, Depends(get_gateway)]


def _perform(callback):
    try:
        return callback()
    except GradeImportInvalid as error:
        raise HTTPException(status_code=422, detail=error.errors) from error
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    except GradeImportUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@import_router.get("/{course_class_id}/import-template", response_class=Response)
def grade_import_template(
    course_class_id: UUID, user: CurrentUser, gateway: Gateway
) -> Response:
    rows = _perform(lambda: gateway.template(course_class_id, user.id))
    content = StringIO()
    writer = csv.writer(content)
    writer.writerow(["student_code", "component_code", "score"])
    for row in rows:
        writer.writerow([row["student_code"], row["component_code"], ""])
    return Response(
        content="\ufeff" + content.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="grades-{course_class_id}.csv"',
            "Cache-Control": "no-store",
        },
    )


@import_router.post("/{course_class_id}/import/preview")
def grade_import_preview(
    course_class_id: UUID,
    user: CurrentUser,
    gateway: Gateway,
    file: Annotated[UploadFile, File()],
) -> dict:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=422, detail="Only .xlsx files are supported")
    contents = file.file.read(MAX_BYTES + 1)
    if len(contents) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 5 MB")
    return _perform(lambda: gateway.preview(course_class_id, user.id, contents))


@import_router.post("/{course_class_id}/import/confirm")
def grade_import_confirm(
    course_class_id: UUID,
    body: GradeImportConfirmBody,
    user: CurrentUser,
    gateway: Gateway,
) -> dict:
    return _perform(
        lambda: gateway.confirm(course_class_id, user.id, body.confirm_token)
    )
