param(
  [string]$Job,             # the job file of the deck (the one html2ppt.ps1 builds): the pages listed in its "pages" are measured
  [string]$Html,            # or: one HTML file, or several separated by | (each one a full slide)
  [string]$Slides = '',     # only these slides, e.g. "2,5" (two slides take about 1 minute). Empty = all
  [string]$Out = '',        # also write the result to this text file
  [int]$QueueWaitSec = -1,  # how long to wait for the hidden PowerPoint when another ppt-html command is using it;
                            # handed on to html2ppt.ps1 (-1 = its default, or the environment variable PPTHTML_QUEUE_WAIT)
  [int]$BudgetSec = 540     # a second run (see below) is only started when everything still fits in so many seconds
                            # (a tool call is usually cut off after 600)
)
# How smooth is every page in the real (hidden) slide show of this PC?
# The build report of html2ppt.ps1 gives an average frame rate for the moment a slide appears. A page can pass that
# and still stutter: while it is scrolled, while the mouse moves over it, or now and then while nothing happens.
# This command measures those situations, slide by slide:
#   appear  the first 1.7 s after the slide appears (the value of the build report)
#   idle    2.5 s left alone
#   sweep   3 s with a pointer moving all over the page (pointermove / mousemove / over / out sent to the element under it)
#   scroll  3 s in which the tallest scrolling box is moved to its end and back
# It builds a throw-away .pptm in the work folder (the "out" of the job and the real .pptm are not touched) with
# html2ppt.ps1 and puts the measuring code (assets\perf-probe.txt) into each page with test actions (eval), so
# the page sources are not changed either. A slide passes when every situation has 57 fps or more, no frame over
# 50 ms and at most 2 frames over 25 ms.
# Output:   SMOOTH <name>  build exit code N, N s
#           target on every line: ...
#             slide N: ok | SLOW <situations> | DEAD (not live) | MISS (not measured)   appear ... | idle ... | sweep ... | scroll ...
#           RESULT: N of N slide(s) need work
# Exit codes: 0 every slide is smooth; 5 measured, and some slides need work; 75 the hidden PowerPoint was busy,
# nothing was started (run the same command again); otherwise the exit code of html2ppt.ps1 (2, 3, 4, 1).
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'lib\common.ps1')
if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }   # PowerShell 7 (pwsh): lib\common.ps1 has said what to run instead
Initialize-Console
$exit = 0
$text = New-Object Collections.ArrayList     # the result, line by line
function Put([string]$s) { [void]$script:text.Add($s); Say $s }
try {
  # ---------------------------------------------------------------- what was asked
  $base = (Get-Location).ProviderPath
  $jobObj = $null
  $name = ''
  $asked = @()      # { html (full path), area (as in the job, or $null) }, in the order of the job
  $notes = New-Object Collections.ArrayList
  if ($Job) {
    $jobPath = Resolve-UserPath $Job $base
    if (-not (Test-Path -LiteralPath $jobPath)) { $exit = 3; throw "Job file not found: $jobPath" }
    $jobObj = Read-JsonFile $jobPath
    $jobDir = Split-Path -Parent $jobPath
    $htmlBase = $jobDir
    if ($jobObj.htmlDir) { $htmlBase = Resolve-UserPath ([string]$jobObj.htmlDir) $jobDir }
    foreach ($p in @($jobObj.pages)) {
      if ($p -and $p.html) { $asked += [pscustomobject]@{ html = (Resolve-UserPath ([string]$p.html) $htmlBase); area = $p.area } }
    }
    if ($jobObj.out) { $name = [IO.Path]::GetFileNameWithoutExtension([string]$jobObj.out) }
    elseif ($jobObj.deck) { $name = [IO.Path]::GetFileNameWithoutExtension([string]$jobObj.deck) }
    else { $name = Split-Path -Leaf $jobDir }
    if ($jobObj.deck) {
      [void]$notes.Add('note: the job puts its pages on an existing presentation. Here they were measured on slides of a new one (16:9 unless the job has "slideSize"; a full slide unless the page has an "area"), and "slide N" is the Nth entry of "pages". Pages that the presentation marks with {{html:...}} are not measured unless "pages" lists them.')
    }
  }
  if ($Html) {
    foreach ($h in ($Html -split '\|')) { if ($h.Trim()) { $asked += [pscustomobject]@{ html = (Resolve-UserPath $h $base); area = $null } } }
  }
  if ($asked.Count -eq 0) { $exit = 3; throw 'Nothing to measure: give -Job (a job file with "pages") or -Html "a.html|b.html".' }
  if (-not $name) { $name = [IO.Path]::GetFileNameWithoutExtension($asked[0].html) }
  foreach ($a in $asked) { if (-not (Test-Path -LiteralPath $a.html)) { $exit = 3; throw "HTML file not found: $($a.html)" } }
  $pick = @()
  if ($Slides.Trim()) {
    $pick = @($Slides -split '[,;\s]+' | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ })
    if ($pick.Count -eq 0) { $exit = 3; throw "-Slides takes slide numbers, for example ""2,5"" (got '$Slides')." }
  }
  $sel = New-Object Collections.ArrayList     # the slide numbers that are measured, in order: position k (1..) of the throw-away deck is slide $sel[k - 1]
  for ($i = 1; $i -le $asked.Count; $i++) { if ($pick.Count -eq 0 -or $pick -contains $i) { [void]$sel.Add($i) } }
  if ($sel.Count -eq 0) { $exit = 3; throw "No such slide(s): $Slides (there are $($asked.Count))." }
  # ---------------------------------------------------------------- the throw-away job
  $work = New-WorkDir 'smooth'
  # the measuring code, folded into one line (its comments are block comments only)
  $probe = [regex]::Replace((Read-Asset 'perf-probe.txt'), '/\*[\s\S]*?\*/', '')
  $probe = [regex]::Replace($probe.Replace("`r", ''), '\n\s*', ' ').Trim()
  $define = "(function(){ if (!window.__ihPerf) { " + $probe + " } return 'probe dpr' + (Math.round(window.devicePixelRatio * 100) / 100) + ' ' + window.innerWidth + 'x' + window.innerHeight; })()"
  $modes = @(@('idle', 2500), @('sweep', 3000), @('scroll', 3000))
  $tests = New-Object Collections.ArrayList
  $jobPages = New-Object Collections.ArrayList
  for ($k = 1; $k -le $sel.Count; $k++) {
    $a = $asked[[int]$sel[$k - 1] - 1]
    $pg = [ordered]@{ html = [string]$a.html }
    if ($a.area -ne $null -and -not ($a.area -is [string])) { $pg['area'] = $a.area }
    [void]$jobPages.Add($pg)
    [void]$tests.Add([ordered]@{ slide = $k; eval = $define; wait = 1500 })
    foreach ($m in $modes) {
      [void]$tests.Add([ordered]@{ slide = $k; eval = ("__ihPerf.run('{0}', {1})" -f $m[0], $m[1]); wait = ([int]$m[1] + 500) })
      [void]$tests.Add([ordered]@{ slide = $k; eval = '__ihPerf.read()'; wait = 150 })
    }
  }
  $pj = [ordered]@{ out = (Join-Path $work 'smooth.pptm'); pages = $jobPages; engine = 'modern'; settleMs = 1200; web = $false; share = $false; mac = $false; testClicks = $tests }   # mac: the measured deck is thrown away, so the blocks for PowerPoint for Mac are left out
  if ($jobObj) { foreach ($key in 'slideSize', 'fonts', 'images') { if ($jobObj.$key -ne $null) { $pj[$key] = $jobObj.$key } } }
  $jobFile = Join-Path $work 'job.json'
  Write-JsonFile $jobFile $pj
  # ---------------------------------------------------------------- build and measure (html2ppt.ps1 does both)
  $h2p = Join-Path $PSScriptRoot 'html2ppt.ps1'
  $canWait = $false     # html2ppt.ps1 queues by itself from version 3.4 on; an older one has no such parameter
  try { $canWait = (Get-Command -Name $h2p -ErrorAction Stop).Parameters.ContainsKey('QueueWaitSec') } catch {}
  $waitMax = 240
  if ($env:PPTHTML_QUEUE_WAIT -match '^\d+$') { $waitMax = [int]$env:PPTHTML_QUEUE_WAIT }
  if ($QueueWaitSec -ge 0) { $waitMax = $QueueWaitSec }

  # the report of one build -> @{ rows = @{ k = @{ state; appear; reads; errors } }; env; complete }
  function Read-Build($lines) {
    $rows = @{}; $cur = 0; $envText = ''
    foreach ($line in $lines) {
      $s = [string]$line
      $m = [regex]::Match($s, '^\s+slide (\d+): (NOT LIVE|LIVE|STILL PICTURE)')
      if ($m.Success) {
        $cur = [int]$m.Groups[1].Value
        $ap = '-'
        $a = [regex]::Match($s, '(\d+) fps while appearing \(longest frame (\d+) ms\)')
        if ($a.Success) { $ap = $a.Groups[1].Value + 'fps max' + $a.Groups[2].Value }
        $er = ''
        $e = [regex]::Match($s, ', script errors: (.*?)(?=, picture taken after|, \d+ fps |  picture: )')
        if ($e.Success) { $er = $e.Groups[1].Value.Trim() }
        $rows[$cur] = @{ state = $m.Groups[2].Value; appear = $ap; reads = (New-Object Collections.ArrayList); errors = $er }
        continue
      }
      if ($cur -le 0) { continue }
      $r = [regex]::Match($s, 'eval: __ihPerf\.read\(\) => (.*)$')
      if ($r.Success) { [void]$rows[$cur].reads.Add($r.Groups[1].Value.Trim()); continue }
      if (-not $envText) { $p = [regex]::Match($s, '=> probe dpr([\d.]+) (\d+x\d+)\s*$'); if ($p.Success) { $envText = "devicePixelRatio $($p.Groups[1].Value), window $($p.Groups[2].Value) CSS px" } }
    }
    $complete = 0
    foreach ($k in @($rows.Keys)) {
      $row = $rows[$k]
      $good = @($row.reads | Where-Object { $_ -match '^(idle|sweep|scroll) [\d.]+fps max\d+ ' }).Count
      $row['measured'] = ($row.state -eq 'LIVE' -and $good -ge 3)
      if ($row.measured) { $complete++ }
    }
    return @{ rows = $rows; env = $envText; complete = $complete }
  }

  $clock = [Diagnostics.Stopwatch]::StartNew()
  $best = $null; $code = 0; $attempt = 0; $runSec = 0; $lastLines = @(); $first = ''
  while ($true) {
    $attempt++
    $wait = $QueueWaitSec
    if ($attempt -gt 1) {
      # the show was seen to stop half way once in a while: an incomplete run is done once more, when time allows
      $left = [int]($BudgetSec - $clock.Elapsed.TotalSeconds - $runSec)
      if ($left -lt 5) { [void]$notes.Add("note: $first, and there was no time left for a second run (-BudgetSec $BudgetSec). Run the same command again."); break }
      $wait = [Math]::Min($waitMax, $left)
    }
    $cmd = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $h2p, '-Job', $jobFile)
    if ($canWait -and $wait -ge 0) { $cmd += @('-QueueWaitSec', [string]$wait) }
    $one = [Diagnostics.Stopwatch]::StartNew()
    $lines = @(& (Join-Path $PSHOME 'powershell.exe') @cmd)
    $thisCode = $LASTEXITCODE
    try { [IO.File]::WriteAllLines((Join-Path $work "build-$attempt.txt"), [string[]]@($lines | ForEach-Object { [string]$_ }), $script:Utf8NoBom) } catch {}
    if ($thisCode -eq 75) {
      if ($attempt -eq 1) {
        $busy = @($lines | Where-Object { [string]$_ -match '^\s*BUSY:' }) | Select-Object -First 1
        if (-not $busy) { $busy = 'BUSY: another ppt-html command is using the hidden PowerPoint. Nothing was started. Run the same command again.' }
        Put ([string]$busy).Trim()
        $exit = 75
      } else { [void]$notes.Add("note: $first, and a second run could not start (the hidden PowerPoint was busy). Run the same command again.") }
      break
    }
    if ($attempt -gt 1) { [void]$notes.Add("note: $first, so everything was measured once more; the more complete run is shown.") }
    $waited = 0
    foreach ($x in $lines) { if ([string]$x -match 'note: waited (\d+) s for another') { $waited = [int]$Matches[1] } }
    $runSec = [Math]::Max(30, [int]($one.Elapsed.TotalSeconds - $waited))
    $res = Read-Build $lines
    if ($best -eq $null -or $res.complete -gt $best.complete) { $best = $res; $code = $thisCode; $lastLines = $lines }
    if ($res.complete -ge $sel.Count) { break }
    if ($attempt -ge 2) { break }
    if ($thisCode -eq 2 -or $thisCode -eq 3) { break }    # the pages need fixing / this PC cannot do it: a second run would say the same
    $first = "the first run measured $($res.complete) of $($sel.Count) slide(s) (build exit code $thisCode)"
  }
  # ---------------------------------------------------------------- report
  if ($exit -ne 75) {
    function Test-Slow([string]$t) {
      # slow: under 57 fps, a frame over 50 ms, more than 2 frames over 25 ms, or the page stopped drawing frames (cut)
      $m = [regex]::Match($t, '([\d.]+)fps max(\d+)(?: s25:(\d+))?')
      if (-not $m.Success) { return $false }
      if ([double]$m.Groups[1].Value -lt 57) { return $true }
      if ([int]$m.Groups[2].Value -gt 50) { return $true }
      if ($m.Groups[3].Success -and [int]$m.Groups[3].Value -gt 2) { return $true }
      if ($t -match ' cut$') { return $true }
      return $false
    }
    $rows = @{}
    if ($best) { $rows = $best.rows }
    Put ("SMOOTH {0}  build exit code {1}, {2} s" -f $name, $code, [int][Math]::Round($clock.Elapsed.TotalSeconds))
    Put 'target on every line: 57 fps or more, no frame over 50 ms (max), at most 2 frames over 25 ms (s25)'
    $need = 0; $miss = 0; $dead = 0; $slow = 0; $errNotes = @(); $liteSeen = $false
    for ($k = 1; $k -le $sel.Count; $k++) {
      $no = $sel[$k - 1]
      if (-not $rows.ContainsKey($k)) {
        $miss++
        if ($rows.Count -gt 0) { Put ("  slide {0}: MISS   not measured (the slide show test did not get to this slide)" -f $no) }
        continue
      }
      $row = $rows[$k]
      $parts = New-Object Collections.ArrayList
      [void]$parts.Add('appear ' + $row.appear)
      foreach ($x in $row.reads) { [void]$parts.Add([string]$x) }
      $flags = New-Object Collections.ArrayList
      $mark = 'ok  '
      if ($row.state -ne 'LIVE') {
        $mark = 'DEAD'; $dead++; $need++
        $parts.Clear(); [void]$parts.Add("the page was not live in the slide show ($($row.state.ToLowerInvariant())): the build output says more")
      }
      elseif (-not $row.measured) { $mark = 'MISS'; $miss++ }
      else {
        foreach ($x in $parts) { if (Test-Slow $x) { [void]$flags.Add(($x -split ' ')[0]) } }
        # the kit had switched the motion of the page off: smooth numbers of a page that stands still prove nothing
        if (@($parts | Where-Object { [string]$_ -match ' lite( cut)?$' }).Count -gt 0) { [void]$flags.Add('motion-off'); $liteSeen = $true }
        if ($flags.Count -gt 0) { $mark = 'SLOW'; $need++; $slow++ }
      }
      Put ("  slide {0}: {1} {2}  {3}" -f $no, $mark, ($flags -join ','), ($parts -join ' | '))
      if ($row.errors) { $errNotes += "note: slide $no reported script errors during the measurement (the pointer events of the sweep are made by script, which a page may not expect): $($row.errors)" }
    }
    if ($rows.Count -eq 0) {
      Put 'no slide was measured. The last lines of the build:'
      foreach ($x in @($lastLines | Select-Object -Last 14)) { Put ('  ' + [string]$x) }
      Put ("RESULT: nothing was measured (build exit code {0})" -f $code)
    } else {
      Put ("RESULT: {0} of {1} slide(s) need work" -f $need, $sel.Count)
      if ($miss -gt 0) { Put "note: $miss slide(s) could not be measured (MISS); the build output says why." }
      if ($slow -gt 0) { Put 'note: what is expensive in the slide show and how to change it: references/smooth.md' }
      if ($liteSeen) { Put 'note: motion-off (lite on a line) = the design kit switched the motion of that page off because it was slow when it appeared (class ph-lite on the html element). Its numbers are those of a page standing still, so they do not count as smooth. Make the first second of the page lighter and measure again. (The kit of a deck made before version 3.4 switches the motion off after a single slow moment; the kit of 3.4 only after three in a row.)' }
    }
    foreach ($x in $errNotes) { Put $x }
    foreach ($x in $notes) { Put ([string]$x) }
    if ($best -and $best.env) { Put "note: measured in the hidden slide show of this PC: $($best.env)." }
    Put "details: $work  (build-1.txt is what html2ppt.ps1 reported)"
    Put 'note: a whole deck takes about 3 minutes, two slides about 1. The numbers move by a few fps when this PC is busy with other work: measure a doubtful slide once more (-Slides) before changing the page.'
    if ($rows.Count -eq 0 -or $miss -gt 0 -or $dead -gt 0) { $exit = $code; if ($exit -eq 0) { $exit = 1 } }
    elseif ($slow -gt 0) { $exit = 5 }
    else { $exit = 0 }
  }
  if ($Out) {
    $outPath = Resolve-UserPath $Out $base
    try { [IO.File]::WriteAllText($outPath, (($text -join "`r`n") + "`r`n"), $script:Utf8NoBom) }
    catch { Say "WARNING: the result could not be written to $outPath ($($_.Exception.Message))" }
  }
} catch {
  if ($exit -eq 0) { $exit = 1 }
  Say "FAILED: $($_.Exception.Message)"
  if ($exit -eq 1) { Say $_.ScriptStackTrace }
}
exit $exit
