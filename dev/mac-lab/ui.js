// osascript -l JavaScript dev/mac-lab/ui.js dump|dismiss
// dump: list the windows of PowerPoint and the controls in them.
// dismiss: press one control that moves a first-run, sales or privacy sheet along without signing in,
// buying, starting a trial, agreeing to anything or sending optional data. Preference order below;
// the window's close button only when nothing else fits.
function run(argv) {
  const mode = argv[0] || 'dump';
  const se = Application('System Events');
  const out = [];
  let p;
  try { p = se.processes.byName('Microsoft PowerPoint'); p.name(); } catch (e) { return 'PowerPoint is not running'; }
  const label = (el) => {
    const parts = [];
    for (const k of ['name', 'title', 'description']) {
      try { const v = el[k](); if (v && typeof v === 'string' && !parts.includes(v)) parts.push(v); } catch (e) { /* no such attribute */ }
    }
    return parts.join(' | ');
  };
  const never = /buy|trial|subscribe|purchase|start|pay|upgrade|sign up|sign in|create|accept|agree|yes|send optional|allow/i;
  const ranks = [
    /read-only/i,                                     // "Skip to read-only mode", "Continue to read-only mode"
    /don.t send|no, don|do not send/i,                // the privacy choice that sends nothing optional
    /^(next|done|continue|ok|got it|close)\b/i,       // move the sheet along
    /not now|maybe later|later|no thanks|skip|dismiss|cancel/i,
  ];
  const candidates = [];
  const wins = p.windows();
  out.push(`${wins.length} window(s)`);
  for (const w of wins) {
    out.push('window: ' + label(w));
    let els = [];
    try { els = w.entireContents(); } catch (e) { out.push('  (contents not readable: ' + e + ')'); }
    for (const el of els) {
      let role = '';
      try { role = el.role(); } catch (e) { continue; }
      if (!/AXButton|AXLink|AXCheckBox|AXRadioButton|AXStaticText/.test(role)) continue;
      const text = label(el);
      if (role === 'AXStaticText') { if (text) out.push(`  text: ${text.slice(0, 120)}`); continue; }
      let selected = false;
      if (role === 'AXRadioButton' || role === 'AXCheckBox') { try { selected = el.value() === 1; } catch (e) { /* none */ } }
      out.push(`  ${role}${selected ? ' (selected)' : ''}: ${text}`);
      if (!text || never.test(text) || selected || /close button|zoom|minimize|full screen|arrow button|page button/i.test(text)) continue;
      const rank = ranks.findIndex((re) => re.test(text));
      if (rank >= 0) candidates.push({ rank, el, text });
    }
  }
  if (mode !== 'dismiss') return out.join('\n');
  candidates.sort((a, b) => a.rank - b.rank);
  let clicked = '';
  for (const c of candidates) {
    try { c.el.click(); clicked = c.text; break; } catch (e) { out.push('  click failed: ' + c.text + ': ' + e); }
  }
  if (!clicked && wins.length) {
    try { wins[0].buttons.whose({ subrole: 'AXCloseButton' })[0].click(); clicked = 'window close button'; } catch (e) { out.push('close button failed: ' + e); }
  }
  out.push('clicked: ' + (clicked || 'nothing'));
  return out.join('\n');
}
