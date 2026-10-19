"""Application operations for this module."""

from dataclasses import dataclass

from app.modules.grading.application.use_cases import (
    CreateGradeComponentUseCase,
    CreateGradeUseCase,
    DeleteGradeComponentUseCase,
    DeleteGradeUseCase,
    FinalizeGradesUseCase,
    GetGradeComponentUseCase,
    GetGradeUseCase,
    ListGradeComponentsUseCase,
    ListGradesUseCase,
    UpdateGradeComponentUseCase,
    UpdateGradeUseCase,
)


@dataclass(frozen=True, slots=True)
class GradeComponentOperations:
    create: CreateGradeComponentUseCase
    get: GetGradeComponentUseCase
    list_page: ListGradeComponentsUseCase
    update: UpdateGradeComponentUseCase
    delete: DeleteGradeComponentUseCase


@dataclass(frozen=True, slots=True)
class GradeOperations:
    create: CreateGradeUseCase
    get: GetGradeUseCase
    list_page: ListGradesUseCase
    update: UpdateGradeUseCase
    delete: DeleteGradeUseCase
    finalize: FinalizeGradesUseCase
