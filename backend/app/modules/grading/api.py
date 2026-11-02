"""Public interface of the grading module.

Other modules import from here only; everything else in the package is private.
Persistence models are exported solely for read-side SQL queries in other modules.
"""

from app.modules.grading.infrastructure.adapters.default_components import (
    remove_class_components,
    stage_default_components,
)
from app.modules.grading.infrastructure.adapters.dependency_queries import (
    SqlModelGradingDependencies,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade import (
    SqlModelGrade,
)
from app.modules.grading.infrastructure.persistence.models.sqlmodel_grade_component import (
    SqlModelGradeComponent,
)

__all__ = [
    "SqlModelGrade",
    "SqlModelGradeComponent",
    "SqlModelGradingDependencies",
    "remove_class_components",
    "stage_default_components",
]
