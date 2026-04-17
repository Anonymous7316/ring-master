# ⚡ Ring-Master Quick Reference

## Installation

### 🍎 macOS
```bash
curl -sSL https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.sh | bash
```

### 🐧 Linux  
```bash
wget https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.sh
chmod +x install.sh && ./install.sh
```

### 🪟 Windows (PowerShell)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.ps1" -OutFile install.ps1
.\install.ps1
```

---

## File Structure

```
ring-master/
├── agents/                    # Agent definitions
│   ├── lead.agent.md         # Lead coordinator agent
│   ├── researcher.agent.md   # Research agent
│   └── implementer.agent.md  # Implementation agent
│
├── skills/                    # Reusable skills
│   ├── pre-hooks-validator/
│   ├── post-hooks-verifier/
│   └── quality-gates-runner/
│
├── systems/                   # Core system modules
│   ├── hooks/                # Hook system
│   │   ├── exceptions.py     # Custom exceptions
│   │   ├── utils.py          # Utility functions
│   │   ├── pre_hooks.py      # Pre-execution hooks
│   │   ├── post_hooks.py     # Post-execution hooks
│   │   ├── hooks.py          # Registry & executor
│   │   └── hooks.json        # Hook configuration
│   │
│   ├── handoff/              # Handoff orchestration
│   │   ├── protocol.py       # Data structures
│   │   ├── framework.py      # Decision framework
│   │   ├── engine.py         # Orchestrator
│   │   └── tracker.py        # History tracking
│   │
│   └── tests/                # Comprehensive tests
│       ├── test_protocol.py
│       ├── test_classifier.py
│       └── test_*.py         # 125+ tests
│
├── hooks/                     # Hook configuration
│   ├── hooks.json            # VS Code plugin hooks
│   └── quality-gates.sh      # QA validation script
│
├── plugin.json               # VS Code plugin manifest
├── mcp.json                  # MCP server config
├── README.md                 # Main documentation
├── INSTALLATION_GUIDE.md     # This guide
├── install.sh                # macOS/Linux installer
├── install.ps1               # Windows installer
└── requirements.txt          # Python dependencies
```

---

## Common Tasks

### Verify Installation
```bash
cd ~/.ring-master/ring-master
source venv/bin/activate
pytest systems/tests/ -v
```

### Run Quality Checks
```bash
cd ~/.ring-master/ring-master
./hooks/quality-gates.sh
```

### Add New Skill
```bash
# 1. Create skill directory
mkdir -p skills/my-skill

# 2. Create SKILL.md with documentation
# 3. Add Python module in systems/hooks/
# 4. Create tests in systems/tests/test_my_skill.py
# 5. Register in plugin.json
# 6. Run: pytest systems/tests/test_my_skill.py -v
```

### Add New Agent
```bash
# 1. Create agents/my-agent.agent.md
# 2. Define capabilities and skills
# 3. Register in plugin.json
# 4. Test integration with existing hooks
```

### Add MCP Server
```bash
# 1. Add to mcp.json:
# {
#   "mcpServers": {
#     "my-server": {
#       "command": "npx",
#       "args": ["@my-org/server@latest"]
#     }
#   }
# }

# 2. Restart Claude/VS Code
# 3. Verify in settings → plugins
```

---

## Installation Paths

| OS | VS Code Agent Plugins | Claude Config |
|----|----------------------|---------------|
| **macOS** | `~/Library/Application Support/Code/agentPlugins/github.com/Anonymous7316/ring-master` | `~/.claude/config.json` |
| **Linux** | `~/.config/Code/agentPlugins/github.com/Anonymous7316/ring-master` | `~/.config/claude/config.json` |
| **Windows** | `%APPDATA%\Code\agentPlugins\github.com\dhawalsarin\ring-master` | `%APPDATA%\Claude\config.json` |

---

## Python Environment

### Activate
```bash
# macOS/Linux
source ~/.ring-master/ring-master/venv/bin/activate

# Windows PowerShell
. $env:USERPROFILE\.ring-master\ring-master\venv\Scripts\Activate.ps1
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Update Dependencies
```bash
pip install --upgrade -r requirements.txt
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: systems` | Activate Python environment: `source venv/bin/activate` |
| `pytest not found` | Install: `pip install -r requirements.txt` |
| VS Code doesn't see plugin | Restart VS Code, check `plugin.json` exists |
| Claude doesn't see plugin | Restart Claude app, verify config file |
| Permission denied (macOS/Linux) | Make script executable: `chmod +x install.sh` |
| Python 3 not found | Install from https://python.org |
| Git not found | Install from https://git-scm.com |

---

## Development Workflow

### Create New Feature
```bash
cd ~/.ring-master/ring-master

# 1. Create feature branch
git checkout -b feature/my-feature

# 2. Implement with tests (TDD)
# - Write test first: systems/tests/test_feature.py
# - Run: pytest systems/tests/test_feature.py
# - Implement code to pass test

# 3. Run quality gates
./hooks/quality-gates.sh

# 4. Commit changes
git add systems/
git commit -m "feat: add my feature"

# 5. Submit PR
git push origin feature/my-feature
```

### Run Tests
```bash
# All tests
pytest systems/tests/ -v

# Specific file
pytest systems/tests/test_hooks.py -v

# With coverage
pytest systems/tests/ --cov=systems --cov-report=term-missing

# Quick test (first 10)
pytest systems/tests/ -k "test_" --maxfail=1
```

### Code Quality
```bash
# Run all checks
./hooks/quality-gates.sh

# Individual checks
black systems/           # Format code
flake8 systems/          # Lint code  
isort systems/           # Sort imports
mypy systems/            # Type check
```

---

## API Reference

### HandoffEngine
```python
from systems.handoff.engine import HandoffEngine

engine = HandoffEngine()

# Route task to appropriate agent
agent, package, reasoning = engine.process_task(
    task_id="task-001",
    task_goal="Your goal here",
    scope="Feature scope",
    background="Business context",
    blocking_deps=["dep-1", "dep-2"],
    priority=Priority.HIGH,
)

# Mark as complete
engine.complete_handoff("task-001", "Result details")

# Get task status
status = engine.get_task_status("task-001")  # "pending", "completed", "failed"

# Get all handoffs
handoffs = engine.get_all_handoffs()
```

### Classifier (Task Domain Detection)
```python
from systems.handoff.framework import Classifier, TaskDomain

classifier = Classifier()
domain = classifier.classify("Build login form")
# TaskDomain.FRONTEND
```

### Router (Intelligent Routing)
```python
from systems.handoff.framework import Router

router = Router()
agent, reasoning = router.route(
    task_id="task-001",
    task_description="Create API endpoint",
    required_skills=["Python", "REST APIs"],
    blocking_deps=["user-model"]
)
# Returns: ("BackendDeveloper", "Classified as backend...")
```

### HandoffHistory (Audit Log)
```python
from systems.handoff.tracker import HandoffHistory

history = HandoffHistory()

# Log handoff
record = history.log_handoff(
    task_id="task-001",
    agent="FrontendDeveloper",
    task_description="Build UI",
    package_dict={...}
)

# Get history
pending = history.get_pending_handoffs()
frontend = history.get_agent_handoffs("FrontendDeveloper")
```

---

## Environment Variables

### Configure in .env
```bash
# Python
PYTHONPATH=systems/

# Claude
CLAUDE_API_KEY=your-key-here
CLAUDE_MODEL=claude-3.5-sonnet

# Ring-Master
RING_MASTER_DEBUG=false
RING_MASTER_LOG_LEVEL=info
```

### Load in Python
```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("CLAUDE_API_KEY")
```

---

## Performance Tips

1. **Virtual Environment:** Always use venv to isolate dependencies
2. **Lazy Loading:** Hooks are dynamically loaded, not imported at startup
3. **Parallel Tasks:** HandoffEngine can route multiple tasks concurrently
4. **Caching:** Router caches classifier results for repeated task types
5. **Batch Operations:** Log multiple handoffs before retrieving history

---

## Resources

- **Documentation:** https://github.com/Anonymous7316/ring-master#readme
- **Installation Guide:** See `INSTALLATION_GUIDE.md`
- **API Docs:** See docstrings in `systems/handoff/` modules
- **Examples:** Check test files in `systems/tests/`
- **Issues:** https://github.com/Anonymous7316/ring-master/issues
- **Discussions:** https://github.com/Anonymous7316/ring-master/discussions

---

## Updates

### Check for Updates
```bash
cd ~/.ring-master/ring-master
git fetch origin
git log origin/main -1 --oneline
```

### Update Ring-Master
```bash
cd ~/.ring-master/ring-master
git pull origin main
pip install -r requirements.txt --upgrade
pytest systems/tests/ -v
```

---

## Support

- **Issue:** Create GitHub issue with error message and context
- **Question:** Start a discussion or check existing Q&A
- **Feature Request:** Open an issue with `[FEATURE]` prefix
- **Security:** Report to security@example.com (do NOT use issues)

---

**Last Updated:** 2024
**Version:** 1.0.0 Release
