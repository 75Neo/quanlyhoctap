from enum import Enum


class GradingStatus(str, Enum):
    DRAFT = "DRAFT"
    FINALIZED = "FINALIZED"
