param([Parameter(Mandatory)][string]$ArgsFile)
# Child script (hidden PowerPoint): runs the finished presentation as a real slide show, visits every slide
# that carries a page and checks that the live page is there: a browser window inside the slide show window,
# script running, no script errors. It measures how smoothly the page moves (frames per second while it
# appears, and while the test actions run) and saves a picture of the slide show per slide.
#   args: file, shotsDir, showType (1 = full screen, 2 = window), maxShotWidth, perf (false = no frame measurement),
#         click = [ actions ], each for one slide, in canvas coordinates of its page:
#           { slide, x, y }                      a click
#           { slide, x, y, hold: 700 }           press and hold (ms), then release
#           { slide, x, y, to: [x2, y2] }        drag (optional hold: ms before moving)
#           { slide, text: "abc" }               characters, as typed (after a click that put the caret somewhere)
#           { slide, key: 13 }                   a key (virtual key code)
#           { slide, x, y, wheel: 600 }          the mouse wheel over that point, in px down (modern engine only)
#           { slide, eval: "js expression" }     evaluated in the page; the value goes into the report
#         any action may carry  wait: ms  (pause after it, default 900)
#         stills = true saves a picture of each visited slide as it looks OUTSIDE the show afterwards (still_after_NN.png)
#         engine = 'classic' makes the show use the classic engine (the fallback) even where the modern one is there;
#         'runtime' = the modern engine, started without the loader that newer versions of Office bring;
#         noClassic = [ page numbers ] that have no document for the classic engine (they are not waited for then)
#         only = [ slide numbers ] visits just those slides; keep = true opens the file for writing and saves it
#         after the show (what the pages stored during the test stays in the file: for testing that, nothing else)
#         attempt = 1 or 2 (the caller runs the whole test once more, with a fresh hidden PowerPoint, when it failed);
#         keepStorage = true leaves what earlier shows stored in the build browser (localStorage ...) in place
# A slide whose page is not live after 20 s is visited once more after the other slides (at most 6 slides): on a
# busy PC a page was seen to need longer than that and to be fine. Its result then says secondVisit and slowSec.
# After two visits in a row without a live page each further visit waits 5 s instead of 20 s, until a page is live
# again: a stalled engine or PC is then reported in about two minutes instead of ten or more (result: deadRun = the
# longest such run, per slide waitLimitSec).
# A page may add a slide to the deck while it is tested (pptHtml.addShapes(.., "new") puts one right after its own
# slide): every slide after it then has a higher number than when the test began. So the slide of a page is found
# by its SlideID at every visit, while the result, the pictures and the test actions keep the numbers of the file
# (result per slide: slideInShow = its number in the show at that visit, slidesAdded = what the deck grew by during
# that visit; as a whole: slidesAtStart, slidesAtEnd). The file is not saved, so the .pptm keeps its slides.
# Why a page is not live is named where it can be told (result per slide: why, whyInfo). A page of the modern engine
# that was given to its view and never said "ready" is asked itself; the view answers for the document it holds:
#   slide-gone    its slide is no longer in the deck
#   not-shown     the show did not go to its slide
#   elsewhere     the view holds another document than the page (a script sent it away, or the page did not open)
#   not-finished  the page answers, but the block the build adds at its end did not run
#   no-ready      the page answers and ran to its end, and its "ready" did not reach the host (yet)
#   no-page       the view answers, but the page has not arrived in it: it still holds an empty document
#   no-answer     the view does not answer: a script of the page that never returns, or a stalled engine
# A visit counts as one that found no live page (deadRun: a stalled engine, a PC that is too busy) when nothing is
# known, for no-page and no-answer, and for not-finished while the document is still loading. The others are faults
# with a name. slide-gone, elsewhere and not-finished with a complete document are not cured by waiting: such a page
# is not visited twice, and the test stops waiting for it as soon as it says so (it is asked after 8 s of silence).
# When this script fails as a whole (result: error, stage, hostSide), the host side failed, never a page.
# Maintenance hooks (environment variables, for testing the recovery): PPTHTML_TEST_SLOW=N (or "2,3") treats those
# slides as not live on their first visit; PPTHTML_TEST_DEAD=N (or "2,3,4") on every visit;
# PPTHTML_TEST_LOSE=K ends the show behind the script's back in the attempts 1..K; PPTHTML_KEEP_STORAGE=1 is keepStorage.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'hd_core.ps1')
$A = Read-JsonFile $ArgsFile
function L([string]$s) { Write-ChildLog $A.log $s }
$pres = $null; $app = $null; $oldSec = $null; $w = $null
$stage = 'reaching the hidden PowerPoint'
# Empties what pages stored in the browser profile of the BUILD PowerPoint during earlier shows (localStorage,
# sessionStorage, IndexedDB, cookies, caches), so that one test never colours the next (a page that remembers
# "dark mode" would be drawn dark in every later build). Only the profile of the hidden instance is touched
# (%LOCALAPPDATA%\ppt-html\hd\wvdata, see Start-Hd); the profile real slide shows use (...\ppt-html\wv2) never is.
# Nothing is removed while a browser still has the profile open. Returns 'cleared ...', 'kept ...' or why not.
function Clear-BuildBrowserData {
  if ([bool]$A.keepStorage -or $env:PPTHTML_KEEP_STORAGE -eq '1') { return 'kept (asked to)' }
  try {
    $prof = Join-Path (Join-Path (Get-HdRoot) 'hd') 'wvdata'
    if ($prof -notmatch '\\ppt-html\\hd\\wvdata$') { return 'not cleared: unexpected profile folder' }
    $def = Join-Path $prof 'EBWebView\Default'
    if (-not (Test-Path -LiteralPath $def)) { return 'cleared (nothing stored yet)' }
    # the browser process keeps this file open for itself as long as it runs with the profile
    $lock = Join-Path $prof 'EBWebView\lockfile'
    # (the browser of a PowerPoint that has just been ended needs a moment to go: wait a little for it)
    $free = $false; $lw = [Diagnostics.Stopwatch]::StartNew()
    while (-not $free) {
      if (-not (Test-Path -LiteralPath $lock)) { $free = $true; break }
      try { $fs = [IO.File]::Open($lock, 'Open', 'ReadWrite', 'None'); $fs.Dispose(); $free = $true } catch { if ($lw.Elapsed.TotalSeconds -gt 6) { break }; Start-Sleep -Milliseconds 500 }
    }
    if (-not $free) { return 'not cleared: a browser of an earlier show still has the profile open' }
    $done = 0; $failed = @()
    foreach ($name in 'Local Storage', 'Session Storage', 'IndexedDB', 'WebStorage', 'databases', 'File System', 'Service Worker', 'blob_storage', 'Cache', 'Code Cache', 'Network\Cookies', 'Network\Cookies-journal') {
      $item = Join-Path $def $name
      if (-not (Test-Path -LiteralPath $item)) { continue }
      try { Remove-Item -LiteralPath $item -Recurse -Force -ErrorAction Stop; $done++ } catch { $failed += $name }
    }
    if ($failed.Count -gt 0) { return "not cleared completely: $($failed -join ', ') could not be removed ($done removed)" }
    return "cleared ($done item(s))"
  } catch { return "not cleared: $($_.Exception.Message)" }
}
function ShowWin { Get-HdWindows | Where-Object { $_.Class -eq 'screenClass' -or ($_.Class -eq 'PPTFrameClass' -and $_.Title -match ' - \[') } | Select-Object -First 1 }
# the browser window of the page on screen: the Internet Explorer_Server whose left edge is its host form's
function CurIe($sw) {
  $form = $null; $ie = $null
  foreach ($line in [DeskKit.Desk]::Tree($script:HdDesk, $sw.Hwnd)) {
    if ($line -match '^hwnd=(\d+) class=ThunderDFrame .* rect=(-?\d+),(-?\d+) (\d+)x(\d+) .* vis=(\w+)') { $form = @{ x = [int]$Matches[2]; y = [int]$Matches[3]; w = [int]$Matches[4]; h = [int]$Matches[5]; vis = $Matches[6] } }
    elseif ($form -and $line -match '^hwnd=(\d+) class=Internet Explorer_Server .* rect=(-?\d+),(-?\d+) (\d+)x(\d+)') {
      if ([int]$Matches[2] -eq $form.x -and $form.vis -eq 'True') { $ie = @{ h = [IntPtr][int64]$Matches[1]; x = [int]$Matches[2]; y = [int]$Matches[3]; w = [int]$Matches[4]; hh = [int]$Matches[5] } }
    }
  }
  return $ie
}
function Shrink([string]$path, [int]$maxW) {
  $img = [Drawing.Image]::FromFile($path)
  try {
    if ($img.Width -le $maxW) { return "$($img.Width)x$($img.Height)" }
    $nh = [int]($img.Height * $maxW / $img.Width)
    $bmp = New-Object Drawing.Bitmap($maxW, $nh)
    $g = [Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.DrawImage($img, 0, 0, $maxW, $nh); $g.Dispose()
  } finally { $img.Dispose() }
  $bmp.Save($path, [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
  return "${maxW}x$nh"
}
function PageEval([int]$page, [string]$js) { return [string](Invoke-HdMacro $app $pres 'InlineHtml_Eval' @($page, $js)) }
# The number a slide has in the deck now (0 = it is gone). $t: slide = its number when the test began, id = its SlideID.
function SlideNow($t) {
  if ([int]$t.id -le 0) { return [int]$t.slide }
  try { return [int]$pres.Slides.FindBySlideID([int]$t.id).SlideIndex } catch { return 0 }
}
# Asked of a page that was given to its view and never said "ready": is this the page at all (the block at its
# start makes window.pptHtml; a view that has not taken the page in yet answers for an empty document, about:blank),
# did the block at its end run (it marks the body), does the page hold the way to the host (kept by the block at
# its start), how far is the document, and what is its address.
$probeJs = '(function(){try{var b=document.body,o=String(location.origin||"");return "head="+(window.pptHtml?1:0)+" tail="+((b&&b.getAttribute("data-ih-ready")==="1")?1:0)+" way="+(window.__ihWv?1:0)+" state="+document.readyState+" at="+encodeURI(((o===""||o==="null")?location.protocol:o)+location.pathname).slice(0,90);}catch(e){return "error "+e.message;}})()'
# The reason such an answer gives (see the header; '' = no answer that can be read) ...
function WhyOf([string]$said) {
  if ($said -notmatch '^head=([01]) tail=([01]) way=[01] state=(\w+) at=(\S*)$') { return '' }
  if ($Matches[1] -eq '0') { if ($Matches[4] -match '^about:') { return 'no-page' }; return 'elsewhere' }
  if ($Matches[2] -eq '1') { return 'no-ready' }
  return 'not-finished'
}
# ... and whether waiting can still cure it ($info: the answer of the page)
function WhyIsFinal([string]$why, [string]$info) { return ($why -eq 'slide-gone' -or $why -eq 'elsewhere' -or ($why -eq 'not-finished' -and $info -match ' state=complete ')) }
# "fps|longest frame ms|frames over 34 ms|frames" -> object (or $null when the page has no counter)
function ReadFps([int]$page) {
  $r = PageEval $page 'window.__ihFps ? window.__ihFps(0) : ""'
  if ($r -notmatch '^(\d+)\|(\d+)\|(\d+)\|(\d+)$') { return $null }
  if ([int]$Matches[4] -lt 3) { return $null }
  return [pscustomobject]@{ fps = [int]$Matches[1]; worst = [int]$Matches[2]; slow = [int]$Matches[3]; frames = [int]$Matches[4] }
}
# ---- input for a page of the modern engine: through the browser's developer protocol, in CSS px of the page
function Num([double]$v) { return [Math]::Round($v, 1).ToString([Globalization.CultureInfo]::InvariantCulture) }
function Cdp([int]$page, [string]$method, [string]$json) { return [string](Invoke-HdMacro $app $pres 'InlineHtml_Cdp' @($page, $method, $json)) }
function MMouse([int]$page, [string]$type, [double]$x, [double]$y, [bool]$down) {
  $moving = ($type -eq 'mouseMoved')
  $button = if ($moving -and -not $down) { 'none' } else { 'left' }
  $buttons = if ($type -eq 'mouseReleased' -or ($moving -and -not $down)) { 0 } else { 1 }
  $j = '{"type":"' + $type + '","x":' + (Num $x) + ',"y":' + (Num $y) + ',"button":"' + $button + '","buttons":' + $buttons + ',"clickCount":' + $(if ($moving) { 0 } else { 1 }) + '}'
  [void](Cdp $page 'Input.dispatchMouseEvent' $j)
}
function MClick([int]$page, [double]$x, [double]$y, [int]$holdMs) {
  MMouse $page 'mouseMoved' $x $y $false; Start-Sleep -Milliseconds 40
  MMouse $page 'mousePressed' $x $y $true; Start-Sleep -Milliseconds ([Math]::Max(40, $holdMs))
  MMouse $page 'mouseReleased' $x $y $false
}
function MDrag([int]$page, [double]$x, [double]$y, [double]$x2, [double]$y2, [int]$steps, [int]$stepMs, [int]$holdMs) {
  MMouse $page 'mouseMoved' $x $y $false; Start-Sleep -Milliseconds 40
  MMouse $page 'mousePressed' $x $y $true; Start-Sleep -Milliseconds ([Math]::Max(40, $holdMs))
  for ($q = 1; $q -le $steps; $q++) { MMouse $page 'mouseMoved' ($x + ($x2 - $x) * $q / $steps) ($y + ($y2 - $y) * $q / $steps) $true; Start-Sleep -Milliseconds $stepMs }
  MMouse $page 'mouseReleased' $x2 $y2 $false
}
function MKey([int]$page, [int]$vk) {
  [void](Cdp $page 'Input.dispatchKeyEvent' ('{"type":"rawKeyDown","windowsVirtualKeyCode":' + $vk + ',"nativeVirtualKeyCode":' + $vk + '}'))
  Start-Sleep -Milliseconds 30
  [void](Cdp $page 'Input.dispatchKeyEvent' ('{"type":"keyUp","windowsVirtualKeyCode":' + $vk + ',"nativeVirtualKeyCode":' + $vk + '}'))
}
function MWheel([int]$page, [double]$x, [double]$y, [double]$dy) {
  MMouse $page 'mouseMoved' $x $y $false; Start-Sleep -Milliseconds 30
  [void](Cdp $page 'Input.dispatchMouseEvent' ('{"type":"mouseWheel","x":' + (Num $x) + ',"y":' + (Num $y) + ',"deltaX":0,"deltaY":' + (Num $dy) + '}'))
}
function MText([int]$page, [string]$text) { [void](Cdp $page 'Input.insertText' ('{"text":' + (ConvertTo-Json $text -Compress) + '}')) }
try {
  $app = Get-HdApp
  Close-HdExtra $app
  $attempt = 1; if ($A.attempt) { $attempt = [int]$A.attempt }
  $storage = ''
  if ([string]$A.engine -ne 'classic') { $storage = Clear-BuildBrowserData; L "browser data of the build profile: $storage" }
  try { $oldSec = $app.AutomationSecurity; $app.AutomationSecurity = 1 } catch {}
  $keep = [bool]$A.keep
  $stage = 'opening the presentation'
  $pres = $app.Presentations.Open([string]$A.file, $(if ($keep) { 0 } else { -1 }), 0, -1)
  Start-Sleep -Milliseconds 800
  # which engine the show may use: a tag of the presentation (set here in memory only) asks for another one.
  # (No macro is called before the show: a call that early, while PowerPoint is still loading the code, fails
  # and was seen to leave every later call failing as well.)
  try { $pres.Tags.Delete('HtmlEngine') } catch {}
  if (@('classic', 'runtime') -contains [string]$A.engine) { [void]$pres.Tags.Add('HtmlEngine', [string]$A.engine) }
  $noClassic = @(); if ($A.noClassic) { $noClassic = @($A.noClassic | ForEach-Object { [int]$_ }) }
  $modern = $false; $browser = ''
  $targets = @()
  for ($i = 1; $i -le $pres.Slides.Count; $i++) {
    $tag = ''; try { $tag = [string]$pres.Slides.Item($i).Tags.Item('HtmlPage') } catch {}
    if ($tag) { $sid = 0; try { $sid = [int]$pres.Slides.Item($i).SlideID } catch {}; $targets += [pscustomobject]@{ slide = $i; page = [int]$tag; id = $sid } }
  }
  $slidesAtStart = [int]$pres.Slides.Count; $slideCount = $slidesAtStart
  if ($A.only) { $only = @($A.only | ForEach-Object { [int]$_ }); $targets = @($targets | Where-Object { $only -contains $_.slide }) }
  $showType = 1; if ($A.showType) { $showType = [int]$A.showType }
  $maxW = 1600; if ($A.maxShotWidth) { $maxW = [int]$A.maxShotWidth }
  $perf = $true; if ($A.perf -ne $null -and -not [bool]$A.perf) { $perf = $false }
  $stage = 'starting the slide show'
  $ss = $pres.SlideShowSettings; $ss.ShowType = $showType
  $startClock = [Diagnostics.Stopwatch]::StartNew()
  $w = $ss.Run()
  Start-Sleep -Milliseconds 2500
  $sw = ShowWin
  if (-not $sw) { throw 'the slide show window did not appear' }
  $showDesc = [DeskKit.Desk]::Describe($script:HdDesk, $sw.Hwnd)
  # maintenance hook: the show ends behind the script's back, as when the show window is lost on a busy PC
  if ([string]$env:PPTHTML_TEST_LOSE -match '^\d+$' -and $attempt -le [int]$env:PPTHTML_TEST_LOSE) { L "PPTHTML_TEST_LOSE: ending the show behind the test (attempt $attempt)"; try { $app.SlideShowWindows.Item(1).View.Exit() } catch {}; Start-Sleep -Milliseconds 800 }
  $results = @(); $firstLive = 0.0
  # the slides to visit, in order; a slide that is not live in time is put at the end once more (second = $true)
  $visits = New-Object Collections.ArrayList
  foreach ($t0 in $targets) { [void]$visits.Add([pscustomobject]@{ slide = $t0.slide; page = $t0.page; id = $t0.id; second = $false; since = $null; index = -1 }) }
  $revisits = 0
  $deadRun = 0; $deadMax = 0     # visits in a row that found no live page (now, and the longest such run)
  $mute = 0                      # pages in a row that were asked why they are not live and did not answer
  for ($vi = 0; $vi -lt $visits.Count; $vi++) {
    $t = $visits[$vi]
    $stage = "showing slide $($t.slide)$(if ($t.second) { ' (second visit)' })"
    # where the slide is now: a page tested before this one may have added slides in front of it (see the header)
    $now = SlideNow $t; $gone = ($now -lt 1)
    if ($gone) { L "slide $($t.slide): its slide is no longer in the deck ($slidesAtStart slides when the test began, $slideCount now)" }
    else {
      if ($now -ne $t.slide) { L "slide $($t.slide): it is slide $now of the show now ($slidesAtStart slides when the test began, $slideCount now)" }
      try { if ($w.View.Slide.SlideIndex -ne $now) { $w.View.GotoSlide($now) } } catch { $w.View.GotoSlide($now) }
    }
    $ie = $null; $status = ''; $early = ''
    $clock = [Diagnostics.Stopwatch]::StartNew()
    if (-not $t.second) { $t.since = [Diagnostics.Stopwatch]::StartNew() }
    # maintenance hook: this slide counts as "not live in time" on its first visit
    # (PPTHTML_TEST_DEAD: the slides named there count as not live on every visit)
    $simDead = (@(([string]$env:PPTHTML_TEST_DEAD) -split '[,\s]+' | Where-Object { $_ }) -contains [string]$t.slide)
    $simSlow = ($simDead -or (-not $t.second -and (@(([string]$env:PPTHTML_TEST_SLOW) -split '[,\s]+' | Where-Object { $_ }) -contains [string]$t.slide)))
    # Two visits in a row that found no live page: the page engine or the whole PC is stalled (seen on a PC with 200
    # browser processes and 4 GB of 32 free: the second page needed 9 minutes). Waiting 20 s for every further slide,
    # and again on its second visit, then only keeps the hidden PowerPoint busy (14 minutes for 7 slides, with other
    # builds waiting behind it). So each further visit gets 5 s, until a page comes alive again.
    $limitSec = 20; if ($deadRun -ge 2) { $limitSec = 5; L "slide $($t.slide): given $limitSec s ($deadRun visits in a row found no live page)" }
    if ($simSlow) { L "PPTHTML_TEST_$(if ($simDead) { 'DEAD' } else { 'SLOW' }): slide $($t.slide) is treated as not live on this visit"; Start-Sleep -Milliseconds 1200; $status = ((Invoke-HdMacro $app $pres 'InlineHtml_Status') -split "`r`n")[0]; $modern = ($status -match ' engine=modern ') }
    if ($gone -and -not $simSlow) { $status = ((Invoke-HdMacro $app $pres 'InlineHtml_Status') -split "`r`n")[0]; $modern = ($status -match ' engine=modern ') }
    while (-not $simSlow -and -not $gone -and $clock.Elapsed.TotalSeconds -lt $limitSec) {
      Start-Sleep -Milliseconds 400
      $status = ((Invoke-HdMacro $app $pres 'InlineHtml_Status') -split "`r`n")[0]
      $modern = ($status -match ' engine=modern ')
      if ($status -match (' cur=' + $t.page + ' ') -and $status -match ' shown=True ') {
        if ($modern) { if ($status -match (' p' + $t.page + '\[alive,hooked')) { $ie = @{ modern = $true; w = 0 }; break } }
        else { $ie = CurIe $sw; if ($ie) { break } }
      }
      # the classic engine has nothing to show for this page: its still picture is all there will be
      if (-not $modern -and $noClassic -contains $t.page -and $clock.Elapsed.TotalSeconds -gt 4) { break }
      # A page of the modern engine that has been silent for 8 s is asked once while the test waits: when its view
      # holds another document, or its document is complete without the block at its end, waiting longer is no use.
      if ($modern -and -not $early -and $mute -lt 2 -and $limitSec -gt 8 -and $clock.Elapsed.TotalSeconds -ge 8 -and $status -match (' p' + $t.page + '\[loading\b')) {
        $early = '-'; try { $heard = PageEval $t.page $probeJs; if ($heard) { $early = $heard } } catch {}
        L "slide $($t.slide): silent for 8 s, asked why: $(if ($early -eq '-') { 'no answer in time' } else { $early })"
        if (WhyIsFinal (WhyOf $early) $early) { break }
      }
    }
    # (A page that was asked while the test waited and did not answer in time answers late, perhaps while this page
    # or another one is asked the next thing. The host drops such an answer: every question has a number there, and
    # an answer is kept only for the question that still waits for it. The status line counts them as late=N.)
    $waitedSec = [int][Math]::Round($clock.Elapsed.TotalSeconds)                                             # this visit waited so long
    $sinceSec = 0; if ($t.since) { $sinceSec = [int][Math]::Round($t.since.Elapsed.TotalSeconds) }             # since the first visit began
    if ($modern -and $ie -and -not $browser) { $browser = PageEval $t.page '(navigator.userAgent.match(/Edg\/(\d+)/)||[0,""])[1]' }
    if ($firstLive -eq 0 -and $ie) { $firstLive = [Math]::Round($startClock.Elapsed.TotalSeconds, 1) }
    Start-Sleep -Milliseconds 700
    $pageInfo = ''
    if ($status -match (' p' + $t.page + '\[([^\]]*)\]')) { $pageInfo = $Matches[1] }
    $view = ''; if ($pageInfo -match 'view=(\d+x\d+)') { $view = $Matches[1] }
    $docMode = 0; if ($pageInfo -match ' mode=(\d+)') { $docMode = [int]$Matches[1] }
    $err = ''; if ($pageInfo -match 'ERR\{(.*)\}') { $err = $Matches[1] }
    $attach = 0; if ($status -match ' mode=(\d) ') { $attach = [int]$Matches[1] }
    $k = 0.0; if ($ie -and $view -match '^(\d+)x') { $k = $ie.w / [double]$Matches[1] }
    if ($modern -and $ie) { $k = 1.0 }     # the developer protocol takes CSS px of the page
    # Why the page is not live, where that can be told (see the header). A page of the modern engine that was
    # loaded and never said "ready" is asked itself: a page that answers is no stalled engine and no busy PC.
    $why = ''; $whyInfo = ''
    if (-not $ie -and -not $simSlow) {
      $shownId = 0; $shownAt = 0; try { $shownId = [int]$w.View.Slide.SlideID; $shownAt = [int]$w.View.Slide.SlideIndex } catch {}
      if ($gone) { $why = 'slide-gone' }
      elseif ([int]$t.id -gt 0 -and $shownId -gt 0 -and $shownId -ne [int]$t.id) { $why = 'not-shown'; $whyInfo = "the test asked for slide $now of the show, the show is on slide $shownAt" }
      elseif ($modern -and $pageInfo -match '^loading\b') {
        # (after two pages in a row without an answer the next ones are not asked: each question waits up to 8 s)
        if ($mute -ge 2) { $why = 'no-answer'; $whyInfo = 'not asked: the two pages before it did not answer' }
        else {
          # (asked a second time when no answer comes: a question was seen to get lost, once in six, on a page that
          # answered the next one at once)
          $said = ''; $asked = [Diagnostics.Stopwatch]::StartNew()
          if (WhyIsFinal (WhyOf $early) $early) { $said = $early }     # it said so while the test waited
          else { foreach ($ask in 1, 2) { try { $said = PageEval $t.page $probeJs } catch { $said = 'the question failed: ' + $_.Exception.Message }; if (WhyOf $said) { break } } }
          $why = WhyOf $said
          if ($why) { $mute = 0; $whyInfo = $said }
          else { $mute++; $why = 'no-answer'; $whyInfo = "asked for $([Math]::Round($asked.Elapsed.TotalSeconds, 1)) s" + $(if ($said) { ': ' + $(if ($said.Length -gt 120) { $said.Substring(0, 120) } else { $said }) }) }
        }
      }
      if ($why) { L "slide $($t.slide): not live: $why $(if ($whyInfo) { "($whyInfo)" })" }
    }
    # one that waiting does not cure; a fault with a name (no stalled engine, no busy PC); and one in which the
    # view of this page showed that the engine works
    $final = WhyIsFinal $why $whyInfo
    $named = ($final -or $why -eq 'not-shown' -or $why -eq 'no-ready')
    $answers = ($why -eq 'elsewhere' -or $why -eq 'no-ready' -or ($why -eq 'not-finished' -and $final))
    # how smoothly the page appears: the entrance is played once more with the frame counter running
    $appear = $null; $act = $null
    if ($perf -and $ie) {
      if ((PageEval $t.page 'window.__ihFps ? window.__ihFps(1) : ""') -eq 'started') {
        # as the host does it when the slide comes up: the function of the page, then the "pptshow" event (the harness
        # of the page does both in window.__ihReplay). With the function alone, a page that plays its entrance on the
        # event was measured standing still.
        [void](PageEval $t.page 'window.__ihReplay ? (window.__ihReplay(), "ok") : (typeof window.pptHtmlOnShow === "function" ? (window.pptHtmlOnShow(), "ok") : "none")')
        Start-Sleep -Milliseconds 1700
        $appear = ReadFps $t.page
      }
    }
    # test actions for this slide, in the order given (canvas coordinates); the picture is taken after the last one
    $actions = @($A.click | Where-Object { $_ -and [int]$_.slide -eq $t.slide })
    $clicks = 0; $evals = @()
    if ($actions.Count -gt 0 -and $ie -and $k -gt 0) {
      if ($perf) { [void](PageEval $t.page 'window.__ihFps ? window.__ihFps(1) : ""') }
      foreach ($c in $actions) {
        $wait = 900; if ($c.wait -ne $null) { $wait = [int]$c.wait }
        $x = 0; $y = 0
        if ($c.x -ne $null) { $x = [int]([double]$c.x * $k); $y = [int]([double]$c.y * $k) }
        if ($c.eval) { $evals += ("{0} => {1}" -f [string]$c.eval, (PageEval $t.page ([string]$c.eval))) }
        elseif ($modern) {
          if ($c.wheel -ne $null) { MWheel $t.page ([double]$c.x) ([double]$c.y) ([double]$c.wheel) }
          elseif ($c.text -ne $null) { MText $t.page ([string]$c.text) }
          elseif ($c.key -ne $null) { MKey $t.page ([int]$c.key) }
          elseif ($c.to) { $hold = 60; if ($c.hold -ne $null) { $hold = [int]$c.hold }; MDrag $t.page ([double]$c.x) ([double]$c.y) ([double]@($c.to)[0]) ([double]@($c.to)[1]) 18 16 $hold }
          elseif ($c.hold -ne $null) { MClick $t.page ([double]$c.x) ([double]$c.y) ([int]$c.hold) }
          else { MClick $t.page ([double]$c.x) ([double]$c.y) 60 }
        }
        elseif ($c.text -ne $null) { [void][DeskKit.Desk]::PostText($script:HdDesk, $ie.h, [string]$c.text) }
        elseif ($c.key -ne $null) { [void][DeskKit.Desk]::PostKey($script:HdDesk, $ie.h, [int]$c.key) }
        elseif ($c.to) {
          $hold = 60; if ($c.hold -ne $null) { $hold = [int]$c.hold }
          [void][DeskKit.Desk]::PostDragSlow($script:HdDesk, $ie.h, $x, $y, [int]([double]@($c.to)[0] * $k), [int]([double]@($c.to)[1] * $k), 18, 16, $hold)
        }
        elseif ($c.hold -ne $null) { [void][DeskKit.Desk]::PostHold($script:HdDesk, $ie.h, $x, $y, [int]$c.hold) }
        else { [void][DeskKit.Desk]::PostClick($script:HdDesk, $ie.h, $x, $y) }
        Start-Sleep -Milliseconds $wait
        $clicks++
      }
      if ($perf) { $act = ReadFps $t.page }
      # script errors raised by the handlers show up in the status only now
      $status = ((Invoke-HdMacro $app $pres 'InlineHtml_Status') -split "`r`n")[0]
      if ($status -match (' p' + $t.page + '\[([^\]]*)\]')) { $pageInfo = $Matches[1] }
      $err = ''; if ($pageInfo -match 'ERR\{(.*)\}') { $err = $Matches[1] }
    }
    # the design kit switches the motion of a page off when the page is slow while it appears (class ph-lite): the
    # frame numbers of such a page are those of a page standing still, and the report has to say so
    $lite = $false
    if ($ie) { try { $lite = ((PageEval $t.page '/(^|\s)ph-lite(\s|$)/.test(document.documentElement.className) ? "1" : "0"') -eq '1') } catch {} }
    $shot = Join-Path ([string]$A.shotsDir) ("show_slide_{0:D2}.png" -f $t.slide)
    $shotOk = $false
    try { $shotOk = [bool](Save-HdShot $sw.Hwnd $shot 2) } catch { L "shot failed: $($_.Exception.Message)" }
    $live = ([bool]$ie -and $pageInfo -match '^alive,hooked')
    # The browser's own picture of the page (the modern engine draws in a process of its own). It is taken right
    # after the window capture, before either is made smaller, so that the two show nearly the same moment; and
    # once more (.again.png, not kept): the caller compares the three to tell "the window capture misses layers"
    # from "the page moved in between".
    $own = ''; $own2 = ''
    if ($modern -and $live) {
      $own = Join-Path ([string]$A.shotsDir) ("page_slide_{0:D2}.png" -f $t.slide)
      try { if ((Invoke-HdMacro $app $pres 'InlineHtml_Snap' @($t.page, $own)) -ne 'ok') { $own = '' } } catch { $own = ''; L "own picture failed: $($_.Exception.Message)" }
      if ($own -and $shotOk) {
        $own2 = Join-Path ([string]$A.shotsDir) ("page_slide_{0:D2}.again.png" -f $t.slide)
        try { if ((Invoke-HdMacro $app $pres 'InlineHtml_Snap' @($t.page, $own2)) -ne 'ok') { $own2 = '' } } catch { $own2 = '' }
      }
    }
    if ($shotOk) { try { [void](Shrink $shot $maxW) } catch { L "shot failed: $($_.Exception.Message)" } }
    if ($own) { try { [void](Shrink $own $maxW) } catch { $own = ''; L "own picture failed: $($_.Exception.Message)" } }
    if ($own2) { try { [void](Shrink $own2 640) } catch { $own2 = '' } }
    # what the page has stored in the presentation so far (edits, kept values): characters in its slide tags
    $stateChars = 0
    $at = SlideNow $t
    for ($q = 0; $q -lt 200 -and $at -ge 1; $q++) { $piece = ''; try { $piece = [string]$pres.Slides.Item($at).Tags.Item('HtmlState' + $q) } catch {}; if (-not $piece) { break }; $stateChars += $piece.Length }
    # slides the deck gained (or lost) during this visit: a page drew PowerPoint shapes on a new slide
    $added = 0; $count = 0; try { $count = [int]$pres.Slides.Count } catch {}
    if ($count -gt 0 -and $count -ne $slideCount) { $added = $count - $slideCount; L "slide $($t.slide): the deck had $slideCount slides before this visit and has $count now"; $slideCount = $count }
    $one = [pscustomobject][ordered]@{ slide = $t.slide; page = $t.page; live = $live; engine = $(if ($modern) { 'modern' } else { 'classic' }); pagePicture = $own; pagePicture2 = $own2; view = $view; docMode = $docMode; attachMode = $attach; errors = $err; clicks = $clicks
      slideInShow = $now; slidesAdded = $added; why = $(if ($live) { '' } else { $why }); whyInfo = $(if ($live) { '' } else { $whyInfo })
      appearFps = $(if ($appear) { $appear.fps } else { 0 }); appearWorstMs = $(if ($appear) { $appear.worst } else { 0 })
      actionFps = $(if ($act) { $act.fps } else { 0 }); actionWorstMs = $(if ($act) { $act.worst } else { 0 })
      evals = @($evals); stateChars = $stateChars; shot = $(if ($shotOk) { $shot } else { '' })
      secondVisit = [bool]$t.second; slowSec = $(if ($t.second) { $sinceSec } else { 0 }); waitLimitSec = $limitSec; lite = $lite }
    # (a page the classic engine has no document for is a still picture by design: it does not count)
    # (nor does a fault with a name; a page whose view answered for a loaded document shows that the engine is not stalled)
    if ($live -or $answers) { $deadRun = 0 }
    elseif (-not $named -and ($modern -or $noClassic -notcontains $t.page)) { $deadRun++; if ($deadRun -gt $deadMax) { $deadMax = $deadRun } }
    L ("slide {0} (page {1}){11}: live={2} view={3} docMode={4} attach={5} errors=[{6}] appear={7}fps/{8}ms actions={9}fps/{10}ms" -f $t.slide, $t.page, $live, $view, $docMode, $attach, $err, $(if ($appear) { $appear.fps } else { '-' }), $(if ($appear) { $appear.worst } else { '-' }), $(if ($act) { $act.fps } else { '-' }), $(if ($act) { $act.worst } else { '-' }), $(if ($t.second) { " second visit after $($one.slowSec) s" } else { '' }))
    if ($t.second) { $one.slidesAdded = [int]$one.slidesAdded + [int]$results[$t.index].slidesAdded; $results[$t.index] = $one }
    else {
      $results += $one
      # Not live in time: before that is called NOT LIVE the slide is seen once more, after the others. Only when
      # the host code answers at all (with macros off nothing ever comes alive), not for a page the classic
      # engine has no document for, and not for a page that waiting does not bring alive ($final).
      $hostUp = ($status -match '^pages=\d+ up=')
      $nothingToShow = (-not $modern -and $noClassic -contains $t.page)
      if (-not $live -and $hostUp -and -not $nothingToShow -and -not $final -and $revisits -lt 6) {
        $revisits++
        [void]$visits.Add([pscustomobject]@{ slide = $t.slide; page = $t.page; id = $t.id; second = $true; since = $t.since; index = ($results.Count - 1) })
        L "slide $($t.slide): not live after $waitedSec s; it will be visited once more after the other slides"
      }
    }
  }
  $stage = 'ending the slide show'
  $full = Invoke-HdMacro $app $pres 'InlineHtml_Status'
  $engineNow = [string](Invoke-HdMacro $app $pres 'InlineHtml_Engine')
  $engineWhy = ''; if ($full -match 'engine classic: ([^\r\n]*)') { $engineWhy = $Matches[1].Trim() }
  $w.View.Exit(); $w = $null
  Start-Sleep -Milliseconds 1200
  # the host may still be drawing the stills of pages that stored something: wait until it has gone
  $endClock = [Diagnostics.Stopwatch]::StartNew(); $endStatus = ''
  while ($endClock.Elapsed.TotalSeconds -lt (20 + 6 * $targets.Count)) {
    try { $endStatus = [string](Invoke-HdMacro $app $pres 'InlineHtml_Status') } catch { $endStatus = '' }
    if ($endStatus -match '^pages=\d+ up=False ') { break }
    Start-Sleep -Milliseconds 300
  }
  $stillLog = @(($endStatus -split "`r`n") | Where-Object { $_ -match ' still' }) -join ' | '
  if ($stillLog) { L "stills: $stillLog" }
  if ([bool]$A.stills) {
    foreach ($t in $targets) {
      $sf = Join-Path ([string]$A.shotsDir) ("still_after_{0:D2}.png" -f $t.slide)
      try { $pres.Slides.Item((SlideNow $t)).Export($sf, 'PNG', 1600, [int](1600 * $pres.PageSetup.SlideHeight / $pres.PageSetup.SlideWidth)) } catch { L "still export failed: $($_.Exception.Message)" }
    }
  }
  if ($keep) { $pres.Save(); L 'saved (keep)' }
  # only the pages of this (hidden) PowerPoint: another PowerPoint of the user may be running a show of its own
  $myPid = 0; try { $myPid = [int](Get-HdPid) } catch {}
  $pat = 'ppthtml_*.html'; if ($myPid) { $pat = 'ppthtml_' + $myPid + '_*.html' }
  $left = @(Get-ChildItem -Path (Join-Path $env:TEMP $pat) -ErrorAction SilentlyContinue).Count
  if ($myPid) { $left += @(Get-ChildItem -Path (Join-Path $env:TEMP ('ppthtml_' + $myPid + '_m')) -File -ErrorAction SilentlyContinue).Count }
  $after = ((Invoke-HdMacro $app $pres 'InlineHtml_Status') -split "`r`n")[0]
  L "show window: $showDesc"
  L "status log: $full"
  L "after the show: $after ; temp pages left: $left"
  Write-JsonFile $A.result ([ordered]@{ engine = $engineNow; engineWhy = $engineWhy; browser = $browser; slides = @($results); showWindow = $showDesc; statusLog = $full; tempLeft = $left; firstLiveSec = $firstLive; stills = $stillLog; storage = $storage; attempt = $attempt; revisited = $revisits; deadRun = $deadMax; slidesAtStart = $slidesAtStart; slidesAtEnd = $slideCount })
} catch {
  # Whatever ends up here is a failure of the host side (PowerPoint, the presentation object, the show window):
  # what a page does wrong is reported per slide above and never throws.
  L "ERROR while ${stage}: $($_.Exception.Message) $($_.InvocationInfo.PositionMessage)"
  Write-JsonFile $A.result ([ordered]@{ error = "while ${stage}: $($_.Exception.Message)"; stage = $stage; hostSide = $true })
} finally {
  try { if ($app.SlideShowWindows.Count -gt 0) { $app.SlideShowWindows.Item(1).View.Exit(); Start-Sleep -Milliseconds 800 } } catch {}
  try { if ($pres) { $pres.Saved = -1; $pres.Close() } } catch {}
  try { if ($app -and $oldSec -ne $null) { $app.AutomationSecurity = $oldSec } } catch {}
}
