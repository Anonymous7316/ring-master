# Comprehensive Pre/Post Hooks for Ring-Master Multi-Agent System

**Date:** April 16, 2026  
**Topic:** Pre-hook Validation & Post-hook Verification System  
**Status:** Approved Design  

---

## Problem Statement

The Ring-Master handoff system successfully routes tasks to agents and tracks execution. However, it lacks:

1. **Pre-execution validation** — No checks before handoff; invalid packages can reach agents
2. **Dependency verification** — No guarantee blocking dependencies are complete
3. **Agent readiness checks** — No visibility into whether target agent can actually handle the work
4. **Post-execution verification** — No automated quality gates or success confirmation
5. **Failure recovery** — No auto-escalation or remediation suggestions when tasks fail
6. **Status propagation** — No mechanism to unblock dependent tasks or trigger cascades

This results in:
- Invalid handoffs wasting agent time
- Tasks proceeding despite unmet dependencies
- Quality regressions (low test coverage, missing tests)
- Failed tasks stuck without escalation or recovery path
- Dependent work blocked with no automatic trigger

**Goal:** Implement a comprehensive pre/post hook system that validates before handoff and verifies after execution, with automatic escalation and dependency propagation.

---

## Proposed Solution: Comprehensive Hook System

A two-phase hook architecture:
- **Pre-hooks**: Run before task handoff; validate package, agent readiness, dependencies, context
- **Post-hooks**: Run after task execution; verify success, enforce quality gates, handle failures, propagate status

All hooks are configured in `hooks/hooks.json` (VS Code-friendly schema), with implementations in Python and Bash.

---

## Design: Hook System Architecture

### 1. Execution Flow Diagram

```
Lead Agent decides to handoff task
         ↓
    PRE-HOOKS PHASE
    ├─ validate_package()         Check all 14 fields present & valid
    ├─ check_agent_ready()        Agent available & not overloaded?
    ├─ resolve_dependencies()     Are blocking dependencies complete?
    └─ audit_context()            Instructions clear? Contradictions?
         ↓
    [If all pass → handoff]
    [If any fail → escalate to Lead with reasons]
         ↓
    TASK EXECUTES (agent works)
         ↓
    POST-HOOKS PHASE
    ├─ verify_success()           Task completed? Success criteria met?
    ├─ check_quality_gates()      Coverage ≥80%? Linting passed? Docs present?
    ├─ capture_results()          Archive outputs, logs, artifacts
    ├─ handle_failure()           If failed: escalate + suggest remediation
    └─ propagate_status()         Unblock dependent tasks, trigger cascades
         ↓
    [Update audit trail, notify Lead]
```

### 2. Pre-Hooks: Validation Layer

Pre-hooks execute sequentially before a task is handed to an agent. All must pass; first failure blocks handoff.

#### **Pre-Hook: validate_package**

**Purpose:** Ensure handoff package is complete and structurally valid.

**Validates:**
- All 14 required fields present (task_id, goal, scope, success_criteria, background, blocking_deps, dependent_work, constraints, role_instructions, priority, expected_duration, lead_contact, required_skills, known_issues)
- Field types correct (string, list, enum for priority)
- Task ID is unique (not already in history)
- Priority is one of: CRITICAL, HIGH, NORMAL, LOW
- Duration format valid (e.g., "2 hours", "30 minutes")

**Failure modes:**
- Missing required field → Error: "Missing field: {field}"
- Invalid priority → Error: "Invalid priority: {value}"
- Duplicate task ID → Error: "Task {id} already exists in history"

**Returns:** `{"status": "pass"} | {"status": "fail", "reason": "..."}`

---

#### **Pre-Hook: check_agent_ready**

**Purpose:** Verify target agent is available, has required tools, and not overloaded.

**Validates:**
- Agent exists (found in agent profiles)
- Agent has required skills (check against agent.md metadata)
- Agent capacity not exhausted (current handoff count < threshold)
- Agent tools include required tools (e.g., Playwright for QA)

**Agent profiles (hardcoded for now):**
```
FrontendDeveloper: skills=[UI Development, Client-Side Logic], tools=[VSCode, Browser, GitHub]
BackendDeveloper: skills=[Backend Development, Database Management], tools=[VSCode, Postman, GitHub]
QAEngineer: skills=[Quality Assurance, Testing], tools=[VSCode, Browser, GitHub]
```

**Failure modes:**
- Agent not found → Error: "Agent {name} not found"
- Missing skill → Error: "Agent lacks required skill: {skill}"
- Overloaded → Error: "Agent at capacity: {count}/{max} tasks"
- Missing tool → Error: "Agent missing required tool: {tool}"

**Returns:** `{"status": "pass"} | {"status": "fail", "reason": "..."}`

---

#### **Pre-Hook: resolve_dependencies**

**Purpose:** Verify blocking dependencies are complete before task starts.

**Validates:**
- For each blocking dependency: is its status "completed"?
- For dependent work: is it registered in handoff history?
- Check dependency cycle (no circular dependencies)

**Behavior:**
- If dependency not completed: escalate to Lead (return fail)
- If dependency not in history: assume it's pending, escalate to Lead
- If no blocking dependencies: pass

**Failure modes:**
- Dependency not complete → Error: "Blocking dependency not complete: {dep_id}"
- Circular dependency detected → Error: "Circular dependency: {dep_chain}"
- Dependency not in history → Error: "Dependency not tracked: {dep_id}"

**Returns:** `{"status": "pass"} | {"status": "fail", "reason": "..."}`

---

#### **Pre-Hook: audit_context**

**Purpose:** Ensure role-specific instructions are clear and non-contradictory.

**Validates:**
- Role instructions not empty (not just placeholder text)
- No conflicting instructions (check for "must" vs "must not" conflicts)
- Background context clearly explains "why" (not just "do X")
- Success criteria are measurable (include clear acceptance conditions)
- Constraints don't make task impossible (conflicting constraints)

**Analysis:**
- Use simple heuristics: detect contradictions ("must X" and "must not X" in same package)
- Ensure instructions are specific enough (> 10 words, includes concrete details)
- Flag generic instructions as warnings (not errors)

**Failure modes:**
- Contradictory constraints → Error: "Conflicting constraints: {c1} vs {c2}"
- Unclear success criteria → Error: "Success criteria too vague: {criteria}"
- Generic instructions → Warning: "Instructions may be too generic"

**Returns:** `{"status": "pass"} | {"status": "warn", "issues": [...]} | {"status": "fail", "reason": "..."}`

---

### 3. Post-Hooks: Verification & Propagation

Post-hooks execute after task completion. All run (even if one fails); results collected and logged.

#### **Post-Hook: verify_success**

**Purpose:** Confirm task was actually completed and success criteria were met.

**Validates:**
- Task marked as "completed" in handoff history
- Agent provided completion confirmation
- Success criteria explicitly verified (not just assumed)
- No blocker errors reported

**Behavior:**
- Query task status from HandoffHistory
- If status = "completed": check for success confirmation
- If status = "failed" or "pending": mark as failure
- If no confirmation provided: treat as incomplete (not success)

**Failure modes:**
- Task status not "completed" → Fail: "Task not completed, status: {status}"
- No success confirmation → Fail: "Task completed but no success confirmation provided"
- Partial completion → Fail: "Task incomplete: {incompleteness_reason}"

**Returns:** `{"status": "pass", "confirmed_at": "..."} | {"status": "fail", "reason": "..."}`

---

#### **Post-Hook: check_quality_gates**

**Purpose:** Enforce quality standards: code coverage, linting, tests.

**Validates (runs via bash script `hooks/bash/check_quality_gates.sh`):**
1. **Code Coverage** — Run pytest with coverage report
   - Requirement: ≥80% code coverage
   - Command: `pytest --cov=. --cov-report=term-missing --cov-fail-under=80`
2. **Linting** — Run Black, Flake8, isort
   - Command: `black --check . && flake8 . && isort --check .`
3. **Type Checking** — Run mypy (if Python)
   - Command: `mypy --strict .`
4. **Documentation** — Verify docstrings and READMEs present
   - Check for module docstrings, class docstrings, function docstrings

**Behavior:**
- Run all checks; collect results
- If any check fails: mark gate as failed, but continue other post-hooks
- Return detailed failure info (line numbers, specific errors)

**Failure modes:**
- Coverage < 80% → Fail: "Code coverage {current}% below threshold 80%"
- Linting errors → Fail: "Linting errors found: {file}:{line}: {error}"
- Type errors → Fail: "Type checking failed: {error}"
- Missing docstrings → Warn: "Missing docstrings in {module}"

**Returns:** `{"status": "pass"} | {"status": "fail", "details": {...}}`

---

#### **Post-Hook: capture_results**

**Purpose:** Archive task outputs, logs, and artifacts for audit trail.

**Captures:**
- Task output/logs (stdout, stderr from agent execution)
- Artifacts (generated files, code changes)
- Execution time and resource usage
- Agent comments/notes on completion
- Success/failure details

**Storage:**
- Add to HandoffHistory record (task_id → results dict)
- Store with timestamp for audit trail
- Include metadata: agent, duration, status

**Behavior:**
- Query agent for completion outputs
- Store in task record
- Always succeeds (just captures data)

**Returns:** `{"status": "pass", "captured_fields": [...]}`

---

#### **Post-Hook: handle_failure**

**Purpose:** Detect task failures, escalate, and suggest remediation.

**Validates:**
- Check if task failed (status = "failed")
- Analyze failure reason
- Generate remediation suggestions
- Escalate to Lead with context

**Behavior:**
- If task failed: extract error message/reason
- Match against known failure patterns:
  - Missing dependencies → Suggest: "Re-check blocking dependencies"
  - Agent timeout → Suggest: "Increase expected duration or split task"
  - Quality gate failure → Suggest: "Address coverage/linting issues"
  - Agent-reported error → Suggest: "See agent comments"
- Create escalation handoff to Lead with recommendations

**Failure modes:**
- (This hook itself doesn't fail; it always handles failures)

**Returns:** `{"status": "pass", "escalation": {...}} | {"status": "no_failure"}`

---

#### **Post-Hook: propagate_status**

**Purpose:** Unblock dependent tasks and trigger cascading work.

**Validates:**
- If task completed: find all tasks that depend on it
- For each dependent task: check if ALL its blocking deps are now complete
- If yes: trigger handoff for dependent task(s)
- Update task status in tracker

**Behavior:**
- Query HandoffHistory for tasks with this task as dependency
- For each: verify all blockers complete
- If complete: automatically call `engine.process_task()` for dependent task
- Update dependency graph

**Failure modes:**
- Dependency chain broken → Warn: "Dependent task {id} cannot proceed: {reason}"
- Circular dependency detected → Error: "Circular dependency detected"

**Returns:** `{"status": "pass", "triggered": [...]} | {"status": "warn", "reason": "..."}`

---

## Design: Configuration Schema (hooks.json)

A VS Code-friendly JSON schema for hook configuration:

```json
{
  "version": "1.0",
  "description": "Ring-Master Hook Configuration",
  
  "pre_task_handoff": {
    "validate_package": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.pre_hooks",
      "function": "validate_package",
      "description": "Validate handoff package has all required fields",
      "timeout": 5
    },
    "check_agent_ready": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.pre_hooks",
      "function": "check_agent_ready",
      "description": "Verify target agent is available and not overloaded",
      "timeout": 5
    },
    "resolve_dependencies": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.pre_hooks",
      "function": "resolve_dependencies",
      "description": "Check blocking dependencies are complete",
      "timeout": 10
    },
    "audit_context": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.pre_hooks",
      "function": "audit_context",
      "description": "Analyze role instructions for clarity and conflicts",
      "timeout": 5
    }
  },
  
  "post_task_execution": {
    "verify_success": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.post_hooks",
      "function": "verify_success",
      "description": "Confirm task completed and success criteria met",
      "timeout": 5,
      "on_failure": "warn"
    },
    "check_quality_gates": {
      "enabled": true,
      "type": "bash",
      "path": "hooks/bash/check_quality_gates.sh",
      "description": "Verify code coverage, linting, test results",
      "timeout": 60,
      "on_failure": "warn"
    },
    "capture_results": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.post_hooks",
      "function": "capture_results",
      "description": "Archive task outputs, logs, and artifacts",
      "timeout": 5,
      "on_failure": "continue"
    },
    "handle_failure": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.post_hooks",
      "function": "handle_failure",
      "description": "Detect failures, escalate to Lead, suggest remediation",
      "timeout": 10,
      "on_failure": "continue"
    },
    "propagate_status": {
      "enabled": true,
      "type": "python",
      "module": "systems.hooks.post_hooks",
      "function": "propagate_status",
      "description": "Unblock dependent tasks, trigger cascading work",
      "timeout": 15,
      "on_failure": "warn"
    }
  },
  
  "hook_registry": {
    "python_base_path": "systems/hooks",
    "bash_base_path": "hooks/bash",
    "timeout_seconds": 30,
    "fail_on_error": true,
    "log_level": "INFO",
    "agent_capacity_threshold": 5
  }
}
```

**Schema Notes:**
- `enabled`: Run this hook? (can disable without code changes)
- `type`: "python" or "bash"
- `module`/`function`: Python location (ignored for bash)
- `path`: Bash script location
- `timeout`: Max seconds before hook times out
- `on_failure`: "fail" (block handoff), "warn" (log warning, continue), "continue" (ignore)
- `hook_registry`: Global settings for all hooks

---

## Design: Directory Structure

```
systems/hooks/
├── __init__.py                    Module exports
├── hooks.py                       Hook executor & registry loader
├── pre_hooks.py                   All pre-hook implementations
├── post_hooks.py                  All post-hook implementations
├── exceptions.py                  HookError, HookTimeout, etc.
└── utils.py                       Validation helpers, logging

hooks/
├── hooks.json                     Hook configuration (VS Code schema)
└── bash/
    ├── check_quality_gates.sh     Run pytest, coverage, linters
    ├── run_linters.sh             Run Black, Flake8, isort
    └── verify_tests.sh            Run test suite
```

**New files:**
- `systems/hooks/hooks.py` — HookRegistry, HookExecutor classes
- `systems/hooks/pre_hooks.py` — All pre-hook functions
- `systems/hooks/post_hooks.py` — All post-hook functions
- `systems/hooks/exceptions.py` — Custom exceptions
- `systems/hooks/utils.py` — Validation & logging helpers
- `hooks/bash/check_quality_gates.sh` — Quality gate script
- `hooks/hooks.json` — Configuration file

---

## Design: Hook Execution Model

### Pre-Hook Execution (Sequential, Fail-Fast)

```python
def run_pre_hooks(package, target_agent):
    """Execute all enabled pre-hooks. Stop on first failure."""
    for hook_name in PRE_HOOK_ORDER:  # Order: validate → check_agent → resolve_deps → audit
        hook_config = hooks_config["pre_task_handoff"][hook_name]
        if not hook_config["enabled"]:
            continue
        
        try:
            result = execute_hook(hook_name, hook_config, package, target_agent)
            if result["status"] == "pass":
                log(f"✓ {hook_name}: PASSED")
            elif result["status"] == "warn":
                log(f"⚠ {hook_name}: WARNING - {result.get('issues')}")
            else:  # fail
                log(f"✗ {hook_name}: FAILED - {result['reason']}")
                return {"status": "blocked", "reason": result["reason"], "hook": hook_name}
        except Exception as e:
            log(f"✗ {hook_name}: EXCEPTION - {e}")
            return {"status": "blocked", "reason": str(e), "hook": hook_name}
    
    return {"status": "approved", "message": "All pre-hooks passed"}
```

**Key behavior:**
- Stops at first failure (fail-fast)
- Warnings don't block, but are logged
- If blocked, handoff doesn't proceed; escalate to Lead

### Post-Hook Execution (Parallel-Safe, Collect Results)

```python
def run_post_hooks(task_id, task_result):
    """Execute all enabled post-hooks. Collect all results."""
    hook_results = {}
    
    for hook_name in POST_HOOK_ORDER:  # Order: verify → quality → capture → failure → propagate
        hook_config = hooks_config["post_task_execution"][hook_name]
        if not hook_config["enabled"]:
            continue
        
        try:
            result = execute_hook(hook_name, hook_config, task_id, task_result)
            hook_results[hook_name] = result
            log(f"✓ {hook_name}: {result['status'].upper()}")
        except Exception as e:
            hook_results[hook_name] = {"status": "error", "error": str(e)}
            log(f"✗ {hook_name}: EXCEPTION - {e}")
            
            if hook_config.get("on_failure") == "fail":
                break
    
    return {"status": "complete", "hook_results": hook_results}
```

**Key behavior:**
- Runs all hooks (doesn't stop on first error)
- Collects results from all
- Respects `on_failure` setting per hook
- Updates audit trail with all results

---

## Design: Integration with HandoffEngine

### Modified process_task() Flow

```python
def process_task(self, task_id, task_goal, ..., target_agent=None):
    # 1. Build handoff package (existing)
    package = self.builder.build(...)
    
    # 2. RUN PRE-HOOKS
    pre_result = run_pre_hooks(package, target_agent)
    if pre_result["status"] != "approved":
        # Log failure, escalate to Lead
        self.history.log_handoff(
            task_id=task_id,
            agent="Lead",  # Escalate back to Lead
            status="blocked",
            reason=pre_result["reason"]
        )
        return ("Lead", package, f"Blocked: {pre_result['reason']}")
    
    # 3. Log handoff (existing)
    self.history.log_handoff(task_id, target_agent, "pending")
    
    # 4. Return to agent for execution
    return (target_agent, package, reasoning)

def complete_handoff(self, task_id, result_status, result_data=None):
    # 1. Update history (existing)
    self.history.mark_completed(task_id) if result_status == "success" else self.history.mark_failed(task_id, result_data)
    
    # 2. RUN POST-HOOKS
    post_result = run_post_hooks(task_id, result_data)
    
    # 3. Log all hook results
    log_hook_results(task_id, post_result)
    
    # 4. Return results with hook feedback
    return post_result
```

---

## Error Handling & Edge Cases

### Pre-Hook Failures

| Failure | Behavior | Escalation |
|---------|----------|------------|
| Package invalid | Block handoff | Send package back to Lead for fixing |
| Agent not ready | Block handoff | Queue task, suggest alternative agent |
| Dependency not met | Block handoff | Queue as "waiting", notify Lead |
| Context unclear | Log warning (continue) | Proceed but flag for manual review |

### Post-Hook Failures

| Failure | Behavior | Recovery |
|---------|----------|----------|
| Success not verified | Log warning | Mark as "pending review" for Lead |
| Quality gate fails | Log failure, suggest fix | Escalate to agent for remediation |
| Results not captured | Log warning | Continue (best effort) |
| Failure detected | Escalate to Lead | Include remediation suggestions |
| Dependent task fails | Log and notify | Manual intervention needed |

---

## Testing Strategy

### Pre-Hook Tests (8 tests)
- ✓ validate_package: complete package passes
- ✓ validate_package: missing field fails
- ✓ check_agent_ready: agent available passes
- ✓ check_agent_ready: agent overloaded fails
- ✓ resolve_dependencies: all deps complete passes
- ✓ resolve_dependencies: missing dep fails
- ✓ audit_context: clear instructions pass
- ✓ audit_context: contradictory constraints fail

### Post-Hook Tests (10 tests)
- ✓ verify_success: completed task passes
- ✓ verify_success: failed task fails
- ✓ check_quality_gates: coverage ≥80% passes
- ✓ check_quality_gates: coverage <80% fails
- ✓ capture_results: artifacts captured and stored
- ✓ handle_failure: failure detected and escalated
- ✓ handle_failure: suggestions provided
- ✓ propagate_status: dependent task triggered
- ✓ propagate_status: blocked dependent detected
- ✓ circular_dependency: detected and failed

### Integration Tests (5 tests)
- ✓ Full pre+post flow: task passes all hooks
- ✓ Pre-hook blocks handoff: proper escalation
- ✓ Post-hook failure handling: escalation works
- ✓ Dependency propagation: cascading triggers
- ✓ Hooks disabled: bypass works correctly

---

## Success Criteria

✅ **Pre-hooks prevent invalid handoffs** — 100% of invalid packages blocked before agent sees them  
✅ **Post-hooks verify quality** — All tasks pass 80% coverage gate or are flagged  
✅ **Dependencies respected** — No task starts with unmet blocking dependencies  
✅ **Failures escalated** — All failures automatically escalated to Lead with suggestions  
✅ **Cascading works** — Dependent tasks automatically triggered when blockers complete  
✅ **Zero false positives** — Valid packages never blocked; only genuine issues flagged  
✅ **Extensible** — New hooks can be added to hooks.json without code changes  
✅ **Well-tested** — 23 unit/integration tests with ≥95% hook coverage  

---

## Implementation Order

1. **Create hook modules structure** — hooks.py, pre_hooks.py, post_hooks.py, exceptions.py, utils.py
2. **Implement pre-hooks** — validate_package, check_agent_ready, resolve_dependencies, audit_context
3. **Implement post-hooks** — verify_success, capture_results, handle_failure, propagate_status
4. **Create quality gate bash script** — check_quality_gates.sh with pytest, coverage, linting
5. **Create hooks.json schema** — With all hook configurations
6. **Integrate with HandoffEngine** — Modify process_task() and complete_handoff()
7. **Write comprehensive tests** — 23 tests for pre/post/integration
8. **Add logging & monitoring** — Full audit trail of hook execution

---

## Non-Goals (Out of Scope)

- ML-based anomaly detection for failure patterns (future)
- Custom hook plugins from users (future)
- Performance benchmarking/SLAs (future)
- Metrics export to external monitoring systems (future)

---

## Summary

This comprehensive hook system transforms Ring-Master's handoff system from reactive (tasks complete or fail) to proactive (validation prevents issues, verification ensures quality, automation handles failures). 

**Key innovations:**
- Pre-hooks catch issues before handoff (prevents wasted work)
- Post-hooks enforce quality standards (no regressions)
- Auto-escalation and remediation suggestions (less manual intervention)
- Dependency propagation (automatic cascade triggering)
- Full configurability via hooks.json (extensible without code changes)

The system is production-ready for comprehensive validation, quality enforcement, and failure recovery.
