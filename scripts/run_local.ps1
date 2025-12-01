# Run the local app using the project's virtual environment
# Usage: From project root in PowerShell:
#   .\scripts\run_local.ps1

$venv = Join-Path $PSScriptRoot '..\.venv\Scripts\python.exe'
if (-not (Test-Path $venv)) {
    Write-Error "Virtualenv python not found at $venv`nPlease create a venv (python -m venv .venv) and install dependencies (pip install -r web_app/requirements.txt)"
    exit 1
}

Write-Host "Using python: $venv"
# Ensure FLASK_APP is set so flask CLI works
$env:FLASK_APP = 'web_app.app'
$env:FLASK_ENV = 'development'

# Run flask through the venv python to avoid global python picking up missing packages
& $venv -m flask run --host 127.0.0.1 --port 5000
