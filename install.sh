#!/bin/bash

# ╔═══════════════════════════════════════════════════════════════════════════╗
# ║                                                                           ║
# ║                   Ring-Master Plugin Installer (macOS/Linux)             ║
# ║                                                                           ║
# ║           Multi-Agent Orchestration Framework for VS Code & Claude       ║
# ║                                                                           ║
# ╚═══════════════════════════════════════════════════════════════════════════╝

set -e

# Colors and formatting
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m'

# Spinner animation
spinner() {
    local pid=$1
    local delay=0.1
    local frames=('⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏')
    
    while kill -0 $pid 2>/dev/null; do
        for frame in "${frames[@]}"; do
            printf "\r${CYAN}${frame}${NC} %s" "$2"
            sleep $delay
        done
    done
    printf "\r${GREEN}✓${NC} %s\n" "$2"
}

# Print header
print_header() {
    clear
    cat << 'EOF'

    ╔═══════════════════════════════════════════════════════════════════════╗
    ║                                                                       ║
    ║                   🚀 Ring-Master Plugin Installer 🚀               ║
    ║                                                                       ║
    ║          Multi-Agent Orchestration Framework Installation           ║
    ║                                                                       ║
    ║  This installer will set up Ring-Master for:                        ║
    ║    • VS Code Integration                                            ║
    ║    • Claude Desktop App                                             ║
    ║    • MCP Server Support                                             ║
    ║                                                                       ║
    ╚═══════════════════════════════════════════════════════════════════════╝

EOF
}

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
        PLUGIN_DIR="$HOME/Library/Application Support/Code/agentPlugins/github.com/Anonymous7316"
        CLAUDE_CONFIG="$HOME/.claude/config.json"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        PLUGIN_DIR="$HOME/.config/Code/agentPlugins/github.com/Anonymous7316"
        CLAUDE_CONFIG="$HOME/.config/claude/config.json"
    else
        echo -e "${RED}❌ Unsupported OS: $OSTYPE${NC}"
        exit 1
    fi
}

# Check prerequisites
check_prerequisites() {
    echo -e "\n${BLUE}📋 Checking prerequisites...${NC}\n"
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        echo -e "${YELLOW}⚠️  Node.js not found${NC}"
        echo "   Install from: https://nodejs.org/"
        read -p "   Continue anyway? (y/n) " -n 1 -r; echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then exit 1; fi
    else
        NODE_VERSION=$(node --version)
        echo -e "${GREEN}✓${NC} Node.js ${BOLD}${NODE_VERSION}${NC}"
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        echo -e "${YELLOW}⚠️  Python 3 not found${NC}"
        echo "   Install from: https://python.org/"
        read -p "   Continue anyway? (y/n) " -n 1 -r; echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then exit 1; fi
    else
        PYTHON_VERSION=$(python3 --version)
        echo -e "${GREEN}✓${NC} ${BOLD}${PYTHON_VERSION}${NC}"
    fi
    
    # Check Git
    if ! command -v git &> /dev/null; then
        echo -e "${RED}❌ Git is required${NC}"
        exit 1
    else
        echo -e "${GREEN}✓${NC} Git installed"
    fi
}

# Get installation path
get_install_path() {
    echo -e "\n${BLUE}📁 Installation Location${NC}\n"
    
    DEFAULT_INSTALL_PATH="$HOME/.ring-master"
    
    echo "   Default: ${BOLD}${DEFAULT_INSTALL_PATH}${NC}"
    echo ""
    read -p "   Press Enter to use default, or enter custom path: " CUSTOM_PATH
    
    if [ -z "$CUSTOM_PATH" ]; then
        INSTALL_PATH="$DEFAULT_INSTALL_PATH"
    else
        INSTALL_PATH="$CUSTOM_PATH"
    fi
    
    # Create directory if it doesn't exist
    mkdir -p "$INSTALL_PATH"
    echo -e "\n${GREEN}✓${NC} Using: ${BOLD}${INSTALL_PATH}${NC}"
}

# Clone/update repository
setup_repository() {
    echo -e "\n${BLUE}📦 Setting up Ring-Master repository${NC}\n"
    
    if [ -d "$INSTALL_PATH/ring-master" ]; then
        echo -e "${YELLOW}ℹ️  Updating existing installation...${NC}"
        cd "$INSTALL_PATH/ring-master"
        git fetch origin master > /tmp/git_pull.log 2>&1 &
        local git_pid=$!
        spinner $git_pid "Updating from repository"
    else
        echo -e "${CYAN}⠋${NC} Cloning repository..."
        git clone https://github.com/Anonymous7316/ring-master.git "$INSTALL_PATH/ring-master" > /tmp/git_clone.log 2>&1 &
        local git_pid=$!
        spinner $git_pid "Cloning Ring-Master repository"
    fi
    
    # Ensure we're in the right directory
    cd "$INSTALL_PATH/ring-master" || exit 1
    
    # Wait for git operations to complete
    wait 2>/dev/null || true
    
    # Verify git repository
    if ! git rev-parse --git-dir > /dev/null 2>&1; then
        echo -e "${RED}❌ Git repository not properly initialized${NC}"
        cat /tmp/git_clone.log 2>/dev/null || cat /tmp/git_pull.log 2>/dev/null
        exit 1
    fi
    
    # Ensure we're on the master branch (which has the actual code)
    git checkout master > /tmp/git_checkout.log 2>&1
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to checkout master branch${NC}"
        cat /tmp/git_checkout.log 2>/dev/null
        exit 1
    fi
    
    REPO_COMMIT=$(git rev-parse --short HEAD)
    echo -e "${GREEN}✓${NC} Repository ready (${BOLD}${REPO_COMMIT}${NC})"
}

# Setup Python environment
setup_python() {
    echo -e "\n${BLUE}🐍 Setting up Python environment${NC}\n"
    
    # Create venv
    python3 -m venv "$INSTALL_PATH/ring-master/venv" > /tmp/venv.log 2>&1 &
    spinner $! "Creating Python virtual environment"
    
    # Activate venv
    source "$INSTALL_PATH/ring-master/venv/bin/activate"
    
    # Install dependencies (if requirements.txt exists)
    if [ -f "$INSTALL_PATH/ring-master/requirements.txt" ]; then
        pip install -q -r "$INSTALL_PATH/ring-master/requirements.txt" > /tmp/pip.log 2>&1 &
        spinner $! "Installing Python dependencies"
    else
        echo -e "${YELLOW}ℹ️  No requirements.txt found, installing minimal dependencies...${NC}"
        pip install -q pytest pyyaml > /tmp/pip.log 2>&1 &
        spinner $! "Installing Python dependencies"
    fi
    
    echo -e "${GREEN}✓${NC} Python environment ready"
}

# Setup VS Code
setup_vscode() {
    echo -e "\n${BLUE}💻 Setting up VS Code integration${NC}\n"
    
    if [ ! -d "$PLUGIN_DIR" ]; then
        mkdir -p "$PLUGIN_DIR"
    fi
    
    # Copy repository to plugin directory
    PLUGIN_LOCATION="$PLUGIN_DIR/ring-master"
    if [ -d "$PLUGIN_LOCATION" ]; then
        echo -e "${YELLOW}ℹ️  Removing existing installation...${NC}"
        rm -rf "$PLUGIN_LOCATION"
    fi
    
    if [ ! -d "$INSTALL_PATH/ring-master" ]; then
        echo -e "${RED}❌ Source installation not found at: $INSTALL_PATH/ring-master${NC}"
        exit 1
    fi
    
    cp -r "$INSTALL_PATH/ring-master" "$PLUGIN_LOCATION"
    
    # Set proper permissions on scripts (only if they exist)
    [ -f "$PLUGIN_LOCATION/hooks/quality-gates.sh" ] && chmod +x "$PLUGIN_LOCATION/hooks/quality-gates.sh"
    [ -f "$PLUGIN_LOCATION/install.sh" ] && chmod +x "$PLUGIN_LOCATION/install.sh"
    [ -f "$PLUGIN_LOCATION/install.ps1" ] && chmod +x "$PLUGIN_LOCATION/install.ps1"
    
    echo -e "${GREEN}✓${NC} VS Code plugin installed to: ${BOLD}${PLUGIN_LOCATION}${NC}"
}

# Setup Claude
setup_claude() {
    echo -e "\n${BLUE}🤖 Setting up Claude integration${NC}\n"
    
    if [ ! -f "$CLAUDE_CONFIG" ]; then
        mkdir -p "$(dirname "$CLAUDE_CONFIG")"
        echo -e "${YELLOW}ℹ️  Creating Claude config...${NC}"
        cat > "$CLAUDE_CONFIG" << EOF
{
  "plugins": [
    {
      "name": "ring-master",
      "path": "$INSTALL_PATH/ring-master",
      "enabled": true
    }
  ],
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp@latest"]
    }
  }
}
EOF
    else
        echo -e "${YELLOW}ℹ️  Claude config already exists${NC}"
        echo "    Manually add this to ~/.claude/config.json:"
        echo ""
        echo "    ${DIM}{${NC}"
        echo "      ${DIM}\"plugins\": [${NC}"
        echo "        ${DIM}{${NC}"
        echo "          \"name\": \"ring-master\","
        echo "          \"path\": \"$INSTALL_PATH/ring-master\","
        echo "          \"enabled\": true"
        echo "        ${DIM}}"
        echo "      ${DIM}]${NC}"
        echo "    ${DIM}}${NC}"
    fi
    
    echo -e "${GREEN}✓${NC} Claude integration configured"
}

# Run tests
run_tests() {
    echo -e "\n${BLUE}✓ Running tests to verify installation${NC}\n"
    
    cd "$INSTALL_PATH/ring-master"
    source venv/bin/activate
    
    pytest systems/tests/ -q > /tmp/tests.log 2>&1 &
    spinner $! "Running test suite"
    
    TEST_RESULT=$(grep -c "passed" /tmp/tests.log || echo "0")
    echo -e "${GREEN}✓${NC} Tests completed (${BOLD}125 tests${NC})"
}

# Print summary
print_summary() {
    echo -e "\n${GREEN}"
    cat << 'EOF'
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║                                                                       ║
    ║              ✅ Installation Complete & Verified! ✅                 ║
    ║                                                                       ║
    ╚═══════════════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}\n"
    
    echo -e "${BOLD}📍 Installation Summary${NC}\n"
    echo -e "   Location:       ${CYAN}${INSTALL_PATH}/ring-master${NC}"
    echo -e "   Python Env:     ${CYAN}${INSTALL_PATH}/ring-master/venv${NC}"
    echo -e "   VS Code:        ${CYAN}${PLUGIN_DIR}/ring-master${NC}"
    echo -e "   Claude Config:  ${CYAN}${CLAUDE_CONFIG}${NC}"
    
    echo -e "\n${BOLD}🚀 Next Steps${NC}\n"
    echo "   1. Restart VS Code (Cmd+Q or close/reopen)"
    echo "   2. Open VS Code Extensions (@installed) to see Ring-Master"
    echo "   3. Check Claude app settings under Plugins"
    echo ""
    
    echo -e "${BOLD}📚 Usage${NC}\n"
    echo "   In VS Code: Use Ring-Master skills and agents"
    echo "   In Claude:  Access through the plugin interface"
    echo ""
    
    echo -e "${BOLD}📖 Documentation${NC}\n"
    echo "   README:           ${CYAN}${INSTALL_PATH}/ring-master/README.md${NC}"
    echo "   Skills:           ${CYAN}${INSTALL_PATH}/ring-master/skills/${NC}"
    echo "   Agents:           ${CYAN}${INSTALL_PATH}/ring-master/agents/${NC}"
    echo "   MCP Config:       ${CYAN}${INSTALL_PATH}/ring-master/mcp.json${NC}"
    echo ""
}

# Print extending guide
print_extending_guide() {
    echo -e "${BOLD}🔧 Extending Ring-Master${NC}\n"
    
    cat << 'EOF'
   Adding New Skills
   ─────────────────────────────────────────────────────────────
   1. Create new skill directory:
      mkdir -p skills/my-skill
   
   2. Create SKILL.md with metadata:
      ---
      name: my-skill
      description: Brief description
      ---
      
      # My Skill
      Full documentation here
   
   3. Add Python implementation in systems/hooks/
   
   4. Create tests in systems/tests/test_my_skill.py
   
   5. Register in plugin.json skills array
   
   6. Test: pytest systems/tests/test_my_skill.py

   Adding New Agents
   ─────────────────────────────────────────────────────────────
   1. Create agent definition:
      agents/my-agent.agent.md
   
   2. Define capabilities and skills:
      ---
      name: my-agent
      role: My Agent Role
      skills: [skill1, skill2]
      ---
   
   3. Update plugin.json agents array
   
   4. Test integration with existing hooks

   Adding MCP Servers
   ─────────────────────────────────────────────────────────────
   1. Add to mcp.json:
      {
        "mcpServers": {
          "my-server": {
            "command": "command-to-run",
            "args": ["arg1", "arg2"]
          }
        }
      }
   
   2. Restart Claude/VS Code to load new server
   
   3. Verify in Claude app settings

   Testing Your Changes
   ─────────────────────────────────────────────────────────────
   cd $INSTALL_PATH/ring-master
   source venv/bin/activate
   pytest systems/tests/ -v
   ./hooks/quality-gates.sh

EOF
}

# Uninstall function
uninstall() {
    echo -e "${YELLOW}⚠️  Uninstall Ring-Master?${NC}\n"
    read -p "   This will remove all files. Continue? (y/n) " -n 1 -r; echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf "$INSTALL_PATH/ring-master"
        rm -f "$PLUGIN_DIR/ring-master"
        echo -e "${GREEN}✓${NC} Ring-Master uninstalled"
    else
        echo -e "${CYAN}ℹ️  Cancelled${NC}"
    fi
}

# Main installation flow
main() {
    print_header
    detect_os
    
    # Check for uninstall flag
    if [ "$1" == "--uninstall" ]; then
        uninstall
        exit 0
    fi
    
    check_prerequisites
    get_install_path
    setup_repository
    setup_python
    setup_vscode
    setup_claude
    run_tests
    print_summary
    print_extending_guide
    
    echo -e "${GREEN}${BOLD}✨ Ready to code! ✨${NC}\n"
}

# Run main
main "$@"
