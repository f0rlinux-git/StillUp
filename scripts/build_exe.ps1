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
if (-not (Test-Path $ExePath)) {
    throw "Expected output not found: $ExePath"
}

$PackageDir = Join-Path $RepoRoot "dist\StillUp"
if (Test-Path $PackageDir) {
    Remove-Item -Recurse -Force $PackageDir
}
New-Item -ItemType Directory -Force -Path $PackageDir | Out-Null
Copy-Item -Force $ExePath (Join-Path $PackageDir "StillUp.exe")
Copy-Item -Force (Join-Path $RepoRoot "config.yaml") (Join-Path $PackageDir "config.yaml")

$ZipPath = Join-Path $RepoRoot "dist\StillUp-Windows.zip"
if (Test-Path $ZipPath) {
    Remove-Item -Force $ZipPath
}
Compress-Archive -Path $PackageDir -DestinationPath $ZipPath -Force

$RarExe = "C:\Program Files\WinRAR\Rar.exe"
$RarPath = Join-Path $RepoRoot "dist\StillUp-Windows.rar"
if (Test-Path $RarExe) {
    if (Test-Path $RarPath) {
        Remove-Item -Force $RarPath
    }
    Push-Location (Join-Path $RepoRoot "dist")
    try {
        & $RarExe a -r -y "StillUp-Windows.rar" "StillUp"
        if ($LASTEXITCODE -ne 0) {
            throw "WinRAR archiving failed."
        }
    } finally {
        Pop-Location
    }
}

Write-Host "Build succeeded: $PackageDir" -ForegroundColor Green
Write-Host "ZIP archive    : $ZipPath" -ForegroundColor Green
if (Test-Path $RarPath) {
    Write-Host "RAR archive    : $RarPath" -ForegroundColor Green
}
