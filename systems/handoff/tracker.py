"""Handoff tracker: Audit log and history management."""

from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class HandoffRecord:
    """Record of a single handoff."""
    task_id: str
    agent: str
    timestamp: datetime
    task_description: str
    package_dict: Dict
    result: Optional[str] = None
    status: str = "pending"  # pending, completed, failed
    
    def to_dict(self) -> dict:
        """Convert record to dictionary."""
        return {
            "task_id": self.task_id,
            "agent": self.agent,
            "timestamp": self.timestamp.isoformat(),
            "task_description": self.task_description,
            "status": self.status,
            "result": self.result,
        }


class HandoffHistory:
    """Maintains audit log of all handoffs."""
    
    def __init__(self):
        self.records: List[HandoffRecord] = []
        self.task_to_record: Dict[str, HandoffRecord] = {}
    
    def log_handoff(
        self,
        task_id: str,
        agent: str,
        task_description: str,
        package_dict: Dict,
    ) -> HandoffRecord:
        """Log a new handoff."""
        record = HandoffRecord(
            task_id=task_id,
            agent=agent,
            timestamp=datetime.now(),
            task_description=task_description,
            package_dict=package_dict,
        )
        self.records.append(record)
        self.task_to_record[task_id] = record
        return record
    
    def mark_completed(self, task_id: str, result: str):
        """Mark a handoff as completed."""
        if task_id in self.task_to_record:
            self.task_to_record[task_id].status = "completed"
            self.task_to_record[task_id].result = result
    
    def mark_failed(self, task_id: str, error: str):
        """Mark a handoff as failed."""
        if task_id in self.task_to_record:
            self.task_to_record[task_id].status = "failed"
            self.task_to_record[task_id].result = error
    
    def get_record(self, task_id: str) -> Optional[HandoffRecord]:
        """Get a specific handoff record."""
        return self.task_to_record.get(task_id)
    
    def get_agent_handoffs(self, agent: str) -> List[HandoffRecord]:
        """Get all handoffs to a specific agent."""
        return [r for r in self.records if r.agent == agent]
    
    def get_pending_handoffs(self) -> List[HandoffRecord]:
        """Get all pending handoffs."""
        return [r for r in self.records if r.status == "pending"]
    
    def get_all_records(self) -> List[HandoffRecord]:
        """Get all handoff records."""
        return self.records.copy()
