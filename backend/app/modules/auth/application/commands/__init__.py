"""Commands handled by the auth module, grouped per feature."""

from dataclasses import dataclass

from .lecturers import (
    CreateLecturerProfileHandler,
    DeleteLecturerProfileHandler,
    UpdateLecturerProfileHandler,
)
from .recovery import (
    CompletePasswordRecoveryHandler,
    IssueRecoveryLinkHandler,
    MarkRecoveryLinkSentHandler,
    RejectRecoveryRequestHandler,
    RequestPasswordRecoveryHandler,
)
from .sessions import LoginHandler, LogoutHandler
from .students import (
    CreateStudentProfileHandler,
    DeleteStudentProfileHandler,
    UpdateStudentProfileHandler,
)
from .users import (
    ChangePasswordHandler,
    CreateUserHandler,
    ResetUserPasswordHandler,
    UpdateUserHandler,
)


@dataclass(frozen=True, slots=True)
class StudentProfileCommands:
    create: CreateStudentProfileHandler
    update: UpdateStudentProfileHandler
    delete: DeleteStudentProfileHandler


@dataclass(frozen=True, slots=True)
class LecturerProfileCommands:
    create: CreateLecturerProfileHandler
    update: UpdateLecturerProfileHandler
    delete: DeleteLecturerProfileHandler


@dataclass(frozen=True, slots=True)
class AuthCommands:
    login: LoginHandler
    change_password: ChangePasswordHandler
    create_user: CreateUserHandler
    logout: LogoutHandler
    reset_user_password: ResetUserPasswordHandler
    update_user: UpdateUserHandler


@dataclass(frozen=True, slots=True)
class RecoveryCommands:
    request: RequestPasswordRecoveryHandler
    issue: IssueRecoveryLinkHandler
    reject: RejectRecoveryRequestHandler
    mark_sent: MarkRecoveryLinkSentHandler
    complete: CompletePasswordRecoveryHandler


__all__ = [
    "AuthCommands",
    "LecturerProfileCommands",
    "RecoveryCommands",
    "StudentProfileCommands",
]
