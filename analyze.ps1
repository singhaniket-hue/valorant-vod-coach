<#
.SYNOPSIS
Reusable End-to-End Valorant VOD Coaching CLI for Windows PowerShell.

.EXAMPLE
.\analyze.ps1 -Url "https://www.youtube.com/watch?v=..." -Rank "Gold" -Agent "claude"
.\analyze.ps1 -Url "https://drive.google.com/file/d/..." -Rank "Diamond" -Agent "codex"
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$Url,
    [string]$Rank = "Gold",
    [ValidateSet("claude", "codex", "extract-only")]
    [string]$Agent = "claude",
    [string]$MatchId = ("match_" + (Get-Date -Format "yyyyMMdd_HHmmss")),
    [double]$StartSec = -1,
    [double]$DurationSec = -1
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

$Py = if (Test-Path ".venv\Scripts\python.exe") { ".\.venv\Scripts\python.exe" } else { "python" }
$VodPath = "work\$MatchId\source_vod.mp4"
$MetaPath = "work\$MatchId\source_vod_meta.json"
$TimelinePath = "work\$MatchId\match_timeline.json"
$OutDir = "output\$MatchId"

$IngestArgs = @("tools\ingest_vod.py", "--url", $Url, "--output", $VodPath, "--meta-out", $MetaPath)
if ($StartSec -ge 0) { $IngestArgs += @("--start-sec", "$StartSec") }
if ($DurationSec -gt 0) { $IngestArgs += @("--duration-sec", "$DurationSec") }

Write-Host "[1/4] Ingesting VOD -> $VodPath"
& $Py @IngestArgs
if ($LASTEXITCODE -ne 0) { throw "ingest_vod.py failed" }

Write-Host "[2/4] Segmenting rounds & combat events -> $TimelinePath"
& $Py tools\segment_rounds.py --video $VodPath --match-id $MatchId --source-url $Url --output $TimelinePath
if ($LASTEXITCODE -ne 0) { throw "segment_rounds.py failed" }

Write-Host "[3/4] Extracting multimodal evidence packs..."
& $Py tools\extract_evidence.py --timeline $TimelinePath
if ($LASTEXITCODE -ne 0) { throw "extract_evidence.py failed" }

if ($Agent -eq "extract-only") {
    Write-Host "[DONE] Evidence packs ready in work\$MatchId\."
    exit 0
}

$CoachPrompt = "Analyze the extracted Valorant VOD in work/$MatchId/ (player stated rank: $Rank, source: $Url). Strictly follow agent/ANALYZE_VOD_PLAYBOOK.md and agent/QUALITY_BAR.md. Visually inspect every round's buy_phase.jpg, minimap_strip.jpg, and event filmstrips, write $OutDir/report.json conforming to schemas/report_schema.json, render telestrator PNGs via tools/annotate_frame.py --report $OutDir/report.json --video $VodPath, compile $OutDir/report.html via tools/build_html_report.py --report $OutDir/report.json --output-dir $OutDir, and verify with tools/verify_pipeline.py --report-dir $OutDir."

Write-Host "[4/4] Running AI VOD Coach ($Agent) -> $OutDir\report.html"
if ($Agent -eq "claude") {
    & claude -p $CoachPrompt --permission-mode dontAsk --allowedTools "Read,Write,Edit,Bash,Glob,Grep"
} elseif ($Agent -eq "codex") {
    & codex exec -s danger-full-access -a never --skip-git-repo-check $CoachPrompt
}

& $Py tools\verify_pipeline.py --report-dir $OutDir
if ($LASTEXITCODE -ne 0) { throw "verify_pipeline.py failed" }
Write-Host "[SUCCESS] Offline coaching dashboard ready: $OutDir\report.html"
