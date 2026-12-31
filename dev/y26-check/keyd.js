// Presses keys for the check without starting a program each time: reads one key code per line and says when each was sent.
ObjC.import('Foundation');
function run() {
  const se = Application('System Events'), io = $.NSFileHandle.fileHandleWithStandardInput; let rest = '';
  const say = (s) => $.NSFileHandle.fileHandleWithStandardOutput.writeData($.NSString.alloc.initWithUTF8String(s + '\n').dataUsingEncoding($.NSUTF8StringEncoding));
  try { se.processes.length; } catch (e) { say('no processes: ' + e); }
  while (true) {
    const d = io.availableData; if (!Number(d.length)) break;
    rest += ObjC.unwrap($.NSString.alloc.initWithDataEncoding(d, $.NSUTF8StringEncoding)) || '';
    for (let i; (i = rest.indexOf('\n')) >= 0;) {
      const c = Number(rest.slice(0, i)); rest = rest.slice(i + 1);
      if (!c) { say('ready'); continue; }
      const t = new Date().toISOString(); try { se.keyCode(c); say('key ' + c + ' ' + t); } catch (e) { say('failed ' + c + ' ' + e); }
    }
  }
}
