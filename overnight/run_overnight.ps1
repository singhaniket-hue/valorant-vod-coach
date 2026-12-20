<#
.SYNOPSIS
Autonomous Overnight Outer-Loop Runner for Windows PowerShell.
Spawns a FRESH Claude Code or OpenAI Codex CLI session per phase with hard verification gates.

.EXAMPLE
.\overnight\run_overnight.ps1 -Agent claude
.\overnight\run_overnight.ps1 -Agent codex
#>
param(
    [ValidateSet("claude", "codex")]
    [string]$Agent = "claude",
    [int]$MaxRetries = 3
)

$ErrorActionPreference = "Continue"
$RootDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RootDir
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

function Get-PythonExe {
    $venvPy = Join-Path $RootDir ".venv\Scripts\python.exe"
    if (Test-Path $venvPy) { return $venvPy }
    return "python"
}

function Update-State($Phase, $Status, $Attempt, $Err) {
    $statePath = Join-Path $RootDir "overnight\STATE.json"
    $s = Get-Content $statePath -Raw | ConvertFrom-Json
    $s.current_phase = $Phase
    $s.phases.$Phase.status = $Status
    $s.phases.$Phase.attempts = $Attempt
    $s.phases.$Phase.last_error = if ($Err) { $Err } else { $null }
    $allDone = $true
    foreach ($p in $s.phases.PSObject.Properties) {
        if ($p.Value.status -ne "completed") { $allDone = $false }
    }
    $s.status = if ($allDone) { "completed" } elseif ($Status -eq "failed") { "failed" } else { "running" }
    $s | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $statePath
}

$queue = Get-Content "overnight\TASK_QUEUE.json" -Raw | ConvertFrom-Json

Write-Host "============================================================"
Write-Host " Valorant AI VOD Coach - Overnight Autonomous Runner (Win)"
Write-Host " Agent: $Agent | Workspace: $RootDir"
Write-Host "============================================================"

foreach ($phaseObj in $queue.phases) {
    $phase = $phaseObj.id
    $state = Get-Content "overnight\STATE.json" -Raw | ConvertFrom-Json
    if ($state.phases.$phase.status -eq "completed") {
        Write-Host "[SKIP] $phase already completed."
        continue
    }

    $basePrompt = @"
You are executing phase $($phaseObj.id) ($($phaseObj.title)) of the Valorant AI VOD Coach overnight build.
Read AGENTS.md, ARCHITECTURE.md, and overnight/STATE.json first.
Do NOT ask any questions. Work autonomously until this phase passes verification.

GOAL: $($phaseObj.goal)
INSTRUCTIONS: $($phaseObj.prompt_instructions)
VERIFICATION GATE (must exit 0): $($phaseObj.verify_cmd)

When finished, append a short entry to overnight/PROGRESS.md.
"@

    $passed = $false
    $lastErr = ""

    for ($attempt = 1; $attempt -le $MaxRetries; $attempt++) {
        Write-Host ""
        Write-Host ">>> [$phase] Attempt $attempt/$MaxRetries ($(Get-Date -Format 'HH:mm:ss'))"
        Update-State $phase "in_progress" $attempt $lastErr
        $logFile = "logs\${phase}_attempt_${attempt}.log"

        $promptThisTry = $basePrompt
        if ($lastErr) {
            $promptThisTry += "`n`nPREVIOUS ATTEMPT FAILED VERIFICATION WITH:`n$lastErr`nDiagnose the root cause, fix it cleanly, and re-run the verification gate."
        }

        if ($Agent -eq "claude") {
            & claude -p $promptThisTry --permission-mode dontAsk --allowedTools "Read,Write,Edit,Bash,Glob,Grep" --max-turns 80 *> $logFile
        } elseif ($Agent -eq "codex") {
            & codex exec -s danger-full-access -a never --skip-git-repo-check $promptThisTry *> $logFile
        }

        $pyExe = Get-PythonExe
        Write-Host ">>> Running hard gate: $pyExe tools/verify_phase.py --phase $phase"
        $verifyOut = & $pyExe tools\verify_phase.py --phase $phase 2>&1 | Out-String
        $verifyRc = $LASTEXITCODE
        Add-Content -Path $logFile -Value $verifyOut
        Write-Host $verifyOut

        if ($verifyRc -eq 0) {
            Write-Host "[OK] $phase PASSED on attempt $attempt."
            Update-State $phase "completed" $attempt ""
            $passed = $true
            break
        } else {
            Write-Host "[RETRY] $phase failed verification on attempt $attempt."
            $lastErr = $verifyOut
            Start-Sleep -Seconds 3
        }
    }

    if (-not $passed) {
        Write-Host "[STOP] $phase failed after $MaxRetries attempts. Check logs\${phase}_attempt_*.log"
        Update-State $phase "failed" $MaxRetries $lastErr
        exit 1
    }
}

Write-Host "============================================================"
Write-Host " ALL PHASES COMPLETED! Check MORNING_REPORT.md and"
Write-Host " output\leoplayz_test\report.html"
Write-Host "============================================================"
