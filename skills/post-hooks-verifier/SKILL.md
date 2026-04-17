---
name: post-hooks-verifier
description: Verify task execution success with post-hook checks
---

# Post-Hooks Verifier Skill

Runs post-execution verification hooks to ensure task quality and propagate status:
- **verify_success**: Confirms task completed and success criteria met
- **capture_results**: Archives outputs, logs, and artifacts for audit trail
- **handle_failure**: Escalates failures and suggests remediation
- **propagate_status**: Unblocks dependent tasks and triggers cascades

## Usage

The post-hooks are automatically executed when:
1. HandoffEngine.complete_handoff() is called after task execution
2. Post-hooks are enabled in systems/hooks/hooks.json
3. All 4 post-hooks run sequentially, collecting all results

## Configuration

Post-hooks are configured in `systems/hooks/hooks.json`:
- Set `"enabled": true/false` to enable/disable each hook
- Adjust `timeout_seconds` for hook timeout
- Set `retry_count` for transient failure retries

## Returns

**After all post-hooks execute:**
```json
{
  "status": "complete",
  "hook_results": {
    "verify_success": {...},
    "capture_results": {...},
    "handle_failure": {...},
    "propagate_status": {...}
  }
}
```

Post-hooks run collect-all strategy: all hooks execute even if some fail.
