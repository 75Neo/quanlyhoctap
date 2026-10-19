from enum import Enum


class EnrollmentStatus(str, Enum):
    REGISTERED = "REGISTERED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"
