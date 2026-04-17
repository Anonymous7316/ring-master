"""Hook registry and executor for managing hook lifecycle."""

import importlib
import inspect
from typing import Dict, Any

from systems.hooks.exceptions import HookExecutionError
from systems.hooks.utils import log_hook_execution


class HookRegistry:
    """Registry for managing hook configuration and metadata."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize registry with configuration.
        
        Args:
            config: Hook configuration dictionary (from hooks.json)
        """
        self.config = config
        self.pre_hooks = config.get("pre_hooks", {})
        self.post_hooks = config.get("post_hooks", {})
        self.registry = config.get("hook_registry", {})
    
    def get_enabled_pre_hooks(self) -> Dict[str, Dict]:
        """Get all enabled pre-hooks.
        
        Returns:
            Dictionary of hook_name -> hook_config for enabled hooks
        """
        return {
            name: config for name, config in self.pre_hooks.items()
            if config.get("enabled", True)
        }
    
    def get_enabled_post_hooks(self) -> Dict[str, Dict]:
        """Get all enabled post-hooks.
        
        Returns:
            Dictionary of hook_name -> hook_config for enabled hooks
        """
        return {
            name: config for name, config in self.post_hooks.items()
            if config.get("enabled", True)
        }
    
    def get_hook_timeout(self) -> int:
        """Get default timeout in seconds.
        
        Returns:
            Timeout value in seconds (default: 30)
        """
        return self.registry.get("timeout_seconds", 30)


class HookExecutor:
    """Executor for running hooks and collecting results."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize executor with configuration.
        
        Args:
            config: Hook configuration dictionary
        """
        self.registry = HookRegistry(config)
        self.fail_on_error = config.get("hook_registry", {}).get("fail_on_error", True)
    
    def run_pre_hooks(
        self,
        package: Dict[str, Any],
        target_agent: str,
        tracker: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run all enabled pre-hooks in sequence. Stop on first failure.
        
        Args:
            package: Handoff package
            target_agent: Target agent name
            tracker: Task history tracker
            
        Returns:
            {"status": "approved"} or {"status": "blocked", "reason": "..."}
        """
        pre_hooks = self.registry.get_enabled_pre_hooks()
        
        hook_order = [
            "validate_package",
            "check_agent_ready",
            "resolve_dependencies",
            "audit_context",
        ]
        
        for hook_name in hook_order:
            if hook_name not in pre_hooks:
                continue
            
            hook_config = pre_hooks[hook_name]
            
            try:
                result = self._execute_hook(
                    hook_name,
                    hook_config,
                    package=package,
                    target_agent=target_agent,
                    agent_name=target_agent,
                    tracker=tracker
                )
                
                if result.get("status") == "pass":
                    log_hook_execution(hook_name, "pass")
                elif result.get("status") == "warn":
                    log_hook_execution(hook_name, "warn", str(result.get("issues")))
                else:  # fail
                    log_hook_execution(hook_name, "fail", result.get("reason"))
                    return {
                        "status": "blocked",
                        "reason": result.get("reason"),
                        "hook": hook_name
                    }
            except Exception as e:
                log_hook_execution(hook_name, "error", str(e))
                return {
                    "status": "blocked",
                    "reason": str(e),
                    "hook": hook_name
                }
        
        return {"status": "approved"}
    
    def run_post_hooks(
        self,
        task_id: str,
        tracker: Dict[str, Any],
        agent_name: str = None,
        result_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Run all enabled post-hooks. Collect all results.
        
        Args:
            task_id: ID of completed task
            tracker: Task history
            agent_name: Name of agent that executed task
            result_data: Result data from task execution
            
        Returns:
            {"status": "complete", "hook_results": {...}}
        """
        post_hooks = self.registry.get_enabled_post_hooks()
        hook_results = {}
        
        hook_order = [
            "verify_success",
            "capture_results",
            "handle_failure",
            "propagate_status",
        ]
        
        for hook_name in hook_order:
            if hook_name not in post_hooks:
                continue
            
            hook_config = post_hooks[hook_name]
            
            try:
                result = self._execute_hook(
                    hook_name,
                    hook_config,
                    task_id=task_id,
                    tracker=tracker,
                    agent_name=agent_name,
                    result_data=result_data
                )
                hook_results[hook_name] = result
                log_hook_execution(hook_name, "pass" if result.get("status") == "pass" else "warn")
            except Exception as e:
                hook_results[hook_name] = {"status": "error", "error": str(e)}
                log_hook_execution(hook_name, "error", str(e))
        
        return {"status": "complete", "hook_results": hook_results}
    
    def _execute_hook(self, hook_name: str, hook_config: Dict, **kwargs) -> Dict[str, Any]:
        """Execute a single hook.
        
        Args:
            hook_name: Name of hook
            hook_config: Hook configuration
            **kwargs: Arguments to pass to hook function
            
        Returns:
            Hook execution result
            
        Raises:
            HookExecutionError: If hook execution fails
        """
        hook_type = hook_config.get("type", "python")
        
        if hook_type == "python":
            return self._execute_python_hook(hook_name, hook_config, **kwargs)
        else:
            raise HookExecutionError(
                f"Unknown hook type: {hook_type}",
                hook_name
            )
    
    def _execute_python_hook(self, hook_name: str, hook_config: Dict, **kwargs) -> Dict[str, Any]:
        """Execute a Python hook function.
        
        Args:
            hook_name: Name of hook
            hook_config: Hook configuration with module and function
            **kwargs: Arguments to pass to hook
            
        Returns:
            Hook result dictionary
            
        Raises:
            HookExecutionError: If execution fails
        """
        try:
            module_name = hook_config.get("module")
            function_name = hook_config.get("function")
            
            if not module_name or not function_name:
                raise HookExecutionError(
                    "Python hook missing module or function name",
                    hook_name
                )
            
            module = importlib.import_module(module_name)
            hook_fn = getattr(module, function_name)
            
            # Inspect function signature to determine what to pass
            sig = inspect.signature(hook_fn)
            hook_kwargs = {}
            
            for param_name in sig.parameters:
                if param_name in kwargs:
                    hook_kwargs[param_name] = kwargs[param_name]
            
            result = hook_fn(**hook_kwargs)
            return result
        except HookExecutionError:
            raise
        except Exception as e:
            raise HookExecutionError(f"Hook execution failed: {str(e)}", hook_name, cause=e)
