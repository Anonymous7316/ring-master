"""Tests for the Classifier and Framework."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

import pytest
from systems.handoff.framework import (
    Classifier,
    TaskDomain,
    SkillMatcher,
    DependencyResolver,
    Router,
)


class TestClassifier:
    """Test the Classifier."""
    
    def test_classify_frontend_task(self):
        """Test classifying a frontend task."""
        classifier = Classifier()
        domain = classifier.classify("Build a login form with validation")
        assert domain == TaskDomain.FRONTEND
    
    def test_classify_backend_task(self):
        """Test classifying a backend task."""
        classifier = Classifier()
        domain = classifier.classify("Create user authentication API endpoint")
        assert domain == TaskDomain.BACKEND
    
    def test_classify_qa_task(self):
        """Test classifying a QA task."""
        classifier = Classifier()
        domain = classifier.classify("Test login flow across browsers")
        assert domain == TaskDomain.QA
    
    def test_classify_cross_cutting_task(self):
        """Test classifying a cross-cutting task."""
        classifier = Classifier()
        domain = classifier.classify("Implement user authentication system with UI, API, and tests")
        assert domain == TaskDomain.CROSS_CUTTING


class TestSkillMatcher:
    """Test the SkillMatcher."""
    
    def test_has_skill(self):
        """Test checking if agent has a skill."""
        matcher = SkillMatcher()
        assert matcher.has_skill("FrontendDeveloper", "React") is True
        assert matcher.has_skill("BackendDeveloper", "API Design") is True
        assert matcher.has_skill("FrontendDeveloper", "Python") is False
    
    def test_match_required_skills(self):
        """Test matching required skills."""
        matcher = SkillMatcher()
        all_present, missing = matcher.match("FrontendDeveloper", ["React", "TypeScript"])
        assert all_present is True
        assert missing == []
    
    def test_match_missing_skills(self):
        """Test matching when skills are missing."""
        matcher = SkillMatcher()
        all_present, missing = matcher.match("FrontendDeveloper", ["React", "Python"])
        assert all_present is False
        assert "Python" in missing


class TestDependencyResolver:
    """Test the DependencyResolver."""
    
    def test_resolve_blockers_all_satisfied(self):
        """Test resolving blockers when all are satisfied."""
        resolver = DependencyResolver()
        resolver.register_task("dep-1", "done")
        resolver.register_task("dep-2", "done")
        
        all_satisfied, unsatisfied = resolver.resolve_blockers(["dep-1", "dep-2"])
        assert all_satisfied is True
        assert unsatisfied == []
    
    def test_resolve_blockers_some_unsatisfied(self):
        """Test resolving blockers when some are not satisfied."""
        resolver = DependencyResolver()
        resolver.register_task("dep-1", "done")
        resolver.register_task("dep-2", "pending")
        
        all_satisfied, unsatisfied = resolver.resolve_blockers(["dep-1", "dep-2"])
        assert all_satisfied is False
        assert "dep-2" in unsatisfied


class TestRouter:
    """Test the Router."""
    
    def test_route_frontend_task(self):
        """Test routing a frontend task."""
        router = Router()
        agent, reasoning = router.route(
            "task-1",
            "Build login form",
            scope="UI component"
        )
        assert agent == "FrontendDeveloper"
        assert "frontend" in reasoning.lower()
    
    def test_route_backend_task(self):
        """Test routing a backend task."""
        router = Router()
        agent, reasoning = router.route(
            "task-2",
            "Create API endpoint for user registration"
        )
        assert agent == "BackendDeveloper"
    
    def test_route_cross_cutting_task(self):
        """Test routing a cross-cutting task to Lead."""
        router = Router()
        agent, reasoning = router.route(
            "task-complex",
            "Implement full authentication system with React UI, Node.js API, and comprehensive tests"
        )
        assert agent == "Lead"
        assert "cross_cutting" in reasoning.lower() or "lead" in reasoning.lower()
    
    def test_route_escalates_on_missing_skills(self):
        """Test that routing escalates to Lead on missing skills."""
        router = Router()
        agent, reasoning = router.route(
            "task-3",
            "Build login form",
            required_skills=["Rust", "WebAssembly"]
        )
        assert agent == "Lead"
        assert "missing skills" in reasoning.lower()
    
    def test_route_escalates_on_blocked_dependencies(self):
        """Test that routing escalates when dependencies are blocked."""
        router = Router()
        router.dependency_resolver.register_task("user-model", "pending")
        
        agent, reasoning = router.route(
            "task-4",
            "Create user API endpoint",
            blocking_deps=["user-model"]
        )
        assert agent == "Lead"
        assert "dependencies" in reasoning.lower()
