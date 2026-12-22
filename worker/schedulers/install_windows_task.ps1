<#
.SYNOPSIS
Registers an idempotent Windows Task Scheduler job (`ValorantVodCoachWorker`)
that executes `worker\poll_queue.py` every 6 hours under the current user account.

.EXAMPLE
.\worker\schedulers\install_windows_task.ps1
#>
param(
    [string]$TaskName = "ValorantVodCoachWorker",
    [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$LogDir = Join-Path $RepoRoot "logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if ($Uninstall) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "[OK] Removed Windows Scheduled Task '$TaskName'."
    exit 0
}

$VenvPy = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$PyExe = if (Test-Path $VenvPy) { $VenvPy } else { (Get-Command python).Source }
$WorkerScript = Join-Path $RepoRoot "worker\poll_queue.py"
$LogFile = Join-Path $LogDir "worker_windows.log"

$WrapperCmd = "`"$PyExe`" -X utf8 -u `"$WorkerScript`" >> `"$LogFile`" 2>&1"
$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$WrapperCmd`"" -WorkingDirectory $RepoRoot

# Repeat every 6 hours indefinitely starting 2 minutes from registration
$StartTime = (Get-Date).AddMinutes(2)
$Trigger = New-ScheduledTaskTrigger -Once -At $StartTime -RepetitionInterval (New-TimeSpan -Hours 6) -RepetitionDuration (New-TimeSpan -Days 3650)
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Description "6-hour Valorant AI VOD Coach local Antigravity worker for valorantvod.duvera.app" -Force | Out-Null

Write-Host "[OK] Registered 6-hour Windows Scheduled Task '$TaskName'."
Write-Host "     Working Dir: $RepoRoot"
Write-Host "     Python Exe:  $PyExe"
Write-Host "     Log Output:  $LogFile"
Write-Host "     Manual Test: Start-ScheduledTask -TaskName '$TaskName'"
