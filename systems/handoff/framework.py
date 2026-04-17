"""Decision framework: Intelligent task routing to agents."""

from typing import List, Optional, Tuple
from enum import Enum


class TaskDomain(Enum):
    """Task domain classification."""
    FRONTEND = "frontend"
    BACKEND = "backend"
    QA = "qa"
    CROSS_CUTTING = "cross_cutting"


class Classifier:
    """Classifies tasks by domain based on keywords and scope."""
    
    FRONTEND_KEYWORDS = {
        "ui", "ux", "form", "button", "modal", "component",
        "layout", "style", "css", "html", "react", "vue",
        "angular", "frontend", "client", "browser", "render",
        "interface", "screen", "page", "view"
    }
    
    BACKEND_KEYWORDS = {
        "api", "endpoint", "database", "db", "query", "model",
        "backend", "server", "logic", "auth", "token", "permission",
        "validation", "business logic", "service", "controller",
        "middleware", "route", "handler"
    }
    
    QA_KEYWORDS = {
        "test", "qa", "bug", "quality", "validate", "verify",
        "qc", "regression", "e2e", "unit test", "integration test",
        "browser test", "functional test", "smoke test", "check"
    }
    
    def classify(self, task_description: str, scope: str = "") -> TaskDomain:
        """
        Classify a task by domain.
        
        Args:
            task_description: Description of the task
            scope: Additional scope information
            
        Returns:
            TaskDomain classification
        """
        combined_text = f"{task_description} {scope}".lower()
        
        # Count keyword matches per domain
        frontend_score = sum(1 for kw in self.FRONTEND_KEYWORDS if kw in combined_text)
        backend_score = sum(1 for kw in self.BACKEND_KEYWORDS if kw in combined_text)
        qa_score = sum(1 for kw in self.QA_KEYWORDS if kw in combined_text)
        
        # Get the max score
        max_score = max(frontend_score, backend_score, qa_score)
        
        if max_score == 0:
            # No strong match, default to cross-cutting (Lead coordinates)
            return TaskDomain.CROSS_CUTTING
        
        # Count how many domains have > 0 matches
        active_domains = sum(1 for s in [frontend_score, backend_score, qa_score] if s > 0)
        
        # Count how many domains tied for the max score
        tied_domains = sum(1 for s in [frontend_score, backend_score, qa_score] if s == max_score)
        
        # Cross-cutting detection: only if multiple domains are well-represented
        # Require either:
        # 1. Two or more domains tied with score >= 2, OR
        # 2. Three domains all with score > 0 and close scores (max - min <= 1)
        if tied_domains >= 2 and max_score >= 2:
            return TaskDomain.CROSS_CUTTING
        
        if active_domains == 3:
            scores = [frontend_score, backend_score, qa_score]
            if max(scores) - min(s for s in scores if s > 0) <= 1:
                return TaskDomain.CROSS_CUTTING
        
        # Return highest scoring domain
        # Tie-breaking order (by domain priority): QA > Backend > Frontend
        if qa_score == max_score:
            return TaskDomain.QA
        elif backend_score == max_score:
            return TaskDomain.BACKEND
        else:
            return TaskDomain.FRONTEND


class SkillMatcher:
    """Verifies agent capability to handle a task."""
    
    def __init__(self):
        # Agent profiles: agent name -> list of skills
        self.agent_profiles = {
            "FrontendDeveloper": [
                "React", "Vue", "Angular", "CSS", "HTML",
                "JavaScript", "TypeScript", "UI/UX", "Component Design"
            ],
            "BackendDeveloper": [
                "Python", "Node.js", "Java", "API Design",
                "Database", "SQL", "Authentication", "Business Logic"
            ],
            "QAEngineer": [
                "Test Automation", "Selenium", "Jest", "Pytest",
                "E2E Testing", "Unit Testing", "Test Planning"
            ],
        }
    
    def has_skill(self, agent: str, required_skill: str) -> bool:
        """Check if agent has a required skill."""
        # Validate required skill is not empty
        if not required_skill or not required_skill.strip():
            return False
        
        if agent not in self.agent_profiles:
            return False
        
        agent_skills = self.agent_profiles[agent]
        # Case-insensitive exact matching
        return any(
            required_skill.lower() == skill.lower()
            for skill in agent_skills
        )
    
    def get_agent_skills(self, agent: str) -> List[str]:
        """Get all skills for an agent."""
        return self.agent_profiles.get(agent, [])
    
    def match(self, agent: str, required_skills: List[str]) -> Tuple[bool, List[str]]:
        """
        Match agent against required skills.
        
        Returns:
            (all_skills_present, missing_skills)
        """
        missing = [s for s in required_skills if not self.has_skill(agent, s)]
        return len(missing) == 0, missing


class DependencyResolver:
    """Resolves task dependencies and identifies blockers."""
    
    def __init__(self):
        self.task_status = {}  # task_id -> "pending" | "in_progress" | "done" | "blocked"
    
    def register_task(self, task_id: str, status: str = "pending"):
        """Register a task with its status."""
        self.task_status[task_id] = status
    
    def mark_done(self, task_id: str):
        """Mark a task as complete."""
        self.task_status[task_id] = "done"
    
    def resolve_blockers(self, blocking_deps: List[str]) -> Tuple[bool, List[str]]:
        """
        Check if blocking dependencies are satisfied.
        
        Returns:
            (all_satisfied, unsatisfied_deps)
        """
        unsatisfied = [
            dep for dep in blocking_deps
            if self.task_status.get(dep, "pending") != "done"
        ]
        return len(unsatisfied) == 0, unsatisfied
    
    def get_task_status(self, task_id: str) -> str:
        """Get status of a task."""
        return self.task_status.get(task_id, "unknown")


class Router:
    """Routes tasks to appropriate agents based on classification, skills, and dependencies."""
    
    def __init__(self):
        self.classifier = Classifier()
        self.skill_matcher = SkillMatcher()
        self.dependency_resolver = DependencyResolver()
    
    def route(
        self,
        task_id: str,
        task_description: str,
        scope: str = "",
        required_skills: Optional[List[str]] = None,
        blocking_deps: Optional[List[str]] = None,
    ) -> Tuple[str, str]:
        """
        Route a task to an agent.
        
        Returns:
            (agent_name, reasoning)
        """
        # Level 1: Classification
        domain = self.classifier.classify(task_description, scope)
        
        # Map domain to primary agent
        domain_to_agent = {
            TaskDomain.FRONTEND: "FrontendDeveloper",
            TaskDomain.BACKEND: "BackendDeveloper",
            TaskDomain.QA: "QAEngineer",
            TaskDomain.CROSS_CUTTING: "Lead",
        }
        
        primary_agent = domain_to_agent[domain]
        
        # Level 2: Skill Matching
        if required_skills:
            has_skills, missing_skills = self.skill_matcher.match(primary_agent, required_skills)
            if not has_skills:
                return "Lead", f"Agent {primary_agent} missing skills: {missing_skills}. Escalating to Lead."
        
        # Level 3: Dependency Resolution
        if blocking_deps:
            all_satisfied, unsatisfied = self.dependency_resolver.resolve_blockers(blocking_deps)
            if not all_satisfied:
                return "Lead", f"Blocking dependencies not met: {unsatisfied}. Queuing with Lead."
        
        # Level 4: Success
        reasoning = f"Classified as {domain.value}. Routed to {primary_agent}."
        return primary_agent, reasoning
