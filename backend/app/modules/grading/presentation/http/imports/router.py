"""Import grade workbook through validate/preview and one-time confirm."""

import csv
from io import StringIO
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.modules.auth.api import Role
from app.modules.auth.http_api import CurrentUser, require_roles, verify_request_origin
from app.modules.grading.application.commands.imports import (
    ConfirmGradeImport,
    PreviewGradeImport,
)
from app.modules.grading.application.grade_import import MAX_BYTES
from app.modules.grading.application.queries.imports import GetGradeImportTemplate
from app.modules.grading.presentation.http.dependencies import (
    GradeImportCommandsDependency,
    GradeImportQueriesDependency,
)
from app.modules.grading.presentation.http.imports.errors import unwrap_result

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


@import_router.get("/{course_class_id}/import-template", response_class=Response)
def grade_import_template(
    course_class_id: UUID, user: CurrentUser, queries: GradeImportQueriesDependency
) -> Response:
    rows = unwrap_result(
        queries.template.handle(GetGradeImportTemplate(course_class_id, user.id))
    )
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
    commands: GradeImportCommandsDependency,
    file: Annotated[UploadFile, File()],
) -> dict:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=422, detail="Only .xlsx files are supported")
    contents = file.file.read(MAX_BYTES + 1)
    if len(contents) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 5 MB")
    return unwrap_result(
        commands.preview.handle(PreviewGradeImport(course_class_id, user.id, contents))
    )


@import_router.post("/{course_class_id}/import/confirm")
def grade_import_confirm(
    course_class_id: UUID,
    body: GradeImportConfirmBody,
    user: CurrentUser,
    commands: GradeImportCommandsDependency,
) -> dict:
    return unwrap_result(
        commands.confirm.handle(
            ConfirmGradeImport(course_class_id, user.id, body.confirm_token)
        )
    )
