"""Domain exceptions exposed by the AgbakoAI runtime."""
class AgbakoAIError(Exception):
    """Base exception for expected application errors."""
class IndustryNotSupported(AgbakoAIError):
    """Raised when a requested domain has no registered module."""
class TaskNotSupported(AgbakoAIError):
    """Raised when a module does not expose the requested task."""
