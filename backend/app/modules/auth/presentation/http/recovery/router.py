"""Manual recovery request queue and single-use password reset endpoints."""

from datetime import datetime
from typing import Annotated, Literal
from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr

from app.container import ContainerDependency
from app.modules.auth.application.commands.recovery.complete_password_recovery import (
    CompletePasswordRecovery,
)
from app.modules.auth.application.commands.recovery.issue_recovery_link import (
    IssueRecoveryLink,
)
from app.modules.auth.application.commands.recovery.mark_recovery_link_sent import (
    MarkRecoveryLinkSent,
)
from app.modules.auth.application.commands.recovery.reject_recovery_request import (
    RejectRecoveryRequest,
)
from app.modules.auth.application.commands.recovery.request_password_recovery import (
    RequestPasswordRecovery,
)
from app.modules.auth.application.ports import RecoveryTicket
from app.modules.auth.application.queries.recovery.list_recovery_requests import (
    ListRecoveryRequests,
)
from app.modules.auth.domain.types import Role
from app.modules.auth.presentation.http.dependencies import (
    CurrentUser,
    RecoveryCommandsDependency,
    RecoveryQueriesDependency,
    require_roles,
    verify_request_origin,
)
from app.modules.auth.presentation.http.errors import unwrap_result

recovery_router = APIRouter(
    prefix="/auth",
    tags=["Password recovery"],
    dependencies=[Depends(verify_request_origin)],
)
admin_access = [Depends(require_roles(Role.ADMIN))]


class ForgotPasswordBody(BaseModel):
    email: EmailStr = Field(max_length=254)


class CompleteRecoveryBody(BaseModel):
    token: str = Field(min_length=1, max_length=256)
    new_password: SecretStr = Field(min_length=12, max_length=1024)


class RecoveryTicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    email: str
    created_at: datetime
    status: str
    handled_by: str | None
    handled_at: datetime | None
    expires_at: datetime | None
    sent_by: str | None
    sent_at: datetime | None
    completed_at: datetime | None


class RecoveryTicketPage(BaseModel):
    items: list[RecoveryTicketResponse]
    page: int
    limit: int
    total: int


class IssuedRecoveryLink(BaseModel):
    request: RecoveryTicketResponse
    reset_url: str


def _serialize(ticket: RecoveryTicket) -> RecoveryTicketResponse:
    return RecoveryTicketResponse.model_validate(ticket)


@recovery_router.post("/forgot-password", status_code=status.HTTP_202_ACCEPTED)
def forgot_password(
    body: ForgotPasswordBody,
    request: Request,
    commands: RecoveryCommandsDependency,
) -> Response:
    # Never reveal whether an email address belongs to an account.
    unwrap_result(
        commands.request.handle(
            RequestPasswordRecovery(
                str(body.email), request.client.host if request.client else "unknown"
            )
        )
    )
    return Response(status_code=202, headers={"Cache-Control": "no-store"})


@recovery_router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def complete_recovery(
    body: CompleteRecoveryBody, commands: RecoveryCommandsDependency
) -> Response:
    unwrap_result(
        commands.complete.handle(
            CompletePasswordRecovery(body.token, body.new_password.get_secret_value())
        )
    )
    return Response(status_code=204, headers={"Cache-Control": "no-store"})


@recovery_router.get(
    "/password-recovery-requests",
    response_model=RecoveryTicketPage,
    dependencies=admin_access,
)
def list_recovery_requests(
    user: CurrentUser,
    queries: RecoveryQueriesDependency,
    response: Response,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Annotated[
        Literal["PENDING", "ISSUED", "EXPIRED", "REJECTED", "COMPLETED"] | None,
        Query(alias="status"),
    ] = None,
    search: str | None = Query(default=None, max_length=254),
) -> RecoveryTicketPage:
    listed = unwrap_result(
        queries.list_page.handle(
            ListRecoveryRequests(user, page, limit, status_filter, search)
        )
    )
    response.headers["Cache-Control"] = "no-store"
    return RecoveryTicketPage(
        items=[_serialize(ticket) for ticket in listed.items],
        page=page,
        limit=limit,
        total=listed.total,
    )


@recovery_router.post(
    "/password-recovery-requests/{request_id}/approve",
    response_model=IssuedRecoveryLink,
    dependencies=admin_access,
)
def approve_recovery(
    request_id: UUID,
    user: CurrentUser,
    commands: RecoveryCommandsDependency,
    container: ContainerDependency,
    response: Response,
) -> IssuedRecoveryLink:
    ticket, token = unwrap_result(
        commands.issue.handle(IssueRecoveryLink(user, str(request_id)))
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    reset_page = str(container.config.password_recovery_reset_url)
    return IssuedRecoveryLink(
        request=_serialize(ticket),
        # A URL fragment stays in the browser and out of web-server access logs.
        reset_url=f"{reset_page}#{urlencode({'token': token})}",
    )


@recovery_router.post(
    "/password-recovery-requests/{request_id}/reject",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=admin_access,
)
def reject_recovery(
    request_id: UUID, user: CurrentUser, commands: RecoveryCommandsDependency
) -> Response:
    unwrap_result(commands.reject.handle(RejectRecoveryRequest(user, str(request_id))))
    return Response(status_code=204, headers={"Cache-Control": "no-store"})


@recovery_router.post(
    "/password-recovery-requests/{request_id}/mark-sent",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=admin_access,
)
def mark_recovery_sent(
    request_id: UUID, user: CurrentUser, commands: RecoveryCommandsDependency
) -> Response:
    unwrap_result(
        commands.mark_sent.handle(MarkRecoveryLinkSent(user, str(request_id)))
    )
    return Response(status_code=204, headers={"Cache-Control": "no-store"})
