# One-time local setup (Windows PowerShell). Safe to re-run.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

if (-not (Test-Path .venv)) { python -m venv .venv }
$py = ".\.venv\Scripts\python.exe"

& $py -m pip install --upgrade pip
& $py -m pip install -e ".[dev]"
try { & $py -m pip install -e .\ml-engine } catch { Write-Host "ml-engine install skipped (optional)" }

if (-not (Test-Path .env)) { Copy-Item .env.example .env }
New-Item -ItemType Directory -Force -Path var\data, var\models | Out-Null

if (Get-Command npm -ErrorAction SilentlyContinue) {
    npm --prefix frontend ci
} else {
    Write-Host "npm not found: install Node.js 20+ to run the frontend"
}

& $py scripts\check_env.py
Write-Host "Done. Next: $py scripts\seed_dev.py"
