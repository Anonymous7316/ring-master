"""Integration tests for hooks with HandoffEngine."""

import pytest
import json
from systems.handoff.engine import HandoffEngine
from systems.handoff.protocol import Priority
from systems.hooks.hooks import HookExecutor


class TestHandoffEngineWithHooks:
    """Test hooks integration with HandoffEngine."""
    
    def test_engine_with_pre_hooks_approved(self):
        """Test that valid package passes pre-hooks."""
        # Load hooks config
        with open("systems/hooks/hooks.json") as f:
            hooks_config = json.load(f)
        
        hook_executor = HookExecutor(hooks_config)
        
        # Create valid package
        package = {
            "task_id": "integration-test-1",
            "goal": "Build component",
            "scope": "Frontend",
            "success_criteria": "Component renders correctly",
            "background": "Needed for MVP",
            "blocking_dependencies": [],
            "dependent_work": [],
            "constraints": "Use React",
            "role_instructions": "Focus on UX and performance",
            "priority": "HIGH",
            "expected_duration": "2 hours",
            "lead_contact": "lead@example.com",
            "required_skills": ["UI Development"],
            "known_issues": [],
        }
        
        # Run pre-hooks
        pre_result = hook_executor.run_pre_hooks(
            package,
            "FrontendDeveloper",
            {}
        )
        
        assert pre_result["status"] == "approved"
    
    def test_engine_with_invalid_package_blocked(self):
        """Test that invalid package is blocked by pre-hooks."""
        with open("systems/hooks/hooks.json") as f:
            hooks_config = json.load(f)
        
        hook_executor = HookExecutor(hooks_config)
        
        # Invalid package (missing required fields)
        invalid_package = {
            "task_id": "test-2",
            "goal": "Test",
        }
        
        # Run pre-hooks
        pre_result = hook_executor.run_pre_hooks(
            invalid_package,
            "FrontendDeveloper",
            {}
        )
        
        assert pre_result["status"] == "blocked"
        assert "reason" in pre_result
    
    def test_engine_with_post_hooks(self):
        """Test that post-hooks run after task completion."""
        with open("systems/hooks/hooks.json") as f:
            hooks_config = json.load(f)
        
        hook_executor = HookExecutor(hooks_config)
        
        tracker = {
            "task-1": {
                "task_id": "task-1",
                "status": "completed",
                "agent": "FrontendDeveloper",
                "result": "Task completed successfully",
            }
        }
        
        # Run post-hooks
        post_result = hook_executor.run_post_hooks(
            "task-1",
            tracker,
            agent_name="FrontendDeveloper"
        )
        
        assert post_result["status"] == "complete"
        assert "hook_results" in post_result
        assert isinstance(post_result["hook_results"], dict)
    
    def test_handoff_engine_process_task_routes_agent(self):
        """Test that process_task routes to correct agent."""
        engine = HandoffEngine()
        
        agent, package, message = engine.process_task(
            task_id="test-task-001",
            task_goal="Build frontend component",
            scope="Frontend UI",
            background="MVP feature",
            priority=Priority.HIGH,
            run_hooks=False,  # Disable hooks for this routing test
        )
        
        assert agent == "FrontendDeveloper"
        assert package.task_id == "test-task-001"
        assert "FrontendDeveloper" in message
    
    def test_handoff_engine_complete_calls_post_hooks(self):
        """Test that complete_handoff calls post-hooks."""
        engine = HandoffEngine()
        
        # Process a task first with hooks disabled (not testing routing)
        agent, package, _ = engine.process_task(
            task_id="test-task-002",
            task_goal="Build API endpoint",
            scope="Backend API",
            background="User authentication",
            run_hooks=False,  # Disable hooks for this routing test
        )
        
        # Complete the task
        post_result = engine.complete_handoff(
            task_id="test-task-002",
            agent=agent,
            result="API endpoint created successfully",
            status="completed"
        )
        
        # Post-hooks should run and return results
        assert post_result["status"] == "complete"
        assert "hook_results" in post_result
