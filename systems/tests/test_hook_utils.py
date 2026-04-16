"""Tests for hook utility functions."""

import pytest
from systems.hooks.utils import (
    validate_package_fields,
    validate_priority,
    validate_agent_name,
    format_duration,
    log_hook_execution,
)
from systems.hooks.exceptions import HookValidationError


class TestValidatePackageFields:
    """Test package field validation."""
    
    def test_validate_package_fields_with_all_fields(self):
        """Test validation passes with all required fields."""
        fields = {
            "task_id": "task-1",
            "goal": "Build dashboard",
            "scope": "UI component",
            "success_criteria": "Component renders",
            "background": "User feature",
            "blocking_dependencies": [],
            "dependent_work": [],
            "constraints": "React only",
            "role_instructions": "Focus on UX",
            "priority": "HIGH",
            "expected_duration": "2 hours",
            "lead_contact": "lead@example.com",
            "required_skills": ["UI Development"],
            "known_issues": [],
        }
        result = validate_package_fields(fields)
        assert result is True
    
    def test_validate_package_fields_missing_required(self):
        """Test validation fails with missing required fields."""
        fields = {"task_id": "task-1"}
        with pytest.raises(HookValidationError) as exc_info:
            validate_package_fields(fields)
        assert "Missing required fields" in str(exc_info.value)


class TestValidatePriority:
    """Test priority validation."""
    
    def test_validate_priority_valid_critical(self):
        """Test CRITICAL priority is valid."""
        assert validate_priority("CRITICAL") is True
    
    def test_validate_priority_valid_high(self):
        """Test HIGH priority is valid."""
        assert validate_priority("HIGH") is True
    
    def test_validate_priority_valid_normal(self):
        """Test NORMAL priority is valid."""
        assert validate_priority("NORMAL") is True
    
    def test_validate_priority_valid_low(self):
        """Test LOW priority is valid."""
        assert validate_priority("LOW") is True
    
    def test_validate_priority_invalid(self):
        """Test invalid priority raises error."""
        with pytest.raises(HookValidationError):
            validate_priority("URGENT")


class TestValidateAgentName:
    """Test agent name validation."""
    
    def test_validate_agent_frontend(self):
        """Test FrontendDeveloper is valid."""
        assert validate_agent_name("FrontendDeveloper") is True
    
    def test_validate_agent_backend(self):
        """Test BackendDeveloper is valid."""
        assert validate_agent_name("BackendDeveloper") is True
    
    def test_validate_agent_qa(self):
        """Test QAEngineer is valid."""
        assert validate_agent_name("QAEngineer") is True
    
    def test_validate_agent_lead(self):
        """Test Lead is valid."""
        assert validate_agent_name("Lead") is True
    
    def test_validate_agent_invalid(self):
        """Test invalid agent name raises error."""
        with pytest.raises(HookValidationError):
            validate_agent_name("UnknownAgent")


class TestFormatDuration:
    """Test duration formatting and validation."""
    
    def test_format_duration_hours(self):
        """Test duration in hours."""
        assert format_duration("2 hours") == "2 hours"
    
    def test_format_duration_minutes(self):
        """Test duration in minutes."""
        assert format_duration("30 minutes") == "30 minutes"
    
    def test_format_duration_singular_hour(self):
        """Test singular hour."""
        assert format_duration("1 hour") == "1 hour"
    
    def test_format_duration_singular_minute(self):
        """Test singular minute."""
        assert format_duration("1 minute") == "1 minute"
    
    def test_format_duration_seconds(self):
        """Test duration in seconds."""
        assert format_duration("30 seconds") == "30 seconds"
    
    def test_format_duration_invalid_format(self):
        """Test invalid format raises error."""
        with pytest.raises(HookValidationError):
            format_duration("2 xyz")
    
    def test_format_duration_no_number(self):
        """Test missing number raises error."""
        with pytest.raises(HookValidationError):
            format_duration("hours")
    
    def test_format_duration_non_numeric(self):
        """Test non-numeric value raises error."""
        with pytest.raises(HookValidationError):
            format_duration("abc hours")


class TestLogHookExecution:
    """Test hook execution logging."""
    
    def test_log_hook_execution_pass_with_message(self, caplog):
        """Test logging pass status with message."""
        import logging
        caplog.set_level(logging.INFO)
        log_hook_execution("validate_package", "pass", "All fields valid")
        assert "validate_package" in caplog.text
        assert "PASS" in caplog.text
        assert "All fields valid" in caplog.text
        assert "✓" in caplog.text
    
    def test_log_hook_execution_fail_with_message(self, caplog):
        """Test logging fail status with message."""
        import logging
        caplog.set_level(logging.INFO)
        log_hook_execution("check_agent_ready", "fail", "Agent not found")
        assert "check_agent_ready" in caplog.text
        assert "FAIL" in caplog.text
        assert "Agent not found" in caplog.text
        assert "✗" in caplog.text
    
    def test_log_hook_execution_warn_status(self, caplog):
        """Test logging warn status."""
        import logging
        caplog.set_level(logging.INFO)
        log_hook_execution("audit_context", "warn", "Some issues found")
        assert "audit_context" in caplog.text
        assert "WARN" in caplog.text
        assert "Some issues found" in caplog.text
        assert "⚠" in caplog.text
    
    def test_log_hook_execution_without_message(self, caplog):
        """Test logging without message."""
        import logging
        caplog.set_level(logging.INFO)
        log_hook_execution("resolve_dependencies", "pass")
        assert "resolve_dependencies" in caplog.text
        assert "PASS" in caplog.text
