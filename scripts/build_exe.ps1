<#
.SYNOPSIS
    Build standalone dist\StillUp.exe using PyInstaller.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

$Python = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = "python"
}

Write-Host "Checking PyInstaller installation..." -ForegroundColor Cyan
$prevPref = $ErrorActionPreference
$ErrorActionPreference = "Continue"
& $Python -m PyInstaller --version *> $null
$hasPyInstaller = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = $prevPref
if (-not $hasPyInstaller) {
    Write-Host "Installing PyInstaller..." -ForegroundColor Yellow
    & $Python -m pip install "pyinstaller>=6.0"
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to install PyInstaller."
    }
}

Write-Host "Building StillUp.exe from scripts\stillup.spec..." -ForegroundColor Cyan
& $Python -m PyInstaller --noconfirm --clean (Join-Path $RepoRoot "scripts\stillup.spec")
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller build failed."
}

$ExePath = Join-Path $RepoRoot "dist\StillUp.exe"
if (Test-Path $ExePath) {
    Write-Host "Build succeeded: $ExePath" -ForegroundColor Green
} else {
    throw "Expected output not found: $ExePath"
}
