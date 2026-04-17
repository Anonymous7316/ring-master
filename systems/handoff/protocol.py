"""Handoff protocol: Standardized package format for task delegation."""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class Priority(Enum):
    """Task priority levels."""
    CRITICAL = "critical"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


@dataclass
class TaskDefinition:
    """Defines the task goal, scope, and success criteria."""
    goal: str
    scope: str
    success_criteria: str


@dataclass
class Dependencies:
    """Captures task dependencies."""
    blocking: List[str] = field(default_factory=list)
    dependent: List[str] = field(default_factory=list)


@dataclass
class Context:
    """Provides background, dependencies, and constraints."""
    background: str
    dependencies: Dependencies
    constraints: str


@dataclass
class AgentBrief:
    """Role-specific instructions and decisions for the agent."""
    role_instructions: str
    prior_decisions: List[str] = field(default_factory=list)
    known_issues: List[str] = field(default_factory=list)


@dataclass
class HandoffMetadata:
    """Metadata about the handoff."""
    priority: Priority
    expected_duration: str
    lead_contact: str


@dataclass
class HandoffPackage:
    """Complete handoff package sent to an agent."""
    task_id: str
    task_definition: TaskDefinition
    context: Context
    agent_brief: AgentBrief
    metadata: HandoffMetadata
    
    def to_dict(self) -> dict:
        """Convert package to dictionary for logging."""
        return {
            "task_id": self.task_id,
            "goal": self.task_definition.goal,
            "scope": self.task_definition.scope,
            "success_criteria": self.task_definition.success_criteria,
            "background": self.context.background,
            "blocking_dependencies": self.context.dependencies.blocking,
            "dependent_work": self.context.dependencies.dependent,
            "constraints": self.context.constraints,
            "role_instructions": self.agent_brief.role_instructions,
            "prior_decisions": self.agent_brief.prior_decisions,
            "known_issues": self.agent_brief.known_issues,
            "priority": self.metadata.priority.value,
            "expected_duration": self.metadata.expected_duration,
            "lead_contact": self.metadata.lead_contact,
        }


class HandoffPackageBuilder:
    """Builder for constructing HandoffPackage instances."""
    
    def __init__(self, task_id: str):
        self.task_id = task_id
        self._task_definition: Optional[TaskDefinition] = None
        self._context: Optional[Context] = None
        self._agent_brief: Optional[AgentBrief] = None
        self._metadata: Optional[HandoffMetadata] = None
    
    def with_task_definition(
        self, goal: str, scope: str, success_criteria: str
    ) -> "HandoffPackageBuilder":
        """Add task definition."""
        self._task_definition = TaskDefinition(
            goal=goal, scope=scope, success_criteria=success_criteria
        )
        return self
    
    def with_context(
        self,
        background: str,
        blocking_deps: List[str],
        dependent_work: List[str],
        constraints: str,
    ) -> "HandoffPackageBuilder":
        """Add context."""
        self._context = Context(
            background=background,
            dependencies=Dependencies(blocking=blocking_deps, dependent=dependent_work),
            constraints=constraints,
        )
        return self
    
    def with_agent_brief(
        self,
        role_instructions: str,
        prior_decisions: Optional[List[str]] = None,
        known_issues: Optional[List[str]] = None,
    ) -> "HandoffPackageBuilder":
        """Add agent brief."""
        self._agent_brief = AgentBrief(
            role_instructions=role_instructions,
            prior_decisions=prior_decisions or [],
            known_issues=known_issues or [],
        )
        return self
    
    def with_metadata(
        self, priority: Priority, expected_duration: str, lead_contact: str
    ) -> "HandoffPackageBuilder":
        """Add metadata."""
        self._metadata = HandoffMetadata(
            priority=priority,
            expected_duration=expected_duration,
            lead_contact=lead_contact,
        )
        return self
    
    def build(self) -> HandoffPackage:
        """Build the package."""
        if not all([self._task_definition, self._context, self._agent_brief, self._metadata]):
            raise ValueError("All components (task, context, brief, metadata) must be set")
        
        return HandoffPackage(
            task_id=self.task_id,
            task_definition=self._task_definition,
            context=self._context,
            agent_brief=self._agent_brief,
            metadata=self._metadata,
        )
