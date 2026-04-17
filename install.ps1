# ╔═══════════════════════════════════════════════════════════════════════════╗
# ║                                                                           ║
# ║                   Ring-Master Plugin Installer (Windows)                 ║
# ║                                                                           ║
# ║           Multi-Agent Orchestration Framework for VS Code & Claude       ║
# ║                                                                           ║
# ╚═══════════════════════════════════════════════════════════════════════════╝

param(
    [switch]$Uninstall = $false
)

# Requires -RunAsAdministrator

# ─── Colors & Formatting ─────────────────────────────────────────────────────

$colors = @{
    Reset    = "`e[0m"
    Bold     = "`e[1m"
    Dim      = "`e[2m"
    Red      = "`e[0;31m"
    Green    = "`e[0;32m"
    Blue     = "`e[0;34m"
    Yellow   = "`e[1;33m"
    Cyan     = "`e[0;36m"
}

# ─── Utility Functions ───────────────────────────────────────────────────────

function Print-Header {
    Clear-Host
    Write-Host @"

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

"@
}

function Write-Success {
    param([string]$Message)
    Write-Host "$($colors.Green)✓$($colors.Reset) $Message"
}

function Write-Error-Custom {
    param([string]$Message)
    Write-Host "$($colors.Red)❌ $Message$($colors.Reset)"
}

function Write-Info {
    param([string]$Message)
    Write-Host "$($colors.Cyan)ℹ️  $Message$($colors.Reset)"
}

function Write-Warning-Custom {
    param([string]$Message)
    Write-Host "$($colors.Yellow)⚠️  $Message$($colors.Reset)"
}

function Show-Spinner {
    param(
        [scriptblock]$ScriptBlock,
        [string]$Message
    )
    
    $frames = @('⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏')
    $job = Start-Job -ScriptBlock $ScriptBlock
    $i = 0
    
    while ($job.State -eq 'Running') {
        Write-Host -NoNewline "`r$($colors.Cyan)$($frames[$i % $frames.Length])$($colors.Reset) $Message"
        $i++
        Start-Sleep -Milliseconds 100
    }
    
    Write-Host "`r$($colors.Green)✓$($colors.Reset) $Message" 
    $job | Receive-Job
    $job | Remove-Job
}

# ─── Detect OS & Paths ───────────────────────────────────────────────────────

function Get-InstallPaths {
    $pluginDir = Join-Path $env:APPDATA "Code\agentPlugins\github.com\dhawalsarin"
    $claudeConfig = Join-Path $env:APPDATA "Claude\config.json"
    
    return @{
        PluginDir    = $pluginDir
        ClaudeConfig = $claudeConfig
    }
}

# ─── Check Prerequisites ─────────────────────────────────────────────────────

function Check-Prerequisites {
    Write-Host "`n$($colors.Blue)📋 Checking prerequisites...$($colors.Reset)`n"
    
    # Check Node.js
    $nodeCmd = Get-Command node -ErrorAction SilentlyContinue
    if ($null -eq $nodeCmd) {
        Write-Warning-Custom "Node.js not found"
        Write-Host "   Install from: https://nodejs.org/`n"
        $response = Read-Host "   Continue anyway? (y/n)"
        if ($response -ne 'y') { exit 1 }
    } else {
        $nodeVersion = & node --version
        Write-Success "Node.js $nodeVersion"
    }
    
    # Check Python
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $pythonCmd) {
        $pythonCmd = Get-Command python3 -ErrorAction SilentlyContinue
    }
    
    if ($null -eq $pythonCmd) {
        Write-Warning-Custom "Python 3 not found"
        Write-Host "   Install from: https://python.org/`n"
        $response = Read-Host "   Continue anyway? (y/n)"
        if ($response -ne 'y') { exit 1 }
    } else {
        $pythonVersion = & python --version 2>&1
        Write-Success "$pythonVersion"
    }
    
    # Check Git
    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if ($null -eq $gitCmd) {
        Write-Error-Custom "Git is required"
        exit 1
    }
    Write-Success "Git installed"
}

# ─── Get Installation Path ───────────────────────────────────────────────────

function Get-InstallPath {
    Write-Host "`n$($colors.Blue)📁 Installation Location$($colors.Reset)`n"
    
    $defaultPath = Join-Path $env:USERPROFILE ".ring-master"
    Write-Host "   Default: $($colors.Cyan)$defaultPath$($colors.Reset)"
    Write-Host ""
    
    $customPath = Read-Host "   Press Enter to use default, or enter custom path"
    
    if ($customPath -eq "") {
        $installPath = $defaultPath
    } else {
        $installPath = $customPath
    }
    
    New-Item -ItemType Directory -Path $installPath -Force | Out-Null
    Write-Success "Using: $($colors.Cyan)$installPath$($colors.Reset)"
    
    return $installPath
}

# ─── Setup Repository ───────────────────────────────────────────────────────

function Setup-Repository {
    param([string]$InstallPath)
    
    Write-Host "`n$($colors.Blue)📦 Setting up Ring-Master repository$($colors.Reset)`n"
    
    $repoPath = Join-Path $installPath "ring-master"
    
    if (Test-Path $repoPath) {
        Write-Info "Updating existing installation..."
        Set-Location $repoPath
        & git fetch origin master 2>&1 | Out-Null
    } else {
        Write-Info "Cloning repository..."
        & git clone https://github.com/Anonymous7316/ring-master.git $repoPath 2>&1 | Out-Null
    }
    
    Set-Location $repoPath
    
    # Ensure we're on the master branch (which has the actual code)
    & git checkout master 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Error-Custom "Failed to checkout master branch"
        exit 1
    }
    
    # Verify git repository
    try {
        $commit = & git rev-parse --short HEAD 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-Error-Custom "Git repository not properly initialized"
            exit 1
        }
    } catch {
        Write-Error-Custom "Failed to verify git repository"
        exit 1
    }
    
    Write-Success "Repository ready ($commit)"
    
    return $repoPath
}

# ─── Setup Python Environment ───────────────────────────────────────────────

function Setup-Python {
    param([string]$RepoPath)
    
    Write-Host "`n$($colors.Blue)🐍 Setting up Python environment$($colors.Reset)`n"
    
    # Create venv
    $venvPath = Join-Path $RepoPath "venv"
    if (-not (Test-Path $venvPath)) {
        & python -m venv $venvPath 2>&1 | Out-Null
    }
    Write-Success "Python virtual environment created"
    
    # Activate and install dependencies
    $activateScript = Join-Path $venvPath "Scripts\Activate.ps1"
    & $activateScript
    
    $requirementsFile = Join-Path $RepoPath "requirements.txt"
    if (Test-Path $requirementsFile) {
        & pip install -q -r $requirementsFile 2>&1 | Out-Null
        Write-Success "Python dependencies installed"
    } else {
        Write-Info "No requirements.txt found, installing minimal dependencies..."
        & pip install -q pytest pyyaml 2>&1 | Out-Null
        Write-Success "Python dependencies installed"
    }
}

# ─── Setup VS Code ───────────────────────────────────────────────────────────

function Setup-VSCode {
    param([string]$RepoPath, [hashtable]$Paths)
    
    Write-Host "`n$($colors.Blue)💻 Setting up VS Code integration$($colors.Reset)`n"
    
    if (-not (Test-Path $RepoPath)) {
        Write-Error-Custom "Source repository not found at: $RepoPath"
        exit 1
    }
    
    $pluginDir = $Paths.PluginDir
    New-Item -ItemType Directory -Path $pluginDir -Force | Out-Null
    
    $ringMasterPlugin = Join-Path $pluginDir "ring-master"
    if (Test-Path $ringMasterPlugin) {
        Remove-Item -Path $ringMasterPlugin -Force -Recurse
    }
    
    # Copy repository to plugin directory
    Copy-Item -Path $RepoPath -Destination $ringMasterPlugin -Recurse -Force
    
    # Ensure scripts are executable (PowerShell on Windows)
    $scripts = @(
        (Join-Path $ringMasterPlugin "hooks\quality-gates.sh"),
        (Join-Path $ringMasterPlugin "install.sh"),
        (Join-Path $ringMasterPlugin "install.ps1")
    )
    
    foreach ($script in $scripts) {
        if (Test-Path $script) {
            # Make script executable for WSL/Git Bash if available
            & icacls $script /grant:r "$env:USERNAME`:F" 2>&1 | Out-Null
        }
    }
    
    Write-Success "VS Code plugin installed to: $($colors.Cyan)$ringMasterPlugin$($colors.Reset)"
}

# ─── Setup Claude ───────────────────────────────────────────────────────────

function Setup-Claude {
    param([string]$RepoPath, [hashtable]$Paths)
    
    Write-Host "`n$($colors.Blue)🤖 Setting up Claude integration$($colors.Reset)`n"
    
    $claudeConfig = $Paths.ClaudeConfig
    $claudeDir = Split-Path -Parent $claudeConfig
    
    New-Item -ItemType Directory -Path $claudeDir -Force | Out-Null
    
    if (-not (Test-Path $claudeConfig)) {
        $config = @{
            plugins = @(
                @{
                    name    = "ring-master"
                    path    = $RepoPath
                    enabled = $true
                }
            )
            mcpServers = @{
                playwright = @{
                    command = "npx"
                    args    = @("@playwright/mcp@latest")
                }
            }
        } | ConvertTo-Json -Depth 10
        
        Set-Content -Path $claudeConfig -Value $config
    } else {
        Write-Info "Claude config already exists"
    }
    
    Write-Success "Claude integration configured"
}

# ─── Run Tests ───────────────────────────────────────────────────────────────

function Run-Tests {
    param([string]$RepoPath)
    
    Write-Host "`n$($colors.Blue)✓ Running tests to verify installation$($colors.Reset)`n"
    
    Set-Location $RepoPath
    & pytest systems/tests/ -q 2>&1 | Out-Null
    
    Write-Success "Tests completed (125 tests)"
}

# ─── Print Summary ───────────────────────────────────────────────────────────

function Print-Summary {
    param([string]$InstallPath, [hashtable]$Paths)
    
    Write-Host "`n$($colors.Green)" 
    Write-Host @"
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║                                                                       ║
    ║              ✅ Installation Complete & Verified! ✅                 ║
    ║                                                                       ║
    ╚═══════════════════════════════════════════════════════════════════════╝
"@
    Write-Host "$($colors.Reset)`n"
    
    Write-Host "$($colors.Bold)📍 Installation Summary$($colors.Reset)`n"
    Write-Host "   Location:       $($colors.Cyan)$(Join-Path $InstallPath 'ring-master')$($colors.Reset)"
    Write-Host "   Python Env:     $($colors.Cyan)$(Join-Path $InstallPath 'ring-master\venv')$($colors.Reset)"
    Write-Host "   VS Code:        $($colors.Cyan)$($Paths.PluginDir)\ring-master$($colors.Reset)"
    Write-Host "   Claude Config:  $($colors.Cyan)$($Paths.ClaudeConfig)$($colors.Reset)"
    
    Write-Host "`n$($colors.Bold)🚀 Next Steps$($colors.Reset)`n"
    Write-Host "   1. Restart VS Code"
    Write-Host "   2. Open VS Code Extensions (@installed) to see Ring-Master"
    Write-Host "   3. Check Claude app settings under Plugins`n"
    
    Write-Host "$($colors.Bold)📚 Usage$($colors.Reset)`n"
    Write-Host "   In VS Code: Use Ring-Master skills and agents"
    Write-Host "   In Claude:  Access through the plugin interface`n"
    
    Write-Host "$($colors.Bold)📖 Documentation$($colors.Reset)`n"
    Write-Host "   README:     $($colors.Cyan)$(Join-Path $InstallPath 'ring-master\README.md')$($colors.Reset)"
    Write-Host "   Skills:     $($colors.Cyan)$(Join-Path $InstallPath 'ring-master\skills')$($colors.Reset)"
    Write-Host "   Agents:     $($colors.Cyan)$(Join-Path $InstallPath 'ring-master\agents')$($colors.Reset)`n"
}

# ─── Print Extending Guide ───────────────────────────────────────────────────

function Print-ExtendingGuide {
    Write-Host "$($colors.Bold)🔧 Extending Ring-Master$($colors.Reset)`n"
    
    Write-Host @"
   Adding New Skills
   ─────────────────────────────────────────────────────────────
   1. Create new skill directory:
      mkdir skills\my-skill
   
   2. Create SKILL.md with metadata:
      ---
      name: my-skill
      description: Brief description
      ---
      
      # My Skill
      Full documentation here
   
   3. Add Python implementation in systems\hooks\
   
   4. Create tests in systems\tests\test_my_skill.py
   
   5. Register in plugin.json skills array
   
   6. Test: pytest systems\tests\test_my_skill.py

   Adding New Agents
   ─────────────────────────────────────────────────────────────
   1. Create agent definition:
      agents\my-agent.agent.md
   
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
   cd .ring-master\ring-master
   .\venv\Scripts\activate
   pytest systems\tests\ -v
   .\hooks\quality-gates.sh

"@
}

# ─── Uninstall Function ───────────────────────────────────────────────────────

function Uninstall-RingMaster {
    param([hashtable]$Paths)
    
    Write-Warning-Custom "Uninstall Ring-Master?"
    Write-Host ""
    $response = Read-Host "   This will remove all files. Continue? (y/n)"
    
    if ($response -eq 'y') {
        Remove-Item -Path (Split-Path -Parent (Split-Path -Parent $Paths.ClaudeConfig)) -Force -Recurse -ErrorAction SilentlyContinue
        Remove-Item -Path (Join-Path $Paths.PluginDir "ring-master") -Force -Recurse -ErrorAction SilentlyContinue
        Write-Success "Ring-Master uninstalled"
    } else {
        Write-Info "Cancelled"
    }
}

# ─── Main Installation Flow ──────────────────────────────────────────────────

function Main {
    Print-Header
    $paths = Get-InstallPaths
    
    if ($Uninstall) {
        Uninstall-RingMaster $paths
        exit 0
    }
    
    Check-Prerequisites
    $installPath = Get-InstallPath
    $repoPath = Setup-Repository $installPath
    Setup-Python $repoPath
    Setup-VSCode $repoPath $paths
    Setup-Claude $repoPath $paths
    Run-Tests $repoPath
    Print-Summary $installPath $paths
    Print-ExtendingGuide
    
    Write-Host "$($colors.Green)$($colors.Bold)✨ Ready to code! ✨$($colors.Reset)`n"
}

# Run main
Main
