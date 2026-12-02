"""Independent validator (member B). Public API: validate_selection, load_meetings."""
from .validate import load_meetings, validate_selection

__all__ = ["validate_selection", "load_meetings"]
