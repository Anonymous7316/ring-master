"""Tests for pre-hook functions."""

import pytest
from systems.hooks.pre_hooks import (
    validate_package,
    check_agent_ready,
    resolve_dependencies,
    audit_context,
)
from systems.hooks.exceptions import HookValidationError


class TestValidatePackage:
    """Test validate_package pre-hook."""
    
    def test_valid_package_passes(self):
        """Test validation passes with complete package."""
        package = {
            "task_id": "test-1",
            "goal": "Build component",
            "scope": "Frontend",
            "success_criteria": "Component works",
            "background": "Needed for MVP",
            "blocking_dependencies": [],
            "dependent_work": [],
            "constraints": "Use React",
            "role_instructions": "Focus on UX",
            "priority": "HIGH",
            "expected_duration": "2 hours",
            "lead_contact": "lead@example.com",
            "required_skills": ["UI Development"],
            "known_issues": [],
        }
        result = validate_package(package)
        assert result["status"] == "pass"
    
    def test_missing_field_fails(self):
        """Test validation fails with missing fields."""
        package = {"task_id": "test-1"}
        with pytest.raises(HookValidationError):
            validate_package(package)
    
    def test_invalid_priority_fails(self):
        """Test validation fails with invalid priority."""
        package = {
            "task_id": "test-1",
            "goal": "Build",
            "scope": "Frontend",
            "success_criteria": "Works",
            "background": "Needed",
            "blocking_dependencies": [],
            "dependent_work": [],
            "constraints": "None",
            "role_instructions": "Instructions",
            "priority": "INVALID",
            "expected_duration": "2 hours",
            "lead_contact": "lead@example.com",
            "required_skills": [],
            "known_issues": [],
        }
        with pytest.raises(HookValidationError):
            validate_package(package)
    
    def test_empty_task_id_fails(self):
        """Test validation fails with empty task_id."""
        package = {
            "task_id": "",
            "goal": "Build",
            "scope": "Frontend",
            "success_criteria": "Works",
            "background": "Needed",
            "blocking_dependencies": [],
            "dependent_work": [],
            "constraints": "None",
            "role_instructions": "Instructions",
            "priority": "HIGH",
            "expected_duration": "2 hours",
            "lead_contact": "lead@example.com",
            "required_skills": [],
            "known_issues": [],
        }
        with pytest.raises(HookValidationError):
            validate_package(package)
    
    def test_empty_goal_fails(self):
        """Test validation fails with empty goal."""
        package = {
            "task_id": "test-1",
            "goal": "",
            "scope": "Frontend",
            "success_criteria": "Works",
            "background": "Needed",
            "blocking_dependencies": [],
            "dependent_work": [],
            "constraints": "None",
            "role_instructions": "Instructions",
            "priority": "HIGH",
            "expected_duration": "2 hours",
            "lead_contact": "lead@example.com",
            "required_skills": [],
            "known_issues": [],
        }
        with pytest.raises(HookValidationError):
            validate_package(package)


class TestCheckAgentReady:
    """Test check_agent_ready pre-hook."""
    
    def test_valid_agent_ready(self):
        """Test agent check passes for valid agent."""
        result = check_agent_ready("FrontendDeveloper", {})
        assert result["status"] == "pass"
    
    def test_invalid_agent_fails(self):
        """Test agent check fails for unknown agent."""
        with pytest.raises(HookValidationError):
            check_agent_ready("UnknownAgent", {})
    
    def test_agent_with_required_skills(self):
        """Test agent check passes when agent has required skills."""
        result = check_agent_ready(
            "FrontendDeveloper",
            {"required_skills": ["UI Development"]}
        )
        assert result["status"] == "pass"
    
    def test_agent_missing_skill(self):
        """Test agent check fails when agent lacks required skill."""
        result = check_agent_ready(
            "FrontendDeveloper",
            {"required_skills": ["Database Management"]}
        )
        assert result["status"] == "fail"
        assert "lacks required skill" in result["reason"]


class TestResolveDependencies:
    """Test resolve_dependencies pre-hook."""
    
    def test_no_dependencies_passes(self):
        """Test dependency check passes with no dependencies."""
        result = resolve_dependencies(
            {"blocking_dependencies": [], "dependent_work": []},
            {}
        )
        assert result["status"] == "pass"
    
    def test_completed_dependency_passes(self):
        """Test dependency check passes when dependency is completed."""
        tracker = {"task-1": {"status": "completed"}}
        result = resolve_dependencies(
            {"blocking_dependencies": ["task-1"], "dependent_work": []},
            tracker
        )
        assert result["status"] == "pass"
    
    def test_pending_dependency_fails(self):
        """Test dependency check fails when dependency is pending."""
        tracker = {"task-1": {"status": "pending"}}
        result = resolve_dependencies(
            {"blocking_dependencies": ["task-1"], "dependent_work": []},
            tracker
        )
        assert result["status"] == "fail"
        assert "not complete" in result["reason"]
    
    def test_untracked_dependency_fails(self):
        """Test dependency check fails for untracked dependency."""
        result = resolve_dependencies(
            {"blocking_dependencies": ["task-1"], "dependent_work": []},
            {}
        )
        assert result["status"] == "fail"


class TestAuditContext:
    """Test audit_context pre-hook."""
    
    def test_clear_context_passes(self):
        """Test audit passes with clear context."""
        result = audit_context({
            "role_instructions": "Focus on responsive design and accessibility",
            "success_criteria": "Dashboard displays data correctly",
            "background": "Users need visual management interface"
        })
        assert result["status"] == "pass"
    
    def test_empty_instructions_fails(self):
        """Test audit fails with empty instructions."""
        result = audit_context({
            "role_instructions": "",
            "success_criteria": "Works",
            "background": "Needed"
        })
        assert result["status"] == "fail"
    
    def test_empty_success_criteria_fails(self):
        """Test audit fails with empty success criteria."""
        result = audit_context({
            "role_instructions": "Build component",
            "success_criteria": "",
            "background": "Needed"
        })
        assert result["status"] == "fail"
    
    def test_vague_criteria_warns(self):
        """Test audit warns with vague success criteria."""
        result = audit_context({
            "role_instructions": "Build component",
            "success_criteria": "Done when complete",
            "background": "Needed"
        })
        assert result["status"] in ["warn", "fail"]
    
    def test_contradictory_constraints_fails(self):
        """Test audit detects contradictory constraints."""
        result = audit_context({
            "role_instructions": "Must use React",
            "constraints": "Must not use any frameworks",
            "success_criteria": "Component works",
            "background": "Build"
        })
        assert result["status"] in ["warn", "fail"]
