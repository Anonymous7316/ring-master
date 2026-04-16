"""Tests for hook exception classes."""

import pytest
from systems.hooks.exceptions import (
    HookError,
    HookTimeout,
    HookValidationError,
    HookExecutionError,
)


class TestHookError:
    """Test HookError exception."""
    
    def test_hook_error_with_message(self):
        """Test HookError creates with message."""
        error = HookError("Package validation failed")
        assert str(error) == "Package validation failed"
        assert error.hook_name is None
    
    def test_hook_error_with_hook_name(self):
        """Test HookError formats message with hook name."""
        error = HookError("Agent not ready", hook_name="check_agent_ready")
        assert error.hook_name == "check_agent_ready"
        assert "check_agent_ready" in str(error)
        assert "Agent not ready" in str(error)


class TestHookTimeout:
    """Test HookTimeout exception."""
    
    def test_hook_timeout_stores_timeout(self):
        """Test HookTimeout stores timeout value."""
        error = HookTimeout("validate_package", timeout_seconds=5)
        assert error.hook_name == "validate_package"
        assert error.timeout_seconds == 5
        assert "timeout" in str(error).lower()
        assert "5s" in str(error)


class TestHookValidationError:
    """Test HookValidationError exception."""
    
    def test_validation_error_with_message(self):
        """Test HookValidationError creates with message."""
        error = HookValidationError("Missing field: task_id")
        assert "Missing field" in str(error)
        assert error.hook_name == "validation"


class TestHookExecutionError:
    """Test HookExecutionError exception."""
    
    def test_execution_error_with_cause(self):
        """Test HookExecutionError stores cause exception."""
        cause = ValueError("Invalid priority value")
        error = HookExecutionError("Hook failed", hook_name="check_quality_gates", cause=cause)
        assert error.hook_name == "check_quality_gates"
        assert error.cause is cause
        assert isinstance(error.cause, ValueError)
