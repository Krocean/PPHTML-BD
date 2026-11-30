/* Candidate Mac/iOS slide navigation for a PowerPoint content block, without Office.js.
   Sends exactly what Office.js sends for document.goToByIdAsync(id, Office.GoToType.Index)
   over PowerPoint's WebKit bridge (window.webkit.messageHandlers.Agave). See REPORT.md.
   Returns null when the bridge is absent (Windows / browser), else {next, prev, gotoSlide}.
   Each method takes an optional cb(status, rawPayload); status 0 = success (see REPORT.md for codes).
   The callback may never fire if PowerPoint answers into another frame; the navigation can still happen. */
var agaveNav = (function (w) {
  var O = w.Office;
  if (O && O.context && O.context.document && O.context.document.goToByIdAsync) {   // real Office.js present: use it
    var viaOfficeJs = function (id, cb) {
      O.context.document.goToByIdAsync(id, O.GoToType.Index, function (r) { if (cb) cb(r.status === "succeeded" ? 0 : (r.error && r.error.code), r); });
    };
    return { next: function (cb) { viaOfficeJs(O.Index.Next, cb); }, prev: function (cb) { viaOfficeJs(O.Index.Previous, cb); }, gotoSlide: function (n, cb) { viaOfficeJs(+n, cb); } };
  }
  var h = w.webkit && w.webkit.messageHandlers && w.webkit.messageHandlers.Agave;
  if (!h) return null;
  var base = String(Date.now()), seq = 0, waiting = {};
  var sm = ((w.OSF = w.OSF || {}).ScriptMessaging = w.OSF.ScriptMessaging || {});
  // PowerPoint answers by evaluating  <callbackFunction>(callbackId, payload)  in the page.
  sm.agaveHostCallback = sm.agaveHostCallback || function (id, payload) { var f = waiting[id]; delete waiting[id]; if (f) f(payload); };
  sm.agaveHostEventCallback = sm.agaveHostEventCallback || function () {};
  function send(methodId, params, cb) {
    var m = { methodId: methodId, params: params };
    if (cb) { m.callbackId = base + (++seq); m.callbackFunction = "OSF.ScriptMessaging.agaveHostCallback"; waiting[m.callbackId] = cb; }
    h.postMessage(JSON.stringify(m));
  }
  function statusOf(p) {   // Office.js reads the LAST payload element: a number, or [status, data]
    var last = Array.isArray(p) ? p[p.length - 1] : p;
    return typeof last === "number" ? last : (Array.isArray(last) ? last[0] : undefined);
  }
  send(5, [], function () {});            // GetContext: the first thing Office.js always sends
  function go(id, cb) {                   // Execute(1): dispidNavigateToMethod 82, [id, GoToType.Index=3, SelectionMode.Default=0]
    send(1, { id: 82, apiArgs: [id, 3, 0] }, function (p) { if (cb) cb(statusOf(p), p); });
  }
  return {
    next: function (cb) { go("next", cb); },
    prev: function (cb) { go("previous", cb); },
    gotoSlide: function (n, cb) { go(+n, cb); }   // 1-based slide number
  };
})(window);
