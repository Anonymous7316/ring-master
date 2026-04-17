# 🚀 Ring-Master Installation Guide

Ring-Master is a production-ready multi-agent orchestration framework designed for VS Code and Claude Desktop. This guide covers installation, setup, and extension.

---

## Table of Contents

- [Quick Start](#quick-start)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Verification](#verification)
- [Plugin Configuration](#plugin-configuration)
- [Extension Guide](#extension-guide)
- [Troubleshooting](#troubleshooting)
- [Uninstallation](#uninstallation)

---

## Quick Start

### macOS / Linux
```bash
curl -sSL https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.sh | bash
```

### Windows (PowerShell)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
curl -Uri https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.ps1 -OutFile install.ps1
.\install.ps1
```

The installer will:
- ✅ Verify prerequisites (Node.js, Python 3, Git)
- ✅ Clone/update Ring-Master repository
- ✅ Set up Python virtual environment
- ✅ Configure VS Code integration
- ✅ Configure Claude integration
- ✅ Run verification tests

---

## System Requirements

### Minimum
- **OS:** macOS 10.15+, Windows 10+, or Ubuntu 18.04+
- **Node.js:** v14+ (recommended v18+)
- **Python:** 3.8+
- **Git:** 2.20+
- **Disk Space:** 500 MB
- **RAM:** 2 GB (4 GB recommended)

### Installation Paths by OS

| OS | VS Code Agent Plugins | Claude Config |
|----|-----------------------|---------------|
| **macOS** | `~/Library/Application Support/Code/agentPlugins/github.com/Anonymous7316/ring-master` | `~/.claude/config.json` |
| **Linux** | `~/.config/Code/agentPlugins/github.com/Anonymous7316/ring-master` | `~/.config/claude/config.json` |
| **Windows** | `%APPDATA%\Code\agentPlugins\github.com\dhawalsarin\ring-master` | `%APPDATA%\Claude\config.json` |

### Optional but Recommended
- **Docker:** For MCP server execution (v20+)
- **Playwright:** For browser automation skills (`npm install -g @playwright/mcp`)
- **VSCode Extensions:**
  - Python (`ms-python.python`)
  - Pylance (`ms-python.vscode-pylance`)
  - Git Graph (`mhutchie.git-graph`)

---

## Installation

### Option 1: Automated Installation (Recommended)

#### macOS / Linux
```bash
# Run installer
curl -sSL https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.sh | bash

# Or download and run locally
wget https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.sh
chmod +x install.sh
./install.sh
```

#### Windows PowerShell
```powershell
# Allow script execution (one-time)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run installer
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.ps1" -OutFile install.ps1
.\install.ps1
```

### Option 2: Manual Installation

#### macOS / Linux
```bash
# 1. Clone repository
git clone https://github.com/Anonymous7316/ring-master.git ~/.ring-master/ring-master
cd ~/.ring-master/ring-master

# 2. Create Python environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Link to VS Code
ln -s ~/.ring-master/ring-master ~/Library/Application\ Support/Code/User/extensions/ring-master

# 5. Configure Claude
mkdir -p ~/.claude
cp config.json.example ~/.claude/config.json
# Edit ~/.claude/config.json and add Ring-Master path

# 6. Verify installation
pytest systems/tests/ -v
```

#### Windows PowerShell
```powershell
# 1. Clone repository
git clone https://github.com/Anonymous7316/ring-master.git "$env:USERPROFILE\.ring-master\ring-master"
cd "$env:USERPROFILE\.ring-master\ring-master"

# 2. Create Python environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Link to VS Code
New-Item -ItemType Junction -Path "$env:APPDATA\Code\User\extensions\ring-master" `
  -Target "$env:USERPROFILE\.ring-master\ring-master" -Force

# 5. Configure Claude
$claudeDir = "$env:APPDATA\Claude"
New-Item -ItemType Directory -Path $claudeDir -Force
Copy-Item config.json.example "$claudeDir\config.json"
# Edit %APPDATA%\Claude\config.json

# 6. Verify installation
pytest systems\tests\ -v
```

---

## Verification

### 1. Installation Verification
```bash
# Activate environment
source ~/.ring-master/ring-master/venv/bin/activate  # macOS/Linux
# or
. $env:USERPROFILE\.ring-master\ring-master\venv\Scripts\Activate.ps1  # Windows

# Run tests
pytest systems/tests/ -v --tb=short

# Expected output:
# ====== 125 passed in X.XXs ======
```

### 2. VS Code Verification
- Open VS Code
- Press `Cmd+Shift+X` (macOS) or `Ctrl+Shift+X` (Windows/Linux)
- Search for "ring-master" in Extensions
- You should see "Ring-Master" as an installed extension
- Click "Details" to verify skills are loaded

### 3. Claude Desktop Verification
- Open Claude Desktop app
- Go to **Settings** → **Plugins**
- Look for "Ring-Master" in the plugins list
- Verify status is **"Enabled"**

### 4. Manual Functionality Test
```bash
cd ~/.ring-master/ring-master
source venv/bin/activate

# Test hooks system
python -c "from systems.hooks.hooks import HookRegistry; print('✓ Hooks system loaded')"

# Test decision framework
python -c "from systems.handoff.framework import Router; print('✓ Router loaded')"

# Test agents
python -c "from systems.handoff.engine import HandoffEngine; print('✓ Engine loaded')"
```

---

## Plugin Configuration

Ring-Master is packaged as a VS Code agent plugin with specialized configuration for agents, skills, hooks, and MCP servers.

### Configuration Files

**Key Configuration Files:**
- **plugin.json** - Plugin manifest with metadata and paths
- **mcp.json** - MCP server definitions
- **hooks/hooks.json** - Lifecycle hook configurations
- **agents/*.agent.md** - Individual agent definitions
- **skills/*/SKILL.md** - Skill documentation

### Path Resolution

VS Code automatically resolves `${CLAUDE_PLUGIN_ROOT}` to your plugin's installation directory:

```json
{
  "agents": "${CLAUDE_PLUGIN_ROOT}/agents/",
  "skills": "${CLAUDE_PLUGIN_ROOT}/skills/",
  "hooks": "${CLAUDE_PLUGIN_ROOT}/hooks/hooks.json",
  "mcpServers": "${CLAUDE_PLUGIN_ROOT}/mcp.json"
}
```

This ensures all paths work correctly across different OS and user configurations.

### Documentation

For detailed information on plugin configuration, see **[PLUGIN_CONFIGURATION.md](./PLUGIN_CONFIGURATION.md)**

Topics covered:
- Plugin structure and configuration files
- Path resolution with `${CLAUDE_PLUGIN_ROOT}`
- Agent and skill definitions
- Hook implementation (Python and command-based)
- MCP server integration
- Verification and troubleshooting

---

## Extension Guide

### Adding New Skills

Ring-Master skills are modular, self-contained capabilities that agents can use.

#### Step 1: Create Skill Structure
```bash
mkdir -p skills/my-awesome-skill
cd skills/my-awesome-skill
```

#### Step 2: Create SKILL.md Documentation
```markdown
---
name: my-awesome-skill
description: Does something awesome
version: 1.0.0
author: Your Name
keywords: [awesome, productivity]
---

# My Awesome Skill

## Overview
Brief description of what this skill does.

## Usage
How users invoke and use this skill.

## Examples

### Example 1: Basic usage
```
/my-awesome-skill generate something
```

### Example 2: Advanced usage
```
/my-awesome-skill generate something --option=value
```

## Configuration
Any configuration options or setup required.
```

#### Step 3: Implement Python Module

Create `systems/hooks/my_awesome_skill.py`:
```python
"""My Awesome Skill implementation."""

from typing import Any, Dict, List
from .exceptions import HookError


def validate_awesome_input(context: Dict[str, Any]) -> bool:
    """
    Pre-hook: Validate that inputs are awesome.
    
    Args:
        context: Execution context with task details
        
    Returns:
        True if validation passes
        
    Raises:
        HookValidationError if validation fails
    """
    if not context.get('input'):
        raise HookError("Input is required")
    
    # Your validation logic
    return True


def execute_awesome_task(task_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main skill execution.
    
    Args:
        task_data: Task parameters and context
        
    Returns:
        Result dictionary
    """
    # Your implementation logic
    result = {
        'status': 'success',
        'output': 'Awesome result',
        'metadata': {
            'processed_items': 0,
            'errors': []
        }
    }
    return result


def verify_awesome_output(result: Dict[str, Any]) -> bool:
    """
    Post-hook: Verify output quality.
    
    Args:
        result: Execution result from execute_awesome_task
        
    Returns:
        True if output is valid
    """
    required_fields = ['status', 'output', 'metadata']
    if not all(field in result for field in required_fields):
        raise HookError("Output missing required fields")
    
    return True
```

#### Step 4: Create Comprehensive Tests

Create `systems/tests/test_my_awesome_skill.py`:
```python
"""Tests for My Awesome Skill."""

import pytest
from systems.hooks.my_awesome_skill import (
    validate_awesome_input,
    execute_awesome_task,
    verify_awesome_output,
)
from systems.hooks.exceptions import HookError


class TestValidateAwesomeInput:
    """Test input validation."""
    
    def test_validate_with_valid_input(self):
        """Test validation with valid input."""
        context = {'input': 'something awesome'}
        assert validate_awesome_input(context) is True
    
    def test_validate_missing_input(self):
        """Test validation fails without input."""
        context = {}
        with pytest.raises(HookError):
            validate_awesome_input(context)


class TestExecuteAwesomeTask:
    """Test main execution."""
    
    def test_execute_returns_valid_result(self):
        """Test that execution returns valid result."""
        task_data = {'input': 'test'}
        result = execute_awesome_task(task_data)
        
        assert result['status'] == 'success'
        assert 'output' in result
        assert 'metadata' in result


class TestVerifyAwesomeOutput:
    """Test output verification."""
    
    def test_verify_valid_output(self):
        """Test verification of valid output."""
        result = {
            'status': 'success',
            'output': 'result',
            'metadata': {}
        }
        assert verify_awesome_output(result) is True
    
    def test_verify_missing_fields(self):
        """Test verification fails with missing fields."""
        result = {'status': 'success'}
        with pytest.raises(HookError):
            verify_awesome_output(result)
```

Run tests:
```bash
pytest systems/tests/test_my_awesome_skill.py -v
```

#### Step 5: Register Skill in plugin.json

Edit `plugin.json`:
```json
{
  "skills": [
    {
      "id": "my-awesome-skill",
      "name": "My Awesome Skill",
      "path": "./skills/my-awesome-skill",
      "module": "systems.hooks.my_awesome_skill",
      "enabled": true,
      "hooks": {
        "pre": ["validate_awesome_input"],
        "post": ["verify_awesome_output"]
      }
    }
  ]
}
```

#### Step 6: Register Hooks in hooks.json

Edit `hooks/hooks.json`:
```json
{
  "hooks": {
    "pre_hooks": [
      {
        "name": "my_awesome_validation",
        "module": "systems.hooks.my_awesome_skill",
        "function": "validate_awesome_input",
        "enabled": true
      }
    ],
    "post_hooks": [
      {
        "name": "awesome_output_verification",
        "module": "systems.hooks.my_awesome_skill",
        "function": "verify_awesome_output",
        "enabled": true
      }
    ]
  }
}
```

#### Step 7: Update README.md

Add your skill to the skills section in `README.md`:
```markdown
### My Awesome Skill
- **Path:** `skills/my-awesome-skill/`
- **Module:** `systems.hooks.my_awesome_skill`
- **Purpose:** Does something awesome
- **Tests:** 10+ tests in `test_my_awesome_skill.py`
```

---

### Adding New Agents

Agents are autonomous workers that can handle complex tasks independently.

#### Step 1: Create Agent Definition

Create `agents/my-agent.agent.md`:
```markdown
---
name: my-agent
description: My Agent Description
version: 1.0.0
model: claude-3.5-sonnet
role: My Agent Role
capabilities:
  - capability1
  - capability2
skills:
  - skill1
  - skill2
constraints:
  - Never execute commands without permission
  - Always validate outputs
---

# My Agent

## Purpose
Clear statement of what this agent does.

## Capabilities
- Capability 1: Description
- Capability 2: Description

## Workflow

1. Agent receives task
2. Agent gathers information
3. Agent plans approach
4. Agent executes plan
5. Agent verifies results
6. Agent reports findings

## Decision Framework
How this agent makes decisions and routes tasks.

## Integration Points
How this agent integrates with other agents and systems.
```

#### Step 2: Register Agent in plugin.json

Edit `plugin.json`:
```json
{
  "agents": [
    {
      "id": "my-agent",
      "name": "My Agent",
      "path": "./agents/my-agent.agent.md",
      "enabled": true,
      "skills": ["skill1", "skill2"],
      "hooks": ["pre-hook1", "post-hook1"]
    }
  ]
}
```

#### Step 3: Configure Agent Skills

Ensure the agent has access to necessary skills by:
1. Adding skill names to the `skills` array
2. Verifying skills are registered in `skills/` directory
3. Testing skill invocation in agent workflows

#### Step 4: Test Agent Integration

Create integration test `systems/tests/test_my_agent_integration.py`:
```python
"""Integration tests for My Agent."""

from systems.handoff.engine import HandoffEngine
from systems.handoff.protocol import Priority


class TestMyAgentIntegration:
    """Test My Agent integration."""
    
    def test_agent_receives_handoff(self):
        """Test that agent receives proper handoff package."""
        engine = HandoffEngine()
        
        agent, package, reasoning = engine.process_task(
            task_id="test-001",
            task_goal="Test task for my agent",
            scope="Test scope",
            background="Test background",
            role_instructions="Use my agent skills",
        )
        
        assert package.task_id == "test-001"
        assert package.agent_brief.role_instructions
        
    def test_agent_can_use_skills(self):
        """Test that agent can invoke assigned skills."""
        # Test skill invocation
        pass
```

Run tests:
```bash
pytest systems/tests/test_my_agent_integration.py -v
```

---

### Adding MCP Servers

MCP (Model Context Protocol) servers enable agents to access external tools and services.

#### Step 1: Define MCP Server in mcp.json

Edit `mcp.json`:
```json
{
  "mcpServers": {
    "my-server": {
      "command": "npx",
      "args": ["@my-org/my-mcp-server@latest"],
      "env": {
        "MY_API_KEY": "${env:MY_API_KEY}",
        "LOG_LEVEL": "info"
      },
      "timeout": 30000
    },
    "local-server": {
      "command": "python",
      "args": ["-m", "my_server"],
      "cwd": "${RING_MASTER_ROOT}",
      "env": {
        "PYTHONPATH": "${RING_MASTER_ROOT}/systems"
      }
    }
  }
}
```

#### Step 2: Configure Environment Variables

Create `.env.example`:
```bash
# MCP Server Configuration
MY_API_KEY=your-api-key-here
MY_SERVER_PORT=3000
LOG_LEVEL=info
```

Copy and configure:
```bash
cp .env.example .env
# Edit .env with your values
```

#### Step 3: Update plugin.json

Register MCP in plugin.json:
```json
{
  "mcpServers": [
    {
      "name": "my-server",
      "enabled": true,
      "description": "My custom MCP server"
    }
  ]
}
```

#### Step 4: Test MCP Server

```bash
# Verify server can start
node -e "require('@my-org/my-mcp-server')"

# Check server health
curl -X GET http://localhost:3000/health

# Verify Claude can connect
# Open Claude and check MCP settings
```

---

### Adding Custom Hooks

Hooks execute before/after task execution for validation, logging, or side effects.

#### Step 1: Create Hook Module

Create `systems/hooks/my_custom_hooks.py`:
```python
"""Custom hooks for specific workflows."""

from typing import Any, Dict
from .exceptions import HookError


def pre_workflow_validation(context: Dict[str, Any]) -> bool:
    """
    Pre-hook executed before task starts.
    
    Args:
        context: Task context and metadata
        
    Returns:
        True if validation passes
        
    Raises:
        HookError if validation fails
    """
    # Validate preconditions
    if not context.get('required_field'):
        raise HookError("Required field missing")
    
    return True


def post_workflow_logging(result: Dict[str, Any]) -> bool:
    """
    Post-hook executed after task completes.
    
    Args:
        result: Task result and metrics
        
    Returns:
        True if logging succeeds
    """
    # Log results
    print(f"Task completed: {result['status']}")
    
    return True
```

#### Step 2: Register Hooks in hooks.json

```json
{
  "hooks": {
    "pre_hooks": [
      {
        "name": "my_workflow_validation",
        "module": "systems.hooks.my_custom_hooks",
        "function": "pre_workflow_validation",
        "enabled": true,
        "timeout": 5000
      }
    ],
    "post_hooks": [
      {
        "name": "my_workflow_logging",
        "module": "systems.hooks.my_custom_hooks",
        "function": "post_workflow_logging",
        "enabled": true,
        "timeout": 5000
      }
    ]
  }
}
```

#### Step 3: Test Hooks

```python
"""Test custom hooks."""

from systems.hooks.my_custom_hooks import (
    pre_workflow_validation,
    post_workflow_logging,
)


def test_pre_validation():
    """Test pre-hook validation."""
    context = {'required_field': 'value'}
    assert pre_workflow_validation(context) is True


def test_post_logging():
    """Test post-hook logging."""
    result = {'status': 'success'}
    assert post_workflow_logging(result) is True
```

---

## Troubleshooting

### Installation Issues

#### Problem: "Git not found"
**Solution:** Install Git from https://git-scm.com/

#### Problem: "Python 3 not found"
**Solution:** Install Python 3 from https://python.org/ and ensure it's in PATH

#### Problem: "Permission denied" on macOS/Linux
**Solution:** Make installer executable:
```bash
chmod +x install.sh
./install.sh
```

### Runtime Issues

#### Problem: "ModuleNotFoundError: No module named 'systems'"
**Solution:** Ensure Python environment is activated:
```bash
source ~/.ring-master/ring-master/venv/bin/activate  # macOS/Linux
# or
. $env:USERPROFILE\.ring-master\ring-master\venv\Scripts\Activate.ps1  # Windows
```

#### Problem: "Tests fail with 'pytest not found'"
**Solution:** Install dependencies:
```bash
pip install -r requirements.txt
```

#### Problem: "VS Code doesn't see Ring-Master extension"
**Solution:** 
1. Verify installation path exists
2. Restart VS Code completely
3. Check that `plugin.json` exists in the Ring-Master directory
4. Open Extensions view and search for "ring-master"

#### Problem: "Claude doesn't recognize plugin"
**Solution:**
1. Verify Claude config file exists and is valid JSON
2. Check file path in config is correct
3. Restart Claude Desktop app
4. Check Claude settings → Plugins

### Quality & Performance

#### Run Full Quality Checks
```bash
cd ~/.ring-master/ring-master
source venv/bin/activate

# Run all tests
pytest systems/tests/ -v

# Run quality gates
./hooks/quality-gates.sh

# Check code style
black systems/ --check
flake8 systems/
isort systems/ --check-only
mypy systems/
```

#### Generate Coverage Report
```bash
pytest systems/tests/ --cov=systems --cov-report=html
# Open htmlcov/index.html in browser
```

---

## Uninstallation

### Using Installer
```bash
# macOS/Linux
./install.sh --uninstall

# Windows PowerShell
.\install.ps1 -Uninstall
```

### Manual Uninstallation

#### macOS/Linux
```bash
# Remove Ring-Master directory
rm -rf ~/.ring-master/ring-master

# Remove VS Code link
rm ~/Library/Application\ Support/Code/User/extensions/ring-master

# Remove Claude config
rm ~/.claude/config.json  # (backup first if needed)
```

#### Windows PowerShell
```powershell
# Remove Ring-Master directory
Remove-Item -Path "$env:USERPROFILE\.ring-master\ring-master" -Force -Recurse

# Remove VS Code link
Remove-Item -Path "$env:APPDATA\Code\User\extensions\ring-master" -Force -Recurse

# Remove Claude config
Remove-Item -Path "$env:APPDATA\Claude\config.json" -Force  # (backup first if needed)
```

---

## Getting Help

- **Documentation:** See `README.md` in Ring-Master root directory
- **Issues:** https://github.com/Anonymous7316/ring-master/issues
- **Discussions:** https://github.com/Anonymous7316/ring-master/discussions
- **Examples:** Check `skills/` and `agents/` directories for reference implementations

---

## Contributing

We welcome contributions! To contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run `./hooks/quality-gates.sh` to verify quality
6. Submit a pull request

See `CONTRIBUTING.md` for detailed guidelines.

---

**Last Updated:** 2024
**Version:** 1.0.0
