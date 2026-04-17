"""Tests for the Handoff Protocol."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

import pytest
from systems.handoff.protocol import (
    Priority,
    TaskDefinition,
    Dependencies,
    Context,
    AgentBrief,
    HandoffMetadata,
    HandoffPackage,
    HandoffPackageBuilder,
)


class TestHandoffPackageBuilder:
    """Test the HandoffPackageBuilder."""
    
    def test_build_complete_package(self):
        """Test building a complete handoff package."""
        builder = HandoffPackageBuilder(task_id="task-001")
        package = (
            builder
            .with_task_definition(
                goal="Implement user login form",
                scope="UI only, not auth backend",
                success_criteria="Form validates and submits correctly"
            )
            .with_context(
                background="User auth is blocking feature X",
                blocking_deps=["User model created"],
                dependent_work=["Integration testing"],
                constraints="Must use existing auth library"
            )
            .with_agent_brief(
                role_instructions="Focus on UI validation and error handling",
                prior_decisions=["Use React for UI", "Bootstrap for styling"],
                known_issues=["Auth library has CSRF token issue"]
            )
            .with_metadata(
                priority=Priority.HIGH,
                expected_duration="3 hours",
                lead_contact="lead@example.com"
            )
            .build()
        )
        
        assert package.task_id == "task-001"
        assert package.task_definition.goal == "Implement user login form"
        assert package.context.background == "User auth is blocking feature X"
        assert package.metadata.priority == Priority.HIGH
        assert package.metadata.expected_duration == "3 hours"
        assert package.metadata.lead_contact == "lead@example.com"
    
    def test_build_fails_without_task_definition(self):
        """Test that build fails if task definition is missing."""
        builder = HandoffPackageBuilder(task_id="task-001")
        builder.with_context(
            background="test",
            blocking_deps=[],
            dependent_work=[],
            constraints="test"
        )
        builder.with_agent_brief(role_instructions="test")
        builder.with_metadata(priority=Priority.NORMAL, expected_duration="1h", lead_contact="test")
        
        with pytest.raises(ValueError):
            builder.build()
    
    def test_build_fails_without_context(self):
        """Test that build fails if context is missing."""
        builder = HandoffPackageBuilder(task_id="task-001")
        builder.with_task_definition("goal", "scope", "criteria")
        builder.with_agent_brief(role_instructions="test")
        builder.with_metadata(priority=Priority.NORMAL, expected_duration="1h", lead_contact="test")
        
        with pytest.raises(ValueError):
            builder.build()
    
    def test_build_fails_without_agent_brief(self):
        """Test that build fails if agent brief is missing."""
        builder = HandoffPackageBuilder(task_id="task-001")
        builder.with_task_definition("goal", "scope", "criteria")
        builder.with_context("background", [], [], "constraints")
        builder.with_metadata(priority=Priority.NORMAL, expected_duration="1h", lead_contact="test")
        
        with pytest.raises(ValueError):
            builder.build()
    
    def test_build_fails_without_metadata(self):
        """Test that build fails if metadata is missing."""
        builder = HandoffPackageBuilder(task_id="task-001")
        builder.with_task_definition("goal", "scope", "criteria")
        builder.with_context("background", [], [], "constraints")
        builder.with_agent_brief(role_instructions="test")
        
        with pytest.raises(ValueError):
            builder.build()
    
    def test_package_to_dict(self):
        """Test converting package to dictionary."""
        builder = HandoffPackageBuilder(task_id="task-001")
        package = (
            builder
            .with_task_definition("goal", "scope", "criteria")
            .with_context("background", ["dep1"], ["dep2"], "constraints")
            .with_agent_brief("instructions", ["decision1"], ["issue1"])
            .with_metadata(Priority.NORMAL, "2h", "contact@test.com")
            .build()
        )
        
        pkg_dict = package.to_dict()
        assert pkg_dict["task_id"] == "task-001"
        assert pkg_dict["goal"] == "goal"
        assert pkg_dict["scope"] == "scope"
        assert pkg_dict["success_criteria"] == "criteria"
        assert pkg_dict["background"] == "background"
        assert pkg_dict["blocking_dependencies"] == ["dep1"]
        assert pkg_dict["dependent_work"] == ["dep2"]
        assert pkg_dict["constraints"] == "constraints"
        assert pkg_dict["role_instructions"] == "instructions"
        assert pkg_dict["prior_decisions"] == ["decision1"]
        assert pkg_dict["known_issues"] == ["issue1"]
        assert pkg_dict["priority"] == "normal"
        assert pkg_dict["expected_duration"] == "2h"
        assert pkg_dict["lead_contact"] == "contact@test.com"
    
    def test_build_with_empty_dependencies(self):
        """Test building with empty dependency lists."""
        builder = HandoffPackageBuilder(task_id="task-empty-deps")
        package = (
            builder
            .with_task_definition("goal", "scope", "criteria")
            .with_context("background", [], [], "constraints")
            .with_agent_brief("instructions")
            .with_metadata(Priority.LOW, "1h", "contact@test.com")
            .build()
        )
        
        assert package.context.dependencies.blocking == []
        assert package.context.dependencies.dependent == []
    
    def test_builder_allows_method_chaining(self):
        """Test that builder supports method chaining."""
        result = (
            HandoffPackageBuilder("task-chain")
            .with_task_definition("goal", "scope", "criteria")
            .with_context("background", [], [], "constraints")
            .with_agent_brief("instructions")
            .with_metadata(Priority.CRITICAL, "urgent", "contact@test.com")
        )
        
        # Result should be a builder instance, not a package
        assert isinstance(result, HandoffPackageBuilder)
        # Can call build to get the package
        package = result.build()
        assert package.task_id == "task-chain"
