"""Post-hook implementations for handoff verification and propagation."""

from typing import Dict, Any, List

from systems.hooks.utils import log_hook_execution


def verify_success(task_id: str, tracker: Dict[str, Any]) -> Dict[str, Any]:
    """Verify task was completed successfully.
    
    Args:
        task_id: ID of task to verify
        tracker: Dictionary of task status
        
    Returns:
        {"status": "pass"} or {"status": "fail", "reason": "..."}
    """
    if task_id not in tracker:
        log_hook_execution("verify_success", "fail", f"Task {task_id} not found")
        return {"status": "fail", "reason": f"Task {task_id} not found in history"}
    
    task_record = tracker[task_id]
    status = task_record.get("status")
    
    if status == "completed":
        log_hook_execution("verify_success", "pass", f"Task {task_id} completed")
        return {"status": "pass", "confirmed_at": task_record.get("completed_at")}
    else:
        log_hook_execution(
            "verify_success",
            "fail",
            f"Task {task_id} status: {status}"
        )
        return {
            "status": "fail",
            "reason": f"Task not completed, status: {status}"
        }


def capture_results(
    task_id: str,
    tracker: Dict[str, Any],
    result_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Capture and archive task results.
    
    Args:
        task_id: ID of completed task
        tracker: Task history tracker
        result_data: Results from task execution
        
    Returns:
        {"status": "pass", "captured_fields": [...]}
    """
    captured_fields = []
    
    if task_id in tracker:
        task_record = tracker[task_id]
        
        # Capture key fields
        if "status" in task_record:
            captured_fields.append("status")
        if "agent" in task_record:
            captured_fields.append("agent")
        if "completed_at" in task_record:
            captured_fields.append("completed_at")
    
    # Capture result data
    if result_data:
        if "output" in result_data:
            captured_fields.append("output")
        if "error" in result_data:
            captured_fields.append("error")
    
    log_hook_execution(
        "capture_results",
        "pass",
        f"Captured {len(captured_fields)} fields"
    )
    return {"status": "pass", "captured_fields": captured_fields}


def handle_failure(
    task_id: str,
    tracker: Dict[str, Any],
    agent_name: str
) -> Dict[str, Any]:
    """Handle task failure, escalate to Lead, suggest remediation.
    
    Args:
        task_id: ID of failed task
        tracker: Task history
        agent_name: Name of agent that failed
        
    Returns:
        {"status": "pass", "escalation": {...}} or {"status": "no_failure"}
    """
    if task_id not in tracker:
        return {"status": "no_failure"}
    
    task_record = tracker[task_id]
    status = task_record.get("status")
    
    if status != "failed":
        return {"status": "no_failure"}
    
    # Extract failure reason
    error_msg = task_record.get("error", "Unknown error")
    
    # Generate remediation suggestions
    suggestions = []
    if "timeout" in error_msg.lower():
        suggestions.append("Increase expected_duration or split task")
    elif "dependency" in error_msg.lower():
        suggestions.append("Re-check blocking dependencies are complete")
    elif "coverage" in error_msg.lower():
        suggestions.append("Address code coverage issues (< 80%)")
    else:
        suggestions.append("Review agent execution logs for details")
    
    log_hook_execution(
        "handle_failure",
        "pass",
        f"Escalating failure of {task_id} to Lead"
    )
    
    return {
        "status": "pass",
        "escalation": {
            "task_id": task_id,
            "agent": agent_name,
            "reason": error_msg,
            "suggestions": suggestions,
            "escalate_to": "Lead"
        }
    }


def propagate_status(
    completed_task_id: str,
    tracker: Dict[str, Any]
) -> Dict[str, Any]:
    """Propagate status of completed task to unblock dependents.
    
    Args:
        completed_task_id: ID of task that just completed
        tracker: Task history
        
    Returns:
        {"status": "pass", "triggered": [...]}
    """
    triggered_tasks = []
    
    # Find all tasks that depend on this one
    for task_id, task_record in tracker.items():
        blocking_deps = task_record.get("blocking_dependencies", [])
        
        if completed_task_id in blocking_deps:
            # Check if all blocking dependencies are now complete
            all_deps_complete = all(
                tracker.get(dep_id, {}).get("status") == "completed"
                for dep_id in blocking_deps
            )
            
            if all_deps_complete and task_record.get("status") == "pending":
                triggered_tasks.append(task_id)
                log_hook_execution(
                    "propagate_status",
                    "pass",
                    f"Ready to trigger {task_id}"
                )
    
    log_hook_execution(
        "propagate_status",
        "pass",
        f"Triggered {len(triggered_tasks)} dependent tasks"
    )
    
    return {"status": "pass", "triggered": triggered_tasks}
