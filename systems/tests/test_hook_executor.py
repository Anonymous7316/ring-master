"""Tests for hook registry and executor."""

import pytest
from systems.hooks.hooks import HookRegistry, HookExecutor
from systems.hooks.exceptions import HookExecutionError


class TestHookRegistry:
    """Test HookRegistry functionality."""
    
    def test_load_hooks_config(self):
        """Test loading hook configuration."""
        config = {
            "pre_task_handoff": {
                "validate_package": {
                    "enabled": True,
                    "type": "python",
                    "module": "systems.hooks.pre_hooks",
                    "function": "validate_package",
                }
            },
            "post_task_execution": {
                "verify_success": {
                    "enabled": True,
                    "type": "python",
                    "module": "systems.hooks.post_hooks",
                    "function": "verify_success",
                }
            },
        }
        registry = HookRegistry(config)
        assert registry.get_enabled_pre_hooks() is not None
        assert registry.get_enabled_post_hooks() is not None
    
    def test_get_pre_hooks(self):
        """Test retrieving pre-hooks."""
        config = {
            "pre_task_handoff": {
                "validate_package": {"enabled": True},
                "check_agent_ready": {"enabled": True},
            },
            "post_task_execution": {},
        }
        registry = HookRegistry(config)
        pre_hooks = registry.get_enabled_pre_hooks()
        assert len(pre_hooks) == 2
    
    def test_disabled_hooks_excluded(self):
        """Test disabled hooks are excluded."""
        config = {
            "pre_task_handoff": {
                "validate_package": {"enabled": True},
                "check_agent_ready": {"enabled": False},
            },
            "post_task_execution": {},
        }
        registry = HookRegistry(config)
        pre_hooks = registry.get_enabled_pre_hooks()
        assert len(pre_hooks) == 1
        assert "validate_package" in pre_hooks
    
    def test_get_hook_timeout(self):
        """Test getting hook timeout."""
        config = {
            "pre_task_handoff": {},
            "post_task_execution": {},
            "hook_registry": {"timeout_seconds": 60},
        }
        registry = HookRegistry(config)
        assert registry.get_hook_timeout() == 60
    
    def test_default_timeout(self):
        """Test default timeout value."""
        config = {
            "pre_task_handoff": {},
            "post_task_execution": {},
        }
        registry = HookRegistry(config)
        assert registry.get_hook_timeout() == 30


class TestHookExecutor:
    """Test HookExecutor functionality."""
    
    def test_run_pre_hooks_all_pass(self):
        """Test running pre-hooks when all pass."""
        config = {
            "pre_task_handoff": {
                "validate_package": {
                    "enabled": True,
                    "type": "python",
                    "module": "systems.hooks.pre_hooks",
                    "function": "validate_package",
                }
            },
            "post_task_execution": {},
            "hook_registry": {"fail_on_error": True},
        }
        
        executor = HookExecutor(config)
        
        package = {
            "task_id": "test-1",
            "goal": "Build",
            "scope": "Frontend",
            "success_criteria": "Works",
            "background": "Needed",
            "blocking_dependencies": [],
            "dependent_work": [],
            "constraints": "None",
            "role_instructions": "Do it",
            "priority": "HIGH",
            "expected_duration": "2 hours",
            "lead_contact": "lead@example.com",
            "required_skills": [],
            "known_issues": [],
        }
        
        result = executor.run_pre_hooks(package, "FrontendDeveloper", {})
        assert result["status"] == "approved"
    
    def test_run_post_hooks_collects_results(self):
        """Test running post-hooks collects all results."""
        config = {
            "pre_task_handoff": {},
            "post_task_execution": {
                "verify_success": {
                    "enabled": True,
                    "type": "python",
                    "module": "systems.hooks.post_hooks",
                    "function": "verify_success",
                }
            },
            "hook_registry": {},
        }
        
        executor = HookExecutor(config)
        tracker = {"task-1": {"status": "completed"}}
        
        result = executor.run_post_hooks("task-1", tracker)
        assert result["status"] == "complete"
        assert "hook_results" in result
