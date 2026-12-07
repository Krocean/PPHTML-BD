var base = 10;
onmessage = function (e) { postMessage({ v: e.data.n + base }); };
