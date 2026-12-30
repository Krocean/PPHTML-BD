#!/bin/bash
# mac-check.sh OUT PAGE... : makes a deck of pages (or takes one), opens it in the real PowerPoint for Mac, goes through the show with the
# space bar and photographs every step. For a runner of GitHub (.github/workflows/mac-check.yml): it installs PowerPoint, which shows
# a deck without an account, and presses keys. Not for a Mac that somebody works on.
set -u
out="$1"; shift; mkdir -p "$out"; root="$(cd "$(dirname "$0")/.." && pwd)"; tmp="$(mktemp -d)"; app='/Applications/Microsoft PowerPoint.app'
for _ in 1 2 3; do brew install --cask microsoft-powerpoint >"$tmp/brew.txt" 2>&1 && break; sleep 30; brew update >/dev/null 2>&1; done
[ -d "$app" ] || { tail -5 "$tmp/brew.txt"; exit 1; }
python3 -m pip install -q --break-system-packages pillow 2>/dev/null || python3 -m pip install -q pillow
case "$1" in *.pptm | *.pptx) cp "$1" "$tmp/check.pptm" ;; *) python3 "$root/scripts/pptm.py" "$@" -o "$tmp/check.pptm" || exit 1 ;; esac
echo "macOS $(sw_vers -productVersion), PowerPoint $(defaults read "$app/Contents/Info.plist" CFBundleShortVersionString)" | tee "$out/steps.txt"
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual

# ui: "show" while one runs, "open" when a deck stands there. A question is moved along with the button that signs in to nothing, buys nothing and sends
# nothing; the one about macros can be answered either way. ui show: Slide Show > Play from Start.
ui() { perl -e 'alarm 40; exec @ARGV' osascript -l JavaScript "$tmp/ui.js" "$@" 2>&1; }
cat > "$tmp/ui.js" <<'JS'
function run([what]) {
  const p = Application('System Events').processes.byName('Microsoft PowerPoint'), say = (e, k) => { try { return e[k]() || ''; } catch (x) { return ''; } };
  const windows = p.windows(), is = kind => windows.find(w => kind.test(say(w, 'subrole'))), dialog = is(/Dialog/);
  if (dialog) {
    const all = dialog.entireContents().filter(e => /Button|CheckBox|Link/.test(say(e, 'role'))).map(e => ({ e, on: say(e, 'value') === 1, text: say(e, 'name') || say(e, 'title') || say(e, 'description') }));
    const none = /don.t send|do not send/i, never = /buy|trial|subscribe|purchase|start|pay|upgrade|sign (up|in)|create|agree|allow|\byes\b/i, sure = all.some(b => b.on && none.test(b.text));
    for (const good of [/^disable macros/i, /read-only/i, none, /^(next|done|continue|ok|got it|close|accept)\b/i, /not now|later|no thanks|skip|dismiss|cancel/i])
      for (const b of all) if (good.test(b.text) && !b.on && !never.test(b.text) && (sure || !/^accept/i.test(b.text))) { b.e.click(); return 'question: ' + b.text; }
    return 'question: ' + all.map(b => b.text).join(' | ');
  }
  if (what === 'show') p.menuBars[0].menuBarItems().find(m => /slide show/i.test(m.name())).menus[0].menuItems().find(m => /play from start/i.test(say(m, 'name'))).click();
  return is(/Unknown/) ? 'show' : is(/Standard/) ? 'open' : 'no deck';
}
JS
press() { osascript -e "tell application \"System Events\" to $*"; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
ready() { local calm=0 s; for _ in $(seq 40); do sleep 2; s="$(ui)"; [ "$s" = open ] && calm=$((calm + 1)) || { calm=0; echo "$s" >> "$out/steps.txt"; }; [ $calm = 3 ] && return; done; }
# in the first minutes after its installation PowerPoint can say "This feature could not be started", on a yellow bar: once more then
yellow() { python3 -c "from PIL import Image; i = Image.open('$out/00-window.jpg').convert('RGB'); i = i.crop((i.width * 3 // 10, i.height // 6, i.width * 19 // 20, i.height * 3 // 5)); print(sum(r > 235 and g > 225 and b < 225 and r - b > 20 for r, g, b in i.getdata()) * 100 // (i.width * i.height))"; }
for _ in 1 2 3 4 5 6 7 8; do open -a "$app" "$tmp/check.pptm"; sleep 12; ready; sleep 6; shot 00-window; [ "$(yellow)" -lt 8 ] && break; press 'keystroke "w" using command down'; sleep 10; done
ui show >> "$out/steps.txt"; sleep 8
rest=$([ "$(uname -m)" = arm64 ] && echo 3 || echo 9)          # a Mac with an Intel chip draws without one for pictures
for n in $(seq -w 200); do shot "$n"; press key code 49; sleep $rest; [ "$(ui)" = open ] && sleep 5 && [ "$(ui)" = open ] && break; done          # 49 is the space bar; a busy Mac may say so for a moment
echo "$((10#$n)) steps" | tee -a "$out/steps.txt"
