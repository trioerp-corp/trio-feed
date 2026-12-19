/* Trio analysis worker: Pyodide + the basic bundle, off the page's main thread. */
importScripts("/tools/py/pyodide.js");
let py = null;
const PRE = [["numpy-2.0.2-cp312-cp312-pyodide_2024_0_wasm32.whl", 3061133], ["pandas-2.2.3-cp312-cp312-pyodide_2024_0_wasm32.whl", 5707178], ["pyodide.asm.js", 1255688], ["pyodide.asm.wasm", 10105545], ["python_dateutil-2.9.0.post0-py2.py3-none-any.whl", 229892], ["python_stdlib.zip", 2360737], ["pytz-2024.1-py2.py3-none-any.whl", 505474], ["six-1.16.0-py2.py3-none-any.whl", 11053], ["tzdata-2024.1-py2.py3-none-any.whl", 345370]];
async function prefetch() {
  // download the big files once with a visible percentage; pyodide then reads them from the browser cache
  const total = PRE.reduce((a, f) => a + f[1], 0);
  let got = 0, last = -1;
  await Promise.all(PRE.map(async ([name]) => {
    const r = await fetch("/tools/py/" + name);
    if (!r.ok || !r.body) return;
    const rd = r.body.getReader();
    for (;;) {
      const { done, value } = await rd.read();
      if (done) break;
      got += value.length;
      const pc = Math.min(99, Math.floor(got * 100 / total));
      if (pc !== last) { last = pc; postMessage({ type: "progress", key: "loading_pct", pct: pc }); }
    }
  }));
}
async function init(bundle) {
  try { await prefetch(); } catch (e) {}
  postMessage({ type: "progress", key: "load_py" });
  py = await loadPyodide({ indexURL: "/tools/py/" });
  postMessage({ type: "progress", key: "load_libs" });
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
