<#
.SYNOPSIS
  Verdicts of the slide show test that were wrong once, each kept as a small deck: dev\show-cases\<case> holds
  the pages, a job file (job.json) and what the build has to report (expect.json). Every case is built with
  scripts\html2ppt.ps1 and run as a real, hidden slide show, and its report is compared with expect.json.
  Needs PowerPoint and the Edge WebView2 runtime, so it is not part of GitHub Actions. About six minutes for all
  cases. Run it after a change to scripts\lib\show_test.ps1, to the show part of scripts\html2ppt.ps1, to the
  blocks the build adds to a page for the modern engine (assets\harness-head-wv.txt, assets\harness-tail-wv.txt)
  or to the host code (scripts\vba).
  Changes nothing in the repository: the decks are built in the work folder of the skill.
  expect.json:  exit       exit code of html2ppt.ps1
                live       slides the report must call LIVE
                notLive    slides the report must call NOT LIVE
                says       texts the report must contain
                neverSays  texts the report must not contain
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File dev\check-show.ps1
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File dev\check-show.ps1 -Case slide-shift
#>
param(
  [string]$Case = '',        # one case (the name of a folder under dev\show-cases); default: all of them
  [switch]$Anyway,           # run although a PowerPoint window is open on this desktop
  [int]$QueueWaitSec = -1    # passed on to html2ppt.ps1: how long to wait for the hidden PowerPoint
)
# Plain ASCII on purpose: Windows PowerShell 5.1 reads a script without a byte order mark in the old code page.
# Exit codes: 0 every case reports what it should; 1 a case does not; 3 nothing could be run here; 75 see below.
$ErrorActionPreference = 'Stop'
$skill = Split-Path -Parent $PSScriptRoot
. (Join-Path $skill 'scripts\lib\common.ps1')
if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }   # PowerShell 7 (pwsh): lib\common.ps1 has said what to run instead
Initialize-Console
$script:Fails = 0
$script:Count = 0
function Check([string]$Name, $Ok, [string]$Detail = '') {
  $script:Count++
  if ($Ok) { Say "  ok    $Name" } else { $script:Fails++; Say "  FAIL  $Name   $Detail" }
}
$casesDir = Join-Path $PSScriptRoot 'show-cases'
$cases = @(Get-ChildItem -LiteralPath $casesDir -Directory | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'job.json') } | Sort-Object Name)
if ($Case) { $cases = @($cases | Where-Object { $_.Name -eq $Case }) }
if ($cases.Count -eq 0) { Say "No case named '$Case' under $casesDir."; exit 3 }
if (-not (Find-PowerPointExe)) { Say 'PowerPoint (the Windows desktop app) was not found: the cases need a real slide show.'; exit 3 }
# A slide show of the hidden PowerPoint next to a PowerPoint the user is working in: the two share the graphics
# card, the test counts frames, and nobody wants a test beside a deck that is being presented.
$open = @(Get-Process -Name POWERPNT -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne [IntPtr]::Zero })
if ($open.Count -gt 0 -and -not $Anyway) {
  Say 'BUSY: a PowerPoint window is open on this desktop. Nothing was started. Close it and run the same command again, or add -Anyway.'
  exit 75
}
$work = New-WorkDir 'check-show'
Say "Slide show cases: $($cases.Count)   (reports: $work)"
foreach ($c in $cases) {
  $name = $c.Name
  $expect = Read-JsonFile (Join-Path $c.FullName 'expect.json')
  Say ''
  Say "${name}: $([string]$expect.what)"
  $log = Join-Path $work "$name.txt"
  $argList = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"' + (Join-Path $skill 'scripts\html2ppt.ps1') + '"'), '-Job', ('"' + (Join-Path $c.FullName 'job.json') + '"'), '-Out', ('"' + (Join-Path $work "$name.pptm") + '"'))
  if ($QueueWaitSec -ge 0) { $argList += @('-QueueWaitSec', [string]$QueueWaitSec) }
  $p = Start-Process -FilePath (Join-Path $PSHOME 'powershell.exe') -ArgumentList $argList -WindowStyle Hidden -PassThru -Wait -RedirectStandardOutput $log
  $lines = @(); try { $lines = @(Get-Content -LiteralPath $log -Encoding UTF8) } catch {}
  $text = $lines -join "`n"
  if ($p.ExitCode -eq 75) { Check "$name was run" $false 'another ppt-html command was using the hidden PowerPoint (BUSY): run this check again'; continue }
  Check "$name ends with exit code $([int]$expect.exit)" ($p.ExitCode -eq [int]$expect.exit) "exit code $($p.ExitCode); report: $log"
  foreach ($n in @($expect.live | Where-Object { $_ -ne $null })) {
    $line = @($lines | Where-Object { $_ -match ('^\s+slide ' + [int]$n + ': ') }) | Select-Object -First 1
    Check "$name slide $n is LIVE" ([string]$line -match ('^\s+slide ' + [int]$n + ': LIVE\b')) ([string]$line).Trim()
  }
  foreach ($n in @($expect.notLive | Where-Object { $_ -ne $null })) {
    $line = @($lines | Where-Object { $_ -match ('^\s+slide ' + [int]$n + ': ') }) | Select-Object -First 1
    Check "$name slide $n is NOT LIVE" ([string]$line -match ('^\s+slide ' + [int]$n + ': NOT LIVE\b')) ([string]$line).Trim()
  }
  foreach ($s in @($expect.says | Where-Object { $_ })) { Check "$name says: $s" ($text.IndexOf([string]$s, [StringComparison]::Ordinal) -ge 0) "not in the report: $log" }
  foreach ($s in @($expect.neverSays | Where-Object { $_ })) { Check "$name does not say: $s" ($text.IndexOf([string]$s, [StringComparison]::Ordinal) -lt 0) "in the report: $log" }
}
Say ''
Say "$($script:Count) checks, $($script:Fails) failed"
if ($script:Fails -gt 0) { exit 1 }
exit 0
