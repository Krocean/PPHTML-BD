<#
.SYNOPSIS
  What can be checked without PowerPoint, in a few seconds, on any Windows (also in GitHub Actions): the
  PowerShell scripts parse in Windows PowerShell 5.1, the code files are plain ASCII, the VBA sources keep the
  rules of a deck that opens on Windows and on a Mac, the C# helpers compile with the very Add-Type calls of
  the scripts, the files that the scripts and the documents name exist, and the places that name the version
  agree. The line ends of the checkout do not matter (CRLF and LF are both read).
  Changes nothing in the repository and starts neither PowerPoint nor a browser. The C# helpers are compiled
  into a temporary folder and are not loaded.
  The slide show itself is checked by scripts\doctor.ps1 -Full, which needs PowerPoint.
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File dev\check-static.ps1
#>
# Plain ASCII on purpose: Windows PowerShell 5.1 reads a script without a byte order mark in the old code page.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$script:Fails = 0
$script:Count = 0
function Check([string]$Name, $Ok, [string]$Detail = '') {
  $script:Count++
  if ($Ok) { [Console]::Out.WriteLine("  ok    $Name") } else { $script:Fails++; [Console]::Out.WriteLine("  FAIL  $Name   $Detail") }
}
# The files of one folder of the repository (not the folders under it: a working copy also holds build output).
function Get-Here([string]$Folder, [string]$Filter) {
  $dir = Join-Path $root $Folder
  if (-not (Test-Path -LiteralPath $dir)) { return @() }
  return @(Get-ChildItem -LiteralPath $dir -File -Filter $Filter -Force | Sort-Object Name)
}
function Rel([string]$Full) { return $Full.Substring($root.Length).TrimStart('\') }
function Read-Text([string]$Path) { return [IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8) }
function Read-Lines([string]$Path) { return @((Read-Text $Path) -split "`n" | ForEach-Object { $_.TrimEnd("`r") }) }

$scripts = @(Get-Here 'scripts' '*.ps1') + @(Get-Here 'scripts\lib' '*.ps1') + @(Get-Here 'dev' '*.ps1')
$cs = @(Get-Here 'scripts\cs' '*.cs')
$vba = @(Get-Here 'scripts\vba' '*')

# ---- 1. the scripts parse in the PowerShell the skill runs in
$v = $PSVersionTable.PSVersion
Check 'this is Windows PowerShell 5.1, the one the skill runs in' ($v.Major -eq 5 -and $v.Minor -eq 1) "this is PowerShell $v; start the check with powershell, not pwsh"
$bad = @()
foreach ($f in $scripts) {
  $tokens = $null; $errors = $null
  [void][Management.Automation.Language.Parser]::ParseFile($f.FullName, [ref]$tokens, [ref]$errors)
  if ($errors -and $errors.Count -gt 0) { $bad += ((Rel $f.FullName) + ':' + $errors[0].Extent.StartLineNumber + ' ' + $errors[0].Message) }
}
Check ("PowerShell scripts parse ($($scripts.Count))") ($scripts.Count -gt 0 -and $bad.Count -eq 0) ($bad -join ' | ')

# ---- 2. code files are plain ASCII
$bad = @(); $crlf = 0
$code = @($scripts) + @($cs) + @($vba)
foreach ($f in $code) {
  $bytes = [IO.File]::ReadAllBytes($f.FullName)
  $cr = $false
  for ($i = 0; $i -lt $bytes.Length; $i++) {
    if ($bytes[$i] -gt 127) { $bad += ((Rel $f.FullName) + ' (byte ' + $i + ')'); break }
    if ($bytes[$i] -eq 13) { $cr = $true }
  }
  if ($cr) { $crlf++ }
}
Check ("code files are plain ASCII ($($code.Count))") ($bad.Count -eq 0) ($bad -join ' | ')
[Console]::Out.WriteLine("  note  $crlf of $($code.Count) code files have CRLF line ends in this checkout")

# ---- 3. the VBA sources: short lines, paired #If, Windows declarations kept away from a Mac
$long = @(); $pairs = @(); $ptr = @(); $onMac = @(); $declares = 0
foreach ($f in $vba) {
  $stack = New-Object System.Collections.ArrayList     # per open #If: 'win' (a Mac never compiles this branch), 'mac', 'other'
  $no = 0
  foreach ($line in (Read-Lines $f.FullName)) {
    $no++
    $at = (Rel $f.FullName) + ':' + $no
    if ($line.Length -gt 1000) { $long += $at }
    if ($line -match '^\s*#If\s+(.*?)\s+Then\b') {
      $cond = $Matches[1].Trim()
      if ($cond -match '^Not\s+Mac$') { [void]$stack.Add('win') } elseif ($cond -match '^Mac$') { [void]$stack.Add('mac') } else { [void]$stack.Add('other') }
    } elseif ($line -match '^\s*#ElseIf\b') {
      if ($stack.Count -eq 0) { $pairs += $at } else { $stack[$stack.Count - 1] = 'other' }
    } elseif ($line -match '^\s*#Else\b') {
      if ($stack.Count -eq 0) { $pairs += $at }
      elseif ($stack[$stack.Count - 1] -eq 'mac') { $stack[$stack.Count - 1] = 'win' }
      elseif ($stack[$stack.Count - 1] -eq 'win') { $stack[$stack.Count - 1] = 'mac' }
    } elseif ($line -match '^\s*#End\s+If\b') {
      if ($stack.Count -eq 0) { $pairs += $at } else { $stack.RemoveAt($stack.Count - 1) }
    } elseif ($line -match '^\s*(?:(?:Public|Private)\s+)?Declare\s') {
      $declares++
      if ($line -notmatch '\bDeclare\s+PtrSafe\s') { $ptr += $at }
      if (-not ($stack -contains 'win')) { $onMac += $at }
    }
  }
  if ($stack.Count -ne 0) { $pairs += ((Rel $f.FullName) + ': ' + $stack.Count + ' #If left open') }
}
Check ("VBA lines have at most 1000 characters ($($vba.Count) files)") ($vba.Count -gt 0 -and $long.Count -eq 0) ($long -join ' | ')
Check 'VBA: every #If has its #End If' ($pairs.Count -eq 0) ($pairs -join ' | ')
Check ("VBA: every Declare is PtrSafe, as 64-bit Office needs ($declares)") ($ptr.Count -eq 0) ($ptr -join ' | ')
Check 'VBA: every Declare is on the Windows side of #If Mac' ($onMac.Count -eq 0) ($onMac -join ' | ')

# The list of modules is written in three places. The Mac builder trusts assets\vbaProject.bin only as far as its
# own list goes, so a module missing from one list would ship an old Windows host without a word.
function Get-ModuleList([string]$RelPath) {
  foreach ($line in (Read-Lines (Join-Path $root $RelPath))) {
    $found = [regex]::Matches($line, '[''"]([A-Za-z0-9_]+\.(?:bas|cls|frm))[''"]')
    if ($found.Count -ge 2) { return (@($found | ForEach-Object { $_.Groups[1].Value }) -join ', ') }
  }
  return ''
}
$inBuild = Get-ModuleList 'scripts\lib\common.ps1'
$inMac = Get-ModuleList 'scripts\portable_pptm.py'
$inAsset = Get-ModuleList 'dev\make-vba-asset.ps1'
$onDisk = (@($vba | ForEach-Object { $_.Name }) | Sort-Object) -join ', '
$same = ($inBuild -and $inBuild -eq $inMac -and $inBuild -eq $inAsset -and ((@($inBuild -split ', ') | Sort-Object) -join ', ') -eq $onDisk)
Check 'the VBA modules are the same in common.ps1, portable_pptm.py, make-vba-asset.ps1 and scripts\vba' $same "common.ps1 [$inBuild] / portable_pptm.py [$inMac] / make-vba-asset.ps1 [$inAsset] / scripts\vba [$onDisk]"

# ---- 4. the C# helpers compile the way the scripts compile them (Add-Type of Windows PowerShell: C# 5,
#         a warning counts as an error). They are written to a temporary folder and never loaded.
$calls = @{}     # "Name.cs|reference,reference" -> the first script that makes this call
$rx = "Add-Type\s+-TypeDefinition\s+\(\[IO\.File\]::ReadAllText\(\(Join-Path\s+\S+\s+'cs\\([A-Za-z0-9_]+\.cs)'\)\)\)(?:\s+-ReferencedAssemblies\s+([A-Za-z0-9_., ]+))?"
foreach ($f in $scripts) {
  foreach ($m in [regex]::Matches((Read-Text $f.FullName), $rx)) {
    $refs = @($m.Groups[2].Value -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    $key = $m.Groups[1].Value + '|' + ($refs -join ',')
    if (-not $calls.ContainsKey($key)) { $calls[$key] = (Rel $f.FullName) }
  }
}
$orphans = @($cs | Where-Object { $n = $_.Name; -not @($calls.Keys | Where-Object { $_.StartsWith($n + '|') }).Count } | ForEach-Object { $_.Name })
Check ("every file of scripts\cs is compiled by a script ($($cs.Count))") ($cs.Count -gt 0 -and $orphans.Count -eq 0) ($orphans -join ', ')
$tmp = Join-Path ([IO.Path]::GetTempPath()) ('ppt-html-check-' + [Guid]::NewGuid().ToString('N'))
[void](New-Item -ItemType Directory -Path $tmp)
try {
  $i = 0
  foreach ($key in ($calls.Keys | Sort-Object)) {
    $i++
    $name = ($key -split '\|', 2)[0]
    $refs = @(($key -split '\|', 2)[1] -split ',' | Where-Object { $_ })
    $path = Join-Path $root "scripts\cs\$name"
    $why = ''
    if (-not (Test-Path -LiteralPath $path)) { $why = 'the file is missing' }
    else {
      $src = [IO.File]::ReadAllText($path)
      $dll = Join-Path $tmp "$i.dll"
      try {
        if ($refs.Count -gt 0) { Add-Type -TypeDefinition $src -ReferencedAssemblies $refs -OutputAssembly $dll -OutputType Library }
        else { Add-Type -TypeDefinition $src -OutputAssembly $dll -OutputType Library }
      } catch {
        # the compiler names its own temporary copy of the source: keep the line number, drop that path
        $why = (@(([string]$_.Exception.Message) -split "`n" | ForEach-Object { ($_.Trim() -replace '^[A-Za-z]:\\.*?\.cs\((\d+)\)\s*:\s*', 'line $1: ') } | Where-Object { $_ } | Select-Object -First 2) -join '  ')
      }
    }
    $with = 'no extra reference'
    if ($refs.Count -gt 0) { $with = $refs -join ', ' }
    Check ("scripts\cs\$name compiles ($with; as in $($calls[$key]))") (-not $why) $why
  }
} finally { Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue }

# ---- 5. files that the scripts name by a path from their own folder or from the skill folder exist
$bad = @(); $named = 0
foreach ($f in $scripts) {
  $text = Read-Text $f.FullName
  foreach ($m in [regex]::Matches($text, "'((?:lib|cs|vba)\\[A-Za-z0-9_.-]+\.[A-Za-z0-9]+)'")) {
    $named++
    if (-not (Test-Path -LiteralPath (Join-Path $root ('scripts\' + $m.Groups[1].Value)))) { $bad += ((Rel $f.FullName) + ' -> scripts\' + $m.Groups[1].Value) }
  }
  foreach ($m in [regex]::Matches($text, "'((?:assets|scripts|dev)\\[A-Za-z0-9_.\\-]+\.[A-Za-z0-9]+)'")) {
    $named++
    if (-not (Test-Path -LiteralPath (Join-Path $root $m.Groups[1].Value))) { $bad += ((Rel $f.FullName) + ' -> ' + $m.Groups[1].Value) }
  }
}
$bad = @($bad | Select-Object -Unique)
Check ("files the scripts name exist ($named)") ($bad.Count -eq 0) ($bad -join ' | ')

# ---- 6. JSON files read
$bad = @()
$jsons = @(Get-Here '.claude-plugin' '*.json') + @(Get-Here 'assets' '*.json') + @(Get-Here 'assets\kit' '*.json') + @(Get-Here 'assets\templates' '*.json') + @(Get-Here 'examples\mac' '*.json') + @(Get-Here 'dev' 'package.json')
foreach ($f in $jsons) { try { [void]((Read-Text $f.FullName) | ConvertFrom-Json) } catch { $bad += (Rel $f.FullName) } }
Check ("JSON files read ($($jsons.Count))") ($jsons.Count -gt 0 -and $bad.Count -eq 0) ($bad -join ' | ')

# ---- 7. the documents point at files that exist
$docs = @(Get-Here '' '*.md') + @(Get-Here '' 'llms.txt') + @(Get-Here 'references' '*.md') + @(Get-Here 'dev' '*.md') + @(Get-Here '.github' '*.md') + @(Get-Here '.github\ISSUE_TEMPLATE' '*.md')
$bad = @(); $links = 0
foreach ($f in $docs) {
  $dir = Split-Path -Parent $f.FullName
  foreach ($m in [regex]::Matches((Read-Text $f.FullName), '\]\(([^)\s]+)\)')) {
    $t = $m.Groups[1].Value
    if ($t -match '^(?i)(https?:|mailto:|#)') { continue }
    $t = ($t -split '#')[0]
    if (-not $t) { continue }
    $links++
    if (-not (Test-Path -LiteralPath (Join-Path $dir ([Uri]::UnescapeDataString($t).Replace('/', '\'))))) { $bad += ((Rel $f.FullName) + ' -> ' + $t) }
  }
}
Check ("links between the documents lead to files ($links in $($docs.Count) documents)") ($docs.Count -gt 0 -and $bad.Count -eq 0) ($bad -join ' | ')
# paths written as `scripts\...`, `assets/...`, `references/...`, `examples/...`, `dev\...`
# (not in CHANGELOG.md: an old entry may name a file that is gone)
$bad = @(); $paths = 0
$ellipsis = [string][char]0x2026
foreach ($f in $docs) {
  if ($f.Name -eq 'CHANGELOG.md') { continue }
  foreach ($m in [regex]::Matches((Read-Text $f.FullName), '`((?:references|assets|scripts|examples|dev)[\\/][^`\s]+)`')) {
    $t = $m.Groups[1].Value.Replace('\', '/').TrimEnd('.', ',', ':', ';')
    if ($t.IndexOfAny([char[]]'*<>{') -ge 0 -or $t.Contains($ellipsis)) { continue }     # a pattern or a placeholder
    if ($t.StartsWith('dev/mac-lab') -or $t.StartsWith('dev/out')) { continue }            # the mac-lab branch, build output
    $paths++
    if (-not (Test-Path -LiteralPath (Join-Path $root $t.Replace('/', '\')))) { $bad += ((Rel $f.FullName) + ' -> ' + $t) }
  }
}
Check ("files the documents name exist ($paths)") ($bad.Count -eq 0) ($bad -join ' | ')

# ---- 8. one version, one name
$name = ''; $ver = ''; $date = ''
$verLine = (Read-Text (Join-Path $root 'VERSION')).Trim()
if ($verLine -match '^(\S+) (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$') { $name = $Matches[1]; $ver = $Matches[2]; $date = $Matches[3] }
Check 'VERSION reads "ppt-html x.y.z (yyyy-mm-dd)"' ($name -eq 'ppt-html' -and $ver) $verLine
$top = ''; $topDate = ''
foreach ($line in (Read-Lines (Join-Path $root 'CHANGELOG.md'))) {
  if ($line -match '^## \[?v?(\d+\.\d+\.\d+)\]?(.*)$') {
    $top = $Matches[1]; $rest = $Matches[2]
    if ($rest -match '(\d{4}-\d{2}-\d{2})') { $topDate = $Matches[1] }
    break
  }
}
Check 'the first entry of CHANGELOG.md is the version and the date of VERSION' ($ver -and $top -eq $ver -and (-not $topDate -or $topDate -eq $date)) "VERSION $ver ($date) / CHANGELOG $top ($topDate)"
$skill = ''
if ((Read-Text (Join-Path $root 'SKILL.md')) -match '(?m)^name:\s*(\S+)\s*$') { $skill = $Matches[1] }
$market = (Read-Text (Join-Path $root '.claude-plugin\marketplace.json')) | ConvertFrom-Json
$plugin = [string]$market.plugins[0].name
Check 'VERSION, SKILL.md and marketplace.json name the same skill' ($name -and $skill -eq $name -and $plugin -eq $name) "VERSION $name / SKILL.md $skill / marketplace.json $plugin"
# marketplace.json carries no version today (the plugin is the repository itself). When one is written, it must be this one.
$stated = @(@($market.version, $market.plugins[0].version) | Where-Object { $_ })
if ($market.metadata -and $market.metadata.version) { $stated += $market.metadata.version }
if ($stated.Count -gt 0) {
  Check 'a version in marketplace.json is the version of VERSION' (@($stated | Where-Object { [string]$_ -ne $ver }).Count -eq 0) "VERSION $ver / marketplace.json $($stated -join ', ')"
}

[Console]::Out.WriteLine('')
[Console]::Out.WriteLine("$($script:Count) checks, $($script:Fails) failed")
if ($script:Fails -gt 0) { exit 1 }
exit 0
