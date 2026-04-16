"""Tests for quality gates script."""

import os
import subprocess

import pytest


class TestQualityGates:
    """Test quality gates execution."""

    def test_quality_gates_script_exists(self):
        """Test that quality-gates.sh exists."""
        script_path = "/Users/dhawalsarin/Projects/ring-master/hooks/quality-gates.sh"
        assert os.path.exists(script_path), "quality-gates.sh not found"

    def test_quality_gates_is_executable(self):
        """Test that quality-gates.sh is executable."""
        script_path = "/Users/dhawalsarin/Projects/ring-master/hooks/quality-gates.sh"
        assert os.access(script_path, os.X_OK), "quality-gates.sh not executable"

    def test_pytest_runs_successfully(self):
        """Test that pytest can run on hooks tests."""
        project_root = "/Users/dhawalsarin/Projects/ring-master"
        result = subprocess.run(
            ["python", "-m", "pytest", "systems/tests/test_hook_utils.py", "-q"],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, f"pytest failed: {result.stderr}"

    def test_coverage_report_generated(self):
        """Test that coverage report is generated."""
        project_root = "/Users/dhawalsarin/Projects/ring-master"
        result = subprocess.run(
            [
                "python",
                "-m",
                "pytest",
                "systems/tests/test_hook_utils.py",
                "--cov=systems/hooks",
                "--cov-report=html",
                "-q",
            ],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=60,
        )
        coverage_dir = os.path.join(project_root, "htmlcov")
        assert os.path.exists(coverage_dir), "Coverage report not generated"
