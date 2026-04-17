# Ring-Master Plugin Configuration Guide

This guide explains how Ring-Master is configured as a VS Code agent plugin and how path references work.

---

## Plugin Structure

Ring-Master follows the VS Code agent plugin structure with the following key files at the root:

```
ring-master/
├── plugin.json              # Plugin manifest and configuration
├── mcp.json                 # MCP (Model Context Protocol) servers
├── hooks/hooks.json         # Hook configurations for lifecycle events
├── agents/                  # Agent definitions
├── skills/                  # Reusable skills
└── systems/                 # Python implementation modules
```

---

## Configuration Files

### plugin.json (Plugin Manifest)

The `plugin.json` file defines your plugin's metadata and configuration:

```json
{
    "name": "ring-master",
    "version": "1.0.0",
    "description": "Multi-agent orchestration framework",
    "author": "Dhawan Sarin",
    "license": "MIT",
    "repository": {
        "type": "git",
        "url": "https://github.com/Anonymous7316/ring-master"
    },
    "agents": "${CLAUDE_PLUGIN_ROOT}/agents/",
    "skills": "${CLAUDE_PLUGIN_ROOT}/skills/",
    "hooks": "${CLAUDE_PLUGIN_ROOT}/hooks/hooks.json",
    "mcpServers": "${CLAUDE_PLUGIN_ROOT}/mcp.json",
    "python": {
        "entry": "${CLAUDE_PLUGIN_ROOT}/systems",
        "version": "3.8+"
    },
    "requirements": "${CLAUDE_PLUGIN_ROOT}/requirements.txt",
    "keywords": ["multi-agent", "orchestration", "hooks"]
}
```

**Key Fields:**

- **name**: Unique identifier for your plugin
- **agents**: Path to agent definitions directory
- **skills**: Path to skills directory  
- **hooks**: Path to hook configuration file
- **mcpServers**: Path to MCP server configuration
- **python**: Python entry point and version requirements
- **requirements**: Path to Python dependencies file

### mcp.json (MCP Servers Configuration)

Defines external tools and services available to your agents:

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"],
      "env": {
        "PLUGIN_ROOT": "${CLAUDE_PLUGIN_ROOT}"
      }
    }
  }
}
```

**Usage in Agents:**
- Reference MCP servers in agent definitions to extend capabilities
- Environment variables are inherited from the host system
- Use `${CLAUDE_PLUGIN_ROOT}` for plugin-relative paths

### hooks/hooks.json (Hook Configuration)

Defines lifecycle hooks that execute during task processing:

```json
{
  "PostToolUse": [
    {
      "type": "command",
      "command": "${CLAUDE_PLUGIN_ROOT}/hooks/quality-gates.sh"
    }
  ],
  "PreTaskHandoff": [
    {
      "type": "python",
      "module": "systems.hooks.pre_hooks",
      "function": "validate_package",
      "description": "Validate package structure"
    }
  ],
  "PostTaskExecution": [
    {
      "type": "python",
      "module": "systems.hooks.post_hooks",
      "function": "verify_success",
      "description": "Verify task execution success"
    }
  ]
}
```

**Hook Lifecycle Points:**

- **PostToolUse**: After Claude uses a tool
- **PreTaskHandoff**: Before handing off task to an agent
- **PostTaskExecution**: After agent completes task execution

---

## Path Resolution

### The ${CLAUDE_PLUGIN_ROOT} Token

VS Code automatically resolves `${CLAUDE_PLUGIN_ROOT}` to your plugin's installation directory:

**macOS:**
```
${CLAUDE_PLUGIN_ROOT} = 
  ~/Library/Application Support/Code/agentPlugins/github.com/Anonymous7316/ring-master/
```

**Linux:**
```
${CLAUDE_PLUGIN_ROOT} = 
  ~/.config/Code/agentPlugins/github.com/Anonymous7316/ring-master/
```

**Windows:**
```
${CLAUDE_PLUGIN_ROOT} = 
  %APPDATA%\Code\agentPlugins\github.com\dhawalsarin\ring-master\
```

### Why Use ${CLAUDE_PLUGIN_ROOT}

When the plugin is installed by the user, it's copied to their local system. Hard-coded paths won't work across different environments. The `${CLAUDE_PLUGIN_ROOT}` token ensures all paths are resolved relative to the actual installation location.

### Examples

**Hook Command Path:**
```json
"command": "${CLAUDE_PLUGIN_ROOT}/hooks/quality-gates.sh"
```
Resolves to:
```
~/Library/Application Support/Code/agentPlugins/github.com/Anonymous7316/ring-master/hooks/quality-gates.sh
```

**Python Module Import:**
```json
"module": "systems.hooks.pre_hooks"
```
Python automatically discovers modules in `${CLAUDE_PLUGIN_ROOT}/systems/`

**MCP Server Config:**
```json
"env": {
  "PLUGIN_ROOT": "${CLAUDE_PLUGIN_ROOT}",
  "CONFIG": "${CLAUDE_PLUGIN_ROOT}/config/mcp.conf"
}
```

---

## Agent Configuration

Each agent is defined as a separate `.agent.md` file in the `agents/` directory:

**agents/lead.agent.md**
```markdown
---
name: lead
role: Lead Coordinator
capabilities:
  - task-routing
  - decision-making
  - orchestration
skills:
  - decision-framework
  - task-classifier
mcp_servers:
  - playwright
---

# Lead Agent

Central coordinator that routes tasks to appropriate agents.
```

**Agent Metadata Fields:**

- **name**: Unique agent identifier
- **role**: Human-readable agent role
- **capabilities**: List of things this agent can do
- **skills**: Skills available to this agent
- **mcp_servers**: MCP servers this agent can access

---

## Skill Configuration

Skills are defined in the `skills/` directory with a `SKILL.md` file:

**skills/my-skill/SKILL.md**
```markdown
---
name: my-skill
description: Brief description
version: 1.0.0
author: Your Name
dependencies: []
mcp_required: []
---

# My Skill

Detailed documentation of the skill functionality.
```

**Skill Structure:**

```
skills/
├── pre-hooks-validator/
│   └── SKILL.md           # Skill documentation
├── post-hooks-verifier/
│   └── SKILL.md
└── quality-gates-runner/
    └── SKILL.md
```

---

## Hook Implementation

### Python Hooks

Python hooks are implemented as functions in `systems/hooks/`:

```python
# systems/hooks/pre_hooks.py
def validate_package(context: Dict[str, Any]) -> bool:
    """Pre-hook: Validate package structure."""
    if not context.get('required_field'):
        raise HookError("Required field missing")
    return True
```

**Hook Signature:**
```python
def hook_function(context: Dict[str, Any]) -> bool:
    """Hook description."""
    # Validation or processing logic
    return True
```

### Command Hooks

Command hooks execute external scripts:

```json
{
  "type": "command",
  "command": "${CLAUDE_PLUGIN_ROOT}/hooks/quality-gates.sh",
  "timeout": 30000,
  "env": {
    "PLUGIN_ROOT": "${CLAUDE_PLUGIN_ROOT}"
  }
}
```

**Script Access to Plugin Root:**

Your scripts can access the plugin root via environment variable:

```bash
#!/bin/bash
# hooks/quality-gates.sh

# Access plugin root from environment
PLUGIN_ROOT="${CLAUDE_PLUGIN_ROOT}"

# Run quality checks
cd "$PLUGIN_ROOT"
pytest systems/tests/ -v
black systems/ --check
```

---

## MCP Server Integration

### Defining MCP Servers

Add custom MCP servers to `mcp.json`:

```json
{
  "mcpServers": {
    "my-server": {
      "command": "python",
      "args": ["-m", "my_server"],
      "env": {
        "PYTHONPATH": "${CLAUDE_PLUGIN_ROOT}/systems",
        "LOG_LEVEL": "info"
      },
      "timeout": 30000
    }
  }
}
```

### Environment Variables Available in MCP

- `${CLAUDE_PLUGIN_ROOT}`: Plugin installation directory
- `${HOME}` or `${USERPROFILE}`: User home directory
- Any system environment variables

### Using MCP Servers in Agents

Reference MCP servers in agent configuration:

```markdown
---
name: backend-developer
role: Backend Development Specialist
mcp_servers:
  - playwright
  - my-custom-server
skills:
  - api-development
  - database-design
---
```

The agent can now use capabilities provided by both `playwright` and `my-custom-server`.

---

## Installation Process

The installation scripts handle plugin deployment:

1. **Copy Plugin Files**
   - Repository copied to OS-specific agentPlugins directory
   - All files preserved with correct structure

2. **Set Script Permissions**
   - Bash scripts marked executable (chmod +x)
   - PowerShell scripts granted proper permissions

3. **Path Resolution**
   - VS Code registers plugin at installation location
   - `${CLAUDE_PLUGIN_ROOT}` automatically configured
   - All relative paths work correctly

4. **Python Setup**
   - Virtual environment created in source directory
   - Dependencies installed from `requirements.txt`
   - Python modules accessible for hook execution

---

## Verification

### Check Plugin Installation

**macOS/Linux:**
```bash
ls -la ~/.config/Code/agentPlugins/github.com/Anonymous7316/ring-master/

# Should show:
# plugin.json
# mcp.json
# hooks/
# agents/
# skills/
# systems/
# requirements.txt
```

**Windows:**
```powershell
ls "$env:APPDATA\Code\agentPlugins\github.com\dhawalsarin\ring-master\"

# Should show same files as above
```

### Verify Hook Configuration

```bash
# Check hooks can be accessed
cat ~/.config/Code/agentPlugins/github.com/Anonymous7316/ring-master/hooks/hooks.json

# Verify quality-gates script is executable
ls -la ~/.config/Code/agentPlugins/github.com/Anonymous7316/ring-master/hooks/quality-gates.sh
# Should show: -rwxr-xr-x (executable)
```

### Test MCP Server Discovery

In Claude or VS Code:
- Open plugin settings
- Verify MCP servers are listed
- Check that playwright (or custom servers) appear available

---

## Troubleshooting

### Issue: Plugin not discovered by VS Code

**Solution:**
1. Verify installation path is correct (see Installation Paths by OS above)
2. Verify `plugin.json` exists and is valid JSON
3. Restart VS Code completely (not just reload window)
4. Check VS Code output: Help → Toggle Developer Tools → Console

### Issue: Hooks fail to execute

**Solution:**
1. Verify hook command path uses `${CLAUDE_PLUGIN_ROOT}`
2. For bash scripts: Check they're executable (`chmod +x`)
3. For Python hooks: Verify module path is correct
4. Check hook function signature matches expected format

### Issue: MCP servers not available

**Solution:**
1. Verify `mcp.json` is valid JSON
2. Check server command and args are correct
3. Verify environment variables are set properly
4. Check server logs for startup errors

### Issue: Python modules not found

**Solution:**
1. Verify `requirements.txt` is installed
2. Check `python.entry` in plugin.json points to systems directory
3. Run `pytest` to verify test infrastructure
4. Verify PYTHONPATH includes `${CLAUDE_PLUGIN_ROOT}/systems`

---

## Best Practices

### Path References

✅ **Do:**
```json
"command": "${CLAUDE_PLUGIN_ROOT}/hooks/quality-gates.sh"
"module": "systems.hooks.pre_hooks"
"env": {"PLUGIN_ROOT": "${CLAUDE_PLUGIN_ROOT}"}
```

❌ **Don't:**
```json
"command": "/Users/username/...ring-master/hooks/quality-gates.sh"
"command": "./hooks/quality-gates.sh"
"command": "~/ring-master/hooks/quality-gates.sh"
```

### Configuration Files

- Keep all JSON files valid (use jsonlint to validate)
- Use consistent indentation (2 spaces recommended)
- Include descriptions for hooks and agents
- Document MCP server requirements

### Python Hooks

- Use type hints for hook functions
- Return boolean (success/failure)
- Raise specific exceptions (HookError, etc.)
- Include comprehensive docstrings

### Script Execution

- Always use `${CLAUDE_PLUGIN_ROOT}` in commands
- Set proper timeout values (30000ms recommended)
- Test scripts locally before deployment
- Include error handling and logging

---

## Reference

### Configuration File Locations

| File | Location | Purpose |
|------|----------|---------|
| plugin.json | `${CLAUDE_PLUGIN_ROOT}/` | Plugin manifest |
| mcp.json | `${CLAUDE_PLUGIN_ROOT}/` | MCP servers |
| hooks/hooks.json | `${CLAUDE_PLUGIN_ROOT}/hooks/` | Lifecycle hooks |
| agents/*.agent.md | `${CLAUDE_PLUGIN_ROOT}/agents/` | Agent definitions |
| skills/*/SKILL.md | `${CLAUDE_PLUGIN_ROOT}/skills/` | Skill documentation |
| systems/ | `${CLAUDE_PLUGIN_ROOT}/systems/` | Python implementation |

### Environment Variables

| Variable | Value | Usage |
|----------|-------|-------|
| `${CLAUDE_PLUGIN_ROOT}` | Plugin installation directory | All path references |
| `${HOME}` | User home directory | Cross-platform paths |
| `PYTHONPATH` | Python module search path | Python imports |
| `PLUGIN_ROOT` | Same as `${CLAUDE_PLUGIN_ROOT}` | Custom env var |

---

**Last Updated:** 2026-04-17
**Version:** 1.0.0
