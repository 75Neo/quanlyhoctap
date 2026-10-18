from enum import Enum


class ExamType(str, Enum):
    MIDTERM = "MIDTERM"
    FINAL = "FINAL"
    OTHER = "OTHER"
