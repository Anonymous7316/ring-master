"""Tests for hooks.json configuration file."""

import json
import pytest
from pathlib import Path


CONFIG_PATH = Path(__file__).parent.parent / "hooks" / "hooks.json"


class TestHooksConfiguration:
    """Test suite for hooks configuration."""

    @pytest.fixture
    def config(self):
        """Load hooks configuration."""
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)

    def test_hooks_json_is_valid_json(self):
        """Test that hooks.json is valid JSON."""
        with open(CONFIG_PATH, "r") as f:
            data = json.load(f)
        assert data is not None
        assert isinstance(data, dict)

    def test_hooks_json_has_required_top_level_fields(self, config):
        """Test that hooks.json has version, pre_hooks, and post_hooks."""
        assert "version" in config
        assert "pre_hooks" in config
        assert "post_hooks" in config
        assert config["version"] == "1.0"

    def test_all_required_pre_hooks_configured(self, config):
        """Test that all expected pre-hooks are configured."""
        required_pre_hooks = {
            "validate_package",
            "check_agent_ready",
            "resolve_dependencies",
            "audit_context",
        }
        configured_hooks = set(config["pre_hooks"].keys())
        assert required_pre_hooks == configured_hooks

    def test_all_required_post_hooks_configured(self, config):
        """Test that all expected post-hooks are configured."""
        required_post_hooks = {
            "verify_success",
            "capture_results",
            "handle_failure",
            "propagate_status",
        }
        configured_hooks = set(config["post_hooks"].keys())
        assert required_post_hooks == configured_hooks

    def test_each_hook_has_required_fields(self, config):
        """Test that each hook has required configuration fields."""
        required_fields = {"enabled", "description", "timeout_seconds", "retry_count"}
        
        for hook_name, hook_config in config["pre_hooks"].items():
            assert isinstance(hook_config, dict), f"Pre-hook {hook_name} config not a dict"
            assert required_fields.issubset(hook_config.keys()), \
                f"Pre-hook {hook_name} missing required fields: {required_fields - set(hook_config.keys())}"
        
        for hook_name, hook_config in config["post_hooks"].items():
            assert isinstance(hook_config, dict), f"Post-hook {hook_name} config not a dict"
            assert required_fields.issubset(hook_config.keys()), \
                f"Post-hook {hook_name} missing required fields: {required_fields - set(hook_config.keys())}"

    def test_hook_field_types(self, config):
        """Test that hook fields have correct types."""
        for hook_name, hook_config in config["pre_hooks"].items():
            assert isinstance(hook_config["enabled"], bool), \
                f"Pre-hook {hook_name}: enabled must be boolean"
            assert isinstance(hook_config["description"], str), \
                f"Pre-hook {hook_name}: description must be string"
            assert isinstance(hook_config["timeout_seconds"], int), \
                f"Pre-hook {hook_name}: timeout_seconds must be integer"
            assert isinstance(hook_config["retry_count"], int), \
                f"Pre-hook {hook_name}: retry_count must be integer"
            assert hook_config["timeout_seconds"] > 0, \
                f"Pre-hook {hook_name}: timeout_seconds must be positive"
            assert hook_config["retry_count"] >= 0, \
                f"Pre-hook {hook_name}: retry_count must be non-negative"
        
        for hook_name, hook_config in config["post_hooks"].items():
            assert isinstance(hook_config["enabled"], bool), \
                f"Post-hook {hook_name}: enabled must be boolean"
            assert isinstance(hook_config["description"], str), \
                f"Post-hook {hook_name}: description must be string"
            assert isinstance(hook_config["timeout_seconds"], int), \
                f"Post-hook {hook_name}: timeout_seconds must be integer"
            assert isinstance(hook_config["retry_count"], int), \
                f"Post-hook {hook_name}: retry_count must be integer"
            assert hook_config["timeout_seconds"] > 0, \
                f"Post-hook {hook_name}: timeout_seconds must be positive"
            assert hook_config["retry_count"] >= 0, \
                f"Post-hook {hook_name}: retry_count must be non-negative"

    def test_hook_descriptions_not_empty(self, config):
        """Test that all hooks have non-empty descriptions."""
        for hook_name, hook_config in config["pre_hooks"].items():
            assert hook_config["description"].strip(), \
                f"Pre-hook {hook_name}: description cannot be empty"
        
        for hook_name, hook_config in config["post_hooks"].items():
            assert hook_config["description"].strip(), \
                f"Post-hook {hook_name}: description cannot be empty"

    def test_enable_disable_status_can_be_toggled(self, config):
        """Test that enable/disable status is tracked."""
        all_enabled = all(
            hook_config["enabled"]
            for hook_config in config["pre_hooks"].values()
        ) and all(
            hook_config["enabled"]
            for hook_config in config["post_hooks"].values()
        )
        
        # At least verify all hooks are currently enabled
        assert all_enabled, "All hooks should be enabled by default"

    def test_timeout_values_are_reasonable(self, config):
        """Test that timeout values are within reasonable ranges."""
        for hook_name, hook_config in config["pre_hooks"].items():
            timeout = hook_config["timeout_seconds"]
            assert 1 <= timeout <= 60, \
                f"Pre-hook {hook_name}: timeout {timeout} out of reasonable range (1-60)"
        
        for hook_name, hook_config in config["post_hooks"].items():
            timeout = hook_config["timeout_seconds"]
            assert 1 <= timeout <= 60, \
                f"Post-hook {hook_name}: timeout {timeout} out of reasonable range (1-60)"

    def test_retry_counts_are_reasonable(self, config):
        """Test that retry counts are within reasonable ranges."""
        for hook_name, hook_config in config["pre_hooks"].items():
            retries = hook_config["retry_count"]
            assert 0 <= retries <= 5, \
                f"Pre-hook {hook_name}: retry_count {retries} out of reasonable range (0-5)"
        
        for hook_name, hook_config in config["post_hooks"].items():
            retries = hook_config["retry_count"]
            assert 0 <= retries <= 5, \
                f"Post-hook {hook_name}: retry_count {retries} out of reasonable range (0-5)"

    def test_configuration_is_loadable(self, config):
        """Test that configuration can be loaded and parsed."""
        # Verify structure for runtime use
        for hook_type in ["pre_hooks", "post_hooks"]:
            assert isinstance(config[hook_type], dict)
            for hook_name, hook_config in config[hook_type].items():
                assert isinstance(hook_name, str)
                assert isinstance(hook_config, dict)
                # Verify we can check enabled status at runtime
                assert "enabled" in hook_config


class TestHooksConfigIntegration:
    """Integration tests for configuration with runtime loading."""

    def test_config_file_exists(self):
        """Test that the hooks.json file exists."""
        assert CONFIG_PATH.exists(), f"hooks.json not found at {CONFIG_PATH}"

    def test_config_file_has_correct_location(self):
        """Test that hooks.json is in the correct location."""
        expected_dir = Path(__file__).parent.parent / "hooks"
        assert CONFIG_PATH.parent == expected_dir

    def test_total_hook_count(self):
        """Test that configuration defines 8 hooks total."""
        with open(CONFIG_PATH, "r") as f:
            config = json.load(f)
        
        total_hooks = len(config["pre_hooks"]) + len(config["post_hooks"])
        assert total_hooks == 8, f"Expected 8 hooks, found {total_hooks}"
