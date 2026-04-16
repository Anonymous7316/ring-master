"""Utility functions for hook validation and logging."""

import logging
from typing import Dict, Any, Optional

from systems.hooks.exceptions import HookValidationError

logger = logging.getLogger(__name__)

VALID_PRIORITIES = {"CRITICAL", "HIGH", "NORMAL", "LOW"}
VALID_AGENTS = {"FrontendDeveloper", "BackendDeveloper", "QAEngineer", "Lead"}
REQUIRED_PACKAGE_FIELDS = {
    "task_id",
    "goal",
    "scope",
    "success_criteria",
    "background",
    "blocking_dependencies",
    "dependent_work",
    "constraints",
    "role_instructions",
    "priority",
    "expected_duration",
    "lead_contact",
    "required_skills",
    "known_issues",
}


def validate_package_fields(fields: Dict[str, Any]) -> bool:
    """Validate that package has all required fields.
    
    Args:
        fields: Dictionary of package fields
        
    Returns:
        True if all required fields present
        
    Raises:
        HookValidationError: If any required field is missing
    """
    missing = REQUIRED_PACKAGE_FIELDS - set(fields.keys())
    if missing:
        raise HookValidationError(f"Missing required fields: {missing}")
    return True


def validate_priority(priority: str) -> bool:
    """Validate priority is one of allowed values.
    
    Args:
        priority: Priority string
        
    Returns:
        True if valid
        
    Raises:
        HookValidationError: If priority is invalid
    """
    if priority not in VALID_PRIORITIES:
        raise HookValidationError(
            f"Invalid priority: {priority}. Must be one of {VALID_PRIORITIES}"
        )
    return True


def validate_agent_name(agent: str) -> bool:
    """Validate agent name is recognized.
    
    Args:
        agent: Agent name
        
    Returns:
        True if valid
        
    Raises:
        HookValidationError: If agent not recognized
    """
    if agent not in VALID_AGENTS:
        raise HookValidationError(
            f"Invalid agent: {agent}. Must be one of {VALID_AGENTS}"
        )
    return True


def format_duration(duration: str) -> str:
    """Validate and normalize duration string.
    
    Args:
        duration: Duration string (e.g., "2 hours", "30 minutes")
        
    Returns:
        Normalized duration string
        
    Raises:
        HookValidationError: If duration format invalid
    """
    valid_units = {"hours", "hour", "minutes", "minute", "seconds", "second"}
    parts = duration.split()
    if len(parts) != 2:
        raise HookValidationError(
            f"Invalid duration format: {duration}. Use format '2 hours'"
        )
    
    try:
        int(parts[0])
    except ValueError:
        raise HookValidationError(f"Duration must start with number: {duration}")
    
    if parts[1] not in valid_units:
        raise HookValidationError(
            f"Invalid time unit: {parts[1]}. Must be one of {valid_units}"
        )
    
    return duration


def log_hook_execution(hook_name: str, status: str, message: Optional[str] = None) -> None:
    """Log hook execution result.
    
    Args:
        hook_name: Name of hook
        status: "pass", "fail", "warn", or "error"
        message: Optional detailed message
        
    Returns:
        None
    """
    symbols = {"pass": "✓", "fail": "✗", "warn": "⚠", "error": "✗"}
    symbol = symbols.get(status, "?")
    
    if message:
        logger.info(f"{symbol} [{hook_name}] {status.upper()}: {message}")
    else:
        logger.info(f"{symbol} [{hook_name}] {status.upper()}")
