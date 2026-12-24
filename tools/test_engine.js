/* Checks site/tools/engine.js: same figures as the Python engine (trio-core) on the samples, and sound verdicts on hard cases.
   Run: node tools/test_engine.js */
const fs = require("fs"), path = require("path"), assert = require("assert"), zlib = require("zlib"), crypto = require("crypto");
const ROOT = path.join(__dirname, "..", "site", "tools"), E = require(path.join(ROOT, "engine.js")), G = JSON.parse(fs.readFileSync(path.join(__dirname, "engine_golden.json")));
const near = (a, b, m) => assert(a === b || (a == null && b == null) || Math.abs(a - b) <= 1e-6 * Math.max(1, Math.abs(b)), `${m}: ${a} should be ${b}`), csv = s => new TextEncoder().encode(s), read = f => new Uint8Array(fs.readFileSync(path.join(ROOT, "samples", f)));
(async () => {
  const f = await E.analyze("fin", read("fin-sample.xlsx"), "f.xlsx", {});
  for (const p in G.fin.totals) for (const k in G.fin.totals[p]) near(f.totals[p][k], G.fin.totals[p][k], p + " " + k);
  for (const k in G.fin.ratios) G.fin.ratios[k].forEach((v, i) => near(f.ratios.find(x => x.key === k).values[i], v, k)); G.fin.mapping.forEach(([s, l], i) => assert.equal(f.mapping[i].line, l || null, s)); near(f.breakeven.breakeven_sales, G.fin.breakeven, "break-even");
  near(f.bridge.slice(0, -1).reduce((a, x) => a + x.value, 0), f.bridge.at(-1).value, "profit bridge adds up");
  assert(f.pillars.some(p => p.score < 50) ? f.overall.verdict !== "good" : true, "strong only without a weak side");
  const s = await E.analyze("sales", read("sales-sample.xlsx"), "s.xlsx", {});
  for (const k in G.sales.summary) near(s.summary[k], G.sales.summary[k], k); G.sales.monthly.forEach(([m, r, n, y], i) => { assert.equal(s.monthly[i].month, m); near(s.monthly[i].revenue, r, m); near(s.monthly[i].invoices, n, m); near(s.monthly[i].yoy, y, m); }); G.sales.abc.forEach(([a, r, c, x], i) => { assert.deepEqual([s.abc[i].item, s.abc[i].abc, s.abc[i].xyz], [a, c, x]); near(s.abc[i].revenue, r, a); }); assert.equal(s.rows_out, G.sales.rows_out);
  near(s.bridge.slice(0, -1).reduce((a, x) => a + x.value, 0), s.bridge.at(-1).value, "sales bridge adds up");
  // a losing company with negative equity can never look acceptable, and the same file can be judged again under another activity
  const bad = "البيان,2025,2024\nالمبيعات,9000000,10000000\nتكلفة المبيعات,8100000,8200000\nمصروفات إدارية,1500000,1400000\nفوائد بنكية,600000,400000\nأصول ثابتة,3000000,3000000\nالمخزون,2500000,1800000\nالعملاء,1500000,1200000\nالبنك,60000,700000\nقروض قصيرة الأجل,4000000,2500000\nالموردون,3260000,3200000\nرأس المال,1000000,1000000\n";
  for (const sector of E.sectors("ar").map(x => x.key)) { const b = await E.analyze("fin", sector === "general" ? csv(bad) : null, "b.csv", { sector }); assert.equal(b.overall.verdict, "weak", sector); assert(b.overall.score <= 25 && b.flags.length >= 4); assert.equal(b.ratios.find(x => x.key === "roce").verdict, "na"); assert(!/NaN|undefined|Infinity/.test(JSON.stringify(b)), sector); }
  for (const lang of ["ar", "en", "fr"]) for (const k of ["fin", "sales"]) { const r = await E.analyze(k, read(k + "-sample.xlsx"), "x.xlsx", { lang }); assert(!/NaN|undefined|Infinity/.test(JSON.stringify(r)), lang + k); if (lang !== "ar") assert(!/[\u0600-\u06ff]/.test(JSON.stringify([r.overall, r.actions, r.flags, r.pillars, k === "fin" ? [r.strengths, r.ratios] : []]).replace(/بيض|جبنة|[\u0600-\u06ff]+(?= ?[\d,)])/g, "")), "Arabic left in " + lang); }
  // every line of business is judged against Egyptian companies, and only them
  assert(!/Damodaran|US listed/.test(fs.readFileSync(path.join(ROOT, "engine.js"), "utf8")));
  const eg = await E.analyze("fin", read("fin-sample.xlsx"), "f", { sector: "wholesale" }); assert(/ابن سينا/.test(eg.reference) && /المصرية/.test(eg.ratios.find(x => x.key === "net_margin").ref));
  // inflation: the same growth is good or weak according to prices
  const lo = await E.analyze("sales", read("sales-sample.xlsx"), "x", { infl: 0.02 }), hi = await E.analyze("sales", null, "x", { infl: 0.4 }); assert.equal(lo.verdicts[0].verdict, "good"); assert.equal(hi.verdicts[0].verdict, "weak");
  for (const b of ["", "a,b\n1,2", "date,x\n2024-01-01,5"]) for (const k of ["fin", "sales"]) await assert.rejects(E.analyze(k, csv(b), "x.csv", {}), E.UserError);
  const u = E._t; [["1.250,5", 1250.5], ["(300)", -300], ["٣٠٠٫٥", 300.5], ["1,234,567", 1234567], ["EGP 1,200.00", 1200], ["12-", -12], ["1.5e6", 1.5e6]].forEach(([a, b]) => assert.equal(u.num(a), b, a)); assert(isNaN(u.num("01/02/2025")));
  for (const b of [Buffer.from("abc".repeat(9999)), crypto.randomBytes(90000), Buffer.alloc(0)]) for (const level of [0, 1, 9]) assert(Buffer.from(u.inflateRaw(new Uint8Array(zlib.deflateRawSync(b, { level })))).equals(b), "inflate " + level);
  console.log("engine: all checks passed");
})().catch(e => { console.error(e.message || e); process.exit(1); });
