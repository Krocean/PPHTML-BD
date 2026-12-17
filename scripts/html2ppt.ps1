param(
  [string]$Job,            # job file (JSON, UTF-8): see references\job-file.md. Use it for anything beyond the simplest case.
  [string]$Html,           # simple form: one HTML file, or several separated by | (each becomes one full slide)
  [string]$Deck,           # existing presentation to put pages on (places marked {{html:file.html}}, or pages from the job file)
  [string]$Out,            # result (.pptm). Default: next to the deck / first HTML file.
  [string]$HtmlDir,        # folder that {{html:...}} markers and relative html paths refer to (default: the deck's / job file's folder)
  [string]$SlideSize = '16:9',   # for a new presentation: 16:9, 4:3 or WIDTHxHEIGHT in points
  [switch]$Web,            # also write the single-file web version (opens in any browser, no macros)
  [switch]$Share,          # also make a share folder + zip: .pptm, web version, a short read-me
  [switch]$Force,          # build even though the checks found problems
  [switch]$NoTest,         # skip the slide show test
  [switch]$KeepHidden,     # leave the hidden PowerPoint running afterwards
  [int]$SettleMs = -1,     # wait before the still picture of a page is taken (default 1500; job file: settleMs)
  [string]$Engine = '',    # which engine shows the pages in the slide show (job file: engine):
                           #   auto (default)  the modern engine (Edge WebView2): pages run exactly as written; plus, where the page allows it,
                           #                   a converted copy for the classic engine (Internet Explorer 11) for PCs without WebView2
                           #   modern          the modern engine only (faster build; PCs without WebView2 show the still pictures)
                           #   classic         the classic engine only (as before version 3: pages are converted for IE11 and checked against its rules)
  [switch]$TestFallback,   # engine auto: run the slide show test a second time with the classic engine (job file: testFallback)
  [string]$Convert = '',   # classic engine: auto (default): pages that use modern CSS / JavaScript are converted for IE11 automatically; always; never (job file: convert)
  [string]$Fonts = '',     # auto (default): the fonts a page uses are embedded in it; off (job file: fonts)
  [string]$Images = '',    # auto (default): large pictures are scaled down / stored as JPEG while they are pulled in; keep (job file: images)
  [switch]$Portable,       # embed native interactive content blocks only, no macros (job file: portable)
  [switch]$NoMac,          # do not write the second file, <name>_Mac.pptm, for PowerPoint for Mac (job file: "mac": false)
  [switch]$OneFile,        # one .pptm for Windows and Mac instead of two files (job file: oneFile). A PowerPoint for Windows
                           #   without Microsoft 365 interactive content shows a message about an add-in over its pages
  [int]$QueueWaitSec = -1  # how long to wait for the turn when another ppt-html command is using the hidden PowerPoint
                           #   (default 240, or the environment variable PPTHTML_QUEUE_WAIT). When the turn does not come in
                           #   that time, nothing is started: one line starting with BUSY, exit code 75. Run the same command again.
)
# The result is <name>.pptm for Windows and, next to it, <name>_Mac.pptm (needs Python 3.9+ on the build PC) with the
# same pages as interactive content blocks, the only thing PowerPoint for Mac runs. They are two files because
# PowerPoint for Windows takes such a block for an add-in (native_slides.py, mac_path).
# HTML -> PowerPoint: puts HTML pages on slides so that they are live (clickable, animated) during the slide show.
# The result is one self-contained .pptm; nothing is installed and no server runs. In the show the pages run in
# the engine of Microsoft Edge (WebView2, part of Windows 11 and of current Windows 10 / Office), so a page may
# use whatever a current browser offers; the classic engine (Internet Explorer 11) is the fallback.
# Exit codes: 0 done; 2 the pages need fixing (see the report); 3 the presentation / this PC cannot be used as
# asked; 4 built, but the slide show test did not see the live page; 1 unexpected error;
# 75 BUSY: another ppt-html command was using the hidden PowerPoint for longer than -QueueWaitSec; nothing was started.
$ErrorActionPreference = 'Stop'
$PictureScale = 2     # still pictures are rendered at this multiple of the canvas (job file: pictureScale, 1-4)
$ShotWidth = 1600    # slide show test pictures are shrunk to this width (job file: shotWidth; 8000 keeps the original size)
. (Join-Path $PSScriptRoot 'lib\common.ps1')
if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }   # PowerShell 7 (pwsh): lib\common.ps1 has said what to run instead
. (Join-Path $PSScriptRoot 'lib\pages.ps1')
. (Join-Path $PSScriptRoot 'lib\modern.ps1')
Initialize-Console
# There is one hidden PowerPoint per PC: the commands that use it take turns (lib\common.ps1, Enter-HdQueue).
$queue = Enter-HdQueue $QueueWaitSec 'html2ppt.ps1'
if (-not $queue.Got) { Say $queue.Message; exit 75 }
$exit = 0
$hdStarted = $false
$work = New-WorkDir 'html2ppt'
$Res = [ordered]@{ ok = $false; out = ''; web = ''; webCheck = $null; shareFolder = ''; shareZip = ''; workDir = $work; engine = ''; pages = @(); notes = @(); warnings = @() }
if ($queue.Message) { $Res.notes += $queue.Message; Say $queue.Message }
function Note([string]$s) { $script:Res.notes += $s; Say "  $s" }
function Warn([string]$s) { $script:Res.warnings += $s; Say "  WARNING: $s" }
function Fail([int]$code, [string]$msg) { $script:exit = $code; throw $msg }
# What the show test found out about a page that is not live (lib\show_test.ps1: why, whyInfo), as a sentence that
# says what to look for. $t: the result of that slide, $all: the result of the whole test. '' = nothing is known.
function Get-WhyNotLive($t, $all) {
  $deck = "the deck had $([int]$all.slidesAtStart) slides when the test began and has $([int]$all.slidesAtEnd) now"
  $loaded = "the page engine was given the page, but the page never told PowerPoint that it is ready (""wv-go $([int]$t.page)"" without ""wv-ready $([int]$t.page)"" in the host log). "
  switch ([string]$t.why) {
    'slide-gone' { return "its slide is no longer in the deck of the test ($deck): something removed it during the show, so the page could not be visited. The .pptm is as it was built." }
    'not-shown' { return "the slide show did not go to the slide of this page ($([string]$t.whyInfo); $deck). The show or the deck changed under the test: that, and not a busy PC, is why the page was not seen." }
    'not-finished' {
      $state = ''; if ([string]$t.whyInfo -match 'state=(\w+)') { $state = $Matches[1] }
      if ($state -eq 'complete') { return $loaded + 'The page itself answers, and the block the build adds before the end of the page did not run (document.readyState: complete). Look for what cuts the page short: document.write() or document.open() while or after the page loads, or a tag left open (script, style, textarea, title, a comment) that swallows the end of the page. This is no slow PC.' }
      return $loaded + "The page itself answers, but it is still loading (document.readyState: $state), so the block the build adds before the end of the page has not run. Look for what holds the page back: a script or style sheet from the network that does not arrive, or a very large page on a slow PC."
    }
    'elsewhere' {
      $at = ''; if ([string]$t.whyInfo -match ' at=(\S+)$') { $at = $Matches[1] }
      $what = "another document than the page ($at)"; if ($at -match '^chrome-error:') { $what = "the error page of the engine instead of the page (an address that could not be opened)" }
      return $loaded + "Its view holds $what. A script of the page sent the view away in the slide show (location = ..., a form that was sent, a meta refresh), or the page itself could not be opened. That, and not a busy PC, is why the page is not live."
    }
    'no-ready' {
      if ([string]$t.whyInfo -match ' way=0 ') { return $loaded + 'The page itself answers and ran to its end, but it had no way to the host when it began (window.chrome.webview was not there): its "ready" could not be sent. This is no slow PC; the host log shows what the engine did.' }
      return $loaded + 'The page itself answers and ran to its end, and its "ready" still did not reach the host. This is no slow PC: the host log shows what did arrive.'
    }
    'no-page' { return $loaded + 'Its view has not taken the page in yet (it still holds an empty document): a page engine that is stalled, or a PC that is too busy.' }
    'no-answer' { return $loaded + 'The page does not answer either: a script of the page that never returns (an endless loop, a synchronous wait), or a page engine that is stalled. When other slides are live, it is this page.' }
  }
  return ''
}

try {
  $strings = Read-JsonFile (Join-Path $script:HdSkill 'assets\strings.json')

  # ---------------------------------------------------------------- what was asked
  $base = (Get-Location).ProviderPath
  $jobObj = $null
  if ($Job) {
    $jobPath = Resolve-UserPath $Job $base
    if (-not (Test-Path -LiteralPath $jobPath)) { Fail 3 "Job file not found: $jobPath" }
    $jobObj = Read-JsonFile $jobPath
    $base = Split-Path -Parent $jobPath
    if (-not $Deck -and $jobObj.deck) { $Deck = [string]$jobObj.deck }
    if (-not $Out -and $jobObj.out) { $Out = [string]$jobObj.out }
    if (-not $HtmlDir -and $jobObj.htmlDir) { $HtmlDir = [string]$jobObj.htmlDir }
    if ($jobObj.slideSize) { $SlideSize = [string]$jobObj.slideSize }
    if ($SettleMs -lt 0 -and $jobObj.settleMs -ne $null) { $SettleMs = [int]$jobObj.settleMs }
    if ($jobObj.pictureScale) { $PictureScale = [Math]::Max(1, [Math]::Min(4, [int]$jobObj.pictureScale)) }
    if ($jobObj.shotWidth -ne $null) { $ShotWidth = [int]$jobObj.shotWidth }
    if (-not $Convert -and $jobObj.convert -ne $null) { $Convert = [string]$jobObj.convert }
    if (-not $Fonts -and $jobObj.fonts -ne $null) { $Fonts = [string]$jobObj.fonts }
    if (-not $Images -and $jobObj.images -ne $null) { $Images = [string]$jobObj.images }
    if (-not $Engine -and $jobObj.engine -ne $null) { $Engine = [string]$jobObj.engine }
    if ($jobObj.testFallback) { $TestFallback = $true }
    if ($jobObj.web) { $Web = $true }
    if ($jobObj.share) { $Share = $true }
    if ($jobObj.portable) { $Portable = $true }
    if ($jobObj.mac -eq $false) { $NoMac = $true }
    if ($jobObj.oneFile) { $OneFile = $true }
  }
  if ($SettleMs -lt 0) { $SettleMs = 1500 }
  if (-not $Convert) { $Convert = 'auto' }; if ($Convert -eq 'True') { $Convert = 'auto' }; if ($Convert -eq 'False') { $Convert = 'never' }
  if (-not $Images) { $Images = 'auto' }; if (-not $Fonts) { $Fonts = 'auto' }; if ($Fonts -eq 'True') { $Fonts = 'auto' }; if ($Fonts -eq 'False') { $Fonts = 'off' }
  if (@('auto', 'always', 'never') -notcontains $Convert.ToLowerInvariant()) { Fail 3 "Unknown -Convert value '$Convert' (use auto, always or never)." }
  if (-not $Engine) { $Engine = 'auto' }; $Engine = $Engine.ToLowerInvariant()
  if ($Engine -eq 'webview2' -or $Engine -eq 'edge') { $Engine = 'modern' }; if ($Engine -eq 'ie11' -or $Engine -eq 'ie') { $Engine = 'classic' }
  if (@('auto', 'modern', 'classic') -notcontains $Engine) { Fail 3 "Unknown -Engine value '$Engine' (use auto, modern or classic)." }
  if ($Portable) {
    if ($Engine -eq 'classic' -or $TestFallback) { Fail 3 'Portable presentations use native content blocks. Use modern HTML and omit -TestFallback.' }
    $Engine = 'modern'
  }
  $python = $null; $pyArgs = @()
  if ($Out -match '_Mac(\.pptm)?$') { $OneFile = $true }      # asked for by the name of the file for the Mac: that one file
  if ($Portable -or $Deck -or (-not $NoMac -and $Engine -ne 'classic')) {
    $found = Find-Python
    if ($found) { $python = [string]$found.Exe; $pyArgs = @($found.Args) }
    if (-not $python -and $Portable) { Fail 3 'Install Python 3.9+ on the build computer (or set the environment variable PPTHTML_PYTHON to a python.exe) to create a portable PPTM. Viewers do not need Python.' }
  }
  # the file for PowerPoint for Mac (each page as an interactive content block on the same htmlArea)
  $macFinal = ''
  $macCopy = [bool]$python -and -not $Portable -and -not $NoMac -and $Engine -ne 'classic'
  if ($Share) { $Web = $true }
  $deckPath = Resolve-UserPath $Deck $base
  if ($deckPath -and -not (Test-Path -LiteralPath $deckPath)) { Fail 3 "Presentation not found: $deckPath" }
  $htmlBase = if ($HtmlDir) { Resolve-UserPath $HtmlDir $base } elseif ($jobObj) { $base } elseif ($deckPath) { Split-Path -Parent $deckPath } else { $base }

  $asked = @()    # { html, slide (int, 0 = new), area }
  if ($jobObj -and $jobObj.pages) {
    foreach ($p in @($jobObj.pages)) {
      if (-not $p.html) { Fail 3 'Job file: every page needs "html".' }
      $slide = 0
      if ($p.slide -ne $null -and "$($p.slide)" -ne 'new') { $slide = [int]$p.slide }
      $asked += [pscustomobject]@{ html = (Resolve-UserPath ([string]$p.html) $htmlBase); slide = $slide; area = $p.area }
    }
  }
  if ($Html) {
    foreach ($h in ($Html -split '\|')) { if ($h.Trim()) { $asked += [pscustomobject]@{ html = (Resolve-UserPath $h $base); slide = 0; area = $null } } }
  }

  # ---------------------------------------------------------------- the presentation
  $info = $null
  $deckCopy = ''
  if ($deckPath) {
    Say "[1/6] Reading the presentation (hidden PowerPoint) ..."
    try { Start-Hd | Out-Null } catch { Fail 3 "PowerPoint could not be started on this PC: $($_.Exception.Message)" }; $hdStarted = $true
    $deckCopy = Join-Path $work ('deck_in' + [IO.Path]::GetExtension($deckPath).ToLowerInvariant())
    $run = Invoke-HdChild -Script 'deck_stage.ps1' -WorkDir $work -Params @{ deck = $deckPath; copyTo = $deckCopy }
    if (-not $run.Ok) { Fail 3 (Format-ChildFailure $run 'Reading the presentation') }
    $info = $run.Result
    Note "$($info.name): $($info.slideCount) slides, $($info.slideWidth) x $($info.slideHeight) pt"
    if ($info.hasVba -and -not $info.inlineDeck) { Fail 3 'This presentation already contains macros of its own. Use a copy without macros to preserve the original project.' }
  } else {
    Say "[1/6] New presentation ..."
    $sw = 960.0; $sh = 540.0
    if ($SlideSize -eq '4:3') { $sw = 720.0; $sh = 540.0 }
    elseif ($SlideSize -match '^\s*(\d+(?:\.\d+)?)\s*[xX*]\s*(\d+(?:\.\d+)?)\s*$') { $sw = [double]$Matches[1]; $sh = [double]$Matches[2] }
    elseif ($SlideSize -ne '16:9') { Fail 3 "Unknown slide size '$SlideSize' (use 16:9, 4:3 or WIDTHxHEIGHT in points)." }
    $info = [pscustomobject]@{ name = ''; slideWidth = $sw; slideHeight = $sh; slideCount = 0; hasVba = $false; inlineDeck = $false; slides = @() }
  }
  $SW = [double]$info.slideWidth; $SH = [double]$info.slideHeight

  # ---------------------------------------------------------------- pages and their places
  function Resolve-Rect($spec) {
    $one = {
      param($v, [double]$total)
      if ($v -is [string] -and $v.Trim().EndsWith('%')) { return ([double]$v.Trim().TrimEnd('%')) / 100.0 * $total }
      return [double]$v
    }
    $l = & $one $spec.left $SW; $t = & $one $spec.top $SH; $w = & $one $spec.width $SW; $h = & $one $spec.height $SH
    if ($l -lt 0) { $l = 0 }; if ($t -lt 0) { $t = 0 }
    if ($l + $w -gt $SW) { $w = $SW - $l }; if ($t + $h -gt $SH) { $h = $SH - $t }
    if ($w -lt 40 -or $h -lt 40) { throw 'an area must be at least 40 x 40 pt and lie on the slide' }
    return @{ left = $l; top = $t; width = $w; height = $h }
  }
  $pages = @()
  $taken = @{}
  foreach ($a in $asked) {
    $pg = [ordered]@{ html = $a.html; slide = $a.slide; shapeId = 0; left = 0.0; top = 0.0; width = $SW; height = $SH; where = 'full slide' }
    if ($a.slide -gt 0) {
      if ($a.slide -gt [int]$info.slideCount) { Fail 3 "Page $($a.html): slide $($a.slide) does not exist (the presentation has $($info.slideCount) slides)." }
      if ($taken.ContainsKey($a.slide)) { Fail 3 "Slide $($a.slide) was given two pages; one page per slide." }
      $taken[$a.slide] = $true
      $sl = @($info.slides)[$a.slide - 1]
      $spot = @($sl.areas) | Select-Object -First 1
      $explicit = ($a.area -ne $null -and -not ($a.area -is [string]))
      if ($explicit) {
        try { $r = Resolve-Rect $a.area } catch { Fail 3 "Page $($a.html): $($_.Exception.Message)" }
        $pg.left = $r.left; $pg.top = $r.top; $pg.width = $r.width; $pg.height = $r.height; $pg.where = 'given area'
        if ($spot) { $pg.shapeId = [int]$spot.id }
      } elseif ($spot -and "$($a.area)" -ne 'full') {
        $pg.shapeId = [int]$spot.id; $pg.left = [double]$spot.left; $pg.top = [double]$spot.top; $pg.width = [double]$spot.width; $pg.height = [double]$spot.height
        $pg.where = if ($spot.kind -eq 'marker') { 'marked shape' } else { 'area of the earlier build' }
      } elseif ("$($a.area)" -eq 'marker') { Fail 3 "Page $($a.html): slide $($a.slide) has no shape marked {{html:...}}." }
    } elseif ($a.area -ne $null -and -not ($a.area -is [string])) {
      try { $r = Resolve-Rect $a.area } catch { Fail 3 "Page $($a.html): $($_.Exception.Message)" }
      $pg.left = $r.left; $pg.top = $r.top; $pg.width = $r.width; $pg.height = $r.height; $pg.where = 'given area'
    }
    $pages += [pscustomobject]$pg
  }
  # shapes marked {{html:file}} on slides that were not given a page explicitly
  foreach ($sl in @($info.slides)) {
    if ($taken.ContainsKey([int]$sl.index)) { continue }
    $spot = @($sl.areas | Where-Object { $_.kind -eq 'marker' }) | Select-Object -First 1
    if (-not $spot) {
      if (@($sl.areas | Where-Object { $_.kind -eq 'area' }).Count -gt 0) { Warn "Slide $($sl.index) had a live page in the earlier build but none was given now: it keeps its still picture only." }
      continue
    }
    if (@($sl.areas | Where-Object { $_.kind -eq 'marker' }).Count -gt 1) { Warn "Slide $($sl.index) has more than one marked shape; only the first is used (one page per slide)." }
    $taken[[int]$sl.index] = $true
    $pages += [pscustomobject][ordered]@{ html = (Resolve-UserPath ([string]$spot.file) $htmlBase); slide = [int]$sl.index; shapeId = [int]$spot.id; left = [double]$spot.left; top = [double]$spot.top; width = [double]$spot.width; height = [double]$spot.height; where = 'marked shape' }
  }
  if ($pages.Count -eq 0) { Fail 3 'No pages to place: give -Html, a job file with "pages", or mark shapes in the presentation with {{html:file.html}}.' }
  if ($pages.Count -gt 30) { Fail 3 "Too many pages ($($pages.Count)); the limit is 30 per presentation." }
  if ($pages.Count -gt 12) { Warn "$($pages.Count) pages: each one is a browser of its own during the show; starting the show will take a few seconds." }
  $pages = @(@($pages | Where-Object { $_.slide -gt 0 } | Sort-Object slide) + @($pages | Where-Object { $_.slide -eq 0 }))
  $n = 0
  foreach ($p in $pages) {
    $n++
    $p | Add-Member -NotePropertyName n -NotePropertyValue $n
    $p | Add-Member -NotePropertyName canvasW -NotePropertyValue ([int][Math]::Round($p.width * 4 / 3))
    $p | Add-Member -NotePropertyName canvasH -NotePropertyValue ([int][Math]::Round($p.height * 4 / 3))
    if (-not (Test-Path -LiteralPath $p.html)) { Fail 3 "HTML file not found: $($p.html)" }
  }

  # ---------------------------------------------------------------- prepare + check the pages
  foreach ($p in $pages) { $p | Add-Member -NotePropertyName label -NotePropertyValue ("slide {0}, {1}" -f $(if ($p.slide) { $p.slide } else { 'new' }), $p.where) }
  $problem = $false
  if ($Engine -ne 'classic') {
    Say "[2/6] Preparing $($pages.Count) page(s) for the modern engine (Edge WebView2: pages run as written; fonts: $Fonts) ..."
    $mRun = Invoke-ModernPrep -Pages $pages -WorkDir $work -SettleMs $SettleMs -Scale $PictureScale -Fonts $Fonts -Images $Images -Portable:$Portable
    if ($mRun.Fatal) { Fail $mRun.FatalCode $mRun.Fatal }
    if (-not $mRun.Ok) {
      if ($Engine -eq 'modern') { Fail 3 "The modern engine was asked for, but Edge cannot be used as the build tool on this PC: $($mRun.Why)" }
      Warn "Edge cannot be used as the build tool on this PC ($($mRun.Why)), so the pages are built for the classic engine (Internet Explorer 11) only."
      $Engine = 'classic'
    } else {
      Say $mRun.Report
      $problem = $mRun.Problem
      if ($problem -and -not $Force) {
        Say ''
        Say 'The pages need fixing before they can go on the slides (ERROR lines above): a file the page uses is missing, or the page''s own script fails in a current browser.'
        Fail 2 'pages need fixing'
      }
      foreach ($p in $pages) { if ($p.inlinedBytesM -gt 6MB) { Warn "Page $($p.n) pulls in $([Math]::Round($p.inlinedBytesM / 1MB, 1)) MB of files; the presentation grows by about that much." } }
    }
  }
  if ($Engine -eq 'classic') {
    Say "[2/6] Preparing $($pages.Count) page(s) for the classic engine (IE11; automatic conversion: $Convert, fonts: $Fonts) and rendering them off screen ..."
    $prepRun = Invoke-PagePrep -Pages $pages -WorkDir $work -SettleMs $SettleMs -Scale $PictureScale -Convert $Convert -Fonts $Fonts -Images $Images
    if ($prepRun.Fatal) { Fail $prepRun.FatalCode $prepRun.Fatal }
    foreach ($x in $prepRun.Warnings) { Warn $x }
    $problem = $prepRun.Problem
    Say $prepRun.Report
    if ($problem -and -not $Force) {
      Say ''
      Say 'The pages need fixing before they can go on the slides (ERROR lines above).'
      Say 'These are the things the automatic conversion for the classic engine could not do. Fix them in the HTML source files (references\ie11-rules.md has the rewrites), or build for the modern engine (-Engine auto), which runs pages as written.'
      Fail 2 'pages need fixing'
    }
    foreach ($p in $pages) { $p | Add-Member -NotePropertyName docM -NotePropertyValue '' -Force }
  } elseif ($Engine -eq 'auto') {
    # The same pages once more for the classic engine: the fallback on PCs without WebView2. It never blocks the
    # build: a page the classic engine cannot run simply has no fallback (its slide shows the still picture there).
    Say "      ... and for the classic engine (IE11), as the fallback for PCs without WebView2 ..."
    $cwork = Join-Path $work 'classic'; New-Item -ItemType Directory -Force $cwork | Out-Null
    $cRun = $null; $cWhy = ''
    try { $cRun = Invoke-PagePrep -Pages $pages -WorkDir $cwork -SettleMs $SettleMs -Scale $PictureScale -Convert $Convert -Fonts $Fonts -Images $Images } catch { $cWhy = $_.Exception.Message }
    if ($cRun -and $cRun.Fatal) { $cWhy = [string]$cRun.Fatal; $cRun = $null }
    $withFallback = 0
    foreach ($p in $pages) {
      $ok = ($cRun -ne $null -and $p.PSObject.Properties['doc'] -and $p.doc -and -not $p.prepProblem -and -not $p.renderProblem)
      if ($ok) {
        $withFallback++
        $like = ''
        try {
          if (-not ('ImgKit.Compare' -as [type])) { Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $script:HdScripts 'cs\ImgKit.cs'))) -ReferencedAssemblies System.Drawing }
          $cmp = Join-Path $cwork ("pages\page_{0:D2}.fallback.png" -f $p.n)
          $f = ([ImgKit.Compare]::Run([string]$p.pngM, [string]$p.png, $cmp, 2600)) -split '\|'
          $like = ", its picture is $($f[0])% like the modern one (side by side: $cmp)"
        } catch {}
        Say ("      page {0}: fallback ready{1}{2}" -f $p.n, $(if ($p.converted) { ' (converted for IE11)' } else { '' }), $like)
      } else {
        $p | Add-Member -NotePropertyName doc -NotePropertyValue '' -Force
        $why = $cWhy
        if (-not $why -and $p.PSObject.Properties['reportLines']) { $why = (@(@($p.reportLines) + @($p.renderLines) | Where-Object { $_ -match '^\s+ERROR' } | ForEach-Object { ($_ -replace '^\s+ERROR\s*', '') -replace '\s+', ' ' } | Select-Object -First 2) -join '; ') }
        if ($why.Length -gt 220) { $why = $why.Substring(0, 220) + ' ...' }
        Say ("      page {0}: no fallback (a PC without WebView2 shows this slide's still picture): {1}" -f $p.n, $why)
      }
      $p | Add-Member -NotePropertyName classicPng -NotePropertyValue $(if ($p.PSObject.Properties['png']) { [string]$p.png } else { '' }) -Force
    }
    if ($cRun -and $cRun.ReportFile) { Say "      full report of the classic engine: $($cRun.ReportFile)" }
    Note "$withFallback of $($pages.Count) page(s) also run in the classic engine."
  } else {
    foreach ($p in $pages) { $p | Add-Member -NotePropertyName doc -NotePropertyValue '' -Force }
  }
  # the still picture and the background of each slide come from the engine the show will use
  if ($Engine -ne 'classic') {
    foreach ($p in $pages) {
      $p | Add-Member -NotePropertyName png -NotePropertyValue ([string]$p.pngM) -Force
      $p | Add-Member -NotePropertyName bg -NotePropertyValue ([string]$p.bgM) -Force
    }
  }
  if ($problem) { Warn 'Problems were found but -Force was given: building anyway.' }

  # ---------------------------------------------------------------- deck manifest
  # Every page is told the slide list (number, title, small picture of the page): its slide picker uses it.
  try {
    if (-not ('ImgKit.Compare' -as [type])) { Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $script:HdScripts 'cs\ImgKit.cs'))) -ReferencedAssemblies System.Drawing }
    $total = [int]$info.slideCount + @($pages | Where-Object { $_.slide -eq 0 }).Count
    $slideOf = @{}; $nextNew = [int]$info.slideCount
    foreach ($p in $pages) { if ($p.slide -gt 0) { $slideOf[[int]$p.n] = [int]$p.slide } else { $nextNew++; $slideOf[[int]$p.n] = $nextNew } }
    $thumbW = if ($total -gt 16) { 168 } else { 224 }
    $list = New-Object Collections.ArrayList
    for ($i = 1; $i -le $total; $i++) {
      $entry = New-Object 'Collections.Generic.Dictionary[string,object]'
      $entry['n'] = $i; $entry['title'] = ''
      $pg = $pages | Where-Object { $slideOf[[int]$_.n] -eq $i } | Select-Object -First 1
      if ($pg) {
        $tdoc = if ($pg.docM) { [string]$pg.docM } else { [string]$pg.doc }
        # CultureInvariant: under the Turkish regional format -match does not take <TITLE> for <title> (I is not i there)
        $tm = [regex]::Match($tdoc, '<title[^>]*>([^<]*)</title>', 'IgnoreCase, CultureInvariant')
        if ($tm.Success) { $entry['title'] = [Net.WebUtility]::HtmlDecode($tm.Groups[1].Value.Trim()) }
        if ($total -le 40 -and $pg.png -and (Test-Path -LiteralPath $pg.png)) { try { $entry['thumb'] = 'data:image/jpeg;base64,' + [ImgKit.Compare]::Thumb([string]$pg.png, $thumbW, 62) } catch {} }
      } elseif ($i -le @($info.slides).Count) { $entry['title'] = [string]@($info.slides)[$i - 1].title }
      [void]$list.Add($entry)
    }
    $deckId = [Guid]::NewGuid().ToString('N').Substring(0, 12)
    $mark = [PptHtml.HtmlPrep]::HeadClose
    foreach ($p in $pages) {
      $man = New-Object 'Collections.Generic.Dictionary[string,object]'
      $man['id'] = $deckId; $man['n'] = $slideOf[[int]$p.n]; $man['total'] = $total; $man['slides'] = $list.ToArray()
      $json = (ConvertTo-BigJson $man).Replace('</', '<\/')
      foreach ($which in 'doc', 'docM') {
        $text = [string]$p.$which
        if (-not $text) { continue }
        $at = $text.IndexOf($mark)
        if ($at -ge 0) { $p.$which = $text.Insert($at + $mark.Length, '<script>window.__ihDeck=' + $json + ';</script>') }
      }
    }
  } catch { Warn "The slide list could not be added to the pages (the slide picker will be empty): $($_.Exception.Message)" }

  # ---------------------------------------------------------------- build
  Say "[3/6] Putting the pages on the slides ..."
  if (-not $hdStarted) { try { Start-Hd | Out-Null } catch { Fail 3 "PowerPoint could not be started on this PC: $($_.Exception.Message)" }; $hdStarted = $true }
  $xml = New-Object Text.StringBuilder
  # generator: where the deck came from. Readers only look at the <page> children, so it changes nothing else.
  [void]$xml.Append('<?xml version="1.0" encoding="UTF-8"?><inlineHtml xmlns="urn:ppt-html:inline:v1" generator="PPHTML-BD https://github.com/Krocean/PPHTML-BD">')
  foreach ($p in $pages) {
    # html = the document for the classic engine, htmlm = the document for the modern engine (either may be empty)
    [void]$xml.Append("<page><bg>$(ConvertTo-OleColor $p.bg)</bg><w>$($p.canvasW)</w><h>$($p.canvasH)</h><settle>$([int]$SettleMs)</settle><html>")
    [void]$xml.Append([PptHtml.HtmlPrep]::XmlEscape([string]$p.doc))
    [void]$xml.Append('</html><htmlm>')
    [void]$xml.Append([PptHtml.HtmlPrep]::XmlEscape([string]$p.docM))
    [void]$xml.Append('</htmlm></page>')
  }
  [void]$xml.Append('</inlineHtml>')
  $xmlFile = Join-Path $work 'pages.xml'
  [IO.File]::WriteAllText($xmlFile, $xml.ToString(), $script:Utf8NoBom)
  $ap = @()
  foreach ($p in $pages) {
    $alt = ([string]$strings.areaAlt) -replace '\{file\}', [IO.Path]::GetFileName($p.html)
    $ap += @{ n = $p.n; slide = $p.slide; shapeId = $p.shapeId; left = $p.left; top = $p.top; width = $p.width; height = $p.height; png = $p.png; bg = $p.bg; alt = $alt }
  }
  $stage = Join-Path $work 'stage.pptm'
  $removeInlineHost = ($Portable -and $info.hasVba)
  $run = Invoke-HdChild -Script 'deck_apply.ps1' -WorkDir $work -Params @{ deck = $deckCopy; slideWidth = $SW; slideHeight = $SH; xmlFile = $xmlFile; stageOut = $stage; pages = $ap; portable = [bool]$Portable; removeInlineHost = $removeInlineHost }
  if (-not $run.Ok) { Fail 3 (Format-ChildFailure $run 'Putting the pages on the slides') }
  foreach ($pl in @($run.Result.placed)) {
    ($pages | Where-Object { $_.n -eq $pl.n }).slide = [int]$pl.slide
    $cov = @($pl.covers | Where-Object { $_ })
    if ($cov.Count -gt 0) {
      # shapes that are only partly under the area come first: a cut-off title is the case that looks broken
      $cov = @(@($cov | Where-Object { $_ -like '*(partly covered)' }) + @($cov | Where-Object { $_ -notlike '*(partly covered)' }))
      $list = (@($cov | Select-Object -First 6) -join '; ') + $(if ($cov.Count -gt 6) { "; and $($cov.Count - 6) more" } else { '' })
      Warn "Slide $($pl.slide): the HTML area lies over existing slide content, which the live page hides or cuts during the show: $list. Move or shrink the area (or those shapes) unless that is intended."
    }
    $ov = @($pl.over | Where-Object { $_ })
    if ($ov.Count -gt 0) {
      $list = (@($ov | Select-Object -First 6) -join '; ') + $(if ($ov.Count -gt 6) { "; and $($ov.Count - 6) more" } else { '' })
      if ($Portable -or $Engine -eq 'classic') { Warn "Slide $($pl.slide): these shapes lie above the HTML area, but the live page hides them during the show (only the modern engine on Windows shows them over a live page): $list." }
      else { Note "slide $($pl.slide): shapes above the HTML area stay visible during the show: the live page shows a picture of them over itself (modern engine on Windows; a still picture, so no animation and no click action of theirs; the classic engine and PowerPoint for Mac hide them): $list" }
    }
  }

  $final = Join-Path $work 'final.pptm'
  if ($Portable) {
    Say "[4/6] Embedding native interactive content and preview pictures ..."
    if ($removeInlineHost) { Remove-InlineRibbonHook $stage }
    $nativePages = @()
    foreach ($p in $pages) {
      # The prepared file predates the slide-picker manifest. The sandbox hosts each page independently.
      $nativeFile = Join-Path $work ("native-{0}.html" -f $p.n)
      $prepared = [IO.File]::ReadAllText([string]$p.fileM, [Text.Encoding]::UTF8)
      [IO.File]::WriteAllText($nativeFile, [PptHtml.HtmlPrep]::StripHarness($prepared), $script:Utf8NoBom)
      $nativePages += @{ slide = [int]$p.slide; html = $nativeFile; canvas = @([int]$p.canvasW, [int]$p.canvasH) }
    }
    $manifest = Join-Path $work 'native-pages.json'
    [IO.File]::WriteAllText($manifest, (ConvertTo-Json -InputObject $nativePages -Compress), $script:Utf8NoBom)
    # --shim: pages written for the Windows host keep a pptHtml object (navigation is a no-op in a content block)
    # --fit: each page keeps its canvas size and is scaled to the block, without an iframe (see native_slides.fit_stage)
    & $python @pyArgs (Join-Path $PSScriptRoot 'native_slides.py') $stage $final --pages $manifest --shim --fit
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $final)) { Fail 3 'Could not package and verify the native content blocks. See the Python diagnostic above.' }
    $Res.engine = 'native-content-block'
    $Res.portable = [ordered]@{ blocks = $nativePages.Count; slideShowVerified = $false }
  } else {
    Say "[4/6] Adding the host code ..."
    $vbaBin = Join-Path $work 'vbaProject.bin'
    [void](New-VbaProject $vbaBin)
    $staged2 = Join-Path $work 'stage_vba.pptm'
    foreach ($x in (Add-VbaToPackage $stage $vbaBin $staged2)) { if ($x -like 'WARNING:*') { Warn $x.Substring(8).Trim() } else { Note $x } }
    $run = Invoke-HdChild -Script 'deck_finalize.ps1' -WorkDir $work -Params @{ file = $staged2; saveTo = $final }
    if (-not $run.Ok) { Fail 3 (Format-ChildFailure $run 'Finishing the presentation') }
    if (-not $run.Result.hasVba) { Fail 1 'PowerPoint did not accept the host code (the saved file has no macro project).' }
  }
  $finalWin = $final
  if ($macCopy) {
    # The same page as an interactive content block on the same htmlArea: PowerPoint for Mac runs that one, and
    # the host code stays idle there. With -OneFile the blocks go into the file for Windows as well: the host code
    # hides them while it shows the pages.
    Say "      ... and the file for PowerPoint for Mac (each page as an interactive content block) ..."
    $macPages = @(); $macSkipped = @()
    foreach ($p in $pages) {
      if (-not $p.fileM -or -not (Test-Path -LiteralPath ([string]$p.fileM))) { $macSkipped += "slide $($p.slide) (the page has no modern-engine version)"; continue }
      $macDoc = [PptHtml.HtmlPrep]::StripHarness([IO.File]::ReadAllText([string]$p.fileM, [Text.Encoding]::UTF8))
      if ([regex]::IsMatch($macDoc, '<(iframe|frame)\b', 'IgnoreCase, CultureInvariant')) { $macSkipped += "slide $($p.slide) (the page has an iframe; PowerPoint for Mac replaces such a slide with an error line)"; continue }
      $macFile = Join-Path $work ("mac-{0}.html" -f $p.n)
      [IO.File]::WriteAllText($macFile, $macDoc, $script:Utf8NoBom)
      $macPages += @{ slide = [int]$p.slide; html = $macFile; canvas = @([int]$p.canvasW, [int]$p.canvasH) }
    }
    $macCount = 0
    if ($macPages.Count -gt 0) {
      $macManifest = Join-Path $work 'mac-pages.json'
      [IO.File]::WriteAllText($macManifest, (ConvertTo-Json -InputObject $macPages -Compress), $script:Utf8NoBom)
      $finalMac = Join-Path $work 'final_mac.pptm'
      & $python @pyArgs (Join-Path $PSScriptRoot 'native_slides.py') $final $finalMac --pages $macManifest --shim --fit
      if ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $finalMac)) {
        $macCount = $macPages.Count
        if ($OneFile) { $final = $finalMac; Note "PowerPoint for Mac: $macCount page(s) are also in the file as interactive content blocks." }
        else { $macFinal = $finalMac; Note "PowerPoint for Mac: $macCount page(s) are in a file of their own as interactive content blocks." }
      }
      else { Warn 'The file for PowerPoint for Mac could not be made (see the Python message above). On a Mac the slides show their pictures.' }
    }
    foreach ($x in $macSkipped) { Warn "On a Mac this slide shows its picture: $x." }
    $Res.mac = [ordered]@{ blocks = $macCount; skipped = @($macSkipped) }
  } elseif (-not $Portable -and -not $NoMac -and $Engine -ne 'classic') {
    Warn 'Python 3.9 or later was not found on this PC, so no file for PowerPoint for Mac was made: on a Mac the slides show their pictures. Install Python (or set the environment variable PPTHTML_PYTHON to a python.exe) and build again, or run scripts\upgrade_pptm.py --in-place on the file later: it writes the file for the Mac next to it.'
  }
  if ($deckPath -and -not $Portable -and -not $OneFile) {
    # A deck of version 3.2 to 3.6 brings content blocks along on the slides this build did not touch. They do not
    # belong in the file for Windows.
    Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
    $za = [IO.Compression.ZipFile]::OpenRead($final)
    try { $old = @($za.Entries | Where-Object { $_.FullName -like 'ppt/webextensions/*' }).Count } finally { $za.Dispose() }
    if ($old -gt 0) {
      $clean = Join-Path $work 'final_windows.pptm'
      if ($python) { & $python @pyArgs (Join-Path $PSScriptRoot 'native_slides.py') $final $clean --remove }
      if ($python -and $LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $clean)) { $final = $clean; $finalWin = $clean }
      else { Warn 'The presentation brought content blocks for PowerPoint for Mac along, and they could not be taken out (Python 3.9 or later is needed). Some PowerPoints for Windows show a message about an add-in on those slides.' }
    }
  }

  $testFailed = $false; $showErrors = $false
  $hostFailed = $false      # the show test itself could not be run (PowerPoint / the show window failed twice)
  $stutter = @()            # slides whose frames were slow in the show test (modern engine)
  $measured = 0             # slides whose frames were measured
  if ($Portable) { Say '[5/6] Prepared pages rendered in Edge. Native slide show interaction requires a compatible PowerPoint client and has not been tested by this build.' }
  elseif ($NoTest) { Say "[5/6] Slide show test skipped (-NoTest)." }
  else {
    $click = @(); if ($jobObj -and $jobObj.testClicks) { $click = @($jobObj.testClicks) }
    $passes = @('')     # '' = the engine the show picks by itself; 'classic' = the fallback, when asked for
    if ($TestFallback -and $Engine -eq 'auto') { $passes += 'classic' }
    foreach ($pass in $passes) {
    $isFallback = ($pass -eq 'classic')
    if ($isFallback) { Say "      ... and once more with the classic engine (the fallback) ..." } else { Say "[5/6] Testing in a real slide show (hidden) ..." }
    $shots = Join-Path $work $(if ($isFallback) { 'shots_classic' } else { 'shots' }); New-Item -ItemType Directory -Force $shots | Out-Null
    # (the time allowed includes a second visit of slides that were slow to load: at most 6 of them)
    $stTimeout = 120 + 30 * $pages.Count + 45 * [Math]::Min(6, $pages.Count)
    $stParams = { param([int]$attempt) @{ file = $final; shotsDir = $shots; showType = 1; click = $click; maxShotWidth = $ShotWidth; engine = $pass; attempt = $attempt; noClassic = @($pages | Where-Object { -not $_.doc } | ForEach-Object { [int]$_.n }) } }
    $run = Invoke-HdChild -Script 'show_test.ps1' -WorkDir $work -Params (& $stParams 1) -TimeoutSec $stTimeout
    if (-not $run.Ok) {
      # The show test fails as a whole only when the host side fails: PowerPoint, its slide show window, a time-out.
      # (A page that does not come alive is reported per slide instead.) Seen on a busy PC: the show window or the
      # presentation object is suddenly gone, and the same file passes when it is tested again. So: a fresh hidden
      # PowerPoint and the test once more, before anything is called a failure.
      $firstFail = Format-ChildFailure $run 'The slide show test (first try)'
      $firstFile = Join-Path $work $(if ($isFallback) { 'show-test-first-try-classic.txt' } else { 'show-test-first-try.txt' })
      try { [IO.File]::WriteAllText($firstFile, $firstFail, $script:Utf8NoBom) } catch {}
      Note 'note: the hidden PowerPoint was lost during the show test; the test was run once more'
      $restartWhy = ''
      try { [void](Stop-Hd) } catch {}
      try { Start-Hd | Out-Null; $hdStarted = $true } catch { $restartWhy = $_.Exception.Message }
      if (-not $restartWhy) { $run = Invoke-HdChild -Script 'show_test.ps1' -WorkDir $work -Params (& $stParams 2) -TimeoutSec $stTimeout }
      if (-not $run.Ok) {
        $hostFailed = $true
        $why1 = ''; if ($firstFail -match 'Error: ([^\r\n]+)') { $why1 = $Matches[1] } elseif ($firstFail -match 'did not finish in time') { $why1 = 'it did not finish in time' }
        if ($why1.Length -gt 200) { $why1 = $why1.Substring(0, 200) + ' ...' }
        Warn ("The slide show test could not be completed: the hidden PowerPoint failed twice in a row. This is an accident on the host side (PowerPoint or its slide show window), not a fault of the pages; the .pptm itself was built. Run the same command again. First try: $why1 (full text: $firstFile)$(if ($restartWhy) { ". The hidden PowerPoint could not be started again: $restartWhy" })")
      }
    }
    if (-not $run.Ok) { $testFailed = $true; Warn (Format-ChildFailure $run 'The slide show test') }
    else {
      if (-not $isFallback -and $run.Result.storage -and [string]$run.Result.storage -notlike 'cleared*' -and [string]$run.Result.storage -notlike 'kept*') { Note "note: what earlier tests stored in the build browser (localStorage and the like) could not be cleared before this test: $($run.Result.storage)" }
      $shown = [string]$run.Result.engine
      if (-not $isFallback) {
        $Res.engine = $shown
        if ($Engine -ne 'classic' -and $shown -ne 'modern') { Warn "The slide show on this PC did not use the modern engine but the classic one$(if ($run.Result.engineWhy) { " ($($run.Result.engineWhy))" }). Pages that have no fallback stayed still pictures." }
      }
      foreach ($t in @($run.Result.slides)) {
        $p = $pages | Where-Object { $_.n -eq $t.page }
        $noDoc = ($shown -ne 'modern' -and -not $p.doc)      # the classic engine has no document for this page
        if (-not $isFallback) {
          $p | Add-Member -NotePropertyName live -NotePropertyValue ([bool]$t.live) -Force
          $p | Add-Member -NotePropertyName shot -NotePropertyValue ([string]$t.shot) -Force
          $p | Add-Member -NotePropertyName showView -NotePropertyValue ([string]$t.view) -Force
        }
        $state = if ($t.live) { 'LIVE' } elseif ($noDoc) { 'STILL PICTURE (no fallback for this page)' } else { 'NOT LIVE' }
        $clickNote = if ([int]$t.clicks -gt 0) { ", picture taken after $($t.clicks) test action(s)" } else { '' }
        $fpsNote = ''
        if ([int]$t.appearFps -gt 0) { $fpsNote = ", $($t.appearFps) fps while appearing (longest frame $($t.appearWorstMs) ms)" }
        if ([int]$t.actionFps -gt 0) { $fpsNote += ", $($t.actionFps) fps during the test actions (longest frame $($t.actionWorstMs) ms)" }
        if (-not $isFallback) {
          $p | Add-Member -NotePropertyName appearFps -NotePropertyValue ([int]$t.appearFps) -Force
          $p | Add-Member -NotePropertyName actionFps -NotePropertyValue ([int]$t.actionFps) -Force
        }
        $engText = if ($shown -eq 'modern') { "modern engine$(if ($run.Result.browser) { " (Edge $($run.Result.browser))" })" } else { "classic engine (document mode $($t.docMode))" }
        Say ("  slide {0}: {1}  viewport {2} px, {3}{4}{5}  picture: {6}" -f $t.slide, $state, $t.view, $engText, $(if ($t.errors) { ", script errors: $($t.errors)" } else { '' }), ($clickNote + $fpsNote), $t.shot)
        # The browser's own picture of the page (modern engine). The capture of the slide show window (the picture
        # named in the line above) was seen to leave out what the browser composes in layers of its own: bars with
        # backdrop-filter, an open <dialog>, text over WebGL. The page was fine every time; the capture was not.
        $ownPic = [string]$t.pagePicture; $ownPic2 = [string]$t.pagePicture2; $missesLayers = $false; $cmpNote = ''
        if ($shown -eq 'modern' -and $ownPic -and (Test-Path -LiteralPath $ownPic)) {
          Say "      browser's own picture: $ownPic"
          # compared only where both pictures show the same thing: a page that fills its slide
          $fullSlide = ([double]$p.left -lt 0.5 -and [double]$p.top -lt 0.5 -and [Math]::Abs([double]$p.width - $SW) -lt 0.5 -and [Math]::Abs([double]$p.height - $SH) -lt 0.5)
          if ($fullSlide -and $t.shot -and (Test-Path -LiteralPath ([string]$t.shot))) {
            try {
              if (-not ('ImgKit.Compare' -as [type])) { Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $script:HdScripts 'cs\ImgKit.cs'))) -ReferencedAssemblies System.Drawing }
              # cells (of 144) in which the window capture differs from the browser's picture, less the cells in which
              # two pictures of the browser taken one after the other differ (what the page itself moved in between)
              $dc = [int](([ImgKit.Compare]::Differ([string]$t.shot, $ownPic) -split '\|')[0])
              $dm = 0; if ($ownPic2 -and (Test-Path -LiteralPath $ownPic2)) { $dm = [int](([ImgKit.Compare]::Differ($ownPic2, $ownPic) -split '\|')[0]) }
              $cmpNote = "window capture differs from the browser's picture in $dc of 144 cells; two browser pictures in a row differ in $dm"
              if ($dc - $dm -ge 4) {
                $missesLayers = $true
                Say ("      note: the window capture misses layers that the browser's own picture has (backdrop-filter, dialog, WebGL). Trust {0}." -f [IO.Path]::GetFileName($ownPic))
              }
            } catch { $cmpNote = "not compared: $($_.Exception.Message)" }
          } else { $cmpNote = 'not compared: the page does not fill its slide, or there is no window capture' }
        }
        if ($ownPic2) { try { Remove-Item -LiteralPath $ownPic2 -Force -ErrorAction SilentlyContinue } catch {} }
        if (-not $isFallback) {
          $p | Add-Member -NotePropertyName ownShot -NotePropertyValue $ownPic -Force
          $p | Add-Member -NotePropertyName missesLayers -NotePropertyValue $missesLayers -Force
          $p | Add-Member -NotePropertyName captureCompare -NotePropertyValue $cmpNote -Force
          $p | Add-Member -NotePropertyName appearWorstMs -NotePropertyValue ([int]$t.appearWorstMs) -Force
          $p | Add-Member -NotePropertyName actionWorstMs -NotePropertyValue ([int]$t.actionWorstMs) -Force
        }
        # a slide that was not live after 20 s was visited once more after the other slides (a busy PC loads slowly)
        if ([bool]$t.secondVisit) {
          if ($t.live) { Say "      note: slide $($t.slide) was slow to load ($([int]$t.slowSec) s); live on the second visit" }
          else { Say "      note: slide $($t.slide) was visited a second time ($([int]$t.slowSec) s after the first) and was still not live" }
        }
        # why it is not live, where the test could tell (a fault with a name is not what a busy PC looks like)
        $whyText = ''; if (-not $t.live -and -not $noDoc) { $whyText = Get-WhyNotLive $t $run.Result }
        if ($whyText) { Say "      note: slide $($t.slide): $whyText" }
        if (-not $isFallback) { $p | Add-Member -NotePropertyName notLiveWhy -NotePropertyValue $(if ($t.live) { '' } else { [string]$t.why }) -Force }
        if (-not $t.live -and -not $noDoc) { $testFailed = $true }
        if ($t.errors) { $showErrors = $true; Warn "Slide $($t.slide): script error during the show: $($t.errors)" }
        foreach ($ev in @($t.evals)) { Say "      eval: $ev" }
        $slowest = @([int]$t.appearFps, [int]$t.actionFps | Where-Object { $_ -gt 0 } | Sort-Object | Select-Object -First 1)
        if ($slowest.Count -gt 0 -and $slowest[0] -lt 30) { Warn "Slide $($t.slide) moves at $($slowest[0]) frames per second in the slide show ($engText; below 30 looks jerky)." }
        # stutter: under 55 frames per second, or one frame longer than 100 ms, while appearing or during the test
        # actions. (This test is short; smooth.ps1 measures idle time, a moving pointer and scrolling as well.)
        if (-not $isFallback -and $shown -eq 'modern' -and $slowest.Count -gt 0) {
          $measured++
          $longest = [Math]::Max([int]$t.appearWorstMs, [int]$t.actionWorstMs)
          # the kit switched the motion of this page off (it was slow while it appeared): numbers of a still page
          if ([bool]$t.lite) { Say ("      warn: slide {0}: the design kit switched the motion of this page off (class ph-lite: the page was slow while it appeared). The frame numbers above are those of a page standing still." -f $t.slide) }
          $stut = ($slowest[0] -lt 55 -or $longest -gt 100)
          $p | Add-Member -NotePropertyName stutters -NotePropertyValue ($stut -or [bool]$t.lite) -Force
          if ([bool]$t.lite -and -not $stut) { $stutter += [int]$t.slide }
          if ($stut) {
            $stutter += [int]$t.slide
            Say ("      warn: slide {0} stutters ({1} fps, longest frame {2} ms). Measure it with smooth.ps1 (references/smooth.md)." -f $t.slide, $slowest[0], $longest)
          }
        }
      }
      # A page added slides to the deck while it was tested (pptHtml.addShapes(.., "new")): every slide after it
      # moved. The test followed the pages (lib\show_test.ps1); the report says so, and where each one was found.
      $grew = @($run.Result.slides | Where-Object { [int]$_.slidesAdded -ne 0 })
      if ($grew.Count -gt 0) {
        $parts = @($grew | ForEach-Object { $g = [int]$_.slidesAdded; "$(if ($g -gt 0) { 'grew by' } else { 'lost' }) $([Math]::Abs($g)) slide$(if ([Math]::Abs($g) -ne 1) { 's' }) while slide $($_.slide) was tested" })
        $moved = @($run.Result.slides | Where-Object { [int]$_.slideInShow -gt 0 -and [int]$_.slideInShow -ne [int]$_.slide })
        $places = ''
        for ($mi = 0; $mi -lt $moved.Count -and $mi -lt 8; $mi++) { $places += $(if ($mi -eq 0) { "slide $($moved[$mi].slide) was shown as slide $($moved[$mi].slideInShow)" } else { ", slide $($moved[$mi].slide) as slide $($moved[$mi].slideInShow)" }) }
        if ($moved.Count -gt 8) { $places += ", and $($moved.Count - 8) more" }
        $asker = ''; if (@($grew | Where-Object { [int]$_.slidesAdded -gt 0 }).Count -gt 0) { $asker = ' (a page asked PowerPoint for it: pptHtml.addShapes(.., "new"))' }
        Note ("note: the deck $($parts -join ', and ')$asker. " + $(if ($places) { "The pages after it were followed to their new places: $places. " } else { '' }) + 'The slide numbers of this report are those of the .pptm, which the test does not change.')
      }
      if ([int]$run.Result.tempLeft -gt 0) { Warn "$($run.Result.tempLeft) temporary page file(s) were left in %TEMP% after the show." }
      foreach ($d in $run.Dialogs) { Warn "PowerPoint showed a dialog during the test: $d" }
      if ($testFailed) { [IO.File]::WriteAllText((Join-Path $work 'show-status.txt'), [string]$run.Result.statusLog, $script:Utf8NoBom); Warn "The live page was not seen on every slide. Host log: $(Join-Path $work 'show-status.txt')" }
      # several visits in a row without a live page: the engine or the PC was stalled, not one page broken
      # (visits whose fault has a name, see Get-WhyNotLive, are not counted: lib\show_test.ps1)
      if ($testFailed -and [int]$run.Result.deadRun -ge 3) { Note "note: $([int]$run.Result.deadRun) visits in a row found no live page. That is what a stalled page engine or a PC that is too busy looks like (many browser processes, little free memory), not a fault of one page; after two in a row each further visit was given 5 s instead of 20 s, so that the test ends soon. Run the same command again when the PC is quieter." }
    }
    }
  }

  # ---------------------------------------------------------------- deliver
  Say "[6/6] Saving ..."
  if (-not $Out) {
    if ($deckPath) { $Out = Join-Path (Split-Path -Parent $deckPath) ([IO.Path]::GetFileNameWithoutExtension($deckPath) + '_HTML.pptm') }
    else { $Out = [IO.Path]::ChangeExtension($pages[0].html, '.pptm') }   # (a web version next to it gets the suffix _web: see below)
  }
  $outPath = Resolve-UserPath $Out $base
  if ([IO.Path]::GetExtension($outPath).ToLowerInvariant() -ne '.pptm') { $outPath = [IO.Path]::ChangeExtension($outPath, '.pptm'); Note 'The result has to be a .pptm (macro-enabled presentation); the extension was changed.' }
  $written = Copy-Deliver $final $outPath
  if (-not $written -and $Portable) {
    # Re-saving on an Office release that does not support the block can change the embedded object.
    Warn "Could not copy the portable deck to $outPath. The original finished file is here: $final"
    $written = $final
  } elseif (-not $written) {
    # PowerShell may not write there (protected folder): let PowerPoint save the copy
    $run = Invoke-HdChild -Script 'deck_savecopy.ps1' -WorkDir $work -Params @{ file = $final; saveTo = $outPath }
    if ($run.Ok) { $written = $outPath } else { Warn "Could not write $outPath. The finished file is here: $final" ; $written = $final }
  }
  if ($written -ne $outPath -and $written -ne $final) { Note "The name was in use (file open?), so a numbered name was used." }
  $Res.out = $written
  Say "  $written$(if ($macFinal) { '   (for Windows)' })"
  $macWritten = ''
  if ($macFinal) {
    $macWritten = Copy-Deliver $macFinal (Join-Path (Split-Path -Parent $written) ([IO.Path]::GetFileNameWithoutExtension($written) + '_Mac.pptm'))
    if (-not $macWritten) { Warn "The file for PowerPoint for Mac could not be written next to it. It is here: $macFinal"; $macWritten = $macFinal }
    Say "  $macWritten   (the same deck for PowerPoint for Mac)"
    $Res.mac.file = $macWritten
  }

  if ($Web) {
    . (Join-Path $PSScriptRoot 'lib\webdeck.ps1')
    . (Join-Path $PSScriptRoot 'lib\webcheck.ps1')
    $webOut = [IO.Path]::ChangeExtension($written, '.html')
    # never write the web version over a page source that happens to have the same name
    if (@($pages | Where-Object { [string]::Equals([IO.Path]::GetFullPath([string]$_.html), [IO.Path]::GetFullPath($webOut), [StringComparison]::OrdinalIgnoreCase) }).Count -gt 0) {
      $webOut = Join-Path (Split-Path -Parent $webOut) ([IO.Path]::GetFileNameWithoutExtension($webOut) + '_web.html')
      Note 'The web version is named ..._web.html because a page source already has the plain name.'
    }
    $webSource = if ($Portable) { $stage } else { $finalWin }
    $wd = New-WebDeck -Source $webSource -OutFile $webOut -WorkDir $work -Title ([IO.Path]::GetFileNameWithoutExtension($written))
    foreach ($x in $wd.warnings) { Warn $x }
    $Res.web = $wd.out
    Say "  $($wd.out)   (web version for any browser)"
    $shotsW = Join-Path $work 'shots'; if (-not (Test-Path -LiteralPath $shotsW)) { New-Item -ItemType Directory -Force $shotsW | Out-Null }
    $wc = Test-WebDeck -File $wd.out -WorkDir $work -ShotsDir $shotsW -SettleMs $SettleMs
    $Res.webCheck = [ordered]@{ checked = $wc.checked; slides = $wc.slides; livePages = $wc.live; liveOk = $wc.liveOk; errors = @($wc.errors); pictures = @($wc.shots) }
    if (-not $wc.checked) { Say "    web version not checked in a browser: $($wc.why)" }
    else {
      Say "    checked in Edge: $($wc.slides) slide(s), $($wc.liveOk) of $($wc.live) live page(s) running$(if (@($wc.errors).Count -eq 0) { ', no script errors' } else { '' })"
      foreach ($e in @($wc.errors)) { Warn "Web version: $e" }
      foreach ($s in @($wc.shots)) { Say "    picture: $s" }
    }
    if ($Share) {
      $sb = New-ShareBundle -Pptm $written -Web $wd.out -WorkDir $work -Strings $strings -Portable:$Portable -Mac:($OneFile -and $Res.mac -and $Res.mac.blocks -gt 0) -MacFile $macWritten
      $Res.shareFolder = $sb.folder; $Res.shareZip = $sb.zip
      Say "  $($sb.zip)   (share bundle: the .pptm$(if ($macWritten) { ', the one for the Mac' }), the web version and a read-me)"
    }
  }

  foreach ($p in $pages) {
    $Res.pages += [ordered]@{ n = $p.n; html = $p.html; slide = $p.slide; area = @([Math]::Round($p.left, 1), [Math]::Round($p.top, 1), [Math]::Round($p.width, 1), [Math]::Round($p.height, 1)); canvas = @($p.canvasW, $p.canvasH); preview = $p.png; modern = [bool]$p.docM; fallback = [bool]$p.doc; scrolls = [bool]$p.scrolls; prepared = $(if ($p.docM) { $p.fileM } else { $p.readable }); converted = [bool]$p.converted; classicPicture = $p.classicPng; comparePicture = $p.comparePng; live = $p.live; showPicture = $p.shot; appearFps = $p.appearFps; actionFps = $p.actionFps; lintWarnings = $p.lintWarnings; lintErrors = $p.lintErrors
      browserPicture = $p.ownShot; captureMissesLayers = $p.missesLayers; captureCompare = $p.captureCompare; appearWorstMs = $p.appearWorstMs; actionWorstMs = $p.actionWorstMs; stutters = $p.stutters; notLiveWhy = $p.notLiveWhy }
  }
  $Res.ok = $true
  $Res.showTestHostFailed = $hostFailed
  $Res.stutterSlides = @($stutter)
  if ($testFailed) { $exit = 4 }
  Say ''
  if ($hostFailed) { Say 'DONE, but the slide show test could not be completed: the hidden PowerPoint failed twice (an accident on the host side, not a fault of the pages). The .pptm was built; run the same command again to test it.' }
  elseif ($testFailed) { Say 'DONE, but the slide show test did not confirm every live page (see warnings).' }
  elseif ($Portable) { Say 'DONE. The PPTM contains the interactive pages. Native playback depends on the PowerPoint client and its settings.' }
  elseif ($NoTest) { Say 'DONE (not tested in a slide show).' }
  elseif ($showErrors) { Say 'DONE. The .pptm was run as a real (hidden) slide show on this PC and every page was live (loaded, script running), but a page reported script errors during the show (see the warnings). Look at the pictures to judge the layout.' }
  else { Say 'DONE. The .pptm was run as a real (hidden) slide show on this PC and every page was live: loaded, script running, no script errors. Look at the pictures to judge the layout.' }
  if ($measured -gt 0) {
    if ($stutter.Count -gt 0) { Say ("Smoothness: {0} of {1} slide(s) stutter in this test (slide {2}): under 55 fps or a frame over 100 ms. Measure with smooth.ps1 (references/smooth.md)." -f $stutter.Count, $measured, ($stutter -join ', ')) }
    else { Say ("Smoothness: none of the {0} slide(s) stuttered while appearing or during the test actions. Idle time, a moving pointer and scrolling are not part of this test: smooth.ps1 measures them (references/smooth.md)." -f $measured) }
  }
} catch {
  if ($exit -eq 0) { $exit = 1 }
  $Res.error = $_.Exception.Message
  if ($exit -ne 2) { Say "FAILED: $($_.Exception.Message)" }
  if ($exit -eq 1) { Say $_.ScriptStackTrace }
} finally {
  if ($hdStarted -and -not $KeepHidden) { try { [void](Stop-Hd) } catch {} }
  try { Write-JsonFile (Join-Path $work 'result.json') $Res } catch {}
  Say "Details: $(Join-Path $work 'result.json')"
  Exit-HdQueue
}
exit $exit
