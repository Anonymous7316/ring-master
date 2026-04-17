---
name: quality-gates-runner
description: Run comprehensive quality gates (tests, coverage, linting)
---

# Quality Gates Runner Skill

Runs comprehensive quality checks on hook implementations and related code:
- **pytest**: Run full test suite with coverage reporting
- **Black**: Code formatter verification
- **Flake8**: Style and PEP8 compliance checking
- **isort**: Import ordering verification
- **mypy**: Type checking and annotations validation

## Usage

Run quality gates via the bash script:

```bash
./hooks/quality-gates.sh
```

Or manually:

```bash
pytest systems/tests/ --cov=systems/hooks --cov-report=html
black --check systems/hooks systems/tests
flake8 systems/hooks systems/tests
isort --check systems/hooks systems/tests
mypy systems/hooks --ignore-missing-imports
```

## Configuration

No configuration needed. Quality gates automatically run against:
- `/systems/hooks/` - Hook implementation modules
- `/systems/tests/` - Test suites

## Returns

**Quality gates pass (all tests pass, coverage ≥80%, no linting errors):**
```
✅ Quality Gates Complete!
```

**Quality gates fail (tests fail, coverage <80%, or linting errors):**
```
❌ Quality Gates Failed - see output above for details
```

HTML coverage report generated to `/htmlcov/index.html`
