param([Parameter(Mandatory)][string]$Deck, [Parameter(Mandatory)][string]$OutDir, [int]$Width = 1600)
# The slides of a presentation as pictures (1.png, 2.png ...), drawn by PowerPoint for Windows. web.py calls this for the version for browsers.
$ErrorActionPreference = 'Stop'
$running = [bool](Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = New-Object -ComObject PowerPoint.Application
$safety = $app.AutomationSecurity
try {
  $app.AutomationSecurity = 3                         # its macros do not run
  $show = $app.Presentations.Open($Deck, -1, 0, 0)    # to read only, without a window
  $height = [int]($Width * $show.PageSetup.SlideHeight / $show.PageSetup.SlideWidth)
  foreach ($slide in $show.Slides) { $slide.Export((Join-Path $OutDir "$($slide.SlideIndex).png"), 'PNG', $Width, $height) }
  $show.Saved = -1
  $show.Close()
} finally {
  $app.AutomationSecurity = $safety
  if (-not $running) { $app.Quit() }
}
