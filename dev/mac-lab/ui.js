// osascript -l JavaScript dev/mac-lab/ui.js dump|dismiss
// dump: list the windows of PowerPoint and the buttons and links in them.
// dismiss: press one control that closes a first-run or sales sheet without buying or starting a trial
// (never a control named like buy / trial / subscribe / purchase / start), else the window's close button.
function run(argv) {
  const mode = argv[0] || 'dump';
  const se = Application('System Events');
  const out = [];
  let p;
  try { p = se.processes.byName('Microsoft PowerPoint'); p.name(); } catch (e) { return 'PowerPoint is not running'; }
  const label = (el) => {
    const parts = [];
    for (const k of ['name', 'title', 'description', 'value']) {
      try { const v = el[k](); if (v && typeof v === 'string') parts.push(v); } catch (e) { /* no such attribute */ }
    }
    return parts.join(' | ');
  };
  const safe = /not now|skip|maybe later|later|no thanks|dismiss|close|cancel|continue without|use .*free|read.only|view only|got it|ok\b/i;
  const unsafe = /buy|trial|subscribe|purchase|start|pay|upgrade|sign up|create/i;
  let clicked = '';
  const wins = p.windows();
  out.push(`${wins.length} window(s)`);
  for (const w of wins) {
    out.push('window: ' + label(w));
    let els = [];
    try { els = w.entireContents(); } catch (e) { out.push('  (contents not readable: ' + e + ')'); }
    for (const el of els) {
      let role = '';
      try { role = el.role(); } catch (e) { continue; }
      if (!/AXButton|AXLink|AXCheckBox|AXRadioButton/.test(role)) continue;
      const text = label(el);
      out.push(`  ${role}: ${text}`);
      if (mode === 'dismiss' && !clicked && text && safe.test(text) && !unsafe.test(text)) {
        try { el.click(); clicked = text; } catch (e) { out.push('    click failed: ' + e); }
      }
    }
  }
  if (mode === 'dismiss' && !clicked && wins.length) {
    try {
      const close = wins[0].buttons.whose({ subrole: 'AXCloseButton' })[0];
      close.click();
      clicked = 'window close button';
    } catch (e) { out.push('close button failed: ' + e); }
  }
  if (mode === 'dismiss') out.push('clicked: ' + (clicked || 'nothing'));
  return out.join('\n');
}
