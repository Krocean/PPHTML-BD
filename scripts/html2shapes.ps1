param(
  [string]$Job,             # job file as for html2ppt.ps1 ("pages", "deck", "slideSize" ...): every page becomes PowerPoint shapes
  [string]$Html,            # or: one HTML file, or several separated by | (each one a full slide)
  [string]$Spec,            # or, instead of a page: a description of elements (JSON, see references\shapes.md)
  [string]$Into,            # an existing presentation that gets the shapes (-Html / -Spec). Without it: a new presentation
  [int]$Slide = 0,          # with -Into: the slide that gets them (0 = a new slide at the end)
  [string]$Area = '',       # with -Into: where on that slide, "left,top,width,height" in points or percent
                            # ("50%,20%,50%,80%"). Default: the whole slide
  [string]$Out,             # result. Default: next to the input, <name>.pptx (with -Into: <name>-shapes + the format of that file)
  [string]$SlideSize = '16:9',   # for a new presentation: 16:9, 4:3 or WIDTHxHEIGHT in points
  [string]$Canvas = '',     # -Html: the size the pages are laid out at, WIDTHxHEIGHT in px (for example 1280x720); what comes
                            # out is scaled to its place. Default: the size of the place (a whole 16:9 slide: 1280x720)
  [switch]$Backdrop,        # pages: also put the browser's own picture of the page, without its text, under the shapes.
                            # Nothing of the look is lost (canvas, effects, anything that has no shape); the text stays editable
  [string]$Tables = '',     # pages: native (default) = an HTML table becomes a PowerPoint table; boxes = a box and a text box per cell
  [string]$Tall = '',       # pages: split (default) = a page that is taller than the slide becomes one slide per screen; first = only what is seen first
  [int]$SettleMs = -1,      # pages: wait after a page is live before it is read (default 1500; entrances must be over)
  [switch]$KeepHidden,      # leave the hidden PowerPoint running afterwards
  [int]$QueueWaitSec = -1   # how long to wait for the turn when another ppt-html command is using the hidden PowerPoint
                            # (default 240, or the environment variable PPTHTML_QUEUE_WAIT); after that: BUSY, exit code 75
)
# HTML -> PowerPoint shapes: what html2ppt.ps1 puts on a slide as a live page, this command rebuilds as ordinary
# PowerPoint shapes (boxes, text boxes, pictures, tables) that can be edited in PowerPoint. No macros in the
# result, nothing runs in the slide show.
#   html2shapes.ps1 -Html "a.html|b.html" -Out deck.pptx          each page becomes a slide of a new presentation
#   html2shapes.ps1 -Job job.json                                 the pages of a job; with "deck" and "area" in the
#                                                                 job, the elements go into those slides, in that place
#   html2shapes.ps1 -Html card.html -Into deck.pptx -Slide 3 -Area "50%,20%,45%,60%"     elements into an existing slide
#   html2shapes.ps1 -Html page.html -Canvas 1280x720 -Into deck.pptx -Slide 3 -Area "50%,20%,45%,45%"
#                                                                 a page made for 1280x720, scaled down into that place
#   html2shapes.ps1 -Spec elements.json -Into deck.pptx -Slide 3                         elements from a description
# How: the pages are built into a throw-away .pptm with html2ppt.ps1 and run in the hidden slide show; the page
# reader (assets\kit\kit-shapes.js) describes each live page as the browser laid it out, and the engine in the
# host code (scripts\vba\modShapes.bas) draws that description into the presentation.
# Output: one line per slide ("slide N: N shapes ..."), what was left out, the pictures to compare, the file.
# Exit codes: 0 done; 2 the pages need fixing (the report of html2ppt.ps1 is shown); 3 the input / this PC cannot
# be used as asked; 4 a page was not live or could not be drawn; 1 unexpected error;
# 75 BUSY: another ppt-html command was using the hidden PowerPoint for longer than -QueueWaitSec; nothing was started.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'lib\common.ps1')
if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }   # PowerShell 7 (pwsh): lib\common.ps1 has said what to run instead
Initialize-Console
# There is one hidden PowerPoint per PC: the commands that use it take turns (lib\common.ps1, Enter-HdQueue).
$queue = Enter-HdQueue $QueueWaitSec 'html2shapes.ps1'
if (-not $queue.Got) { Say $queue.Message; exit 75 }
if ($queue.Message) { Say $queue.Message }
$exit = 0
$hdStarted = $false
$heldBefore = $env:PPTHTML_QUEUE_HELD
$work = New-WorkDir 'html2shapes'
$Res = [ordered]@{ ok = $false; out = ''; workDir = $work; slides = @(); warnings = @() }
function Warn([string]$s) { $script:Res.warnings += $s; Say "  WARNING: $s" }
function Fail([int]$code, [string]$msg) { $script:exit = $code; throw $msg }
# The fonts of this PC under every name they have (a font has an English name and often one in the language of its
# maker; Windows reports the one of its own language first). Empty when Windows does not say.
function Get-FontNames {
  if ($null -ne $script:FontNames) { return $script:FontNames }
  $list = New-Object Collections.ArrayList; $seen = @{}
  try {
    Add-Type -AssemblyName System.Drawing
    foreach ($f in (New-Object Drawing.Text.InstalledFontCollection).Families) {
      foreach ($nm in @($f.Name, $f.GetName(1033), $f.GetName(1042))) {
        if ($nm) { $low = ([string]$nm).ToLowerInvariant(); if (-not $seen.ContainsKey($low)) { $seen[$low] = $true; [void]$list.Add([string]$nm) } }
      }
    }
  } catch {}
  $script:FontNames = @($list)
  return $script:FontNames
}
# A private copy of a presentation (the original may be open, or lie in a folder that security software watches).
function Copy-Private([string]$Source, [string]$Name) {
  $dir = Join-Path $work 'src'
  if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
  $copy = Join-Path $dir ($Name + [IO.Path]::GetExtension($Source))
  # quoted here: PowerShell quotes only a path with a space, and cmd cuts an unquoted one at & , ; = ^
  try { & cmd.exe /d /c copy /Y /B ('"' + $Source + '"') ('"' + $copy + '"') | Out-Null } catch {}
  if ((Test-Path -LiteralPath $copy) -and ((Get-Item -LiteralPath $copy).Length -eq (Get-Item -LiteralPath $Source).Length)) { return $copy }
  try { [IO.File]::Copy($Source, $copy, $true); return $copy } catch {}
  Fail 3 "The presentation could not be copied for working on it: $Source"
}
try {
  $base = (Get-Location).ProviderPath
  $modeSpec = [bool]$Spec
  if ($modeSpec -and ($Job -or $Html)) { Fail 3 'Give either -Spec (a description of elements) or pages (-Job / -Html), not both.' }
  if (-not $modeSpec -and -not $Job -and -not $Html) { Fail 3 'Nothing to convert: give -Html "a.html|b.html", -Job job.json or -Spec elements.json.' }
  if ($Job -and $Into) { Fail 3 '-Into goes with -Html or -Spec. A job names its presentation itself ("deck").' }
  if ($Tables -and @('native', 'boxes') -notcontains $Tables.ToLowerInvariant()) { Fail 3 "-Tables takes native or boxes (got '$Tables')." }
  if ($Tall -and @('split', 'first') -notcontains $Tall.ToLowerInvariant()) { Fail 3 "-Tall takes split or first (got '$Tall')." }
  $canvasW = 0; $canvasH = 0
  if ($Canvas.Trim()) {
    if ($Canvas -notmatch '^\s*(\d{2,4})\s*[xX*]\s*(\d{2,4})\s*$') { Fail 3 "-Canvas takes WIDTHxHEIGHT in px, for example 1280x720 (got '$Canvas')." }
    $canvasW = [int]$Matches[1]; $canvasH = [int]$Matches[2]
    if ($canvasW -lt 200 -or $canvasH -lt 120 -or $canvasW -gt 5000 -or $canvasH -gt 5000) { Fail 3 "-Canvas: between 200x120 and 5000x5000 px (got '$Canvas')." }
    if (-not $Html -or $Job) { Fail 3 '-Canvas goes with -Html (pages that are scaled into their place).' }
  }
  $intoPath = ''
  if ($Into) {
    $intoPath = Resolve-UserPath $Into $base
    if (-not (Test-Path -LiteralPath $intoPath)) { Fail 3 "Presentation not found: $intoPath" }
  }
  # "left,top,width,height" -> four texts (numbers in points, or percent of the slide)
  $areaParts = @()
  if ($Area.Trim()) {
    $areaParts = @($Area -split '[,;]' | ForEach-Object { $_.Trim() })
    if ($areaParts.Count -ne 4 -or @($areaParts | Where-Object { $_ -notmatch '^\d+(\.\d+)?%?$' }).Count -gt 0) { Fail 3 "-Area takes ""left,top,width,height"" in points or percent, for example ""50%,20%,45%,60%"" (got '$Area')." }
    if (-not $Into) { Fail 3 '-Area goes with -Into (a place on a slide of an existing presentation).' }
  }
  $sw = 960.0; $sh = 540.0
  if ($SlideSize -eq '4:3') { $sw = 720.0; $sh = 540.0 }
  elseif ($SlideSize -match '^\s*(\d+(?:\.\d+)?)\s*[xX*]\s*(\d+(?:\.\d+)?)\s*$') { $sw = [double]$Matches[1]; $sh = [double]$Matches[2] }
  elseif ($SlideSize -ne '16:9') { Fail 3 "Unknown slide size '$SlideSize' (use 16:9, 4:3 or WIDTHxHEIGHT in points)." }
  $shots = Join-Path $work 'shots'; New-Item -ItemType Directory -Force $shots | Out-Null
  $run = $null
  $firstInput = ''

  if ($modeSpec) {
    # ---------------------------------------------------------------- elements from a description
    $specPath = Resolve-UserPath $Spec $base
    if (-not (Test-Path -LiteralPath $specPath)) { Fail 3 "Description not found: $specPath" }
    $firstInput = $specPath
    $specText = [Text.Encoding]::UTF8.GetString((Read-UserBytes $specPath)).TrimStart([char]0xFEFF)
    try { [void]($specText | ConvertFrom-Json) } catch { Fail 3 "The description is not valid JSON: $($_.Exception.Message)" }
    $specCopy = Join-Path $work 'spec.json'
    [IO.File]::WriteAllText($specCopy, $specText, $script:Utf8NoBom)
    Say '[1/2] Drawing the elements (hidden PowerPoint) ...'
    try { Start-Hd | Out-Null; $hdStarted = $true } catch { Fail 3 "PowerPoint could not be started on this PC: $($_.Exception.Message)" }
    # a blank presentation that carries the engine; it draws into the presentation that gets the shapes
    $blank = Join-Path $work 'carrier0.pptm'
    $c = Invoke-HdChild -Script 'shapes_run.ps1' -WorkDir $work -Params @{ phase = 'carrier'; out = $blank; slideWidth = $sw; slideHeight = $sh }
    if (-not $c.Ok) { Fail 3 (Format-ChildFailure $c 'Preparing the engine') }
    $vba = Join-Path $work 'vbaProject.bin'
    [void](New-VbaProject $vba)
    $carrier = Join-Path $work 'carrier.pptm'
    [void](Add-VbaToPackage $blank $vba $carrier)
    $target = ''
    if ($intoPath) { $target = Copy-Private $intoPath 'target' }
    $one = @{ file = $specCopy; slide = $Slide; left = 0; top = 0; width = 0; height = 0 }
    $params = @{ phase = 'run'; mode = 'spec'; engine = $carrier; target = $target; slideWidth = $sw; slideHeight = $sh; shotsDir = $shots; specs = @($one); area = $areaParts }
  } else {
    # ---------------------------------------------------------------- pages
    $jobObj = $null
    $pages = New-Object Collections.ArrayList
    $deckPath = ''
    if ($Job) {
      $jobPath = Resolve-UserPath $Job $base
      if (-not (Test-Path -LiteralPath $jobPath)) { Fail 3 "Job file not found: $jobPath" }
      $jobObj = Read-JsonFile $jobPath
      $jobDir = Split-Path -Parent $jobPath
      $htmlBase = $jobDir
      if ($jobObj.htmlDir) { $htmlBase = Resolve-UserPath ([string]$jobObj.htmlDir) $jobDir }
      foreach ($p in @($jobObj.pages)) {
        if (-not ($p -and $p.html)) { continue }
        $pg = [ordered]@{ html = (Resolve-UserPath ([string]$p.html) $htmlBase) }
        if ($p.slide -ne $null) { $pg['slide'] = $p.slide }
        if ($p.area -ne $null) { $pg['area'] = $p.area }
        [void]$pages.Add($pg)
      }
      if ($jobObj.deck) { $deckPath = Resolve-UserPath ([string]$jobObj.deck) $jobDir }
      $firstInput = $jobPath
      if ($jobObj.out -and -not $Out) { $Out = [IO.Path]::ChangeExtension((Resolve-UserPath ([string]$jobObj.out) $jobDir), '.pptx') }
    }
    if ($Html) {
      foreach ($h in ($Html -split '\|')) {
        if (-not $h.Trim()) { continue }
        $pg = [ordered]@{ html = (Resolve-UserPath $h $base) }
        if ($intoPath -and $Slide -ge 1) { $pg['slide'] = $Slide }
        if ($areaParts.Count -eq 4) { $pg['area'] = [ordered]@{ left = $areaParts[0]; top = $areaParts[1]; width = $areaParts[2]; height = $areaParts[3] } }
        [void]$pages.Add($pg)
      }
      if (-not $firstInput) { $firstInput = [string]$pages[0].html }
      if ($intoPath) { $deckPath = $intoPath }
    }
    if ($pages.Count -eq 0) { Fail 3 'The job has no pages ("pages": [ { "html": ... } ]).' }
    foreach ($p in $pages) { if (-not (Test-Path -LiteralPath ([string]$p.html))) { Fail 3 "HTML file not found: $($p.html)" } }
    if ($deckPath -and -not (Test-Path -LiteralPath $deckPath)) { Fail 3 "Presentation not found: $deckPath" }
    Say "[1/3] Building the pages (html2ppt.ps1) ..."
    $builtPptm = Join-Path $work 'pages.pptm'
    $pj = [ordered]@{ out = $builtPptm; pages = $pages; engine = 'modern'; web = $false; share = $false; mac = $false }
    $places = @()
    if ($canvasW -gt 0) {
      # The pages are read at their own size, each one as a whole slide of a presentation of that size; where they
      # go in the presentation that gets the shapes is told apart from that.
      $readPages = New-Object Collections.ArrayList
      foreach ($p in $pages) {
        [void]$readPages.Add([ordered]@{ html = $p.html })
        $places += [ordered]@{ slide = $(if ($p.Contains('slide')) { [int]$p.slide } else { 0 }); area = @($areaParts) }
      }
      $pj['pages'] = $readPages
      $pj['slideSize'] = ('{0}x{1}' -f ($canvasW * 0.75).ToString([Globalization.CultureInfo]::InvariantCulture), ($canvasH * 0.75).ToString([Globalization.CultureInfo]::InvariantCulture))
    }
    elseif ($deckPath) { $pj['deck'] = (Copy-Private $deckPath 'deck') }
    elseif ($jobObj -and $jobObj.slideSize) { $pj['slideSize'] = $jobObj.slideSize }
    else { $pj['slideSize'] = $SlideSize }
    if ($jobObj) { foreach ($key in 'fonts', 'images', 'settleMs') { if ($jobObj.$key -ne $null) { $pj[$key] = $jobObj.$key } } }
    $jobFile = Join-Path $work 'job.json'
    Write-JsonFile $jobFile $pj
    # html2ppt.ps1 runs inside the turn this command holds
    $env:PPTHTML_QUEUE_HELD = [string]$PID
    $cmd = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $PSScriptRoot 'html2ppt.ps1'), '-Job', $jobFile, '-NoTest', '-KeepHidden')
    $lines = @(& (Join-Path $PSHOME 'powershell.exe') @cmd)
    $code = $LASTEXITCODE
    try { [IO.File]::WriteAllLines((Join-Path $work 'build.txt'), [string[]]@($lines | ForEach-Object { [string]$_ }), $script:Utf8NoBom) } catch {}
    foreach ($x in $lines) { if ([string]$x -match '^\s*(WARNING|warn):') { Say ('  ' + ([string]$x).Trim()) } }
    if ($code -ne 0 -or -not (Test-Path -LiteralPath $builtPptm)) {
      Say '  html2ppt.ps1 could not build the pages. Its report:'
      foreach ($x in $lines) { Say ('    ' + [string]$x) }
      if ($code -eq 0) { $code = 1 }
      Fail $code "The pages could not be built (html2ppt.ps1 exit code $code)."
    }
    Say "[2/3] Reading the live pages and drawing the shapes (hidden PowerPoint) ..."
    try { Start-Hd | Out-Null; $hdStarted = $true } catch { Fail 3 "PowerPoint could not be started on this PC: $($_.Exception.Message)" }
    $target = ''
    if ($deckPath) { $target = Copy-Private $deckPath 'target' }
    $opts = @{}
    if ($Tables) { $opts['tables'] = $Tables.ToLowerInvariant() }
    # the fonts of this PC (under every name they have): the page reader takes a font of the page only when PowerPoint has it
    $installed = @(Get-FontNames)
    $params = @{ phase = 'run'; mode = 'pages'; engine = $builtPptm; target = $target; shotsDir = $shots; walkerFile = (Join-Path $script:HdSkill 'assets\kit\kit-shapes.js'); opts = $opts; backdrop = [bool]$Backdrop; settleMs = $SettleMs; tall = $(if ($Tall) { $Tall.ToLowerInvariant() } else { 'split' }); installed = @($installed) }
    if ($canvasW -gt 0) { $params['places'] = @($places); $params['slideWidth'] = $sw; $params['slideHeight'] = $sh }
  }

  # ---------------------------------------------------------------- where the result goes
  $ext = '.pptx'
  $targetSource = ''
  if ($modeSpec) { $targetSource = $intoPath } else { $targetSource = $deckPath }
  if ($targetSource) { $ext = [IO.Path]::GetExtension($targetSource).ToLowerInvariant() }
  if (-not $Out) {
    if ($targetSource) { $Out = Join-Path (Split-Path -Parent $targetSource) ([IO.Path]::GetFileNameWithoutExtension($targetSource) + '-shapes' + $ext) }
    else { $Out = [IO.Path]::ChangeExtension($firstInput, '.pptx') }
  }
  $outPath = Resolve-UserPath $Out $base
  if ([IO.Path]::GetExtension($outPath).ToLowerInvariant() -ne $ext) {
    $outPath = [IO.Path]::ChangeExtension($outPath, $ext)
    if ($targetSource) { Say "  note: the result keeps the format of the presentation it was put into: $outPath" }
  }
  if ($targetSource -and ($outPath -ieq $targetSource)) { Fail 3 "The result would overwrite the presentation it is put into. Give another name with -Out." }
  $staged = Join-Path $work ('result' + $ext)
  $params['saveTo'] = $staged
  $timeout = 180; if (-not $modeSpec) { $timeout = 240 + 120 * $pages.Count }
  $run = Invoke-HdChild -Script 'shapes_run.ps1' -WorkDir $work -Params $params -TimeoutSec $timeout
  if (-not $run.Ok) { Fail 4 (Format-ChildFailure $run 'Drawing the shapes') }

  # ---------------------------------------------------------------- report
  $bad = 0; $total = 0
  $fonts = New-Object Collections.ArrayList
  foreach ($s in @($run.Result.slides)) {
    $total++
    $r = [string]$s.result
    $entry = [ordered]@{ slide = [int]$s.toSlide; page = [int]$s.page; result = $r; picture = [string]$s.picture; pagePicture = [string]$s.pagePicture }
    if ($r -match '^ok slide=(\d+) shapes=(\d+) boxes=(\d+) texts=(\d+) pictures=(\d+) lines=(\d+) tables=(\d+) skipped=(\d+)') {
      $parts = @()
      if ([int]$Matches[3]) { $parts += "$($Matches[3]) boxes" }
      if ([int]$Matches[4]) { $parts += "$($Matches[4]) text boxes" }
      if ([int]$Matches[5]) { $parts += "$($Matches[5]) pictures" }
      if ([int]$Matches[6]) { $parts += "$($Matches[6]) lines" }
      if ([int]$Matches[7]) { $parts += "$($Matches[7]) tables" }
      $line = "  slide {0}: {1} shapes ({2})" -f $Matches[1], $Matches[2], ($parts -join ', ')
      if ([int]$s.screens -gt 1) { $line += "  [screen $($s.screen) of $($s.screens) of the page]" }
      if ([int]$Matches[8] -gt 0) {
        $why = ''; if ($r -match ' why=(.*)$') { $why = $Matches[1] }
        $line += "  NOT DRAWN: $([regex]::Match($r, 'skipped=(\d+)').Groups[1].Value) element(s)" + $(if ($why) { " (first: $why)" } else { '' })
      }
      Say $line
      # what the page reader left out, and the fonts the page uses
      if ($s.notes) {
        try {
          $n = [string]$s.notes | ConvertFrom-Json
          $left = @()
          if ($n.skipped) { foreach ($pr in $n.skipped.PSObject.Properties) { $left += ("{0} {1}" -f $pr.Value, $pr.Name) } }
          if ($left.Count -gt 0) { Say ("           not converted: " + ($left -join ', ')) }
          foreach ($f in @($n.fonts)) { if ($f -and -not $fonts.Contains([string]$f)) { [void]$fonts.Add([string]$f) } }
          $entry['notes'] = $n
        } catch {}
      }
      if ($s.picture) { Say "           picture: $($s.picture)" }
      if ($s.pagePicture) { Say "           the page: $($s.pagePicture)" }
    } else {
      $bad++
      Say ("  slide {0}: FAILED  {1}" -f $(if ([int]$s.slide) { $s.slide } else { '?' }), $r)
    }
    $Res.slides += $entry
  }
  if ($total -eq 0) { Fail 4 'Nothing was drawn.' }
  if ($fonts.Count -gt 0) {
    $have = @{}
    foreach ($nm in @(Get-FontNames)) { $have[([string]$nm).ToLowerInvariant()] = $true }
    $missing = @($fonts | Where-Object { $have.Count -gt 0 -and -not $have.ContainsKey(([string]$_).ToLowerInvariant()) })
    Say ("  fonts: " + ($fonts -join ', '))
    if ($missing.Count -gt 0) { Warn ("not installed on this PC: " + ($missing -join ', ') + ". PowerPoint shows another font in their place, so lines may break elsewhere. Install the fonts (also where the file is opened), or build the page with fonts PowerPoint has.") }
  }
  Say $(if ($modeSpec) { '[2/2] Saved.' } else { '[3/3] Saved.' })
  $delivered = Copy-Deliver $staged $outPath
  if (-not $delivered) { Fail 3 "The result could not be written to $outPath (it stays in $staged)." }
  if ($delivered -ne $outPath) { Say "  note: $outPath was in use; saved under another name." }
  $Res.out = $delivered
  Say "  $delivered"
  if ($bad -gt 0) { $exit = 4; Say ''; Say "DONE, but $bad of $total slide(s) could not be converted." }
  else { $Res.ok = $true; Say ''; Say 'DONE.' }
} catch {
  if ($exit -eq 0) { $exit = 1 }
  $Res.error = $_.Exception.Message
  Say "FAILED: $($_.Exception.Message)"
  if ($exit -eq 1) { Say $_.ScriptStackTrace }
} finally {
  $env:PPTHTML_QUEUE_HELD = $heldBefore
  if ($hdStarted -and -not $KeepHidden) { try { [void](Stop-Hd) } catch {} }
  try { Write-JsonFile (Join-Path $work 'result.json') $Res } catch {}
  Say "Details: $(Join-Path $work 'result.json')"
  Exit-HdQueue
}
exit $exit
