# Part of plan.sh (PART=part24.sh), the file is tiles/tiles.pptm: which ways of showing what WebGL has drawn reach the screen? Twenty-four small pictures (tiles1.html: A to L, tiles2.html: M to X), first in Safari, then in blocks of PowerPoint.
# On the virtual Macs with macOS 26 the pictures of the deck stay black although the page draws them (2026-12-30).
most() { perl -e "alarm shift; exec @ARGV" "$@"; }
shot() { most 12 screencapture -x -t jpg "$out/$1.jpg"; }
key() { osascript -e "tell application \"System Events\" to key code $1"; }
shot edit-a; sleep 3; shot edit-b
ui show >/dev/null; sleep 7; shot p1-a; sleep 2; shot p1-b
for n in 2 3 4; do key 124; sleep 1; shot "p$n-0"; sleep 5; shot "p$n-a"; sleep 2; shot "p$n-b"; done; key 53; sleep 3; shot after
osascript -e 'tell application "Microsoft PowerPoint" to quit saving no' >/dev/null 2>&1 & sleep 4; pkill -x 'Microsoft PowerPoint'; sleep 2
for k in 1 2; do open -a Safari "$here/tiles/tiles$k.html"; sleep 10; shot "safari-$k-a"; sleep 2; shot "safari-$k-b"; done; log "Safari $(defaults read /Applications/Safari.app/Contents/Info.plist CFBundleShortVersionString)"; pkill -x Safari
cat > "$tmp/w.swift" <<'S'
import Cocoa
import WebKit
let a = NSApplication.shared; a.setActivationPolicy(.regular)
let w = NSWindow(contentRect: NSRect(x: 30, y: 60, width: 960, height: 560), styleMask: [.titled], backing: .buffered, defer: false), v = WKWebView(frame: w.contentView!.bounds, configuration: WKWebViewConfiguration())
w.contentView!.addSubview(v); let u = URL(fileURLWithPath: CommandLine.arguments[1]); v.loadFileURL(u, allowingReadAccessTo: u.deletingLastPathComponent()); w.makeKeyAndOrderFront(nil); a.activate(ignoringOtherApps: true)
DispatchQueue.main.asyncAfter(deadline: .now() + 14) { exit(0) }
a.run()
S
swiftc -o "$tmp/w" "$tmp/w.swift" 2>"$tmp/swift.txt" && for k in 1 2; do most 30 "$tmp/w" "$here/tiles/tiles$k.html" & sleep 10; shot "app-$k"; wait $!; done || log "no app: $(tail -3 "$tmp/swift.txt" | tr '\n' ' ')"
python3 - "$out" <<'P'
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.jpg'):
    try: i = Image.open(f).convert('RGB'); i.thumbnail((1280, 1280)); i.save(f, 'JPEG', quality=76, optimize=True)
    except Exception as e: print(f, e)
P
system_profiler SPDisplaysDataType 2>/dev/null | grep -v '^ *$' | head -20 >> "$out/steps.txt"
