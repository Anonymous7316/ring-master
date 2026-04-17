"""Tests for the Handoff Tracker."""

import pytest
from datetime import datetime
from systems.handoff.tracker import HandoffHistory, HandoffRecord


class TestHandoffHistory:
    """Test the HandoffHistory tracker."""
    
    def test_log_handoff(self):
        """Test logging a handoff."""
        history = HandoffHistory()
        package = {"goal": "Build form", "scope": "UI"}
        
        record = history.log_handoff(
            task_id="task-1",
            agent="FrontendDeveloper",
            task_description="Build login form",
            package_dict=package,
        )
        
        assert record.task_id == "task-1"
        assert record.agent == "FrontendDeveloper"
        assert record.status == "pending"
        assert record.result is None
    
    def test_mark_completed(self):
        """Test marking a handoff as completed."""
        history = HandoffHistory()
        history.log_handoff("task-1", "FrontendDeveloper", "Build form", {})
        
        history.mark_completed("task-1", "Form built successfully")
        
        record = history.get_record("task-1")
        assert record.status == "completed"
        assert record.result == "Form built successfully"
    
    def test_mark_failed(self):
        """Test marking a handoff as failed."""
        history = HandoffHistory()
        history.log_handoff("task-1", "FrontendDeveloper", "Build form", {})
        
        history.mark_failed("task-1", "Missing React dependency")
        
        record = history.get_record("task-1")
        assert record.status == "failed"
        assert record.result == "Missing React dependency"
    
    def test_get_agent_handoffs(self):
        """Test retrieving handoffs for a specific agent."""
        history = HandoffHistory()
        history.log_handoff("task-1", "FrontendDeveloper", "Build form", {})
        history.log_handoff("task-2", "BackendDeveloper", "Create API", {})
        history.log_handoff("task-3", "FrontendDeveloper", "Build modal", {})
        
        frontend_handoffs = history.get_agent_handoffs("FrontendDeveloper")
        assert len(frontend_handoffs) == 2
        assert all(r.agent == "FrontendDeveloper" for r in frontend_handoffs)
    
    def test_get_pending_handoffs(self):
        """Test retrieving pending handoffs."""
        history = HandoffHistory()
        history.log_handoff("task-1", "FrontendDeveloper", "Build form", {})
        history.log_handoff("task-2", "BackendDeveloper", "Create API", {})
        
        history.mark_completed("task-1", "Done")
        
        pending = history.get_pending_handoffs()
        assert len(pending) == 1
        assert pending[0].task_id == "task-2"
    
    def test_get_all_records(self):
        """Test retrieving all records."""
        history = HandoffHistory()
        history.log_handoff("task-1", "FrontendDeveloper", "Build form", {})
        history.log_handoff("task-2", "BackendDeveloper", "Create API", {})
        
        all_records = history.get_all_records()
        assert len(all_records) == 2
    
    def test_record_to_dict(self):
        """Test converting record to dictionary."""
        history = HandoffHistory()
        record = history.log_handoff(
            "task-1",
            "FrontendDeveloper",
            "Build form",
            {"goal": "test"}
        )
        
        record_dict = record.to_dict()
        assert record_dict["task_id"] == "task-1"
        assert record_dict["agent"] == "FrontendDeveloper"
        assert record_dict["task_description"] == "Build form"
        assert record_dict["status"] == "pending"
