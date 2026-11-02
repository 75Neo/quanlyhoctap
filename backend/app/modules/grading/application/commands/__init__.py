"""Commands handled by the grading module, grouped per feature."""

from dataclasses import dataclass

from .grade_components import (
    CreateGradeComponentHandler,
    DeleteGradeComponentHandler,
    UpdateGradeComponentHandler,
)
from .grades import (
    CreateGradeHandler,
    DeleteGradeHandler,
    FinalizeGradesHandler,
    UpdateGradeHandler,
)
from .imports import ConfirmGradeImportHandler, PreviewGradeImportHandler


@dataclass(frozen=True, slots=True)
class GradeComponentCommands:
    create: CreateGradeComponentHandler
    update: UpdateGradeComponentHandler
    delete: DeleteGradeComponentHandler


@dataclass(frozen=True, slots=True)
class GradeCommands:
    create: CreateGradeHandler
    update: UpdateGradeHandler
    delete: DeleteGradeHandler
    finalize: FinalizeGradesHandler


@dataclass(frozen=True, slots=True)
class GradeImportCommands:
    preview: PreviewGradeImportHandler
    confirm: ConfirmGradeImportHandler


__all__ = ["GradeCommands", "GradeComponentCommands", "GradeImportCommands"]
