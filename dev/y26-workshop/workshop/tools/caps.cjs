// which decoders does the test browser have
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: 640, height: 360 } })).newPage(); 

  const srv = require('http').createServer((q, s) => { s.setHeader('content-type', 'text/html'); s.end('<body>x</body>'); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
  await p.goto('http://127.0.0.1:' + srv.address().port);
  console.log(await p.evaluate(async () => { const o = { ua: navigator.userAgent, secure: isSecureContext, vd: 'VideoDecoder' in window, fb64: !!Uint8Array.fromBase64 }; for (const c of ['avc1.64001f', 'avc1.640028', 'avc1.640032', 'vp09.00.31.08', 'vp09.00.40.08', 'av01.0.08M.08', 'vp8']) try { o[c] = (await VideoDecoder.isConfigSupported({ codec: c, codedWidth: 1600, codedHeight: 900 })).supported; } catch (e) { o[c] = String(e); } const v = document.createElement('video'); o.mp4 = v.canPlayType('video/mp4; codecs="avc1.640028"'); o.webm = v.canPlayType('video/webm; codecs="vp9"'); return o; }));
  await b.close(); srv.close();
})();
