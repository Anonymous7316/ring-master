"""Custom exceptions for the hook system."""


class HookError(Exception):
    """Base exception for hook execution errors."""
    
    def __init__(self, message: str, hook_name: str = None):
        self.message = message
        self.hook_name = hook_name
        super().__init__(self._format_message())
    
    def _format_message(self) -> str:
        """Format error message with hook name if provided."""
        if self.hook_name:
            return f"[{self.hook_name}] {self.message}"
        return self.message


class HookTimeout(HookError):
    """Exception raised when a hook exceeds its timeout."""
    
    def __init__(self, hook_name: str, timeout_seconds: int):
        self.hook_name = hook_name
        self.timeout_seconds = timeout_seconds
        message = f"Hook exceeded timeout of {timeout_seconds}s"
        super().__init__(message, hook_name)


class HookValidationError(HookError):
    """Exception raised when hook validation fails."""
    
    def __init__(self, message: str, hook_name: str = "validation"):
        super().__init__(message, hook_name)


class HookExecutionError(HookError):
    """Exception raised when hook execution fails."""
    
    def __init__(self, message: str, hook_name: str, cause: Exception = None):
        self.cause = cause
        super().__init__(message, hook_name)
