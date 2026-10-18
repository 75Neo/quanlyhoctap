class CalendarStorageConflict(Exception):
    """A write violates a database uniqueness or reference constraint."""


class CourseStorageConflict(Exception):
    """Database uniqueness or referential integrity constraint failed."""


class CurriculumStorageConflict(Exception):
    """Persistence uniqueness or referential integrity conflict."""
