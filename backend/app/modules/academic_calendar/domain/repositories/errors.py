class CalendarStorageConflict(Exception):
    """A write violates a database uniqueness or reference constraint."""
