"""Pre-hook implementations for handoff validation."""

from typing import Dict, Any

from systems.hooks.exceptions import HookValidationError
from systems.hooks.utils import (
    validate_package_fields,
    validate_priority,
    validate_agent_name,
    log_hook_execution,
)


def validate_package(package: Dict[str, Any]) -> Dict[str, Any]:
    """Validate handoff package structure and content.
    
    Args:
        package: Handoff package dictionary
        
    Returns:
        {"status": "pass"} or raises HookValidationError
    """
    try:
        # Validate all required fields present
        validate_package_fields(package)
        
        # Validate priority
        validate_priority(package["priority"])
        
        # Validate task_id is not empty
        if not package.get("task_id") or not isinstance(package["task_id"], str):
            raise HookValidationError("task_id must be non-empty string")
        
        # Validate goal is not empty
        if not package.get("goal") or not isinstance(package["goal"], str):
            raise HookValidationError("goal must be non-empty string")
        
        log_hook_execution("validate_package", "pass", "All fields valid")
        return {"status": "pass"}
    except HookValidationError as e:
        log_hook_execution("validate_package", "fail", str(e))
        raise


def check_agent_ready(agent_name: str, package: Dict[str, Any]) -> Dict[str, Any]:
    """Check if target agent is ready to receive task.
    
    Args:
        agent_name: Name of target agent
        package: Handoff package
        
    Returns:
        {"status": "pass"} or {"status": "fail", "reason": "..."}
    """
    try:
        # Validate agent exists
        validate_agent_name(agent_name)
        
        # Define agent capabilities
        agent_skills = {
            "FrontendDeveloper": {"UI Development", "Client-Side Logic", "Collaboration"},
            "BackendDeveloper": {"Backend Development", "Database Management", "API Integration"},
            "QAEngineer": {"Quality Assurance", "Testing", "Test Case Creation"},
            "Lead": {"Orchestration", "Task Routing", "Dependency Management"},
        }
        
        # Check required skills
        required_skills = set(package.get("required_skills", []))
        available_skills = agent_skills.get(agent_name, set())
        
        missing_skills = required_skills - available_skills
        if missing_skills:
            missing_skill = next(iter(missing_skills))
            log_hook_execution(
                "check_agent_ready",
                "fail",
                f"Agent lacks skill: {missing_skill}"
            )
            return {
                "status": "fail",
                "reason": f"Agent lacks required skill: {missing_skill}"
            }
        
        log_hook_execution("check_agent_ready", "pass", f"{agent_name} is ready")
        return {"status": "pass"}
    except HookValidationError as e:
        log_hook_execution("check_agent_ready", "fail", str(e))
        raise


def resolve_dependencies(package: Dict[str, Any], tracker: Dict[str, Any]) -> Dict[str, Any]:
    """Verify blocking dependencies are complete.
    
    Args:
        package: Handoff package with blocking_dependencies
        tracker: Dictionary of task_id -> task_status
        
    Returns:
        {"status": "pass"} or {"status": "fail", "reason": "..."}
    """
    blocking_deps = package.get("blocking_dependencies", [])
    
    if not blocking_deps:
        log_hook_execution("resolve_dependencies", "pass", "No blocking dependencies")
        return {"status": "pass"}
    
    # Check each blocking dependency
    for dep_id in blocking_deps:
        if dep_id not in tracker:
            log_hook_execution(
                "resolve_dependencies",
                "fail",
                f"Dependency {dep_id} not tracked"
            )
            return {
                "status": "fail",
                "reason": f"Blocking dependency not tracked: {dep_id}"
            }
        
        if tracker[dep_id].get("status") != "completed":
            log_hook_execution(
                "resolve_dependencies",
                "fail",
                f"Dependency {dep_id} not complete"
            )
            return {
                "status": "fail",
                "reason": f"Blocking dependency not complete: {dep_id}"
            }
    
    log_hook_execution("resolve_dependencies", "pass", f"All {len(blocking_deps)} dependencies met")
    return {"status": "pass"}


def audit_context(package: Dict[str, Any]) -> Dict[str, Any]:
    """Audit role instructions and context for clarity and contradictions.
    
    Args:
        package: Handoff package with context fields
        
    Returns:
        {"status": "pass"} or {"status": "warn", "issues": [...]} or {"status": "fail", "reason": "..."}
    """
    issues = []
    
    # Check role instructions not empty
    role_instructions = package.get("role_instructions", "").strip()
    if not role_instructions:
        log_hook_execution("audit_context", "fail", "Role instructions empty")
        return {"status": "fail", "reason": "Role instructions must not be empty"}
    
    if len(role_instructions) < 10:
        issues.append("Role instructions too brief (< 10 chars)")
    
    # Check success criteria not empty and specific
    success_criteria = package.get("success_criteria", "").strip()
    if not success_criteria:
        log_hook_execution("audit_context", "fail", "Success criteria empty")
        return {"status": "fail", "reason": "Success criteria must not be empty"}
    
    if "done" in success_criteria.lower() or "complete" in success_criteria.lower():
        issues.append("Success criteria too vague (uses 'done' or 'complete')")
    
    # Check for contradictions between constraints and role instructions
    constraints = package.get("constraints", "").lower()
    role_instructions_lower = role_instructions.lower()
    
    # Simple contradiction detection
    if "must" in constraints and "must not" in constraints:
        issues.append("Contradictory constraints detected")
    
    if issues:
        log_hook_execution("audit_context", "warn", f"{len(issues)} issues found")
        return {"status": "warn", "issues": issues}
    
    log_hook_execution("audit_context", "pass", "Context is clear")
    return {"status": "pass"}
