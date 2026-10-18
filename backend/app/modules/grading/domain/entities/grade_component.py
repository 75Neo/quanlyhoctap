from dataclasses import dataclass
from decimal import Decimal


@dataclass
class GradeComponent:
    id: str
    course_class_id: str
    name: str
    weight: Decimal
    max_score: Decimal
    display_order: int
