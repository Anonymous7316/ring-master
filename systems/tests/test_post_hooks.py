"""Tests for post-hook functions."""

import pytest
from systems.hooks.post_hooks import (
    verify_success,
    capture_results,
    handle_failure,
    propagate_status,
)


class TestVerifySuccess:
    """Test verify_success post-hook."""
    
    def test_completed_task_passes(self):
        """Test verification passes for completed task."""
        tracker = {"task-1": {"status": "completed"}}
        result = verify_success("task-1", tracker)
        assert result["status"] == "pass"
    
    def test_pending_task_fails(self):
        """Test verification fails for pending task."""
        tracker = {"task-1": {"status": "pending"}}
        result = verify_success("task-1", tracker)
        assert result["status"] == "fail"
    
    def test_failed_task_fails(self):
        """Test verification fails for failed task."""
        tracker = {"task-1": {"status": "failed"}}
        result = verify_success("task-1", tracker)
        assert result["status"] == "fail"
    
    def test_missing_task_fails(self):
        """Test verification fails for missing task."""
        result = verify_success("task-1", {})
        assert result["status"] == "fail"


class TestCaptureResults:
    """Test capture_results post-hook."""
    
    def test_capture_results_from_tracker(self):
        """Test capturing results from tracker."""
        tracker = {"task-1": {"status": "completed", "output": "test output"}}
        result_data = {"test": "data"}
        result = capture_results("task-1", tracker, result_data)
        assert result["status"] == "pass"
        assert "captured_fields" in result
    
    def test_capture_handles_missing_tracker(self):
        """Test capture handles missing task in tracker."""
        result = capture_results("task-1", {}, {})
        assert result["status"] == "pass"
    
    def test_capture_returns_field_list(self):
        """Test capture returns list of captured fields."""
        tracker = {
            "task-1": {
                "status": "completed",
                "agent": "FrontendDeveloper",
                "completed_at": "2026-04-16T12:00:00Z"
            }
        }
        result_data = {"output": "Result data"}
        result = capture_results("task-1", tracker, result_data)
        assert result["status"] == "pass"
        assert len(result["captured_fields"]) > 0


class TestHandleFailure:
    """Test handle_failure post-hook."""
    
    def test_failed_task_escalates(self):
        """Test failed task is escalated."""
        tracker = {"task-1": {"status": "failed", "error": "Timeout"}}
        result = handle_failure("task-1", tracker, "FrontendDeveloper")
        assert result["status"] == "pass"
        assert "escalation" in result
        assert result["escalation"]["escalate_to"] == "Lead"
    
    def test_no_failure_returns_no_escalation(self):
        """Test completed task has no escalation."""
        tracker = {"task-1": {"status": "completed"}}
        result = handle_failure("task-1", tracker, "FrontendDeveloper")
        assert result["status"] == "no_failure"
    
    def test_missing_task_returns_no_failure(self):
        """Test missing task returns no_failure status."""
        result = handle_failure("task-1", {}, "FrontendDeveloper")
        assert result["status"] == "no_failure"
    
    def test_failure_includes_suggestions(self):
        """Test failure includes remediation suggestions."""
        tracker = {"task-1": {"status": "failed", "error": "Timeout exceeded"}}
        result = handle_failure("task-1", tracker, "FrontendDeveloper")
        assert result["status"] == "pass"
        assert "suggestions" in result["escalation"]
        assert len(result["escalation"]["suggestions"]) > 0


class TestPropagateStatus:
    """Test propagate_status post-hook."""
    
    def test_propagate_unblocks_dependent(self):
        """Test propagate status unblocks dependent tasks."""
        tracker = {
            "task-1": {"status": "completed"},
            "task-2": {
                "blocking_dependencies": ["task-1"],
                "status": "pending"
            }
        }
        result = propagate_status("task-1", tracker)
        assert result["status"] == "pass"
        assert "triggered" in result
        assert "task-2" in result["triggered"]
    
    def test_no_dependents_returns_empty(self):
        """Test propagate with no dependents returns empty list."""
        tracker = {"task-1": {"status": "completed"}}
        result = propagate_status("task-1", tracker)
        assert result["status"] == "pass"
        assert result["triggered"] == []
    
    def test_propagate_respects_dependencies(self):
        """Test propagate only triggers when all deps complete."""
        tracker = {
            "task-1": {"status": "completed"},
            "task-2": {"status": "pending"},
            "task-3": {
                "blocking_dependencies": ["task-1", "task-2"],
                "status": "pending"
            }
        }
        result = propagate_status("task-1", tracker)
        assert result["status"] == "pass"
        # task-3 should not be triggered since task-2 is not complete
        assert "task-3" not in result["triggered"]
