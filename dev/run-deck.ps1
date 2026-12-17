<#
.SYNOPSIS
  Runs a finished .pptm as a real, hidden slide show and says which slides came alive (scripts\lib\show_test.ps1
  without a build). For decks that were not just built: after scripts\upgrade_pptm.py, after a change to the host
  code, or a file somebody reports. The file itself is not changed: a copy of it is tested.
  -Protect plays the part of document protection (DRM) software: whatever the host writes as a page file into
  %TEMP%\ppthtml_*_m is turned into cipher text at once. A host that hands its pages over through the disk then
  shows nothing but still pictures (versions up to 3.6); one that hands them over in memory does not notice.
  -Engine classic = the fallback engine; runtime = the modern engine started without the loader of Office.
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File dev\run-deck.ps1 deck.pptm
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File dev\run-deck.ps1 deck.pptm -Protect -Only 1,2
#>
param(
  [Parameter(Mandatory, Position = 0)][string]$Deck,
  [ValidateSet('', 'classic', 'runtime')][string]$Engine = '',
  [string]$Only = '',        # these slides only, for example 1,4,7
  [switch]$Protect,
  [switch]$Perf,             # measure the frames as well (slower)
  [string]$Shots = ''        # folder for the pictures of the slides (default: the work folder)
)
# Plain ASCII on purpose: Windows PowerShell 5.1 reads a script without a byte order mark in the old code page.
# Exit codes: 0 every slide with a page was live; 1 a slide was not; 3 the test could not be run.
$ErrorActionPreference = 'Stop'
$skill = Split-Path -Parent $PSScriptRoot
. (Join-Path $skill 'scripts\lib\common.ps1')
if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }   # PowerShell 7 (pwsh): lib\common.ps1 has said what to run instead
Initialize-Console
$file = Resolve-UserPath $Deck (Get-Location).Path
if (-not (Test-Path -LiteralPath $file)) { Say "not found: $file"; exit 3 }
$work = New-WorkDir 'run'
$copy = Join-Path $work 'deck.pptm'
Copy-Item -LiteralPath $file -Destination $copy
if (-not $Shots) { $Shots = Join-Path $work 'shots' }
New-Item -ItemType Directory -Force $Shots | Out-Null
if ($Protect) {
  Add-Type -TypeDefinition @'
using System; using System.Collections.Generic; using System.IO; using System.Threading;
public static class PageScrambler {
  static volatile bool stop; static Thread t; public static int Count; static readonly ManualResetEvent ready = new ManualResetEvent(false);
  public static void Start() { stop = false; t = new Thread(Run); t.IsBackground = true; t.Priority = ThreadPriority.Highest; t.Start(); ready.WaitOne(5000); }
  public static void Stop() { stop = true; t.Join(2000); }
  static void Run() {
    var done = new HashSet<string>(); var rnd = new Random(7);
    // only files written from now on: what an earlier show left behind is not touched
    foreach (var dir in Directory.GetDirectories(Path.GetTempPath(), "ppthtml_*_m"))
      foreach (var f in Directory.GetFiles(dir)) done.Add(f);
    ready.Set();
    while (!stop) {
      try {
        foreach (var dir in Directory.GetDirectories(Path.GetTempPath(), "ppthtml_*_m"))
          foreach (var f in Directory.GetFiles(dir, "*.html")) {
            if (done.Contains(f)) continue;
            try {
              using (var s = new FileStream(f, FileMode.Open, FileAccess.ReadWrite, FileShare.ReadWrite | FileShare.Delete)) {
                if (s.Length == 0) continue;
                var b = new byte[s.Length]; rnd.NextBytes(b); s.Write(b, 0, b.Length);
              }
              done.Add(f); Count++;
            } catch (IOException) { }
          }
      } catch (Exception) { }
      Thread.Sleep(0);
    }
  }
}
'@
}
$exit = 0
$q = Enter-HdQueue -1 'run-deck.ps1'
if (-not $q.Got) { Say "The hidden PowerPoint is in use by $(Get-HdQueueHolder). Nothing was started."; exit 3 }
try {
  [void](Start-Hd)
  if ($Protect) { [PageScrambler]::Start() }
  $arg = @{ file = $copy; shotsDir = $Shots; showType = 1; click = @(); maxShotWidth = 1600; engine = $Engine; attempt = 1; noClassic = @(); perf = [bool]$Perf }
  if ($Only) { $arg.only = @($Only -split '[ ,;]+' | Where-Object { $_ } | ForEach-Object { [int]$_ }) }
  $run = Invoke-HdChild -Script 'show_test.ps1' -WorkDir $work -Params $arg -TimeoutSec 900
  if ($Protect) { [PageScrambler]::Stop() }
  if (-not $run.Ok) { Say (Format-ChildFailure $run 'The slide show test'); $exit = 3 }
  else {
    $r = $run.Result
    Say "$([IO.Path]::GetFileName($file)): engine $($r.engine) $(if ($r.engineWhy) { "($($r.engineWhy)) " })Edge $($r.browser), first page after $($r.firstLiveSec) s, temp files left: $($r.tempLeft)"
    foreach ($t in @($r.slides)) {
      $bad = -not $t.live
      if ($bad) { $exit = 1 }
      Say ("  slide {0,2}: {1}{2}{3}" -f $t.slide, $(if ($bad) { 'NOT LIVE' } else { 'LIVE' }), $(if ($t.errors) { "  script error: $($t.errors)" } else { '' }), $(if ($bad -and $t.why) { "  ($($t.why) $($t.whyInfo))" } else { '' }))
    }
    if ($Protect) { Say "  page files found on the disk and scrambled: $([PageScrambler]::Count)" }
    $files = @(([string]$r.statusLog -split "`r`n") | Where-Object { $_ -match 'wv-file |wv-runtime|engine ' })
    if ($files.Count) { Say "  host: $($files -join ' | ')" }
  }
  Say "  pictures: $Shots"
} finally {
  try { [void](Stop-Hd) } catch {}
  Exit-HdQueue
}
exit $exit
