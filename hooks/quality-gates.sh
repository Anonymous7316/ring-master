#!/bin/bash
# Quality Gate Script for Hooks System
# Runs pytest, coverage, Black, Flake8, isort, and mypy

set -e  # Exit on first error

PROJECT_ROOT="/Users/dhawalsarin/Projects/ring-master"
HOOKS_PATH="$PROJECT_ROOT/systems/hooks"
TESTS_PATH="$PROJECT_ROOT/systems/tests"
VENV_PATH="$PROJECT_ROOT/venv"

# Activate virtual environment
source "$VENV_PATH/bin/activate"

echo "🔍 Starting Quality Gates for Hooks System..."
echo ""

# 1. Run Tests with Coverage
echo "📝 Running Tests with Coverage..."
cd "$PROJECT_ROOT"
python -m pytest "$TESTS_PATH" \
  -v \
  --cov="$HOOKS_PATH" \
  --cov-report=term-missing \
  --cov-report=html \
  --tb=short
TEST_RESULT=$?

if [ $TEST_RESULT -eq 0 ]; then
  echo "✅ Tests PASSED"
else
  echo "❌ Tests FAILED"
  exit 1
fi

echo ""

# 2. Check Code Format with Black
echo "🎨 Checking Code Format with Black..."
python -m black --check "$HOOKS_PATH" "$TESTS_PATH" 2>/dev/null || {
  echo "⚠️  Black format issues found. Run: black $HOOKS_PATH $TESTS_PATH"
}

echo ""

# 3. Run Flake8
echo "📋 Running Flake8 (Style Check)..."
python -m flake8 "$HOOKS_PATH" "$TESTS_PATH" \
  --max-line-length=100 \
  --extend-ignore=E203,W503 \
  || echo "⚠️  Flake8 issues found (see above)"

echo ""

# 4. Run isort
echo "📦 Checking Import Ordering with isort..."
python -m isort --check-only "$HOOKS_PATH" "$TESTS_PATH" 2>/dev/null || {
  echo "⚠️  isort issues found. Run: isort $HOOKS_PATH $TESTS_PATH"
}

echo ""

# 5. Run mypy Type Checking
echo "🔐 Running mypy Type Checking..."
python -m mypy "$HOOKS_PATH" \
  --ignore-missing-imports \
  --strict-optional \
  || echo "⚠️  mypy issues found (see above)"

echo ""

# 6. Generate Report
echo "📊 Quality Gate Report:"
echo "  ✅ Tests: PASSED"
echo "  ⚠️  Code Style: CHECK ABOVE"
echo "  ⚠️  Type Checking: CHECK ABOVE"
echo "  📈 Coverage Report: htmlcov/index.html"

echo ""
echo "✅ Quality Gates Complete!"
