param(
  [Parameter(Position = 0)][ValidateSet('status', 'start', 'stop')][string]$Action = 'status',
  [switch]$Force     # stop / start even though another ppt-html command is using the hidden PowerPoint right now (that command will fail)
)
# Maintenance: the hidden PowerPoint instance this skill works with.
#   hd.ps1 status   is it running? is a command using it (does one have the turn)?
#   hd.ps1 stop     end it (use after a run that was interrupted). When another command is using it, it is NOT ended
#                   (exit code 75) unless -Force is given.
#   hd.ps1 start    start it (the main scripts do this themselves)
# Exit codes: 0 done; 75 another ppt-html command has the turn, nothing was done.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'lib\common.ps1')
if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }   # PowerShell 7 (pwsh): lib\common.ps1 has said what to run instead
Initialize-Console
$code = 0
switch ($Action) {
  'start' {
    $q = Enter-HdQueue 0 'hd.ps1 start'
    if (-not $q.Got -and -not $Force) { Say "hidden PowerPoint: in use by $(Get-HdQueueHolder). Nothing was started."; $code = 75; break }
    try { Say ("hidden PowerPoint: " + (Start-Hd)) } finally { Exit-HdQueue }
  }
  'stop' {
    $q = Enter-HdQueue 0 'hd.ps1 stop'
    if (-not $q.Got -and -not $Force) {
      Say "hidden PowerPoint: in use by $(Get-HdQueueHolder). It was NOT ended. Wait until that command has finished, or give -Force to end it anyway (that command then fails)."
      $code = 75; break
    }
    try { Say ("hidden PowerPoint: " + (Stop-Hd) + $(if (-not $q.Got) { ' (-Force: a command was using it)' } else { '' })) } finally { Exit-HdQueue }
  }
  default {
    $who = Get-HdQueueHolder
    $p = Get-HdPid
    if (-not $p) { Say 'hidden PowerPoint: not running' }
    else {
      try {
        $app = Get-HdApp
        $names = @(); for ($i = 1; $i -le $app.Presentations.Count; $i++) { $names += $app.Presentations.Item($i).Name }
        Say "hidden PowerPoint: running (process $p, version $($app.Version), open: $($names -join ', '))"
      } catch {
        if ($who) { Say "hidden PowerPoint: process $p exists and is busy (it does not answer right now)" }
        else { Say "hidden PowerPoint: process $p exists but does not answer; run 'hd.ps1 stop'" }
      }
    }
    if ($who) { Say "queue: taken by $who" } else { Say 'queue: free (no ppt-html command is using the hidden PowerPoint)' }
  }
}
exit $code
