# Run this script as Administrator in PowerShell to install prerequisites and project deps

function Ensure-Admin {
    $current = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($current)
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltinRole]::Administrator)) {
        Write-Error "Please run this script as Administrator. Open PowerShell as Administrator and re-run."
        exit 1
    }
}

Ensure-Admin

Write-Host "Starting environment setup..."

# Install Chocolatey if missing
if (-not (Get-Command choco -ErrorAction SilentlyContinue)) {
    Write-Host "Chocolatey not found. Installing Chocolatey..."
    Set-ExecutionPolicy Bypass -Scope Process -Force
    irm https://community.chocolatey.org/install.ps1 | iex
} else {
    Write-Host "Chocolatey found."
}

# Packages to ensure
$packages = @(
    @{name='nodejs-lts'; check='node'},
    @{name='openjdk11'; check='java'},
    @{name='maven'; check='mvn'},
    @{name='git'; check='git'}
)

foreach ($pkg in $packages) {
    if (-not (Get-Command $pkg.check -ErrorAction SilentlyContinue)) {
        Write-Host "Installing $($pkg.name) via choco..."
        choco install $($pkg.name) -y --no-progress
    } else {
        Write-Host "$($pkg.check) already available."
    }
}

# Refresh environment variables for this session
& cmd /c "refreshenv" | Out-Null

# Initialize npm and install Playwright in project root
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $projectRoot

if (-not (Test-Path package.json)) {
    Write-Host "Creating package.json..."
    npm init -y
}

Write-Host "Installing Playwright and dev dependencies..."
npm install -D @playwright/test playwright

Write-Host "Running Playwright install to fetch browsers (this may take a while)..."
npx playwright install --with-deps

Write-Host "Environment setup complete. Run 'powershell -NoProfile -ExecutionPolicy Bypass -File tools\check_env.ps1' to verify." 
