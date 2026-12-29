var base = 10;
onmessage = e => {
  if (e.data === "fail") throw new Error("no such work");
  postMessage({ v: e.data.n + base });
  if (e.data.n === 3) close();        // what it said before still arrives, what comes later does not
};
