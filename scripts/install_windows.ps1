<#
.SYNOPSIS
    Registers or removes a Windows Scheduled Task that runs StillUp in the background at user logon.

.PARAMETER WithTray
    Launch StillUp with the optional system tray icon (`stillup start --tray`).

.PARAMETER Uninstall
    Remove the StillUp Scheduled Task if it exists.

.EXAMPLE
    .\scripts\install_windows.ps1
    .\scripts\install_windows.ps1 -WithTray
    .\scripts\install_windows.ps1 -Uninstall
#>
[CmdletBinding()]
param(
    [switch]$WithTray,
    [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$TaskName = "StillUpMonitor"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

if ($Uninstall) {
    $existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($existing) {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        Write-Host "Removed Scheduled Task '$TaskName'." -ForegroundColor Green
    } else {
        Write-Host "Scheduled Task '$TaskName' is not registered." -ForegroundColor Yellow
    }
    exit 0
}

$VenvPythonw = Join-Path $RepoRoot ".venv\Scripts\pythonw.exe"
$VenvPython  = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$PythonExe = if (Test-Path $VenvPythonw) { $VenvPythonw } elseif (Test-Path $VenvPython) { $VenvPython } else { (Get-Command python).Source }

$ArgsList = @("-m", "stillup.cli", "start", "--config", (Join-Path $RepoRoot "config.yaml"))
if ($WithTray) {
    $ArgsList += "--tray"
}
$Arguments = $ArgsList -join " "

$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument $Arguments -WorkingDirectory $RepoRoot
$Trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1) `
    -ExecutionTimeLimit (New-TimeSpan -Days 0)

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "StillUp background internet stability monitor" `
    -Force | Out-Null

Write-Host "Registered Scheduled Task '$TaskName' using $PythonExe." -ForegroundColor Green
Write-Host "To start it immediately, run: Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Cyan
