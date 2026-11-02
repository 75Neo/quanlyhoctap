"""Queries handled by the auth module, grouped per feature."""

from dataclasses import dataclass

from .lecturers import GetLecturerProfileHandler, ListLecturerProfilesHandler
from .recovery import ListRecoveryRequestsHandler
from .sessions import AuthenticateHandler
from .students import GetStudentProfileHandler, ListStudentProfilesHandler
from .users import GetUserHandler, ListUsersHandler


@dataclass(frozen=True, slots=True)
class StudentProfileQueries:
    get: GetStudentProfileHandler
    list_page: ListStudentProfilesHandler


@dataclass(frozen=True, slots=True)
class LecturerProfileQueries:
    get: GetLecturerProfileHandler
    list_page: ListLecturerProfilesHandler


@dataclass(frozen=True, slots=True)
class AuthQueries:
    authenticate: AuthenticateHandler
    get_user: GetUserHandler
    list_users: ListUsersHandler


@dataclass(frozen=True, slots=True)
class RecoveryQueries:
    list_page: ListRecoveryRequestsHandler


__all__ = [
    "AuthQueries",
    "LecturerProfileQueries",
    "RecoveryQueries",
    "StudentProfileQueries",
]
