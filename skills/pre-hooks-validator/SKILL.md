---
name: pre-hooks-validator
description: Validate packages before handoff with pre-hook checks
---

# Pre-Hooks Validator Skill

Runs pre-handoff validation hooks to ensure packages are ready for delegation:
- **validate_package**: Checks all 14 required fields present and valid
- **check_agent_ready**: Verifies target agent has required skills
- **resolve_dependencies**: Confirms blocking dependencies are complete
- **audit_context**: Audits task context for clarity

## Usage

The pre-hooks are automatically executed when:
1. HandoffEngine.process_task() is called with a package
2. Pre-hooks are enabled in systems/hooks/hooks.json
3. All 4 pre-hooks run sequentially with fail-fast behavior

## Configuration

Pre-hooks are configured in `systems/hooks/hooks.json`:
- Set `"enabled": true/false` to enable/disable each hook
- Adjust `timeout_seconds` for hook timeout
- Set `retry_count` for transient failure retries

## Returns

**If all pre-hooks pass:**
```json
{"status": "approved"}
```

**If any pre-hook fails:**
```json
{"status": "blocked", "reason": "...", "hook": "hook_name"}
```

Task is escalated to Lead agent for review and remediation.
