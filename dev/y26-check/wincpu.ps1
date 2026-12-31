# wincpu.ps1 -Out file -Stop file : every second and a half, until the stop file is there: who uses the processor (percent of one core), how much memory he has, how much is free, what the disk does
param([string]$Out, [string]$Stop)
$ErrorActionPreference = 'SilentlyContinue'; $kind = @{}; $was = @{}; $t0 = [Diagnostics.Stopwatch]::StartNew(); $last = 0
while (-not (Test-Path $Stop) -and $t0.Elapsed.TotalSeconds -lt 1200) {
  Start-Sleep -Milliseconds 1200; $now = $t0.Elapsed.TotalSeconds; $d = $now - $last; $last = $now; $rows = @(); $all = 0
  foreach ($p in Get-Process) { $c = $p.TotalProcessorTime; if ($null -eq $c) { continue }; $c = $c.TotalSeconds; $id = $p.Id
    if ($was.ContainsKey($id)) { $u = ($c - $was[$id]) / $d * 100; $all += $u; if ($u -gt 3) {
      if (-not $kind.ContainsKey($id)) { $kind[$id] = $p.ProcessName; if ($p.ProcessName -eq 'msedgewebview2') { $l = (Get-CimInstance Win32_Process -Filter "ProcessId=$id").CommandLine; $kind[$id] = "$(if ($l -match '--type=([\w-]+)') { $Matches[1] } else { 'browser' })$(if ($l -match '--utility-sub-type=(\w+)') { '/' + $Matches[1] }):$id" } }
      $rows += [pscustomobject]@{ n = $kind[$id]; u = $u; m = [int]($p.PrivateMemorySize64 / 1MB); t = $p.Threads.Count } } }
    $was[$id] = $c }
  $o = Get-CimInstance Win32_OperatingSystem; $k = Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory
  [IO.File]::AppendAllText($Out, ("{0:mm:ss} all {1:0}% free {2} MB, commit {3} of {4} MB, paging {5}/s; {6}`r`n" -f (Get-Date), $all, [int]($o.FreePhysicalMemory / 1KB), [int]($k.CommittedBytes / 1MB), [int]($k.CommitLimit / 1MB), $k.PagesPersec, (($rows | Sort-Object u -Descending | Select-Object -First 9 | ForEach-Object { "$($_.n) $([int]$_.u)% $($_.m)MB" }) -join '; ')))
}
