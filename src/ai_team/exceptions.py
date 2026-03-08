"""Custom exceptions for the AI Team Shared Context System."""


class ContextLoadError(Exception):
    """Raised when the context loader fails to load project context."""


class PermissionDeniedError(Exception):
    """Raised when an agent attempts a write outside its memory_scope."""


class SchemaValidationError(Exception):
    """Raised when a file fails Pydantic schema validation."""
