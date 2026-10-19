from enum import Enum


class Role(str, Enum):
    ADMIN = "ADMIN"
    STUDENT = "STUDENT"
    LECTURER = "LECTURER"
    ACADEMIC_AFFAIRS = "ACADEMIC_AFFAIRS"
