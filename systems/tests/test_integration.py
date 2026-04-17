"""Integration tests for the HandoffEngine."""

import pytest
from systems.handoff.engine import HandoffEngine
from systems.handoff.protocol import Priority


class TestHandoffEngineIntegration:
    """Test the complete HandoffEngine workflow."""
    
    def test_process_and_complete_frontend_task(self):
        """Test complete workflow: process task, route, package, log, complete."""
        engine = HandoffEngine()
        
        agent, package, reasoning = engine.process_task(
            task_id="task-001",
            task_goal="Build user profile page",
            scope="Frontend UI component",
            background="User management feature",
            constraints="Must use existing design system",
            role_instructions="Focus on responsive design",
            priority=Priority.HIGH,
            expected_duration="4 hours",
            run_hooks=False,  # Disable hooks for this routing test
        )
        
        assert agent == "FrontendDeveloper"
        assert package.task_id == "task-001"
        assert package.task_definition.goal == "Build user profile page"
        assert package.metadata.priority == Priority.HIGH
        
        # Mark as complete
        engine.complete_handoff("task-001", agent, "Profile page built with responsive design")
        
        status = engine.get_task_status("task-001")
        assert status == "completed"
    
    def test_process_task_with_dependencies(self):
        """Test processing a task with blocking dependencies."""
        engine = HandoffEngine()
        
        # Register a dependency
        engine.router.dependency_resolver.register_task("user-model", "pending")
        
        agent, package, reasoning = engine.process_task(
            task_id="task-002",
            task_goal="Create user API endpoint",
            scope="Backend API",
            background="Auth system",
            blocking_deps=["user-model"],
            run_hooks=False,  # Disable hooks for this routing test
        )
        
        # Should escalate to Lead because dependency is not done
        assert agent == "Lead"
        assert "dependencies" in reasoning.lower()
    
    def test_process_cross_cutting_task(self):
        """Test processing a cross-cutting task that spans multiple domains."""
        engine = HandoffEngine()
        
        agent, package, reasoning = engine.process_task(
            task_id="task-003",
            task_goal="Implement complete user authentication system with UI, API, and tests",
            scope="Full auth feature",
            background="Critical for security",
            constraints="Must support OAuth and local auth",
            run_hooks=False,  # Disable hooks for this routing test
        )
        
        # Should route to Lead for coordination
        assert agent == "Lead"
        assert "cross" in reasoning.lower() or "Lead" in reasoning
    
    def test_handoff_history_audit_trail(self):
        """Test that handoff history maintains audit trail."""
        engine = HandoffEngine()
        
        # Process multiple tasks with hooks disabled
        engine.process_task(
            task_id="task-a",
            task_goal="Build form",
            scope="Frontend",
            background="User registration",
            run_hooks=False,
        )
        engine.process_task(
            task_id="task-b",
            task_goal="Create endpoint",
            scope="Backend",
            background="User registration",
            run_hooks=False,
        )
        
        # Get all handoffs
        all_handoffs = engine.get_all_handoffs()
        assert len(all_handoffs) == 2
        assert all_handoffs[0]["task_id"] == "task-a"
        assert all_handoffs[1]["task_id"] == "task-b"
    
    def test_fail_handoff(self):
        """Test marking a handoff as failed."""
        engine = HandoffEngine()
        
        engine.process_task(
            task_id="task-fail",
            task_goal="Build component",
            scope="Frontend",
            background="Test",
            run_hooks=False,
        )
        
        engine.fail_handoff("task-fail", "Missing dependencies: React Router")
        
        status = engine.get_task_status("task-fail")
        assert status == "failed"
