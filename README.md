# Ring-Master: Multi-Agent Orchestration Framework

A comprehensive VS Code plugin implementing a multi-agent handoff system with pre/post validation hooks and quality gates.

## 🏗️ Architecture

Ring-Master enables sophisticated multi-agent task orchestration with:
- **Lead Agent**: Central decision-making and task routing
- **Specialized Agents**: FrontendDeveloper, BackendDeveloper, QAEngineer
- **Pre-Hook Validation**: Ensure packages are ready before handoff
- **Post-Hook Verification**: Verify success and propagate status
- **Quality Gates**: Enforce code quality standards

## 📁 Project Structure

```
ring-master/
├── agents/                          # Agent definitions
│   ├── lead.agent.md               # Lead agent for coordination
│   ├── FrontendDeveloper.agent.md  # Frontend specialist
│   ├── BackendDeveloper.agent.md   # Backend specialist
│   └── QAEngineer.agent.md         # QA specialist
│
├── skills/                          # Skill modules
│   ├── pre-hooks-validator/        # Pre-handoff validation
│   ├── post-hooks-verifier/        # Post-execution verification
│   └── quality-gates-runner/       # Quality checking
│
├── hooks/                           # Hook definitions and scripts
│   ├── hooks.json                  # VS Code plugin hooks config
│   └── quality-gates.sh            # Quality check bash script
│
├── systems/                         # Core implementation
│   ├── hooks/                      # Hook implementations
│   │   ├── exceptions.py           # Custom exception hierarchy
│   │   ├── utils.py                # Validation utilities
│   │   ├── pre_hooks.py            # Pre-handoff validators
│   │   ├── post_hooks.py           # Post-execution verifiers
│   │   ├── hooks.py                # Registry & Executor
│   │   └── hooks.json              # Runtime hook configuration
│   ├── handoff/                    # Handoff orchestration
│   │   ├── engine.py               # Core orchestration engine
│   │   ├── protocol.py             # Protocol definitions
│   │   └── tracker.py              # Handoff history tracking
│   └── tests/                      # Comprehensive test suite
│       ├── test_hook_*.py          # Hook tests (87 tests)
│       ├── test_integration_*.py   # Integration tests
│       └── ...                     # Other system tests
│
├── docs/                            # Documentation
│   └── superpowers/                # Design & implementation plans
│       ├── specs/                  # Specification documents
│       └── plans/                  # Implementation plans
│
├── plugin.json                      # VS Code plugin manifest
├── mcp.json                         # MCP servers configuration
└── README.md                        # This file
```

## 🚀 Installation

### Automated Setup (Recommended)

**macOS / Linux:**
```bash
curl -sSL https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.sh | bash
```

**Windows (PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/dhawalsarin/ring-master/main/install.ps1" -OutFile install.ps1
.\install.ps1
```

The installer will:
- ✅ Verify Node.js, Python 3, and Git
- ✅ Clone/update the repository  
- ✅ Set up Python virtual environment
- ✅ Configure VS Code and Claude integrations
- ✅ Run verification tests (125/125 passing)

For manual installation or troubleshooting, see **[INSTALLATION_GUIDE.md](./INSTALLATION_GUIDE.md)**.

## 🚀 Quick Start

### Setup
```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run Tests
```bash
# Run all tests (125 tests)
pytest systems/tests/ -v

# Run only hook tests (87 tests)
pytest systems/tests/ -k "hook" -v

# Run with coverage
pytest systems/tests/ --cov=systems/hooks --cov-report=html
```

### Run Quality Gates
```bash
# Run all quality checks
./hooks/quality-gates.sh

# Or manually run individual checks
pytest systems/tests/ --cov=systems/hooks --cov-fail-under=80
black --check systems/
flake8 systems/
isort --check systems/
mypy systems/
```

## 🔌 Plugin Features

### Pre-Hooks: Validation Layer
Runs before task handoff to validate packages:
- **validate_package**: Ensures all 14 required fields present and valid
- **check_agent_ready**: Verifies target agent has required skills
- **resolve_dependencies**: Confirms blocking dependencies are complete
- **audit_context**: Audits task context for clarity

**Behavior**: Sequential execution with fail-fast on first error. Invalid packages escalated to Lead.

### Post-Hooks: Verification Layer
Runs after task execution to verify success:
- **verify_success**: Confirms task completed and success criteria met
- **capture_results**: Archives outputs, logs, and artifacts
- **handle_failure**: Escalates failures and suggests remediation
- **propagate_status**: Unblocks dependent tasks and triggers cascades

**Behavior**: Sequential execution, collect-all results strategy (continues even if hook fails).

### Quality Gates
Comprehensive quality checking:
- **Tests**: pytest with coverage reporting (target: ≥80%)
- **Format**: Black code formatter verification
- **Style**: Flake8 PEP8 compliance checking
- **Imports**: isort import ordering
- **Types**: mypy type checking

## 📊 Test Coverage

**Total Tests**: 125 (all passing ✅)
- Hook Exceptions: 5 tests
- Hook Utilities: 24 tests
- Hook Configuration: 14 tests
- Pre-Hooks: 19 tests
- Post-Hooks: 14 tests
- Integration: 5 tests
- Other Systems: 44 tests

**Code Coverage**: 95% on hooks module

## 🔧 Configuration

### Hook Configuration (systems/hooks/hooks.json)

Enable/disable hooks at runtime:
```json
{
  "version": "1.0",
  "pre_hooks": {
    "validate_package": {
      "enabled": true,
      "description": "...",
      "timeout_seconds": 5,
      "retry_count": 0
    },
    ...
  },
  "post_hooks": {
    ...
  }
}
```

### Plugin Manifest (plugin.json)
```json
{
  "name": "ring-master",
  "version": "1.0.0",
  "agents": "agents/",
  "skills": "skills/",
  "hooks": "hooks/hooks.json",
  "mcpServers": "mcp.json"
}
```

### MCP Servers (mcp.json)
```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"]
    }
  }
}
```

## 📝 Agents

### Lead Agent
Central decision-making and task routing. Receives invalid packages for remediation.

### FrontendDeveloper
Handles UI/UX tasks with skills in:
- UI Development
- Client-Side Logic
- React/Vue/Angular

### BackendDeveloper
Handles backend development with skills in:
- Backend Development
- Database Management
- API Design

### QAEngineer
Handles quality assurance with skills in:
- Quality Assurance
- Testing
- Performance Analysis

## 📚 Documentation

- **Quick Reference**: [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - Commands and common tasks
- **Installation Guide**: [INSTALLATION_GUIDE.md](./INSTALLATION_GUIDE.md) - Setup & extension guide
- **Design Spec**: `docs/superpowers/specs/2026-04-16-comprehensive-hooks-design.md`
- **Implementation Plan**: `docs/superpowers/plans/2026-04-16-comprehensive-hooks-implementation.md`

### Extending Ring-Master

See [INSTALLATION_GUIDE.md](./INSTALLATION_GUIDE.md#extension-guide) for detailed guides on:
- **Adding New Skills** - Create reusable capabilities with pre/post hooks
- **Adding New Agents** - Define autonomous workers for specific domains
- **Adding MCP Servers** - Integrate external tools and services
- **Adding Custom Hooks** - Implement validation and verification logic

## 🎯 Key Features

✅ **Pre-handoff Validation**: Fail-fast validation prevents invalid tasks
✅ **Post-execution Verification**: Quality assurance and status propagation
✅ **Dynamic Hook Loading**: Add new hooks without code changes
✅ **Comprehensive Testing**: 125 tests covering all scenarios
✅ **Production Ready**: 95%+ code coverage, professional code quality
✅ **Zero Regressions**: All tests pass throughout implementation

## 🔐 Security & Robustness

- Input validation on all hook parameters
- Safe defaults (timeout=30s, fail_on_error=true)
- Exception chaining preserves error context
- No external state assumptions
- Injection-safe dynamic loading

## 📈 Metrics

- **Code Coverage**: 95% on hooks module
- **Tests Passing**: 125/125 (100%)
- **Test Categories**: 7 categories covering all scenarios
- **Lines of Code**: ~1,500 lines of production code
- **Documentation**: Comprehensive specs and plans

## 🚢 Deployment

Ring-Master is production-ready:
1. All tests passing with comprehensive coverage
2. Professional code quality standards met
3. Comprehensive error handling and validation
4. Extensible architecture for future enhancements
5. Full integration with HandoffEngine

---

**Created**: April 16, 2026  
**Status**: Production Ready ✅  
**Last Updated**: Current session
