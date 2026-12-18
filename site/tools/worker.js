/* Trio analysis worker: Pyodide + the basic bundle, off the page's main thread. */
importScripts("/tools/py/pyodide.js");
let py = null;
async function init(bundle) {
  postMessage({ type: "progress", text: "جاري تحميل محرك Python…" });
  py = await loadPyodide({ indexURL: "/tools/py/" });
  postMessage({ type: "progress", text: "جاري تحميل مكتبات التحليل…" });
  await py.loadPackage(["numpy", "pandas"]);
  const z = new Uint8Array(await (await fetch(bundle)).arrayBuffer());
  py.unpackArchive(z, "zip", { extractDir: "/lib/trio" });
  py.runPython("import sys; sys.path.insert(0, '/lib/trio'); import trio_web");
  py.FS.mkdirTree("/work");
  postMessage({ type: "ready" });
}
onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.type === "init") return await init(m.bundle);
    const ext = (m.name.match(/\.(xlsx|xlsm|csv)$/i) || [".csv"])[0].toLowerCase();
    const path = "/work/in" + ext;
    py.FS.writeFile(path, m.bytes);
    const W = py.pyimport("trio_web");
    const json = m.type === "fin" ? W.analyze_fin(path, m.mapping || "{}", m.lang || "ar") : W.analyze_sales(path, m.lang || "ar");
    postMessage({ type: "result", id: m.id, json });
  } catch (err) {
    let t = String(err && err.message || err);
    const last = t.trim().split("\n").filter(Boolean).pop() || t;
    postMessage({ type: "error", id: m.id, text: last.replace(/^[\w.]*(Error|ToolError): /, "") });
  }
};
