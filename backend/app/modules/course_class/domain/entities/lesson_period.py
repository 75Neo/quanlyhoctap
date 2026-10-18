from dataclasses import dataclass
from datetime import time


@dataclass
class LessonPeriod:
    period_no: int
    name: str
    start_time: time
    end_time: time
