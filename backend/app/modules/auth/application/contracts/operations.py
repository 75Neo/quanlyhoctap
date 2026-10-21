"""Application operations for this module."""

from dataclasses import dataclass

from app.modules.auth.application.use_cases import (
    AuthenticateUseCase,
    ChangePasswordUseCase,
    CreateLecturerProfileUseCase,
    CreateStudentProfileUseCase,
    CreateUserUseCase,
    DeleteLecturerProfileUseCase,
    DeleteStudentProfileUseCase,
    GetLecturerProfileUseCase,
    GetStudentProfileUseCase,
    GetUserUseCase,
    ListLecturerProfilesUseCase,
    ListStudentProfilesUseCase,
    ListUsersUseCase,
    LoginUseCase,
    LogoutUseCase,
    ResetUserPasswordUseCase,
    UpdateLecturerProfileUseCase,
    UpdateStudentProfileUseCase,
    UpdateUserUseCase,
)
from app.modules.auth.application.use_cases.password_recovery import (
    PasswordRecoveryUseCases,
)


@dataclass(frozen=True, slots=True)
class StudentProfileOperations:
    create: CreateStudentProfileUseCase
    get: GetStudentProfileUseCase
    list_page: ListStudentProfilesUseCase
    update: UpdateStudentProfileUseCase
    delete: DeleteStudentProfileUseCase


@dataclass(frozen=True, slots=True)
class LecturerProfileOperations:
    create: CreateLecturerProfileUseCase
    get: GetLecturerProfileUseCase
    list_page: ListLecturerProfilesUseCase
    update: UpdateLecturerProfileUseCase
    delete: DeleteLecturerProfileUseCase


@dataclass(frozen=True, slots=True)
class AuthUseCases:
    login: LoginUseCase
    authenticate: AuthenticateUseCase
    change_password: ChangePasswordUseCase
    create_user: CreateUserUseCase
    get_user: GetUserUseCase
    list_users: ListUsersUseCase
    logout: LogoutUseCase
    reset_user_password: ResetUserPasswordUseCase
    password_recovery: PasswordRecoveryUseCases
    update_user: UpdateUserUseCase
