from dataclasses import dataclass
from datetime import datetime

from app.modules.registration.domain.enums import RegistrationPeriodStatus


@dataclass
class RegistrationPeriod:
    id: str
    semester_id: str
    name: str
    start_at: datetime
    end_at: datetime
    cancel_until: datetime
    max_credits: int
    status: RegistrationPeriodStatus
