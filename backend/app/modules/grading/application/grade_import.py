"""Validation of uploaded grade cells independent of HTTP and SQLModel."""

from decimal import Decimal, InvalidOperation

MAX_ROWS = 5000
MAX_BYTES = 5 * 1024 * 1024


class GradeImportInvalid(ValueError):
    def __init__(self, errors: list[dict]):
        self.errors = errors
        super().__init__("Grade import validation failed")


class GradeImportUnavailable(RuntimeError):
    """The temporary confirmation store is unavailable."""


def normalize_grade_rows(rows: list[dict]) -> list[dict]:
    errors: list[dict] = []
    normalized: list[dict] = []
    seen: set[tuple[str, str]] = set()
    if len(rows) > MAX_ROWS:
        raise GradeImportInvalid([{"row": 0, "detail": "Maximum 5000 data rows"}])
    for line, row in enumerate(rows, start=2):
        student = str(row.get("student_code") or "").strip()
        component = str(row.get("component_code") or "").strip()
        raw = row.get("score")
        if not student and not component and raw in (None, ""):
            continue
        # Blank template scores are intentionally ignored.
        if student and component and raw in (None, ""):
            continue
        try:
            score = Decimal(str(raw))
            if (
                not score.is_finite()
                or not 0 <= score <= 10
                or score != score.quantize(Decimal("0.01"))
            ):
                raise ValueError("Score outside 0–10")
        except (InvalidOperation, ValueError, TypeError):
            errors.append(
                {
                    "row": line,
                    "detail": "Score must be 0–10 with at most 2 decimal places",
                }
            )
            continue
        if not student or not component:
            errors.append(
                {"row": line, "detail": "student_code and component_code are required"}
            )
            continue
        key = (student, component)
        if key in seen:
            errors.append({"row": line, "detail": "Duplicate student/component pair"})
            continue
        seen.add(key)
        normalized.append(
            {
                "row": line,
                "student_code": student,
                "component_code": component,
                "score": str(score),
            }
        )
    if errors:
        raise GradeImportInvalid(errors[:100])
    if not normalized:
        raise GradeImportInvalid([{"row": 0, "detail": "No grade scores supplied"}])
    return normalized
