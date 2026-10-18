from .lecturer_repository import LecturerRepository
from .profile_repositories import LecturerProfileRepository, StudentProfileRepository
from .student_repository import StudentRepository
from .user_repository import UserRepository

__all__ = [
    "LecturerProfileRepository",
    "LecturerRepository",
    "StudentProfileRepository",
    "StudentRepository",
    "UserRepository",
]
