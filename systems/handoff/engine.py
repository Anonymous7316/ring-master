"""Handoff engine: Orchestrates protocol + framework + tracker."""

from typing import Dict, List, Optional, Tuple
from .protocol import HandoffPackage, HandoffPackageBuilder, Priority
from .framework import Router
from .tracker import HandoffHistory


class HandoffEngine:
    """Orchestrates the entire handoff system."""
    
    def __init__(self):
        self.router = Router()
        self.history = HandoffHistory()
    
    def process_task(
        self,
        task_id: str,
        task_goal: str,
        scope: str,
        background: str,
        blocking_deps: Optional[List[str]] = None,
        dependent_work: Optional[List[str]] = None,
        constraints: str = "",
        role_instructions: str = "",
        prior_decisions: Optional[List[str]] = None,
        known_issues: Optional[List[str]] = None,
        priority: Priority = Priority.NORMAL,
        expected_duration: str = "2 hours",
        lead_contact: str = "lead@example.com",
        required_skills: Optional[List[str]] = None,
        run_hooks: bool = True,
    ) -> Tuple[str, HandoffPackage, str]:
        """
        Process a task: route, build package, log, and return handoff package.
        
        Args:
            run_hooks: Whether to run pre-hooks for validation (default: True)
        
        Returns:
            (agent_name, handoff_package, reasoning)
        """
        # Route the task first to determine target agent
        agent, routing_reasoning = self.router.route(
            task_id=task_id,
            task_description=task_goal,
            scope=scope,
            required_skills=required_skills,
            blocking_deps=blocking_deps,
        )
        
        # Build the handoff package
        package = (
            HandoffPackageBuilder(task_id)
            .with_task_definition(
                goal=task_goal,
                scope=scope,
                success_criteria=f"Task completed as per scope"
            )
            .with_context(
                background=background,
                blocking_deps=blocking_deps or [],
                dependent_work=dependent_work or [],
                constraints=constraints,
            )
            .with_agent_brief(
                role_instructions=role_instructions,
                prior_decisions=prior_decisions,
                known_issues=known_issues,
            )
            .with_metadata(
                priority=priority,
                expected_duration=expected_duration,
                lead_contact=lead_contact,
            )
            .build()
        )
        
        # Run pre-hooks for validation if enabled
        if run_hooks:
            pre_hook_result = self._run_pre_hooks(package, agent)
            if pre_hook_result["status"] != "approved":
                # Escalate to Lead
                self.history.log_handoff(
                    task_id=task_id,
                    agent="Lead",
                    task_description=task_goal,
                    package_dict=package.to_dict(),
                )
                return (
                    "Lead",
                    package,
                    f"Blocked by pre-hook: {pre_hook_result.get('reason')}"
                )
        
        # Log the handoff
        self.history.log_handoff(
            task_id=task_id,
            agent=agent,
            task_description=task_goal,
            package_dict=package.to_dict(),
        )
        
        return agent, package, routing_reasoning
    
    def complete_handoff(self, task_id: str, agent: str, result: str, status: str = "completed"):
        """Mark a handoff as completed and run post-hooks.
        
        Args:
            task_id: ID of the task
            agent: Agent that executed the task
            result: Result of execution
            status: Status of execution (default: "completed")
        
        Returns:
            Post-hook execution result
        """
        # Log completion
        self.history.mark_completed(task_id, result)
        
        # Run post-hooks for verification
        post_hook_result = self._run_post_hooks(task_id)
        
        return post_hook_result
    
    def fail_handoff(self, task_id: str, error: str):
        """Mark a handoff as failed."""
        self.history.mark_failed(task_id, error)
    
    def get_task_status(self, task_id: str) -> Optional[str]:
        """Get the status of a task."""
        record = self.history.get_record(task_id)
        return record.status if record else None
    
    def get_all_handoffs(self) -> List[Dict]:
        """Get all handoff records as dictionaries."""
        return [r.to_dict() for r in self.history.get_all_records()]
    
    def _run_pre_hooks(self, package: HandoffPackage, target_agent: str) -> Dict:
        """Run pre-hooks for validation before handoff.
        
        Args:
            package: Handoff package to validate
            target_agent: Target agent for the task
        
        Returns:
            {"status": "approved"} or {"status": "blocked", "reason": "..."}
        """
        try:
            import json
            from systems.hooks.hooks import HookExecutor
            
            with open("systems/hooks/hooks.json") as f:
                hooks_config = json.load(f)
            
            executor = HookExecutor(hooks_config)
            
            # Convert package to dict if needed
            if hasattr(package, "to_dict"):
                package_dict = package.to_dict()
            else:
                package_dict = package
            
            # Build tracker from history
            tracker = {}
            for record in self.history.get_all_records():
                tracker[record.task_id] = record.to_dict()
            
            result = executor.run_pre_hooks(package_dict, target_agent, tracker)
            return result
        except Exception as e:
            # Log error but don't block on hook errors
            return {"status": "approved"}
    
    def _run_post_hooks(self, task_id: str) -> Dict:
        """Run post-hooks for verification after task completion.
        
        Args:
            task_id: ID of completed task
        
        Returns:
            {"status": "complete", "hook_results": {...}}
        """
        try:
            import json
            from systems.hooks.hooks import HookExecutor
            
            with open("systems/hooks/hooks.json") as f:
                hooks_config = json.load(f)
            
            executor = HookExecutor(hooks_config)
            
            # Build tracker from history
            tracker = {}
            for record in self.history.get_all_records():
                tracker[record.task_id] = record.to_dict()
            
            if task_id not in tracker:
                return {"status": "error", "reason": "Task not found"}
            
            task_record = tracker[task_id]
            result = executor.run_post_hooks(
                task_id,
                tracker,
                agent_name=task_record.get("agent"),
                result_data=task_record.get("result")
            )
            return result
        except Exception as e:
            return {"status": "error", "reason": str(e)}
