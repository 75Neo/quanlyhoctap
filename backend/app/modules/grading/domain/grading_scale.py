"""Grading uses scores out of ten; letter grades are computed at finalization."""

from decimal import Decimal

MAX_SCORE = Decimal(10)
ATTENDANCE_COMPONENT = "Điểm chuyên cần"
EXAM_COMPONENT = "Điểm thi"

# The academic affairs team can redistribute test weights and add/remove tests
# for each course class. Attendance and the final exam always remain.
DEFAULT_COMPONENTS = (
    (ATTENDANCE_COMPONENT, Decimal(10)),
    ("Bài kiểm tra 1", Decimal(15)),
    ("Bài kiểm tra 2", Decimal(15)),
    (EXAM_COMPONENT, Decimal(60)),
)


def is_required_component(name: str) -> bool:
    return name in (ATTENDANCE_COMPONENT, EXAM_COMPONENT)


def letter_grade(score: Decimal) -> str:
    if score >= Decimal("8.5"):
        return "A"
    if score >= Decimal(7):
        return "B"
    if score >= Decimal("5.5"):
        return "C"
    if score >= Decimal(4):
        return "D"
    return "F"
