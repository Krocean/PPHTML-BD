<#
Goes through a finished deck in the PowerPoint of this PC as a presenter does, with the Space bar: is every page live, how
soon after the key, does it report script errors? The pictures of the pages go into a folder beside the deck.

  powershell -ExecutionPolicy Bypass -File dev\show.ps1 talk.pptm

Hands off the keyboard until it is through. GitHub has no PowerPoint, so nothing runs this by itself.
#>
param([Parameter(Mandatory)][string]$Deck)
$ErrorActionPreference = 'Stop'
$file = (Resolve-Path -LiteralPath $Deck).ProviderPath
$out = Join-Path (Split-Path $file) ([IO.Path]::GetFileNameWithoutExtension($file) + '_show')
[void](New-Item -ItemType Directory -Force $out)
$keys = New-Object -ComObject WScript.Shell
$app = New-Object -ComObject PowerPoint.Application
$others = $app.Presentations.Count; $safety = $app.AutomationSecurity; $show = $null; $bad = 0
# a macro of the deck (dev/vba/modInline.bas)
function Ask([string]$Macro, [object[]]$More = @()) {
  try { [string]$app.GetType().InvokeMember('Run', 'InvokeMethod', $null, $app, [object[]](@("$($show.Name)!$Macro") + @($More | ForEach-Object { $_.PSObject.BaseObject }))) } catch { '' }
}
try {
  $app.AutomationSecurity = 1                              # macros run
  $show = $app.Presentations.Open($file, -1, 0, -1)        # to read only, with a window
  Start-Sleep -Milliseconds 800
  $clock = [Diagnostics.Stopwatch]::StartNew()
  $view = $show.SlideShowSettings.Run().View
  Start-Sleep -Milliseconds 2500                           # a macro asked for while PowerPoint still loads them breaks all later ones
  $presses = 0
  for ($at = $view.Slide.SlideIndex; $true; $at = $view.Slide.SlideIndex) {
    $page = [string]$show.Slides.Item($at).Tags.Item('HtmlPage'); $live = $false; $said = ''
    while ($page -and -not $live -and $clock.Elapsed.TotalSeconds -lt 20) {
      $said = (Ask 'InlineHtml_Status') -split "`r`n" | Select-Object -First 1
      $live = $said -match " cur=$page .*shown=True .* p$page\[alive"
      if (-not $live) { Start-Sleep -Milliseconds 40 }
    }
    $line = "slide $at" + $(if ($presses) { " after $presses x Space" }) + ': '
    if (-not $page) { $line += 'an ordinary slide' }
    elseif (-not $live) { $bad++; $line += "NOT LIVE after 20 s: $said" }
    else {
      $line += 'live after {0:N2} s' -f $clock.Elapsed.TotalSeconds
      Start-Sleep -Milliseconds 1500                       # its entrance; the next page gets ready meanwhile
      if ((Ask 'InlineHtml_Status') -match " p$page\[[^\]]*ERR\{(.*?)\}") { $bad++; $line += ", SCRIPT ERROR: $($Matches[1])" }
      if ((Ask 'InlineHtml_Snap' @([int]$page, (Join-Path $out "$at.png"))) -ne 'ok') { $line += ', no picture' }
    }
    $line
    if ($at -ge $show.Slides.Count) { break }
    # a page that scrolls takes the Space bar until its end
    for ($presses = 1; $presses -le 40; $presses++) {
      $clock.Restart(); $keys.SendKeys(' ')
      while ($view.Slide.SlideIndex -eq $at -and $clock.ElapsedMilliseconds -lt 1200) { Start-Sleep -Milliseconds 15 }
      if ($view.Slide.SlideIndex -ne $at) { break }
    }
    if ($view.Slide.SlideIndex -eq $at) { $bad++; "slide ${at}: the Space bar does not go on"; $presses = 0; $clock.Restart(); $view.Next() }
  }
  $view.Exit()
  $clock.Restart()                                         # pages that were changed are being saved
  while ((Ask 'InlineHtml_Status') -notmatch '^pages=\d+ up=False ' -and $clock.Elapsed.TotalSeconds -lt 60) { Start-Sleep -Milliseconds 300 }
} finally {
  if ($show) { $show.Saved = -1; $show.Close() }
  $app.AutomationSecurity = $safety
  if (-not $others) { $app.Quit() }
}
if ($bad) { "to look at: $bad"; exit 1 }
"all pages live, no script errors; pictures: $out"
