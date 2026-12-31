/* up.cjs : a browser started by Playwright sits in a session of its own, so the kernel gives it the smallest share of the processor. This hands it the share of the program that started it. Use: NODE_OPTIONS="--require <here>/up.cjs" */
const fs = require('fs'), nice = f => { const m = /nice (-?\d+)/.exec(fs.readFileSync(f, 'utf8')); return m ? +m[1] : 0; };
const kids = p => { try { return fs.readFileSync(`/proc/${p}/task/${p}/children`, 'utf8').trim().split(/\s+/).filter(Boolean); } catch { return []; } };
setInterval(() => { try { const n = nice('/proc/self/autogroup'); for (const c of kids(process.pid)) for (const p of [c, ...kids(c)]) try { if (nice(`/proc/${p}/autogroup`) !== n) fs.writeFileSync(`/proc/${p}/autogroup`, String(n)); } catch {} } catch {} }, 250).unref();
