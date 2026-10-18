from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class Grade:
    enrollment_id: str
    grade_component_id: str
    score: Decimal
    updated_by: str
    updated_at: datetime
