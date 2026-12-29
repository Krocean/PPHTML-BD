// a bundler's entry: the part it splits off imports it, and it still runs once
export const runs = window.entryRuns = (window.entryRuns || 0) + 1;
import("./split.js").then(m => put("entry", [m.seen, window.entryRuns].join()));
