# Dot-source (entry scripts). Work folders, the hidden PowerPoint instance, child scripts, delivery of results.
# Plain ASCII on purpose (see hd_core.ps1).

# This skill runs in Windows PowerShell 5.1 (powershell.exe) only. PowerShell 6 and later (pwsh) has no powershell.exe
# in $PSHOME, which starts the child scripts, and no System.Web.Extensions, so a run there could only fail later and
# without naming the cause. Instead one line is printed here, before anything is done, that holds the command to run.
# The command is not started from here: the arguments would have to be put together a second time.
# "exit" in a dot-sourced file ends only that file and the script that dot-sourced it goes on (measured in 5.1), so
# this block returns and every entry script ends itself on the line after its dot-source of this file:
#   if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }
# In Windows PowerShell both do nothing.
if ($PSVersionTable.PSEdition -eq 'Core') {
  try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding($false) } catch {}
  $started = [string]$MyInvocation.ScriptName   # the script that dot-sources this file: the one that was started
  if (-not $started) { $started = '<the script>' }
  $what = 'FAILED: ppt-html runs in Windows PowerShell 5.1 (powershell.exe) only, and this is PowerShell ' + [string]$PSVersionTable.PSVersion + ' (pwsh). Nothing was done. '
  if ($IsWindows -eq $false) { $what += 'This is not Windows: build here with Python as references/mac-powerpoint.md says (python3 scripts/portable_pptm.py).' }
  else { $what += 'Start it again like this, with the same arguments after it: powershell -NoProfile -ExecutionPolicy Bypass -File "' + $started + '"' }
  [Console]::Out.WriteLine($what)
  return
}
. (Join-Path $PSScriptRoot 'hd_core.ps1')

$script:Utf8NoBom = New-Object Text.UTF8Encoding($false)

function Initialize-Console {
  try { [Console]::OutputEncoding = $script:Utf8NoBom } catch {}
}
function Say([string]$Text) { [Console]::Out.WriteLine($Text) }

function New-WorkDir([string]$Kind) {
  $root = Join-Path (Get-HdRoot) 'work'
  if (-not (Test-Path -LiteralPath $root)) { New-Item -ItemType Directory -Force $root | Out-Null }
  Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-3) } | ForEach-Object {
    try { Remove-Item -LiteralPath $_.FullName -Recurse -Force -ErrorAction Stop } catch {}
  }
  $d = Join-Path $root ("{0}-{1}-{2}" -f $Kind, (Get-Date -Format 'yyyyMMdd-HHmmss'), ([Guid]::NewGuid().ToString('N').Substring(0, 4)))
  New-Item -ItemType Directory -Force $d | Out-Null
  return $d
}

function Invoke-Retry([scriptblock]$Action, [int]$Times = 5, [int]$DelayMs = 500) {
  for ($i = 1; $i -le $Times; $i++) {
    try { return (& $Action) } catch { if ($i -eq $Times) { throw }; Start-Sleep -Milliseconds $DelayMs }
  }
}

function Read-Asset([string]$Name) {
  return [IO.File]::ReadAllText((Join-Path $script:HdSkill ('assets\' + $Name)), [Text.Encoding]::UTF8).Trim()
}

function Initialize-HtmlPrep {
  if (-not ('PptHtml.HtmlPrep' -as [type])) {
    Add-Type -AssemblyName System.Drawing; Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $script:HdScripts 'cs\HtmlPrep.cs'))) -ReferencedAssemblies System.Drawing
    # what hands a page the files it loads while it runs (modern engine, web version, PowerPoint for Mac)
    [PptHtml.HtmlPrep]::SetFilesShim((Read-Asset 'harness-files.txt'))
    [PptHtml.HtmlPrep]::SetModulesShim((Read-Asset 'harness-modules.txt'))
  }
}

# Writes the VBA project of the inline-HTML host (the text sources in scripts\vba) to a file. The project
# holds source only; Office compiles it when the presentation is opened. (Access to the VBA object model is
# normally blocked, so the file format is written directly.)
function New-VbaProject([string]$OutFile) {
  if (-not ('OleKit.VbaProj' -as [type])) { Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $script:HdScripts 'cs\VbaKit.cs'))) }
  $src = Join-Path $script:HdScripts 'vba'
  $mods = @('modInline.bas', 'modWv2.bas', 'modShapes.bas', 'clsAppEvents.cls', 'clsDomBridge.cls', 'frmInline.frm')
  foreach ($m in $mods) {
    $t = [IO.File]::ReadAllText((Join-Path $src $m))
    foreach ($ch in $t.ToCharArray()) { if ([int]$ch -gt 127) { throw "VBA source $m contains a non-ASCII character" } }
    foreach ($line in ($t -split "`n")) { if ($line.TrimEnd("`r").Length -gt 1000) { throw "VBA source $m has a line longer than 1000 characters" } }
  }
  $pf = $env:ProgramFiles
  $refs = @(
    ('VBA|*\G{000204EF-0000-0000-C000-000000000046}#4.2#9#' + $pf + '\Common Files\Microsoft Shared\VBA\VBA7.1\VBE7.DLL#Visual Basic For Applications'),
    ('PowerPoint|*\G{91493440-5A91-11CF-8700-00AA0060263B}#2.c#0#' + $pf + '\Microsoft Office\root\Office16\MSPPT.OLB#Microsoft PowerPoint 16.0 Object Library'),
    'stdole|*\G{00020430-0000-0000-C000-000000000046}#2.0#0#C:\Windows\System32\stdole2.tlb#OLE Automation',
    ('Office|*\G{2DF8D04C-5BFA-101B-BDE5-00AA0044DE52}#2.0#0#' + $pf + '\Common Files\Microsoft Shared\OFFICE16\MSO.DLL#Microsoft Office 16.0 Object Library'),
    'MSForms|*\G{0D452EE1-E08F-101A-852E-02608C4D0BB4}#2.0#0#C:\Windows\System32\FM20.DLL#Microsoft Forms 2.0 Object Library'
  )
  return [OleKit.VbaProj]::Build($OutFile, $src, [string[]]$mods, 'VBAProject', [string[]]$refs, 949, [uint32]0x0412, [uint32]3, 480, 176, 'InlineHtmlHost')
}

function Find-PowerPointExe {
  foreach ($k in 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe', 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe') {
    try {
      $v = (Get-ItemProperty -LiteralPath $k -ErrorAction Stop).'(default)'
      if ($v) { $v = $v.Trim('"'); if (Test-Path -LiteralPath $v) { return $v } }
    } catch {}
  }
  $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}) | Where-Object { $_ }
  foreach ($r in $roots) {
    foreach ($sub in 'Microsoft Office\root\Office16', 'Microsoft Office\Office16', 'Microsoft Office\root\Office15', 'Microsoft Office\Office15') {
      $p = Join-Path $r (Join-Path $sub 'POWERPNT.EXE')
      if (Test-Path -LiteralPath $p) { return $p }
    }
  }
  return $null
}

# Runs one program hidden and waits for it (no console window, nothing printed, no endless wait).
# Returns @{ Code; Out } or $null when it could not be started or did not end in time.
function Invoke-Quiet([string]$Exe, [string]$Arguments, [int]$TimeoutMs = 20000) {
  $p = $null
  try {
    $psi = New-Object Diagnostics.ProcessStartInfo
    $psi.FileName = $Exe; $psi.Arguments = $Arguments
    $psi.UseShellExecute = $false; $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true; $psi.RedirectStandardError = $true
    $p = [Diagnostics.Process]::Start($psi)
    $out = $p.StandardOutput.ReadToEndAsync(); $err = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit($TimeoutMs)) { try { $p.Kill() } catch {}; return $null }
    $p.WaitForExit()
    return @{ Code = $p.ExitCode; Out = [string]$out.Result }
  } catch { return $null }
  finally { if ($p) { try { $p.Dispose() } catch {} } }
}

# Python 3.9 or later, for the scripts that also store each page for PowerPoint for Mac (native_slides.py).
# Looked for in this order: the environment variable PPTHTML_PYTHON (full path of a python.exe); py.exe,
# python.exe and python3.exe on PATH (every hit: the Microsoft Store alias in WindowsApps answers to the name
# without being a Python); a Python that uv keeps ("uv python find", which downloads nothing).
# Returns @{ Exe; Args; Version } or $null. Nothing is installed or changed.
function Find-Python {
  $probe = '-c "import sys; print(int(sys.version_info >= (3, 9)), sys.version.split()[0])"'
  $candidates = @()
  # quotes around the value are taken off: cmd keeps them (set PPTHTML_PYTHON="C:\...\python.exe"), and the path was
  # then not found and passed over without a word
  $given = ([string]$env:PPTHTML_PYTHON).Trim().Trim('"').Trim()
  if ($given) { $candidates += , @($given, '') }
  foreach ($name in 'py.exe', 'python.exe', 'python3.exe') {
    foreach ($c in @(Get-Command $name -CommandType Application -All -ErrorAction SilentlyContinue)) {
      $candidates += , @([string]$c.Source, $(if ($name -eq 'py.exe') { '-3' } else { '' }))
    }
  }
  $uv = Get-Command 'uv.exe' -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($uv) {
    $found = Invoke-Quiet ([string]$uv.Source) 'python find --no-python-downloads ">=3.9"'
    if ($found -and $found.Code -eq 0) {
      $path = @(([string]$found.Out) -split "`r?`n" | Where-Object { $_.Trim() })
      if ($path.Count -gt 0) { $candidates += , @($path[-1].Trim(), '') }
    }
  }
  $seen = @{}
  foreach ($c in $candidates) {
    $exe = [string]$c[0]; $pre = [string]$c[1]
    $key = ($exe + '|' + $pre).ToLowerInvariant()
    if ($seen.ContainsKey($key)) { continue }
    $seen[$key] = $true
    if (-not (Test-Path -LiteralPath $exe)) { continue }
    $run = Invoke-Quiet $exe (($pre + ' ' + $probe).Trim())
    if (-not $run -or $run.Code -ne 0) { continue }
    $words = @(([string]$run.Out).Trim() -split '\s+')
    if ($words.Count -ge 2 -and $words[0] -eq '1') {
      $pyArgs = @(); if ($pre) { $pyArgs = @($pre) }
      return @{ Exe = $exe; Args = $pyArgs; Version = $words[1] }
    }
  }
  return $null
}

# ---- one hidden PowerPoint per PC: the commands that use it take turns ---------------------------------------
# The queue is a named mutex. (A wrapper around this skill that queues by itself must use another name: with the
# same name, a command started inside the wrapper would wait for the wrapper for ever.)
$script:HdQueueName = 'ppt-html-hidden-powerpoint'
$script:HdQueue = $null          # the mutex, while this process holds it
function Get-HdQueueNoteFile { return (Join-Path (Join-Path (Get-HdRoot) 'hd') 'queue.txt') }
# How long a command waits for its turn: -QueueWaitSec when given (0 or more), else PPTHTML_QUEUE_WAIT, else 240 s.
function Get-HdQueueWait([int]$Given = -1) {
  if ($Given -ge 0) { return $Given }
  if ([string]$env:PPTHTML_QUEUE_WAIT -match '^\s*(\d+)\s*$') { return [int]$Matches[1] }
  return 240
}
# Takes the turn for the hidden PowerPoint. Returns an object:
#   Got      $true = this command may use the hidden PowerPoint now (call Exit-HdQueue when done)
#   Waited   seconds it waited
#   Message  when Got is $false: the BUSY line (the caller prints it, starts nothing and exits with code 75);
#            when it had to wait: the "note: waited ..." line; otherwise ''
# A mutex left behind by a command that was killed counts as free. A command started by another command of the
# skill that already holds the turn (PPTHTML_QUEUE_HELD = that process) does not wait for its own parent.
function Enter-HdQueue([int]$WaitSec = -1, [string]$What = '') {
  $held = 0; if ([string]$env:PPTHTML_QUEUE_HELD -match '^\d+$') { $held = [int]$env:PPTHTML_QUEUE_HELD }
  if ($held -gt 0 -and $held -ne $PID -and (Get-Process -Id $held -ErrorAction SilentlyContinue)) {
    return [pscustomobject]@{ Got = $true; Waited = 0; Message = '' }
  }
  $wait = Get-HdQueueWait $WaitSec
  $m = New-Object Threading.Mutex($false, $script:HdQueueName)
  $got = $false
  $sw = [Diagnostics.Stopwatch]::StartNew()
  try { $got = $m.WaitOne([TimeSpan]::FromSeconds($wait)) }
  catch {
    $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
    if ($e -is [Threading.AbandonedMutexException]) { $got = $true } else { try { $m.Dispose() } catch {}; throw }
  }
  $waited = [int][Math]::Round($sw.Elapsed.TotalSeconds)
  if (-not $got) {
    try { $m.Dispose() } catch {}
    return [pscustomobject]@{ Got = $false; Waited = $waited; Message = "BUSY: another ppt-html command is using the hidden PowerPoint (waited $waited s). Nothing was started. Run the same command again." }
  }
  $script:HdQueue = $m
  # who has the turn, for 'hd.ps1 status' (a convenience only: the mutex is what counts)
  try {
    $nf = Get-HdQueueNoteFile; $nd = Split-Path -Parent $nf
    if (-not (Test-Path -LiteralPath $nd)) { New-Item -ItemType Directory -Force $nd | Out-Null }
    [IO.File]::WriteAllText($nf, ("{0} (process {1}, since {2})" -f $(if ($What) { $What } else { 'a ppt-html command' }), $PID, (Get-Date -Format 'HH:mm:ss')), $script:Utf8NoBom)
  } catch {}
  return [pscustomobject]@{ Got = $true; Waited = $waited; Message = $(if ($waited -ge 1) { "note: waited $waited s for another ppt-html command" } else { '' }) }
}
# Gives the turn back (does nothing when this process does not hold it).
function Exit-HdQueue {
  if (-not $script:HdQueue) { return }
  try { Remove-Item -LiteralPath (Get-HdQueueNoteFile) -Force -ErrorAction SilentlyContinue } catch {}
  try { $script:HdQueue.ReleaseMutex() } catch {}
  try { $script:HdQueue.Dispose() } catch {}
  $script:HdQueue = $null
}
# '' when no other command has the turn right now; otherwise who has it (as far as that is known).
function Get-HdQueueHolder {
  $m = New-Object Threading.Mutex($false, $script:HdQueueName)
  $free = $false
  try { $free = $m.WaitOne(0) }
  catch { $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }; if ($e -is [Threading.AbandonedMutexException]) { $free = $true } }
  if ($free) { try { $m.ReleaseMutex() } catch {} }
  try { $m.Dispose() } catch {}
  if ($free) { return '' }
  $who = ''; try { $who = [IO.File]::ReadAllText((Get-HdQueueNoteFile)).Trim() } catch {}
  if (-not $who) { $who = 'another ppt-html command' }
  return $who
}

# Starts the hidden PowerPoint instance (or reuses a running one). Returns 'started' or 'reused'; throws when it cannot.
function Start-Hd([int]$WaitSec = 60) {
  if (Get-HdPid) {
    try { [void](Get-HdApp); return 'reused' } catch {}
    # There is an instance but it does not answer: usually the one of the command before, still closing.
    # Give it a moment to go by itself, then end it, so that two instances never share the hidden desktop.
    $gone = [Diagnostics.Stopwatch]::StartNew()
    while ($gone.Elapsed.TotalSeconds -lt 8 -and (Get-HdPid)) { Start-Sleep -Milliseconds 400 }
    if (Get-HdPid) { try { [void](Stop-Hd) } catch {} }
  }
  $exe = Find-PowerPointExe
  if (-not $exe) { throw 'PowerPoint (the Windows desktop app) was not found on this PC.' }
  $dir = Join-Path (Get-HdRoot) 'hd'
  if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
  # The modern page engine (WebView2) of the hidden instance gets a browser profile of its own: it must never
  # share one with a PowerPoint the user has open (the host code in the presentation reads this variable).
  $env:PPTHTML_WV2_DATA = Join-Path $dir 'wvdata'
  # the host code writes its log lines to this file as they happen (what it did last when something goes wrong)
  $env:PPTHTML_LOG = Join-Path $dir 'host.log'
  try { if (Test-Path -LiteralPath $env:PPTHTML_LOG) { Remove-Item -LiteralPath $env:PPTHTML_LOG -Force } } catch {}
  # /B = start with a new blank presentation: it gives the instance a document window to be reached through
  $newPid = [DeskKit.Desk]::Start($script:HdDesk, ('"' + $exe + '" /B'), $dir)
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $alive = $true
  while ($sw.Elapsed.TotalSeconds -lt $WaitSec) {
    Start-Sleep -Milliseconds 600
    try {
      $app = Get-HdApp
      if ($app.Presentations.Count -ge 1) {
        # The blank presentation is the anchor of the instance. It is deliberately left "changed": PowerPoint
        # closes an untouched blank presentation by itself as soon as another file is opened in a window.
        $anchor = $app.Presentations.Item(1)
        [void]$anchor.Tags.Add('PptHtmlAnchor', '1')
        try { [void]$anchor.Slides.Add($anchor.Slides.Count + 1, 12) } catch {}
        return 'started'
      }
    } catch {}
    $alive = [bool](Get-Process -Id $newPid -ErrorAction SilentlyContinue)
    if (-not $alive) { break }
    foreach ($w in [DeskKit.Desk]::Windows($script:HdDesk, $newPid)) {
      if ($w.Visible -and ($w.Class -eq '#32770' -or $w.Class -eq 'NUIDialog')) { [void][DeskKit.Desk]::Close($script:HdDesk, $w.Hwnd) }
    }
  }
  if ($alive) {
    try { Stop-Process -Id $newPid -Force -ErrorAction SilentlyContinue } catch {}
    throw 'A separate, hidden PowerPoint could not be started: it did not become ready in time.'
  }
  throw 'A separate, hidden PowerPoint could not be started: the new process ended at once. If PowerPoint is open, it may have taken the request itself (an empty presentation may have appeared there). Close PowerPoint and run again.'
}

# Ends the hidden instance. Only ever touches the process that owns the windows on the hidden desktop.
function Close-HdApp {
  try {
    $app = Get-HdApp
    try { for ($i = $app.SlideShowWindows.Count; $i -ge 1; $i--) { $app.SlideShowWindows.Item($i).View.Exit() } } catch {}
    for ($i = $app.Presentations.Count; $i -ge 1; $i--) {
      try { $p = $app.Presentations.Item($i); $p.Saved = -1; $p.Close(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($p) } catch {}
    }
    $app.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
  } catch {}
}
function Stop-Hd {
  $procId = Get-HdPid
  if (-not $procId) { return 'not running' }
  Close-HdApp
  [GC]::Collect(); [GC]::WaitForPendingFinalizers(); [GC]::Collect()
  $sw = [Diagnostics.Stopwatch]::StartNew()
  while ($sw.Elapsed.TotalSeconds -lt 6 -and (Get-Process -Id $procId -ErrorAction SilentlyContinue)) { Start-Sleep -Milliseconds 300 }
  if (Get-Process -Id $procId -ErrorAction SilentlyContinue) { try { Stop-Process -Id $procId -Force -ErrorAction Stop } catch {}; return 'ended (forced)' }
  return 'ended'
}

# Makes sure the hidden instance is there and answers; restarts it when it does not.
function Assert-Hd {
  try { [void](Get-HdApp); return } catch {}
  try { [void](Stop-Hd) } catch {}
  [void](Start-Hd)
}

# Runs lib\<Script> in its own PowerShell process with the given arguments (hashtable -> JSON file).
# While it runs, dialogs that pop up in the hidden PowerPoint (VBA errors, message boxes) are recorded and
# closed so that automation never hangs. Returns an object: Ok, Result (the child's JSON), Log, Dialogs, TimedOut.
function Invoke-HdChild {
  param([Parameter(Mandatory)][string]$Script, [hashtable]$Params = @{}, [Parameter(Mandatory)][string]$WorkDir, [int]$TimeoutSec = 300, [switch]$NoHd)
  $runDir = Join-Path $WorkDir 'run'
  if (-not (Test-Path -LiteralPath $runDir)) { New-Item -ItemType Directory -Force $runDir | Out-Null }
  $id = [IO.Path]::GetFileNameWithoutExtension($Script) + '_' + [Guid]::NewGuid().ToString('N').Substring(0, 6)
  $argsFile = Join-Path $runDir "$id.args.json"
  $log = Join-Path $runDir "$id.log.txt"
  $result = Join-Path $runDir "$id.result.json"
  $stdout = Join-Path $runDir "$id.out.txt"
  $stderr = Join-Path $runDir "$id.err.txt"
  $Params['log'] = $log
  $Params['result'] = $result
  Write-JsonFile $argsFile $Params
  if (-not $NoHd) { Assert-Hd }
  $argList = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-STA', '-File', ('"' + (Join-Path $script:HdLib $Script) + '"'), '-ArgsFile', ('"' + $argsFile + '"'))
  $child = Start-Process -FilePath (Join-Path $PSHOME 'powershell.exe') -ArgumentList $argList -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $dialogs = New-Object Collections.Generic.List[string]
  $timedOut = $false
  $hdPid = 0
  if (-not $NoHd) { $hdPid = Get-HdPid }
  while (-not $child.HasExited) {
    Start-Sleep -Milliseconds 300
    if ($hdPid) {
      foreach ($w in [DeskKit.Desk]::Windows($script:HdDesk, $hdPid)) {
        if ($w.Visible -and ($w.Class -eq '#32770' -or $w.Class -eq 'NUIDialog')) {
          $dialogs.Add("[$($w.Title)] $($w.ChildText)")
          try { [void](Save-HdShot $w.Hwnd (Join-Path $runDir ("$id.dialog$($dialogs.Count).png")) 0) } catch {}
          [void][DeskKit.Desk]::Close($script:HdDesk, $w.Hwnd)
          Start-Sleep -Milliseconds 400
          if ($w.Title -match 'Visual Basic') {
            Start-Sleep -Milliseconds 600
            $vbe = Get-HdWindows | Where-Object { $_.Class -eq 'wndclass_desked_gsk' } | Select-Object -First 1
            if ($vbe) { try { [void](Save-HdShot $vbe.Hwnd (Join-Path $runDir ("$id.vbe$($dialogs.Count).png")) 0) } catch {} }
            Reset-HdVbe
          }
        }
      }
    }
    if ($sw.Elapsed.TotalSeconds -gt $TimeoutSec) { $timedOut = $true; try { $child.Kill() } catch {}; break }
  }
  $logText = ''
  if (Test-Path -LiteralPath $log) { $logText = [IO.File]::ReadAllText($log, [Text.Encoding]::UTF8) }
  foreach ($f in $stderr, $stdout) {
    if ((Test-Path -LiteralPath $f) -and (Get-Item -LiteralPath $f).Length -gt 0) {
      # The child writes these two files in the code page of its own hidden console: the OEM code page of the PC (949
      # on a Korean one), not UTF-8. An error that the system words in its own language came back as broken characters
      # (measured: 57 of them in one message). When the text is not UTF-8 it is read in that code page.
      $t = [IO.File]::ReadAllText($f)
      if ($t.IndexOf([char]0xFFFD) -ge 0) {
        try { $t = [Text.Encoding]::GetEncoding([int](Get-ItemProperty -LiteralPath 'HKLM:\SYSTEM\CurrentControlSet\Control\Nls\CodePage' -Name OEMCP -ErrorAction Stop).OEMCP).GetString([IO.File]::ReadAllBytes($f)) } catch {}
      }
      $logText += "`r`n" + $t
    }
  }
  $res = $null
  if (Test-Path -LiteralPath $result) { try { $res = Read-JsonFile $result } catch { $logText += "`r`nresult file unreadable: $($_.Exception.Message)" } }
  return [pscustomobject]@{
    Ok = ($res -ne $null -and -not $timedOut -and -not $res.error)
    Result = $res
    Log = $logText.Trim()
    Dialogs = @($dialogs)
    TimedOut = $timedOut
    Seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 1)
  }
}

# Describes why a child failed, for the console.
function Format-ChildFailure($Run, [string]$What) {
  $lines = @("$What failed.")
  if ($Run.TimedOut) { $lines += 'It did not finish in time.' }
  if ($Run.Result -and $Run.Result.error) { $lines += "Error: $($Run.Result.error)" }
  foreach ($d in $Run.Dialogs) { $lines += "PowerPoint showed a dialog: $d" }
  if ($Run.Log) { $lines += 'Log:'; $lines += $Run.Log }
  return ($lines -join "`r`n")
}

# Copies a finished file to where the user wants it. If that name is in use (the file is open), a numbered
# name is tried. Returns the path written, or $null when the folder cannot be written at all.
function Copy-Deliver([string]$Source, [string]$Dest) {
  $dir = Split-Path -Parent $Dest
  try { if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null } } catch {}
  $name = [IO.Path]::GetFileNameWithoutExtension($Dest)
  $ext = [IO.Path]::GetExtension($Dest)
  for ($i = 1; $i -le 4; $i++) {
    $target = if ($i -eq 1) { $Dest } else { Join-Path $dir ("{0} ({1}){2}" -f $name, $i, $ext) }
    try { [IO.File]::Copy($Source, $target, $true); return $target } catch {}
  }
  return $null
}

function Resolve-UserPath([string]$Path, [string]$BaseDir) {
  if (-not $Path) { return $null }
  $p = $Path.Trim().Trim('"')
  if ([IO.Path]::IsPathRooted($p)) { return [IO.Path]::GetFullPath($p) }
  return [IO.Path]::GetFullPath((Join-Path $BaseDir $p))
}

# Adds the macro project (and the ribbon part whose onLoad callback starts the code when the file is opened)
# to a macro-enabled presentation package. Works on a copy; returns notes about what was done.
function Add-VbaToPackage([string]$Base, [string]$Vba, [string]$Out) {
  Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
  $notes = @()
  Invoke-Retry { [IO.File]::Copy($Base, $Out, $true) } | Out-Null
  $fs = [IO.File]::Open($Out, 'Open', 'ReadWrite')
  $zip = New-Object IO.Compression.ZipArchive($fs, [IO.Compression.ZipArchiveMode]::Update)
  $readEntry = {
    param($name)
    $e = $zip.GetEntry($name); if (-not $e) { return $null }
    $sr = New-Object IO.StreamReader($e.Open(), [Text.Encoding]::UTF8); $t = $sr.ReadToEnd(); $sr.Dispose(); return $t
  }
  $writeEntry = {
    param($name, [string]$text)
    $e = $zip.GetEntry($name); if ($e) { $e.Delete() }
    $e = $zip.CreateEntry($name, [IO.Compression.CompressionLevel]::Optimal)
    $s = $e.Open(); $b = $script:Utf8NoBom.GetBytes($text); $s.Write($b, 0, $b.Length); $s.Dispose()
  }
  try {
    $ct = & $readEntry '[Content_Types].xml'
    if ($ct -notmatch 'presentation\.macroEnabled\.main\+xml') { throw 'the staged file is not a macro-enabled presentation' }
    if ($ct -notmatch 'vnd\.ms-office\.vbaProject') {
      $ct = $ct -replace '</Types>', '<Override PartName="/ppt/vbaProject.bin" ContentType="application/vnd.ms-office.vbaProject"/></Types>'
      & $writeEntry '[Content_Types].xml' $ct
    }
    $rels = & $readEntry 'ppt/_rels/presentation.xml.rels'
    if ($rels -notmatch 'relationships/vbaProject') {
      $rels = $rels -replace '</Relationships>', '<Relationship Id="rIdVbaProject1" Type="http://schemas.microsoft.com/office/2006/relationships/vbaProject" Target="vbaProject.bin"/></Relationships>'
      & $writeEntry 'ppt/_rels/presentation.xml.rels' $rels
    }
    $target = 'ppt/vbaProject.bin'
    if ($rels -match 'relationships/vbaProject"\s+Target="([^"]+)"') { $target = 'ppt/' + $Matches[1].TrimStart('/') }
    $e = $zip.GetEntry($target); if ($e) { $e.Delete() }
    $e = $zip.CreateEntry($target, [IO.Compression.CompressionLevel]::Optimal)
    $s = $e.Open(); $b = [IO.File]::ReadAllBytes($Vba); $s.Write($b, 0, $b.Length); $s.Dispose()
    $notes += "macro project added ($($b.Length) bytes)"
    # ribbon part: <customUI onLoad=...> runs InlineHtml_OnLoad when the file is opened with macros enabled
    $cui = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + "`r`n" + '<customUI xmlns="http://schemas.microsoft.com/office/2009/07/customui" onLoad="InlineHtml_OnLoad"><ribbon/></customUI>'
    $root = & $readEntry '_rels/.rels'
    $existing = [regex]::Matches($root, 'relationships/ui/extensibility"\s+Target="([^"]+)"')
    $foreign = $false
    foreach ($m in $existing) {
      $t = & $readEntry ($m.Groups[1].Value.TrimStart('/'))
      if ($t -and $t -notmatch 'InlineHtml_OnLoad') { $foreign = $true }
    }
    if ($foreign) {
      $notes += 'WARNING: the presentation has its own ribbon customisation; the start-on-open hook was not added (the page starts at the first slide change or mouse move instead)'
    } else {
      & $writeEntry 'customUI/customUI14.xml' $cui
      if ($root -notmatch 'ui/extensibility') {
        $root = $root -replace '</Relationships>', '<Relationship Id="rIdPptHtmlUi" Type="http://schemas.microsoft.com/office/2007/relationships/ui/extensibility" Target="customUI/customUI14.xml"/></Relationships>'
        & $writeEntry '_rels/.rels' $root
      }
      $notes += 'start-on-open hook added'
    }
  } finally { $zip.Dispose(); $fs.Dispose() }
  return $notes
}

# The macro-free copy of an earlier Windows build can keep RibbonX. Remove just our callback.
function Remove-InlineRibbonHook([string]$File) {
  Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
  $archive = [IO.Compression.ZipFile]::Open($File, [IO.Compression.ZipArchiveMode]::Update)
  try {
    foreach ($entry in @($archive.Entries | Where-Object { $_.FullName -like 'customUI/*.xml' })) {
      $xml = New-Object Xml.XmlDocument
      $xml.PreserveWhitespace = $true
      $stream = $entry.Open()
      try { $xml.Load($stream) } finally { $stream.Dispose() }
      $root = $xml.DocumentElement
      if ($root.LocalName -ne 'customUI' -or $root.GetAttribute('onLoad') -ne 'InlineHtml_OnLoad') { continue }
      $root.RemoveAttribute('onLoad')
      $name = $entry.FullName
      $entry.Delete()
      $stream = $archive.CreateEntry($name).Open()
      try { $xml.Save($stream) } finally { $stream.Dispose() }
    }
  } finally { $archive.Dispose() }
}

# Reads a text file the user points at. Security software on some PCs refuses script hosts access to files in
# Desktop / Documents: say so plainly instead of failing with a bare "access denied".
function Read-UserBytes([string]$Path) {
  if (-not (Test-Path -LiteralPath $Path)) { throw "File not found: $Path" }
  try { return (Invoke-Retry { [IO.File]::ReadAllBytes($Path) } 3 300) }
  catch { throw "ACCESS-DENIED: this PC does not let PowerShell read '$Path'. Copy the file (and the files it refers to) into a folder under $(Get-HdRoot)\in with your own file tools and pass that copy instead." }
}
