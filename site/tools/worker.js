/* Trio analysis worker: reads and analyses the file off the page's main thread, on the visitor's device. */
importScripts("/tools/engine.js?v=6");
const E = self.TrioEngine; let chain = Promise.resolve();
onmessage = e => { const m = e.data;
  if (m.type === "init") return postMessage({ type: "ready", sectors: E.sectors(m.lang) });
  chain = chain.then(async () => { try { postMessage({ type: "result", id: m.id, data: await E.analyze(m.type, m.bytes, m.name, m) }); }
    catch (err) { postMessage({ type: "error", id: m.id, text: String(err && err.message || err) }); } }); };
