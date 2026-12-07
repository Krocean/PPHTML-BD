# Rebuilds assets\vbaProject.bin, the Windows host that the Mac builder (scripts\portable_pptm.py) puts in its
# decks, from scripts\vba, and records which sources it was built from (assets\vbaProject.sources.txt).
# Run it on Windows after any change in scripts\vba: dev\test_portable_pptm.py fails until then.
#   powershell -NoProfile -ExecutionPolicy Bypass -File dev\make-vba-asset.ps1
$ErrorActionPreference = 'Stop'
$skill = Split-Path -Parent $PSScriptRoot
. (Join-Path $skill 'scripts\lib\common.ps1')
if ($PSVersionTable.PSEdition -eq 'Core') { exit 3 }
$out = Join-Path $skill 'assets\vbaProject.bin'
[void](New-VbaProject $out)
# The same digest as portable_pptm.vba_sources_hash: name, a line feed and the text (LF line ends), per module.
$data = New-Object IO.MemoryStream
foreach ($m in 'modInline.bas', 'modWv2.bas', 'modShapes.bas', 'clsAppEvents.cls', 'clsDomBridge.cls', 'frmInline.frm') {
  $text = [IO.File]::ReadAllText((Join-Path $skill "scripts\vba\$m"), [Text.Encoding]::UTF8).Replace("`r`n", "`n")
  $bytes = [Text.Encoding]::UTF8.GetBytes($m + "`n" + $text)
  $data.Write($bytes, 0, $bytes.Length)
}
$hash = -join ([Security.Cryptography.SHA256]::Create().ComputeHash($data.ToArray()) | ForEach-Object { $_.ToString('x2') })
[IO.File]::WriteAllText((Join-Path $skill 'assets\vbaProject.sources.txt'), "sha256 $hash`n", (New-Object Text.UTF8Encoding($false)))
Write-Output "$out ($((Get-Item -LiteralPath $out).Length) bytes) from sources sha256 $hash"
