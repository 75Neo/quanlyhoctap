"""Queries handled by the grading module, grouped per feature."""

from dataclasses import dataclass

from .grade_components import GetGradeComponentHandler, ListGradeComponentsHandler
from .grades import GetGradeHandler, ListGradesHandler
from .imports import GetGradeImportTemplateHandler


@dataclass(frozen=True, slots=True)
class GradeComponentQueries:
    get: GetGradeComponentHandler
    list_page: ListGradeComponentsHandler


@dataclass(frozen=True, slots=True)
class GradeQueries:
    get: GetGradeHandler
    list_page: ListGradesHandler


@dataclass(frozen=True, slots=True)
class GradeImportQueries:
    template: GetGradeImportTemplateHandler


__all__ = ["GradeComponentQueries", "GradeImportQueries", "GradeQueries"]
