param([Parameter(Mandatory)][string]$ArgsFile)
# Child script (hidden PowerPoint): draws PowerPoint shapes with the engine that travels in the host code
# (scripts\vba\modShapes.bas). The engine of one presentation can draw into any other open presentation, so the
# presentation that gets the shapes needs no macros and keeps its format.
#   phase 'carrier'   args: out, slideWidth, slideHeight
#                     saves a blank macro-enabled presentation there (the caller then adds the host code to it)
#   phase 'run'       args:
#     engine     a .pptm with the host code: the carrier (mode spec) or a deck built by html2ppt.ps1 (mode pages)
#     target     the presentation that gets the shapes ('' = a new one: slideWidth, slideHeight in points)
#     saveTo     where the result is saved (.pptx or .pptm; an existing presentation keeps its format)
#     shotsDir   pictures: shapes_slide_NN.png (the result) and, in mode pages, page_slide_NN.png (the page as the
#                browser drew it)
#     mode 'spec'   specs = [ { file (a description, JSON), slide (0 = a new slide at the end), left, top, width,
#                   height (points; width 0 = the whole slide) } ]
#     mode 'pages'  the engine deck is run as a slide show; every live page is read by the page reader
#                   (walkerFile = assets\kit\kit-shapes.js, opts = its options) and rebuilt as shapes. What
#                   PowerPoint has no shape for is cut out of the browser's own pictures of the page, which are
#                   taken here: as it is, without its text, only its background, and without the content of the
#                   elements the page reader marked.
#                   backdrop = true: the whole page without its text is one picture, with the text on top.
#                   tall = 'split' (default): a page that is taller than the slide becomes one slide per screen;
#                   'first': only what is seen first. installed = the font names of the PC (lower case).
#                   settleMs: wait after the page is live. With a target: a page on slide N of the engine deck goes
#                   to slide N of the target, in the place of its HTML area; pages on slides the target does not
#                   have become new slides. Without one: every page becomes a slide of a new presentation.
#                   places = [ { slide, area = [left, top, width, height] as texts in points or percent } ], one per
#                   page in the order of the engine deck: the engine deck is then only where the pages are read (at
#                   a size of their own), and page k goes to that slide of the target (0 = a new slide), into that
#                   place (no area = the whole slide), scaled to fit.
# Result: slides = [ { page, slide, screen, screens, toSlide, live, result (the engine's answer), notes (what the
#         page reader left out), picture, pagePicture } ], out
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'hd_core.ps1')
$A = Read-JsonFile $ArgsFile
function L([string]$s) { Write-ChildLog $A.log $s }
$pres = $null; $tpres = $null; $app = $null; $oldSec = $null; $w = $null
$stage = 'starting'
function PageEval([int]$page, [string]$js) { return [string](Invoke-HdMacro $app $pres 'InlineHtml_Eval' @($page, $js)) }
function ShowWin { Get-HdWindows | Where-Object { $_.Class -eq 'screenClass' -or ($_.Class -eq 'PPTFrameClass' -and $_.Title -match ' - \[') } | Select-Object -First 1 }
try {
  $app = Get-HdApp
  Close-HdExtra $app
  if ([string]$A.phase -eq 'carrier') {
    try { $oldSec = $app.AutomationSecurity; $app.AutomationSecurity = 3 } catch {}
    $pres = $app.Presentations.Add(0)
    $pres.PageSetup.SlideWidth = [single]$A.slideWidth
    $pres.PageSetup.SlideHeight = [single]$A.slideHeight
    [void]$pres.Slides.Add(1, 12)
    if (Test-Path -LiteralPath ([string]$A.out)) { Remove-Item -LiteralPath ([string]$A.out) -Force }
    $pres.SaveAs([string]$A.out, 25)
    L "carrier saved $($A.out)"
    Write-JsonFile $A.result ([ordered]@{ out = [string]$A.out })
    return
  }
  try { $oldSec = $app.AutomationSecurity; $app.AutomationSecurity = 1 } catch {}
  $shots = [string]$A.shotsDir
  if ($shots -and -not (Test-Path -LiteralPath $shots)) { New-Item -ItemType Directory -Force $shots | Out-Null }
  $stage = 'opening the presentation with the engine'
  $pres = $app.Presentations.Open([string]$A.engine, -1, 0, -1)
  Start-Sleep -Milliseconds 800
  # the pages are read as they are: without the picture of the PowerPoint shapes that lie above them in the deck
  # (the host shows that picture over a page during a show unless the deck has this tag)
  try { [void]$pres.Tags.Add('HtmlOver', '0') } catch {}
  $stage = 'opening the presentation that gets the shapes'
  $isNew = -not [string]$A.target
  if ($isNew) {
    $tpres = $app.Presentations.Add(0)
    $tpres.PageSetup.SlideWidth = $(if ($A.slideWidth) { [single]$A.slideWidth } else { [single]$pres.PageSetup.SlideWidth })
    $tpres.PageSetup.SlideHeight = $(if ($A.slideHeight) { [single]$A.slideHeight } else { [single]$pres.PageSetup.SlideHeight })
  } else {
    $tpres = $app.Presentations.Open([string]$A.target, 0, 0, 0)
  }
  $tName = [string]$tpres.Name
  $had = [int]$tpres.Slides.Count
  $results = @()
  $touched = New-Object Collections.ArrayList
  function Draw-Result([string]$r) { if ($r -match '^ok slide=(\d+)') { $n = [int]$Matches[1]; if (-not $touched.Contains($n)) { [void]$touched.Add($n) }; return $n }; return 0 }

  if ([string]$A.mode -eq 'spec') {
    $stage = 'drawing'
    # area = [left, top, width, height] as texts, in points or percent of the slide: the same place for every description
    $al = 0.0; $at = 0.0; $aw = 0.0; $ah = 0.0
    if (@($A.area).Count -eq 4) {
      $tw = [double]$tpres.PageSetup.SlideWidth; $th = [double]$tpres.PageSetup.SlideHeight
      $conv = { param($v, [double]$total) $v = ([string]$v).Trim(); if ($v.EndsWith('%')) { return ([double]$v.TrimEnd('%')) / 100.0 * $total }; return [double]$v }
      $al = & $conv $A.area[0] $tw; $at = & $conv $A.area[1] $th; $aw = & $conv $A.area[2] $tw; $ah = & $conv $A.area[3] $th
    }
    foreach ($s in @($A.specs)) {
      $json = [IO.File]::ReadAllText([string]$s.file, [Text.Encoding]::UTF8)
      if ([double]$s.width -gt 0) { $al = [double]$s.left; $at = [double]$s.top; $aw = [double]$s.width; $ah = [double]$s.height }
      $r = Invoke-HdMacro $app $pres 'InlineHtml_Shapes' @($tName, [int]$s.slide, $json, [single]$al, [single]$at, [single]$aw, [single]$ah)
      $to = Draw-Result $r
      L "spec $($s.file) -> $r"
      $results += [pscustomobject][ordered]@{ page = 0; slide = [int]$s.slide; toSlide = $to; live = $true; result = [string]$r; notes = ''; picture = ''; pagePicture = '' }
    }
  } else {
    $walker = [IO.File]::ReadAllText([string]$A.walkerFile, [Text.Encoding]::UTF8)
    $optsBase = [ordered]@{}
    if ($A.opts) { foreach ($pr in $A.opts.PSObject.Properties) { $optsBase[$pr.Name] = $pr.Value } }
    if ([bool]$A.backdrop) { $optsBase['backdrop'] = $true }
    $installedJs = '[]'
    if (@($A.installed).Count -gt 0) { $installedJs = (ConvertTo-Json -InputObject @($A.installed | ForEach-Object { [string]$_ }) -Compress) }
    $settle = 1500; if ($A.settleMs -ne $null -and [int]$A.settleMs -ge 0) { $settle = [int]$A.settleMs }
    $split = ([string]$A.tall -ne 'first')
    $picDir = Join-Path $(if ($shots) { Split-Path -Parent $shots } else { [IO.Path]::GetTempPath() }) 'pics'
    if (-not (Test-Path -LiteralPath $picDir)) { New-Item -ItemType Directory -Force $picDir | Out-Null }
    $tw = [double]$tpres.PageSetup.SlideWidth; $th = [double]$tpres.PageSetup.SlideHeight
    $targets = @()
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
      $tag = ''; try { $tag = [string]$pres.Slides.Item($i).Tags.Item('HtmlPage') } catch {}
      if (-not $tag) { continue }
      $ar = $null; try { $ar = $pres.Slides.Item($i).Shapes.Item('htmlArea') } catch {}
      if (-not $ar) { continue }
      $targets += [pscustomobject]@{ slide = $i; page = [int]$tag; left = [double]$ar.Left; top = [double]$ar.Top; width = [double]$ar.Width; height = [double]$ar.Height }
    }
    if ($targets.Count -eq 0) { throw 'the presentation has no HTML pages' }
    $stage = 'starting the slide show'
    $ss = $pres.SlideShowSettings; $ss.ShowType = 1
    $w = $ss.Run()
    Start-Sleep -Milliseconds 2500
    if (-not (ShowWin)) { throw 'the slide show window did not appear' }
    $dead = 0
    $insertedAt = New-Object Collections.ArrayList     # where this run has put new slides into the target
    # the number a slide of the target has now, after the slides this run has put before it
    function NowAt([int]$n) { $c = $n; foreach ($pos in $insertedAt) { if ([int]$pos -le $c) { $c++ } }; return $c }
    $places = @(); if ($A.places) { $places = @($A.places) }
    $toPct = { param($v, [double]$total) $v = ([string]$v).Trim(); if ($v.EndsWith('%')) { return ([double]$v.TrimEnd('%')) / 100.0 * $total }; return [double]$v }
    $ti = -1
    function Snap([int]$page, [string]$file) {
      try { if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file -Force } } catch {}
      try { if ((Invoke-HdMacro $app $pres 'InlineHtml_Snap' @($page, $file)) -eq 'ok' -and (Test-Path -LiteralPath $file)) { return $file } } catch {}
      return ''
    }
    foreach ($t in $targets) {
      $ti++
      $stage = "reading slide $($t.slide)"
      try { if ($w.View.Slide.SlideIndex -ne $t.slide) { $w.View.GotoSlide($t.slide) } } catch { $w.View.GotoSlide($t.slide) }
      $live = $false; $status = ''
      $clock = [Diagnostics.Stopwatch]::StartNew()
      $limit = 25; if ($dead -ge 2) { $limit = 6 }
      while ($clock.Elapsed.TotalSeconds -lt $limit) {
        Start-Sleep -Milliseconds 400
        $status = ((Invoke-HdMacro $app $pres 'InlineHtml_Status') -split "`r`n")[0]
        if ($status -match (' cur=' + $t.page + ' ') -and $status -match ' shown=True ' -and $status -match (' p' + $t.page + '\[alive,hooked')) { $live = $true; break }
      }
      if (-not $live) {
        $dead++
        $one = [ordered]@{ page = $t.page; slide = $t.slide; screen = 1; screens = 1; toSlide = 0; live = $false; result = ''; notes = ''; picture = ''; pagePicture = '' }
        $one.result = 'SHAPES-NOTLIVE ' + $(if ($status -match ' engine=modern ') { 'the page did not come alive in time' } elseif ($status -match '^pages=') { 'the slide show is not using the modern engine (Edge WebView2)' } else { 'the host code did not answer (macros off?)' })
        L "slide $($t.slide): $($one.result) [$status]"
        $results += [pscustomobject]$one
        continue
      }
      $dead = 0
      Start-Sleep -Milliseconds $settle
      # the page reader, once per page; "ok" or what went wrong while it was read in
      $def = PageEval $t.page ($walker + "`n;(window.PHShapes ? (window.PHShapes.installed = " + $installedJs + ", 'ok') : 'no PHShapes')")
      if ($def -ne 'ok') { L "slide $($t.slide): page reader not defined: $def" }
      # A slide has no scroll bars: they go while the page is read. The page gets their room, the host gives it its
      # own width again (a moment later): wait until its size stands still.
      $bars = PageEval $t.page '(function(){try{return String(PHShapes.bars(false));}catch(e){return "ERR "+e;}})()'
      if ($bars -eq 'true') {
        $sizeJs = '(function(){return window.innerWidth+"x"+window.innerHeight+"/"+document.documentElement.clientWidth;})()'
        $was = ''; $same = 0
        for ($k = 0; $k -lt 14 -and $same -lt 2; $k++) {
          Start-Sleep -Milliseconds 200
          $now = [string](PageEval $t.page $sizeJs)
          if ($now -eq $was) { $same++ } else { $same = 0; $was = $now }
        }
        L "slide $($t.slide): scroll bars hidden, the page is $was"
      }
      $screens = 1
      if ($split) { try { $screens = [int](PageEval $t.page '(function(){try{return String(PHShapes.screens());}catch(e){return "1";}})()') } catch { $screens = 1 } }
      if ($screens -lt 1) { $screens = 1 }
      # where it goes: the same slide of the target, in the place of the HTML area; or a new slide
      $l = 0.0; $tp = 0.0; $wd = 0.0; $ht = 0.0
      $place = $null; $want = $t.slide
      if ($places.Count -gt 0) {
        $place = $places[[Math]::Min($ti, $places.Count - 1)]
        $want = [int]$place.slide
        if (@($place.area).Count -eq 4) { $l = & $toPct $place.area[0] $tw; $tp = & $toPct $place.area[1] $th; $wd = & $toPct $place.area[2] $tw; $ht = & $toPct $place.area[3] $th }
        $part = ($wd -gt 0) -and ($l -gt 0.5 -or $tp -gt 0.5 -or $wd -lt $tw - 0.5 -or $ht -lt $th - 0.5)
      } else {
        if (-not $isNew) { $l = $t.left; $tp = $t.top; $wd = $t.width; $ht = $t.height }
        $part = (-not $isNew) -and ($l -gt 0.5 -or $tp -gt 0.5 -or $wd -lt $tw - 0.5 -or $ht -lt $th - 0.5)
      }
      $prevTo = 0
      for ($sc = 0; $sc -lt $screens; $sc++) {
        $tagName = "{0:D2}" -f $t.slide; if ($sc -gt 0) { $tagName += "_$($sc + 1)" }
        $one = [ordered]@{ page = $t.page; slide = $t.slide; screen = $sc + 1; screens = $screens; toSlide = 0; live = $true; result = ''; notes = ''; picture = ''; pagePicture = '' }
        if ($screens -gt 1) {
          [void](PageEval $t.page ('(function(){try{return String(PHShapes.scroll(' + $sc + '));}catch(e){return "ERR "+e;}})()'))
          Start-Sleep -Milliseconds 700
        }
        # the browser's own pictures of the page
        $full = Snap $t.page (Join-Path $(if ($shots) { $shots } else { $picDir }) ("page_slide_$tagName.png"))
        if ($full -and $shots) { $one.pagePicture = $full }
        $o = [ordered]@{}; foreach ($k in $optsBase.Keys) { $o[$k] = $optsBase[$k] }
        if ($part) { $o['strict'] = $true }
        $optsJs = (ConvertTo-Json -InputObject $o -Compress -Depth 6)
        $plan = PageEval $t.page ('(function(){try{return JSON.stringify(PHShapes.plan(' + $optsJs + '));}catch(e){return "ERR "+(e&&e.stack?e.stack:e);}})()')
        $needGround = $plan -match '"ground":true'; $needPeel = $plan -match '"peel":[1-9]'
        $bare = ''; $ground = ''; $peel = ''
        $m = PageEval $t.page '(function(){try{return String(PHShapes.bare(1));}catch(e){return "ERR "+(e&&e.stack?e.stack:e);}})()'
        if ($m -eq '1') {
          Start-Sleep -Milliseconds 350
          $bare = Snap $t.page (Join-Path $picDir "bare_$tagName.png")
          if ($needGround) {
            [void](PageEval $t.page '(function(){try{return String(PHShapes.bare(2));}catch(e){return "ERR "+e;}})()')
            Start-Sleep -Milliseconds 300
            $ground = Snap $t.page (Join-Path $picDir "ground_$tagName.png")
          }
          if ($needPeel) {
            [void](PageEval $t.page '(function(){try{return String(PHShapes.bare(3));}catch(e){return "ERR "+e;}})()')
            Start-Sleep -Milliseconds 300
            $peel = Snap $t.page (Join-Path $picDir "peel_$tagName.png")
          }
        }
        $back = PageEval $t.page '(function(){try{return String(PHShapes.bare(0));}catch(e){return "ERR "+(e&&e.stack?e.stack:e);}})()'
        Start-Sleep -Milliseconds 150
        L "slide $($t.slide) screen $($sc + 1)/$($screens): plan=$plan bare=$m back=$back pictures: full=$([bool]$full) bare=$([bool]$bare) ground=$([bool]$ground) peel=$([bool]$peel)"
        $o['pictures'] = [ordered]@{ page = [bool]$bare; ground = [bool]$ground; peel = [bool]$peel; full = [bool]$full }
        $optsJs = (ConvertTo-Json -InputObject $o -Compress -Depth 6)
        $js = '(function(){try{return PHShapes.walk(' + $optsJs + ');}catch(e){return {error:String(e&&e.stack?e.stack:e)};}})()'
        $toSlide = 0
        if ($sc -gt 0 -and -not $isNew -and $prevTo -ge 1) {
          $toSlide = -$prevTo          # a new slide right after the one of the screen before
        } elseif ($sc -eq 0 -and -not $isNew -and $want -ge 1 -and $want -le $had) {
          $toSlide = NowAt $want
          # the shape that marked the place ({{html:file.html}}) or the still of an earlier build gives way
          try {
            $ts = $tpres.Slides.Item($toSlide)
            for ($k = $ts.Shapes.Count; $k -ge 1; $k--) {
              $sh = $ts.Shapes.Item($k)
              $txt = ''; try { if ($sh.HasTextFrame -and $sh.TextFrame.HasText) { $txt = [string]$sh.TextFrame.TextRange.Text } } catch {}
              $alt = ''; try { $alt = [string]$sh.AlternativeText } catch {}
              if ($sh.Name -eq 'htmlArea' -or $txt -match '^\s*\{\{html:' -or $alt -match '^\s*\{\{html:') { $sh.Delete() }
            }
          } catch { L "slide $($t.slide): marker not removed: $($_.Exception.Message)" }
        }
        $r = Invoke-HdMacro $app $pres 'InlineHtml_PageShapes' @([int]$t.page, $js, $tName, [int]$toSlide, [single]$l, [single]$tp, [single]$wd, [single]$ht, ($bare + '|' + $ground + '|' + $peel + '|' + $full))
        $one.result = [string]$r
        $one.toSlide = Draw-Result $r
        if ($one.toSlide -ge 1) { if ($toSlide -lt 0) { [void]$insertedAt.Add($one.toSlide) }; $prevTo = $one.toSlide }
        try { $one.notes = PageEval $t.page '(function(){try{return JSON.stringify(PHShapes.last ? PHShapes.last.notes : null);}catch(e){return "";}})()' } catch {}
        if ($env:PPTHTML_SHAPES_DUMP -and $shots) {
          # maintenance: the whole description, as the page reader made it
          try { [IO.File]::WriteAllText((Join-Path $shots ("spec_slide_$tagName.json")), (PageEval $t.page '(function(){try{var s=JSON.parse(JSON.stringify(PHShapes.last));for(var i=0;i<s.items.length;i++){if(s.items[i].src&&s.items[i].src.length>200){s.items[i].src=s.items[i].src.slice(0,60)+"...("+s.items[i].src.length+")";}}return JSON.stringify(s);}catch(e){return String(e);}})()'), (New-Object Text.UTF8Encoding($false))) } catch {}
        }
        L "slide $($t.slide) (page $($t.page)) screen $($sc + 1) -> slide $($one.toSlide): $r"
        $results += [pscustomobject]$one
      }
      if ($screens -gt 1) { [void](PageEval $t.page '(function(){try{return String(PHShapes.scroll(0));}catch(e){return "";}})()') }
      if ($bars -eq 'true') { [void](PageEval $t.page '(function(){try{return String(PHShapes.bars(true));}catch(e){return "";}})()') }
    }
    $stage = 'ending the slide show'
    try { $w.View.Exit() } catch {}; $w = $null
    Start-Sleep -Milliseconds 1200
    $endClock = [Diagnostics.Stopwatch]::StartNew()
    while ($endClock.Elapsed.TotalSeconds -lt 25) {
      $endStatus = ''; try { $endStatus = [string](Invoke-HdMacro $app $pres 'InlineHtml_Status') } catch {}
      if ($endStatus -match '^pages=\d+ up=False ') { break }
      Start-Sleep -Milliseconds 300
    }
  }
  $stage = 'saving'
  if ($shots) {
    $sw = [double]$tpres.PageSetup.SlideWidth; $sh2 = [double]$tpres.PageSetup.SlideHeight
    foreach ($one in $results) {
      if ([int]$one.toSlide -lt 1) { continue }
      $pf = Join-Path $shots ("shapes_slide_{0:D2}.png" -f [int]$one.toSlide)
      try { $tpres.Slides.Item([int]$one.toSlide).Export($pf, 'PNG', 1600, [int](1600 * $sh2 / $sw)); $one.picture = $pf } catch { L "picture of slide $($one.toSlide) failed: $($_.Exception.Message)" }
      if ($env:PPTHTML_SHAPES_DUMP) {
        # maintenance: every shape of the slide, with the place of its text as PowerPoint laid it out
        try { [IO.File]::WriteAllText((Join-Path $shots ("info_slide_{0:D2}.txt" -f [int]$one.toSlide)), ([string](Invoke-HdMacro $app $pres 'InlineHtml_ShapesInfo' @($tName, [int]$one.toSlide))).Replace("`n", "`r`n"), (New-Object Text.UTF8Encoding($false))) } catch {}
      }
    }
  }
  $saveTo = [string]$A.saveTo
  if (Test-Path -LiteralPath $saveTo) { Remove-Item -LiteralPath $saveTo -Force }
  $ext = [IO.Path]::GetExtension($saveTo).ToLowerInvariant()
  if ($isNew) {
    # a new presentation starts with no slide; nothing drawn = nothing to save
    if ($tpres.Slides.Count -lt 1) { throw 'nothing was drawn' }
    $tpres.SaveAs($saveTo, $(if ($ext -eq '.pptm') { 25 } else { 24 }))
  } else {
    $tpres.SaveCopyAs($saveTo)
  }
  L "saved $saveTo slides=$($tpres.Slides.Count)"
  Write-JsonFile $A.result ([ordered]@{ out = $saveTo; slideCount = [int]$tpres.Slides.Count; slides = @($results) })
} catch {
  L "ERROR while ${stage}: $($_.Exception.Message) $($_.InvocationInfo.PositionMessage)"
  Write-JsonFile $A.result ([ordered]@{ error = "while ${stage}: $($_.Exception.Message)"; stage = $stage })
} finally {
  try { if ($app.SlideShowWindows.Count -gt 0) { $app.SlideShowWindows.Item(1).View.Exit(); Start-Sleep -Milliseconds 800 } } catch {}
  try { if ($tpres) { $tpres.Saved = -1; $tpres.Close() } } catch {}
  try { if ($pres) { $pres.Saved = -1; $pres.Close() } } catch {}
  try { if ($app -and $oldSec -ne $null) { $app.AutomationSecurity = $oldSec } } catch {}
}
