# winppt.ps1 -Out folder -Deck file.pptm : the finished file in PowerPoint for Windows itself, the way a person uses it: open it, press Enable Content, F5, the arrow, twelve times, Esc.
# PowerPoint comes from Microsoft's own installer (Microsoft 365 Apps, nobody signs in: what it then still does is showing files). Everything is photographed and filmed.
# -Acts: s = two shows one after the other, macros blocked: what do pages hear that were there before?; r = the last pages only, macros blocked: from slide 10 on to the end; q = p, but nobody looks in: for a file whose pages say themselves what happens (overlay.py); p = f with somebody who looks into the pages (wincdp.mjs); a = the whole show; e = from page 6, the propeller, back, hurry; f = a file from the internet whose macros Windows has blocked; d, h = Enable Content was not pressed, and the question of the show is answered with yes (d) or no (h).
param([string]$Out, [string]$Deck, [double]$Per = 6.4, [string]$Acts = 'a,e', [int]$From = 10, [switch]$Doubt, [string]$Flag = 'no')
$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'; New-Item -ItemType Directory -Force $Out | Out-Null; $Out = (Resolve-Path $Out).Path; $Deck = (Resolve-Path $Deck).Path
$tmp = Join-Path $env:RUNNER_TEMP 'winppt'; New-Item -ItemType Directory -Force $tmp | Out-Null
function Log([string]$s) { $l = '[{0:mm:ss}] {1}' -f (Get-Date), $s; Write-Host $l; [IO.File]::AppendAllText("$Out\steps.txt", $l + "`r`n") }
Add-Type -AssemblyName System.Windows.Forms, System.Drawing, UIAutomationClient, UIAutomationTypes
Add-Type @'
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class W {
  public delegate bool P(IntPtr h, IntPtr l); public struct R { public int L, T, Q, B; }
  [DllImport("user32.dll")] static extern bool EnumWindows(P p, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr h, P p, IntPtr l);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint ms, out IntPtr r);
  public static int Ping(IntPtr h) { int t = Environment.TickCount; IntPtr r; return SendMessageTimeout(h, 0, IntPtr.Zero, IntPtr.Zero, 0, 8000, out r) != IntPtr.Zero ? Environment.TickCount - t : -1; }
  [DllImport("user32.dll")] static extern void keybd_event(byte k, byte s, uint f, UIntPtr x);
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] static extern void mouse_event(uint f, uint x, uint y, uint d, UIntPtr e);
  public static string Say(IntPtr h) { var t = new StringBuilder(300); var c = new StringBuilder(200); GetWindowText(h, t, 300); GetClassName(h, c, 200); uint pid; GetWindowThreadProcessId(h, out pid); R r; GetWindowRect(h, out r); return h.ToInt64() + "|" + pid + "|" + c + "|" + (IsWindowVisible(h) ? 1 : 0) + "|" + r.L + "," + r.T + " " + (r.Q - r.L) + "x" + (r.B - r.T) + "|" + t; }
  public static List<string> Top() { var o = new List<string>(); EnumWindows((h, l) => { o.Add(Say(h)); return true; }, IntPtr.Zero); return o; }
  public static List<string> Kids(IntPtr p) { var o = new List<string>(); EnumChildWindows(p, (h, l) => { o.Add(Say(h)); return true; }, IntPtr.Zero); return o; }
  public static void Key(byte k, bool ext) { keybd_event(k, 0, ext ? 1u : 0u, UIntPtr.Zero); System.Threading.Thread.Sleep(40); keybd_event(k, 0, (ext ? 1u : 0u) | 2u, UIntPtr.Zero); }
  public static void Click(int x, int y) { SetCursorPos(x, y); System.Threading.Thread.Sleep(80); mouse_event(2, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(60); mouse_event(4, 0, 0, 0, UIntPtr.Zero); }
}
'@
$jpg = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }; $q = New-Object Drawing.Imaging.EncoderParameters 1; $q.Param[0] = New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality), 72L
function Shot([string]$n) { try { $b = [Windows.Forms.Screen]::PrimaryScreen.Bounds; $m = New-Object Drawing.Bitmap $b.Width, $b.Height; $g = [Drawing.Graphics]::FromImage($m); $g.CopyFromScreen($b.Location, [Drawing.Point]::Empty, $b.Size); $g.Dispose(); $m.Save("$Out\$n.jpg", $jpg, $q); $m.Dispose() } catch { Log "no picture $n`: $_" } }
function Pids { @(Get-Process POWERPNT -ErrorAction SilentlyContinue | ForEach-Object { $_.Id }) }
# the windows of PowerPoint: h, pid, class, visible, place, title
function Wins { $p = Pids; [W]::Top() | ForEach-Object { $a = $_ -split '\|', 6; [pscustomobject]@{ h = [IntPtr][int64]$a[0]; id = [int]$a[1]; cls = $a[2]; vis = $a[3] -eq '1'; at = $a[4]; title = $a[5] } } | Where-Object { $_.vis -and $p -contains $_.id -and $_.at -notmatch ' 0x0$' } }
function MainWin { Wins | Where-Object { $_.cls -eq 'PPTFrameClass' } | Select-Object -First 1 }
function ShowWin { Wins | Where-Object { $_.cls -eq 'screenClass' } | Select-Object -First 1 }
$A = [Windows.Automation.AutomationElement]; $T = [Windows.Automation.ControlType]
function Buttons($h) { try { $r = $A::FromHandle($h); $c = New-Object Windows.Automation.OrCondition @((New-Object Windows.Automation.PropertyCondition $A::ControlTypeProperty, $T::Button), (New-Object Windows.Automation.PropertyCondition $A::ControlTypeProperty, $T::Hyperlink), (New-Object Windows.Automation.PropertyCondition $A::ControlTypeProperty, $T::RadioButton)); @($r.FindAll([Windows.Automation.TreeScope]::Descendants, $c)) } catch { @() } }
function Words($h) { try { $r = $A::FromHandle($h); @($r.FindAll([Windows.Automation.TreeScope]::Descendants, (New-Object Windows.Automation.PropertyCondition $A::ControlTypeProperty, $T::Text)) | Select-Object -First 25 | ForEach-Object { $_.Current.Name }) -join ' / ' } catch { '' } }
function Press($e) { try { $p = $e.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern); $p.Invoke(); return $true } catch { try { $b = $e.Current.BoundingRectangle; [W]::Click([int]($b.X + $b.Width / 2), [int]($b.Y + $b.Height / 2)); return $true } catch { return $false } } }
# a dialog in the way is closed as somebody would who only wants to see the file: never signing in, buying, starting a trial
$never = 'sign ?in|sign ?up|buy|trial|subscri|purchase|upgrade|create|activat|product key|get started'; $ranks = '^enable content$', '^close$', 'not now', 'maybe later', 'no,? thanks', '^skip', 'view.only|read.only|limited|for free', "don.t send|do not send", '^done$', '^next$', '^cancel$', '^ok$', '^accept$'
$seen = @{}
function Dismiss { $did = $false; foreach ($w in @(Wins | Where-Object { $_.cls -ne 'PPTFrameClass' -and $_.cls -ne 'screenClass' -and $_.cls -notmatch 'MsoSplash|Tooltip|Shadow|DropDown|IME' })) {
    $b = @(Buttons $w.h); $names = @($b | ForEach-Object { $_.Current.Name } | Where-Object { $_ }); $k = "$($w.cls)|$($w.title)|$($names -join ',')"
    if (-not $seen[$k]) { $seen[$k] = 1; Log "a window in the way: $($w.cls) '$($w.title)' $($w.at) buttons: $($names -join ', ') words: $((Words $w.h) -replace '\s+', ' ' | ForEach-Object { $_.Substring(0, [Math]::Min(400, $_.Length)) })"; Shot ('w-' + $seen.Count) }
    foreach ($r in $ranks) { $x = $b | Where-Object { $_.Current.Name -match $r -and $_.Current.Name -notmatch $never } | Select-Object -First 1; if ($x) { Log "  pressed '$($x.Current.Name)': $(Press $x)"; $did = $true; break } }
    if (-not $did -and $w.at -notmatch ' \d{1,2}x| \d+x\d{1,2}$') { [void][W]::SetForegroundWindow($w.h); [W]::Key(0x1B, $false); Log '  pressed Esc'; $did = $true } }
  $did }
# brings a window to the front; where Windows does not let a program do that, a click on its title bar does it
function Front($w) { [void][W]::ShowWindow($w.h, 3); [void][W]::SetForegroundWindow($w.h); Start-Sleep -Milliseconds 700; if ([W]::GetForegroundWindow() -ne $w.h) { [W]::Click(520, 12); Start-Sleep -Milliseconds 700 }; Log "  in front: $([W]::Say([W]::GetForegroundWindow()))" }
function Film([string]$n, [double]$s) { if ($ff) { $script:cam = Start-Process $ff -ArgumentList "-y -loglevel error -f gdigrab -framerate 15 -draw_mouse 0 -i desktop -t $s -vf scale=640:-2 -c:v libx264 -preset veryfast -crf 29 -pix_fmt yuv420p `"$Out\$n.mp4`"" -PassThru -WindowStyle Hidden; if ($ear) { $script:mic = Start-Process $ff -ArgumentList "-y -loglevel error -f dshow -i audio=`"$ear`" -t $s -ac 2 -c:a aac -b:a 128k `"$Out\$n.m4a`"" -PassThru -WindowStyle Hidden -RedirectStandardError "$Out\$n-mic.txt" } } }
function App { try { [Runtime.InteropServices.Marshal]::GetActiveObject('PowerPoint.Application') } catch { $null } }
function Macro([string]$n, [object[]]$a = @()) { $p = App; if (-not $p) { return 'no PowerPoint to ask' }; try { $l = New-Object Collections.Generic.List[object]; $l.Add("$($p.Presentations.Item(1).Name)!$n"); foreach ($x in $a) { $l.Add($x) }; [string]$p.GetType().InvokeMember('Run', [Reflection.BindingFlags]::InvokeMethod, $null, $p, $l.ToArray()) } catch { $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }; "failed: $($e.Message)" } }
$ask = 'JSON.stringify({mode:__boot.mode,slide:__boot.slide(),alive:__boot.alive,ready:!!__boot.isReady,gaveUp:__boot.gaveUp,still:__boot.now,w:innerWidth,h:innerHeight,dpr:devicePixelRatio,ms:Math.round(performance.now()),gl:(function(){try{var g=document.querySelector("canvas").getContext("webgl2"),e=g.getExtension("WEBGL_debug_renderer_info");return g.getParameter(e.UNMASKED_RENDERER_WEBGL)}catch(e){return String(e)}})()})'
$rate = '(function(){var t=performance.now(),r=Math.round(window.__c/(t-window.__t)*1000);window.__c=0;window.__t=t;return r})()'
$asks = $true   # (without macros there is nobody to ask)
# where the show stands (PowerPoint says it also to a program outside, macros or not)
function Pos { try { [int](App).SlideShowWindows.Item(1).View.CurrentShowPosition } catch { 0 } }
function Watch([string]$n) { $script:stop = "$tmp\stop-$n"; Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSScriptRoot\wincpu.ps1`" -Out `"$Out\$n-cpu.txt`" -Stop `"$stop`"" -WindowStyle Hidden }
function Unwatch { if ($stop) { Set-Content $stop 'x' } }
function Ask([string]$js) { if ($asks) { Macro 'InlineHtml_Eval' @(1, $js) } else { '-' } }
function Procs { try { (Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | ForEach-Object { "$(if ($_.CommandLine -match '--type=([\w-]+)') { $Matches[1] } else { 'browser' }) $([int]($_.PrivatePageCount / 1MB))+$([int]($_.WorkingSetSize / 1MB))" } | Sort-Object) -join ', ' } catch { "$_" } }   # (every process of the browser: MB of its own + MB in use)
function Mem { "PowerPoint $([int]((Get-Process POWERPNT -ErrorAction SilentlyContinue | Measure-Object WorkingSet64 -Sum).Sum / 1MB)) MB, browser $([int]((Get-Process msedgewebview2 -ErrorAction SilentlyContinue | Measure-Object WorkingSet64 -Sum).Sum / 1MB)) MB" }
# the show from page 6 on: the propeller is touched, one page back, three pages on in a hurry, then a slide by its number
function Touch([string]$tag) {
  $m = MainWin; if ($m) { Front $m }; try { (App).ActiveWindow.View.GotoSlide(6) } catch { Log "$tag`: cannot go to slide 6: $_" }; Start-Sleep 1; Shot "$tag-00-edit6"; Film $tag 48; Start-Sleep -Milliseconds 900
  [Windows.Forms.SendKeys]::SendWait('+{F5}'); Log "$tag`: Shift+F5"; Start-Sleep 9; $s = ShowWin; Log "  the show: $(if ($s) { "$($s.at) '$($s.title)'" } else { 'NO WINDOW' }) $(Macro 'InlineHtml_Eval' @(1, $ask))"; Shot "$tag-01-page6"
  [W]::Click(860, 330); Start-Sleep -Milliseconds 500; Shot "$tag-02-touched"; Start-Sleep -Milliseconds 1200; Shot "$tag-03-later"; Start-Sleep 2; Log "  after the touch: $(Macro 'InlineHtml_Eval' @(1, $ask))"
  [W]::Key(0x25, $true); Start-Sleep -Milliseconds 900; Shot "$tag-04-back"; Start-Sleep 3; Shot "$tag-05-page5"; foreach ($i in 1..3) { [W]::Key(0x27, $true); Start-Sleep -Milliseconds 450 }; Start-Sleep -Milliseconds 900; Shot "$tag-06-hurry"; Start-Sleep 4; Shot "$tag-07-page8"; Log "  after three quick arrows: $(Macro 'InlineHtml_Eval' @(1, $ask))"
  [W]::Key(0x31, $false); [W]::Key(0x31, $false); [W]::Key(0x0D, $false); Start-Sleep 6; Shot "$tag-08-page11"; Log "  11 and Enter: $(Macro 'InlineHtml_Eval' @(1, $ask))"; Start-Sleep 6; [W]::Key(0x1B, $false); Start-Sleep 3; Shot "$tag-09-after"; Log "  slide in the editing view: $(try { (App).ActiveWindow.View.Slide.SlideIndex } catch { $_ })" }
# the question that the show asks when macros are neither allowed nor blocked for good
function Answer([bool]$yes) { $w = Wins | Where-Object { $_.title -match 'Security Options' } | Select-Object -First 1; if (-not $w) { Log '  no question about macros'; return }
  $b = @(Buttons $w.h); Log "  a question: '$($w.title)' $($w.at): $(@($b | ForEach-Object { $_.Current.Name }) -join ', ')"
  if ($yes) { $x = $b | Where-Object { $_.Current.Name -match '^enable content' } | Select-Object -First 1; if ($x) { try { $x.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select() } catch { [void](Press $x) }; Start-Sleep -Milliseconds 500 } }
  $o = $b | Where-Object { $_.Current.Name -match '^ok$' } | Select-Object -First 1; Log "  answered $(if ($yes) { 'enable for this session' } else { 'help protect me' }): $(if ($o) { Press $o } else { 'NO OK' })" }
# macros left alone: what somebody sees who does not press Enable Content
function Plain([string]$tag, [bool]$yes) { $m = MainWin; if ($m) { Front $m }; Shot "$tag-00-edit"; Film $tag 80; Start-Sleep -Milliseconds 900; [W]::Key(0x74, $false); Log "$tag`: F5"; Start-Sleep 5; Shot "$tag-01-00"; Answer $yes; for ($i = 1; $i -le 12; $i++) { Start-Sleep -Milliseconds 1400; Shot ('{0}-01-{1:00}' -f $tag, $i) }; $s = ShowWin; Log "  the show: $(if ($s) { "$($s.at) '$($s.title)'" } else { 'NO WINDOW' })"
  foreach ($n in 2..6) { [W]::Key(0x27, $true); Start-Sleep -Milliseconds 1200; Shot "$tag-0$n-a"; Start-Sleep -Milliseconds 1800; Shot "$tag-0$n-b"; Start-Sleep -Milliseconds 3500; Shot "$tag-0$n-c" }; Log "  $(Mem)"; [W]::Key(0x1B, $false); Start-Sleep 3; Shot "$tag-99-after"; if ($cam) { [void]$cam.WaitForExit(60000) } }
# somebody looks into every page (wincdp.mjs) while the show is walked through: 6 pages on, two back, one on. Ping: how long PowerPoint itself takes to answer
function Look([string]$tag, [double]$each = 8) {
  $m = MainWin; if ($m) { Front $m }; $script:eye = $null; if ($tag -eq 'p') { $script:eye = Start-Process node -ArgumentList "`"$PSScriptRoot\wincdp.mjs`" `"$Out\$tag-pages.txt`" 170" -PassThru -WindowStyle Hidden }; Start-Sleep 3
  [W]::Key(0x74, $false); Log "$tag`: F5"; Start-Sleep 4; if (-not $asks) { Answer $false }; $n = 0
  foreach ($k in 0, 39, 39, 39, 39, 39, 39, 37, 37, 39) { $n++; if ($k) { [W]::Key([byte]$k, $true); Log "$tag`: key $(if ($k -eq 39) { '->' } else { '<-' })" }; $s = ShowWin; $sw = [Diagnostics.Stopwatch]::StartNew(); $i = 0; $p = @()
    while ($sw.Elapsed.TotalSeconds -lt $(if ($k) { $each } else { 13 })) { $i++; Shot ('{0}-{1:00}-{2:00}' -f $tag, $n, $i); if ($s) { $p += "$([W]::Ping($s.h))@$([Math]::Round($sw.Elapsed.TotalSeconds, 1))" }; Start-Sleep -Milliseconds $(if ($i -lt 5) { 350 } else { 900 }) }
    Log "  PowerPoint answered after (ms@s): $($p -join ' ')"; Log "  $(Procs)" }
  try { Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | Where-Object { $_.CommandLine -notmatch '--type=' } | ForEach-Object { Log "  browser $($_.ProcessId) of $((Get-Process -Id $_.ParentProcessId -ErrorAction SilentlyContinue).ProcessName): $($_.CommandLine)" } } catch { Log "  $_" }
  Log "  $(Mem)"; [W]::Key(0x1B, $false); Start-Sleep 3; if ($eye) { [void]$eye.WaitForExit(20000); if (-not $eye.HasExited) { $eye.Kill() } } }
# the show is ended and begun again: do the pages that were in the first one come alive in the second?
function Twice([string]$tag) {
  $m = MainWin; if ($m) { Front $m }; foreach ($round in 1, 2) { [W]::Key(0x74, $false); Log "$tag`: F5, show $round"; Start-Sleep 3; Answer $false; $n = 0
    foreach ($k in 0, 39, 39, 37, 39, 39) { $n++; if ($k) { [W]::Key([byte]$k, $true); Log "$tag`: key $(if ($k -eq 39) { '->' } else { '<-' })" }; $sw = [Diagnostics.Stopwatch]::StartNew(); $i = 0; while ($sw.Elapsed.TotalSeconds -lt $(if ($k -eq 37) { 5 } else { 10 })) { $i++; Shot ('{0}-{1}{2:00}-{3:00}' -f $tag, $round, $n, $i); Start-Sleep -Milliseconds $(if ($i -lt 5) { 350 } else { 900 }) } }
    Log "  $(Procs)"; [W]::Key(0x1B, $false); Log "$tag`: Esc"; Start-Sleep 2; Shot "$tag-$round-99-a"; Start-Sleep 5; Shot "$tag-$round-99-b"; if ($round -eq 1) { try { (App).ActiveWindow.View.GotoSlide(2) } catch { }; Start-Sleep 4; Shot "$tag-$round-99-c"; try { (App).ActiveWindow.View.GotoSlide(1) } catch { }; Start-Sleep 3; Shot "$tag-$round-99-d" } } }
# the last pages, for a computer that has not drawn the others: from slide 10 to the end, then a minute of the last one
function Last([string]$tag, [int]$from = 10) {
  $m = MainWin; if ($m) { Front $m }; try { (App).ActiveWindow.View.GotoSlide($from) } catch { Log "$tag`: cannot go to slide $from`: $_" }; Start-Sleep 2; Shot "$tag-00-edit"; [Windows.Forms.SendKeys]::SendWait('+{F5}'); Log "$tag`: Shift+F5"; Start-Sleep 3; Answer $false
  for ($n = $from; $n -le 13; $n++) { if ($n -gt $from) { [W]::Key(0x27, $true); Log "$tag`: key -> $n" }; $sw = [Diagnostics.Stopwatch]::StartNew(); $i = 0; while ($sw.Elapsed.TotalSeconds -lt $(if ($n -eq 13) { 60 } else { 11 })) { $i++; Shot ('{0}-{1:00}-{2:00}' -f $tag, $n, $i); Start-Sleep -Milliseconds $(if ($i -lt 5) { 350 } elseif ($i -lt 14) { 900 } else { 2900 }) }; Log "  $(Procs)" }
  Log "  $(Mem)"; [W]::Key(0x1B, $false); Start-Sleep 3 }
function Play([string]$tag) {
  $m = MainWin; if ($m) { Front $m }; Shot "$tag-00-edit"; Film $tag (14 + 11 * $Per + 124); Start-Sleep -Milliseconds 900
  [W]::Key(0x74, $false); Log "$tag`: F5"; for ($i = 1; $i -le 12; $i++) { Start-Sleep -Milliseconds 800; Shot ('{0}-01-{1:00}' -f $tag, $i) }; $s = ShowWin; Log "  the show: $(if ($s) { "$($s.at) '$($s.title)'" } else { 'NO WINDOW' })"
  if (-not $s) { Dismiss | Out-Null; Shot "$tag-01-none"; return $false }
  if (-not $asks) { Answer $false; Start-Sleep 2; Log "  PowerPoint stands at slide $(Pos)" }
  [void](Ask '(function(){try{var a=new Audio((function(){var n=800,b=new Uint8Array(44+n),v=new DataView(b.buffer),s=function(o,t){for(var i=0;i<t.length;i++)b[o+i]=t.charCodeAt(i)};s(0,"RIFF");v.setUint32(4,36+n,true);s(8,"WAVEfmt ");v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,8000,true);v.setUint32(28,8000,true);v.setUint16(32,1,true);v.setUint16(34,8,true);s(36,"data");v.setUint32(40,n,true);for(var i=0;i<n;i++)b[44+i]=128+i%8;return URL.createObjectURL(new Blob([b],{type:"audio/wav"}))})());window.__may="?";a.play().then(function(){window.__may="may play"},function(e){window.__may=e.name})}catch(e){window.__may=String(e)}return 1})()')
  [void](Ask 'window.__c=0;window.__t=performance.now();(function f(){window.__c++;requestAnimationFrame(f)})();1')
  Log "  asked: $(Ask $ask)"
  for ($n = 2; $n -le 12; $n++) { [W]::Key(0x27, $true); if (-not $asks) { Start-Sleep -Milliseconds 700; $at = Pos; if ($at -and $at -lt $n) { [W]::Key(0x27, $true); Log "  the key was lost at slide ${at}: pressed again" } }; Start-Sleep -Milliseconds 500; Shot ('{0}-{1:00}-a' -f $tag, $n); Start-Sleep -Milliseconds 700; Shot ('{0}-{1:00}-b' -f $tag, $n); Start-Sleep -Milliseconds ([int]($Per * 1000 - 1300)); Shot ('{0}-{1:00}-c' -f $tag, $n); if (-not $asks) { Log "  slide $n`: PowerPoint stands at $(Pos)"; if ($n -eq 3) { [W]::Click(300, 250); Start-Sleep 2; Shot "$tag-03-touched" } } elseif ($n % 3 -eq 0) { if ($Doubt) { Log "  its sound: $(Ask ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'ear.js'))))" }; Log "  slide $n`: $(Ask $ask) $(Ask $rate) pictures a second; $(Mem); sound $(Ask 'window.__sound?__sound.state():0') [$(Ask 'window.__may')]" } }
  [W]::Key(0x27, $true); if (-not $asks) { Start-Sleep 1; if ((Pos) -eq 12) { [W]::Key(0x27, $true); Log '  the key was lost: pressed again' } }; Log "  the last page: PowerPoint stands at $(Pos)"; for ($i = 1; $i -le 20; $i++) { Start-Sleep -Milliseconds 4100; Shot ('{0}-13-{1:00}' -f $tag, $i) }; Log "  asked: $(Ask $ask)"
  if ($asks) { Log "  host: $((Macro 'InlineHtml_Status') -replace '\r?\n', ' ; ')" }; [W]::Key(0x1B, $false); Start-Sleep 3; Shot "$tag-99-after"; $true }
# the sound when somebody plays with it: the key M (before and after a touch), the show ended and begun again, begun in the middle, one slide back
function Hear([string]$tag) {
  $say = 'window.__sound?("on "+window.__sound.on()+", "+window.__sound.state()+", focus "+document.hasFocus()+", slide "+window.__boot.slide()+", "+document.visibilityState):"no sound"'
  $m = MainWin; if ($m) { Front $m }; Film $tag 175; [W]::Key(0x74, $false); Log "$tag`: F5"; Start-Sleep 15; Log "  the opening: $(Ask $say)"
  [W]::Key(0x4D, $false); Start-Sleep 2; Log "  M: $(Ask $say)"; Shot "$tag-01-M"; [W]::Key(0x4D, $false); Start-Sleep 2; Log "  M again: $(Ask $say)"
  [W]::Key(0x27, $true); Start-Sleep 7; Log "  ->: $(Ask $say)"; [W]::Click(860, 330); Start-Sleep 2; Log "  touched: $(Ask $say)"; [W]::Key(0x4D, $false); Start-Sleep 2; Log "  M: $(Ask $say)"; Shot "$tag-02-M"; [W]::Key(0x4D, $false); Start-Sleep 2; Log "  M again: $(Ask $say)"
  [W]::Key(0x27, $true); Start-Sleep 7; Log "  ->: $(Ask $say)"; [W]::Key(0x1B, $false); Start-Sleep 5; Log "  Esc: $(Ask $say)"
  $m = MainWin; if ($m) { Front $m }; [W]::Key(0x74, $false); Log "$tag`: F5 again"; Start-Sleep 11; Log "  the opening: $(Ask $say)"; Shot "$tag-03-again"; [W]::Key(0x27, $true); Start-Sleep 7; Log "  ->: $(Ask $say)"; [W]::Key(0x1B, $false); Start-Sleep 5
  $m = MainWin; if ($m) { Front $m }; try { (App).ActiveWindow.View.GotoSlide(6) } catch { Log "$tag`: cannot go to slide 6: $_" }; Start-Sleep 1; [Windows.Forms.SendKeys]::SendWait('+{F5}'); Log "$tag`: Shift+F5 at slide 6"; Start-Sleep 10; Log "  $(Ask $say)"; Shot "$tag-04-six"; [W]::Key(0x27, $true); Start-Sleep 7; Log "  ->: $(Ask $say)"; [W]::Key(0x25, $true); Start-Sleep 6; Log "  <-: $(Ask $say)"; [W]::Key(0x1B, $false); Start-Sleep 3 }
# nobody asks the page anything and nobody touches it: a show as a person sees it. The recording says when the sound begins; the page is asked only at the end of every show
function Alone([string]$tag) {
  $say = 'window.__sound?("on "+window.__sound.on()+", "+window.__sound.state()+", focus "+document.hasFocus()+", slide "+window.__boot.slide()+", since the page was opened "+(performance.now()/1000).toFixed(1)+" s"):"no sound"'
  $m = MainWin; if ($m) { Front $m }; Film $tag 150; $t = [Diagnostics.Stopwatch]::StartNew(); Start-Sleep 2; [W]::Key(0x74, $false); Log "$tag`: F5 at $([Math]::Round($t.Elapsed.TotalSeconds, 1)) s of the recording"; Start-Sleep 13; Shot "$tag-01"
  try { Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | Where-Object { $_.CommandLine -notmatch '--type=' } | ForEach-Object { Log "  the browser was started $(if ($_.CommandLine -match '--autoplay-policy=\S+') { "with $($Matches[0])" } else { 'without any word about sound' })" } } catch { Log "  $_" }
  foreach ($i in 2..4) { [W]::Key(0x27, $true); Log "$tag`: -> at $([Math]::Round($t.Elapsed.TotalSeconds, 1)) s"; Start-Sleep 7; Shot "$tag-0$i" }; Log "  now asked for the first time, at $([Math]::Round($t.Elapsed.TotalSeconds, 1)) s: $(Ask $say)"; Start-Sleep 3; [W]::Key(0x1B, $false); Start-Sleep 5
  $m = MainWin; if ($m) { Front $m }; [W]::Key(0x74, $false); Log "$tag`: F5 again at $([Math]::Round($t.Elapsed.TotalSeconds, 1)) s"; Start-Sleep 11; Shot "$tag-05"; [W]::Key(0x27, $true); Start-Sleep 7; Shot "$tag-06"; Log "  asked at $([Math]::Round($t.Elapsed.TotalSeconds, 1)) s: $(Ask $say)"; [W]::Key(0x1B, $false); Start-Sleep 5
  $m = MainWin; if ($m) { Front $m }; try { (App).ActiveWindow.View.GotoSlide(6) } catch { Log "$tag`: cannot go to slide 6: $_" }; Start-Sleep 1; [Windows.Forms.SendKeys]::SendWait('+{F5}'); Log "$tag`: Shift+F5 at slide 6, at $([Math]::Round($t.Elapsed.TotalSeconds, 1)) s"; Start-Sleep 11; Shot "$tag-07"; [W]::Key(0x27, $true); Start-Sleep 7; Shot "$tag-08"; Log "  asked at $([Math]::Round($t.Elapsed.TotalSeconds, 1)) s: $(Ask $say)"; [W]::Key(0x1B, $false); Start-Sleep 3; Log "  host: $((Get-Content "$Out\$tag-host.log" -Tail 60 -ErrorAction SilentlyContinue) -join ' ; ')" }
function Open([string]$tag, [bool]$enable = $true, [bool]$net = $false) {
  $file = "$tmp\2026_2027-$tag.pptm"; Copy-Item $Deck $file -Force; if ($net) { Set-Content $file -Stream Zone.Identifier -Value "[ZoneTransfer]`r`nZoneId=3`r`nReferrerUrl=https://github.com/`r`nHostUrl=https://github.com/"; Log "$tag`: a file from the internet: $((Get-Content $file -Stream Zone.Identifier) -join ' ')" }; $env:PPTHTML_LOG = "$Out\$tag-host.log"; Start-Process $ppt -ArgumentList "`"$file`""; $calm = 0
  for ($i = 1; $i -le 40; $i++) { Start-Sleep 3; if ($i % 2 -eq 1) { Shot ('{0}-open-{1:00}' -f $tag, $i) }; $d = Dismiss; $m = MainWin; if ($d -or -not $m -or $m.title -notmatch '2026_2027') { $calm = 0 } else { $calm++ }; if ($calm -ge 3) { break } }
  Log "$tag`: windows: $((Wins | ForEach-Object { "$($_.cls) '$($_.title)' $($_.at)" }) -join '; ')"; $m = MainWin; if (-not $m) { return $false }
  $b = Buttons $m.h | Where-Object { $_.Current.Name -match '^enable content$|^enable editing$' } | Select-Object -First 1; if ($b -and -not $enable) { Log "$tag`: '$($b.Current.Name)' is there and is left alone" } elseif ($b) { Log "$tag`: pressed '$($b.Current.Name)': $(Press $b)"; Start-Sleep 5; Dismiss | Out-Null; Shot "$tag-open-98"; if ($net) { for ($i = 0; $i -lt 8; $i++) { Start-Sleep 3; [void](Dismiss) }; $m = MainWin; Shot "$tag-open-99"; if ($m) { Log "$tag`: then: $($m.title); buttons: $(@(Buttons $m.h | ForEach-Object { $_.Current.Name } | Where-Object { $_ -match 'enable|learn|activate|setting|trust|unblock' }) -join ', '); words: $((Words $m.h) -replace '\s+', ' ')" } } } else { Log "$tag`: no Enable Content; buttons: $(@(Buttons $m.h | ForEach-Object { $_.Current.Name } | Where-Object { $_ } | Select-Object -First 60) -join ', ')" }
  $true }
function Shut { try { $pp = App; if ($pp) { foreach ($x in @($pp.Presentations)) { $x.Saved = -1 }; $pp.Quit(); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($pp) } } catch { Log "quit: $_" }; $pp = $null; $x = $null; [GC]::Collect(); [GC]::WaitForPendingFinalizers(); for ($i = 0; $i -lt 12 -and (Pids); $i++) { Start-Sleep 1 }; if (Pids) { Log 'PowerPoint did not go by itself' }; Get-Process POWERPNT, msedgewebview2 -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue; Start-Sleep 2; Remove-Item 'HKCU:\Software\Microsoft\Office\16.0\PowerPoint\Resiliency' -Recurse -Force -ErrorAction SilentlyContinue }

Log "$((Get-CimInstance Win32_OperatingSystem).Caption), $((Get-CimInstance Win32_Processor | Select-Object -First 1).Name), $env:NUMBER_OF_PROCESSORS cores"
$cho = Start-Process choco -ArgumentList 'install ffmpeg -y --no-progress' -PassThru -WindowStyle Hidden -RedirectStandardOutput "$tmp\choco.txt"
@'
<Configuration><Add OfficeClientEdition="64" Channel="Current"><Product ID="O365ProPlusRetail"><Language ID="en-us" />
<ExcludeApp ID="Access" /><ExcludeApp ID="Excel" /><ExcludeApp ID="Groove" /><ExcludeApp ID="Lync" /><ExcludeApp ID="OneDrive" /><ExcludeApp ID="OneNote" /><ExcludeApp ID="Outlook" /><ExcludeApp ID="OutlookForWindows" /><ExcludeApp ID="Publisher" /><ExcludeApp ID="Teams" /><ExcludeApp ID="Word" /><ExcludeApp ID="Bing" />
</Product></Add><Updates Enabled="FALSE" /><Display Level="None" AcceptEULA="TRUE" /></Configuration>
'@ | Set-Content "$tmp\office.xml" -Encoding ASCII
$ppt = 'C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE'
try { Invoke-WebRequest 'https://officecdn.microsoft.com/pr/wsus/setup.exe' -OutFile "$tmp\setup.exe" -UseBasicParsing; Log "setup.exe $([int]((Get-Item "$tmp\setup.exe").Length / 1KB)) KB, $((Get-AuthenticodeSignature "$tmp\setup.exe").SignerCertificate.Subject)" } catch { Log "no setup.exe: $_" }
if ((Test-Path "$tmp\setup.exe") -and (Get-AuthenticodeSignature "$tmp\setup.exe").Status -eq 'Valid') { $p = Start-Process "$tmp\setup.exe" -ArgumentList '/configure', "`"$tmp\office.xml`"" -PassThru -Wait; Log "setup ended with $($p.ExitCode)" }
if (-not (Test-Path $ppt)) { Log 'the other way: Chocolatey'; choco install office365proplus -y --no-progress "--params=/ConfigPath:$tmp\office.xml" 2>&1 | Select-Object -Last 6 | ForEach-Object { Log "  $_" } }
if (-not (Test-Path $ppt)) { Log 'PowerPoint could not be installed'; Get-ChildItem "$env:TEMP\*.log" | Sort-Object LastWriteTime | Select-Object -Last 2 | ForEach-Object { Get-Content $_ -Tail 30 | Out-File "$Out\setup-log.txt" -Append }; exit 1 }
Log "PowerPoint $((Get-Item $ppt).VersionInfo.ProductVersion)"; $wv = Get-ChildItem 'C:\Program Files (x86)\Microsoft\EdgeWebView\Application' -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^\d' } | Select-Object -Last 1; Log "WebView2 $(if ($wv) { $wv.Name } else { 'NOT THERE' })"
if (-not $cho.WaitForExit(240000)) { Log 'ffmpeg takes too long' }; $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + $env:Path; $ff = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source; Log "ffmpeg: $ff"; $ear = $null; if ($ff) { $ear = (& $ff -hide_banner -list_devices true -f dshow -i dummy 2>&1 | Out-String) -split "`n" | Where-Object { $_ -match '"(.*cable output.*)"' } | ForEach-Object { [void]($_ -match '"(.*cable output.*)"'); $Matches[1] } | Select-Object -First 1; Log "what is heard can be recorded from: $(if ($ear) { $ear } else { 'nowhere' })" }
try { Set-DisplayResolution -Width 1280 -Height 720 -Force -ErrorAction Stop } catch { Log "the screen stays as it is: $_" }; Start-Sleep 2; Log "screen $([Windows.Forms.Screen]::PrimaryScreen.Bounds)"
$k = 'HKCU:\Software\Microsoft\Office\16.0'; New-Item -Force "$k\Common\General", "$k\FirstRun" | Out-Null; Set-ItemProperty "$k\Common\General" ShownFirstRunOptin 1 -Type DWord; Set-ItemProperty "$k\FirstRun" BootedRTM 1 -Type DWord; Set-ItemProperty "$k\FirstRun" disablemovie 1 -Type DWord

$acts_ = $Acts -split ','
if ($acts_ -contains 'a') {
$ok = (Open 'a') -and (Play 'a'); Log "a: $(if ($ok) { 'played' } else { 'DID NOT PLAY' })"; $live = (Test-Path "$Out\a-host.log") -and (Select-String -Path "$Out\a-host.log" -Pattern 'modern up|wv-ready' -Quiet); Log "a: the host $(if ($live) { 'ran' } else { 'DID NOT RUN' })"; Shut
if (-not ($ok -and $live)) {
  Log 'once more, with macros allowed beforehand (what Enable Content does)'; New-Item -Force "$k\PowerPoint\Security" | Out-Null; Set-ItemProperty "$k\PowerPoint\Security" VBAWarnings 1 -Type DWord
  $ok = (Open 'b') -and (Play 'b'); Log "b: $(if ($ok) { 'played' } else { 'DID NOT PLAY' })"; $live = (Test-Path "$Out\b-host.log") -and (Select-String -Path "$Out\b-host.log" -Pattern 'modern up|wv-ready' -Quiet); Log "b: the host $(if ($live) { 'ran' } else { 'DID NOT RUN' })"; Shut }
if (-not ($ok -and $live)) {
  Log 'once more, opened by a program'; $env:PPTHTML_LOG = "$Out\c-host.log"
  try { $app = New-Object -ComObject PowerPoint.Application; $app.Visible = -1; $app.AutomationSecurity = 1; $pres = $app.Presentations.Open($Deck, -1, 0, -1); Start-Sleep 6; Log "c: open: $($pres.Name), $($pres.Slides.Count) slides"; Dismiss | Out-Null; Shot 'c-open'; [void](Play 'c') } catch { Log "c: $_"; Shot 'c-failed' }; Shut }
}
if ($acts_ -contains 'e') { if (Open 'e') { Touch 'e' }; Shut }
if ($acts_ -contains 'm') { if (Open 'm') { Hear 'm' }; Shut }
# (-Flag yes: what the macros ask of the browser is heard only by a PowerPoint that somebody started without the rights of an administrator; here it is put where an administrator's PowerPoint reads it)
if ($acts_ -contains 'n') { $reg = 'HKLM:\Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments'; if ($Flag -eq 'yes') { [void](New-Item $reg -Force); [void](New-ItemProperty $reg -Name 'POWERPNT.EXE' -Value '--autoplay-policy=no-user-gesture-required' -PropertyType String -Force); Log 'the browser is told that sound may begin without a touch' }; if (Open 'n') { Alone 'n' }; if ($cam) { [void]$cam.WaitForExit(60000) }; Shut }
$asks = $false
if ($acts_ -contains 'p') { $env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = $see = '--remote-debugging-port=0 --remote-allow-origins=*'   # (a program that runs as administrator takes this from the machine's part of the registry only)
  foreach ($k in 'HKLM:', 'HKCU:') { $q = "$k\Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments"; try { [void](New-Item $q -Force); foreach ($n in '*', 'POWERPNT.EXE') { [void](New-ItemProperty $q -Name $n -Value $see -PropertyType String -Force) } } catch { Log "  $q`: $_" } }
  if (Open 'p' $true $true) { Look 'p' }; $env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = $null; foreach ($k in 'HKLM:', 'HKCU:') { Remove-Item "$k\Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments" -Recurse -Force -ErrorAction SilentlyContinue }; Shut }
if ($acts_ -contains 'q') { if (Open 'q' $true $true) { Look 'q' 9 }; Shut }
if ($acts_ -contains 's') { if (Open 's' $true $true) { Twice 's' }; Shut }
if ($acts_ -contains 'r') { if (Open 'r' $true $true) { Watch 'r'; Last 'r' $From; Unwatch }; Shut }
if ($acts_ -contains 'f') { if (Open 'f' $true $true) { Watch 'f'; [void](Play 'f'); Unwatch }; if ($cam) { [void]$cam.WaitForExit(120000) }; Shut }
if ($acts_ -contains 'd') { if (Open 'd' $false) { Plain 'd' $true }; Shut }
if ($acts_ -contains 'h') { if (Open 'h' $false) { Plain 'h' $false }; Shut }
Get-Process ffmpeg -ErrorAction SilentlyContinue | Wait-Process -Timeout 100 -ErrorAction SilentlyContinue
Start-Sleep 2; Log "$(@(Get-ChildItem $Out).Count) files"
