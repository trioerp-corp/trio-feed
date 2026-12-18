"""The client online analysis tool: /tools/ (Arabic). The analysis runs in the visitor's browser (Pyodide):
the files never leave the device. Runtime and bundle are built by trio-core/tools/build_web.py into site/tools/.
Run: python tools/make_tools_page.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_company_pages import SITE, T, foot, head, nav, wa  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402

BUNDLE_V = "1"  # bump when trio_basic.zip changes (cache busting)

CSS = """
.tool{background:#fff;border:1px solid #dce5ef;border-radius:18px;padding:22px;margin:26px 0;box-shadow:0 8px 30px rgba(4,32,63,.06)}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}.tabs button{font:700 15px 'IBM Plex Sans Arabic',sans-serif;border:1.5px solid #cfdbe8;background:#f4f7fb;color:#04203f;border-radius:999px;padding:9px 18px;cursor:pointer}
.tabs button.on{background:#04203f;color:#fff;border-color:#04203f}
.drop{border:2px dashed #9fb6cc;border-radius:14px;padding:26px;text-align:center;background:#f8fbfe;cursor:pointer;transition:.2s}.drop.hover{border-color:#17698f;background:#eef6fb}
.drop b{display:block;font-size:17px;margin-bottom:4px}.drop small{color:#56677d}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px}.muted{color:#56677d;font-size:14px}
.status{margin-top:12px;font-size:15px;color:#17698f;min-height:22px}.status.err{color:#b42318}
.kp{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin:14px 0}.kp div{border:1px solid #dce5ef;border-radius:12px;padding:10px 12px;background:#fff}
.kp b{display:block;font-size:22px;direction:ltr;unicode-bidi:plaintext;text-align:right}.kp span{font-size:13px;color:#56677d}
table.r{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 18px}table.r th,table.r td{border-bottom:1px solid #e6edf4;padding:7px 8px;text-align:right;vertical-align:top}
table.r thead th{background:#f4f7fb;font-weight:700}table.r td.n{direction:ltr;text-align:left;font-variant-numeric:tabular-nums;white-space:nowrap}
.v-good{color:#0f7a5c;font-weight:700}.v-ok{color:#8a5a00;font-weight:700}.v-weak{color:#b42318;font-weight:700}
ul.nt{list-style:none;padding:0}ul.nt li{padding:8px 0;border-bottom:1px dashed #e3e9f0}ul.nt li i{font-style:normal;display:inline-block;width:20px}
.bars{margin:8px 0 18px}.bar{display:grid;grid-template-columns:minmax(110px,32%) 1fr auto;gap:8px;align-items:center;padding:3px 4px;border-radius:6px}
.bar:hover{background:#f1f6fb}.bar .t{font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.bar .k{height:14px;border-radius:4px 0 0 4px;background:#257de0;min-width:2px}
.bar .v{font-size:13px;direction:ltr;font-variant-numeric:tabular-nums;color:#0a1f3c}
.chart{position:relative;margin:6px 0 18px}.chart svg{width:100%;height:auto;display:block;direction:ltr}.tip{position:absolute;pointer-events:none;background:#04203f;color:#fff;font-size:13px;border-radius:8px;padding:5px 9px;white-space:nowrap;transform:translate(-50%,-110%);display:none}
.warn{background:#fff7e6;border:1px solid #f3d9a4;border-radius:12px;padding:10px 12px;margin:10px 0}
.up{background:#04203f;color:#e9f1f8;border-radius:16px;padding:18px 20px;margin:20px 0}.up h3{color:#3cc2b5;margin:0 0 6px}.up a{color:#fff}
select.mp{font:inherit;font-size:13px;padding:4px;border-radius:8px;border:1px solid #cfdbe8;max-width:220px}
.hide{display:none!important}h3.s{margin:22px 0 6px;font-size:19px}
@media print{header,footer,.tabs,.drop,.row,.up,.noprint{display:none!important}.tool{border:0;box-shadow:none;padding:0}}
"""

JS = r"""
(function(){
const $=id=>document.getElementById(id);
const ESC=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const N=(v,d=0)=>v==null||v==="inf"||v==="-inf"||isNaN(v)?"—":Number(v).toLocaleString("en-US",{maximumFractionDigits:d,minimumFractionDigits:d});
const P=(v,d=1)=>v==null||isNaN(v)?"—":(v*100).toLocaleString("en-US",{maximumFractionDigits:d,minimumFractionDigits:d})+"٪";
const U={"%":v=>P(v),"x":v=>v==="inf"?"لا توجد فوائد":N(v,2),"d":v=>v==null?"—":N(v)+" يوم","n":v=>N(v)};
const VERD={good:["● جيد","v-good"],ok:["◐ مقبول","v-ok"],weak:["▲ ضعيف","v-weak"],na:["—",""],info:["",""]};
let tool="fin", worker=null, ready=null, lastFile=null, lastName="", mapping={};

function gate(){
  const A=window.TrioAcct, signed=!!(A&&A.token());
  $("gate").classList.toggle("hide",signed); $("app").classList.toggle("hide",!signed);
  if(signed) boot();
}
function boot(){
  if(ready) return ready;
  worker=new Worker("/tools/worker.js?v=__V__");
  ready=new Promise((res,rej)=>{
    worker.onmessage=e=>{const m=e.data; if(m.type==="ready"){status("جاهز ✔ — اختر ملفك");res();} else if(m.type==="progress"){status(m.text);} else if(m.type==="error"&&!m.id){status(m.text,true);rej(m.text);} else if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id];}};
  });
  status("جاري تجهيز أداة التحليل على جهازك… (أول مرة فقط، حوالي 20 ميجا)");
  worker.postMessage({type:"init",bundle:"/tools/trio_basic.zip?v=__V__"});
  return ready;
}
const pend={}; let seq=0;
function run(cmd,payload){return new Promise((res,rej)=>{const id=++seq; pend[id]=m=>m.type==="result"?res(JSON.parse(m.json)):rej(m.text); worker.postMessage(Object.assign({type:cmd,id},payload));});}
function status(t,err){const s=$("status"); s.textContent=t; s.classList.toggle("err",!!err);}

document.querySelectorAll(".tabs button").forEach(b=>b.onclick=()=>{tool=b.dataset.t; document.querySelectorAll(".tabs button").forEach(x=>x.classList.toggle("on",x===b));
  $("hint-fin").classList.toggle("hide",tool!=="fin"); $("hint-sales").classList.toggle("hide",tool!=="sales"); $("out").innerHTML=""; mapping={}; if(ready) status("جاهز ✔ — اختر ملفك");});
const drop=$("drop"), inp=$("file");
drop.onclick=()=>inp.click();
["dragover","dragenter"].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add("hover");}));
["dragleave","drop"].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.remove("hover");}));
drop.addEventListener("drop",ev=>{if(ev.dataTransfer.files[0]) take(ev.dataTransfer.files[0]);});
inp.onchange=()=>{if(inp.files[0]) take(inp.files[0]);};
document.querySelectorAll("[data-sample]").forEach(a=>a.onclick=async e=>{e.preventDefault(); const r=await fetch(a.dataset.sample); const b=await r.blob(); take(new File([b],a.dataset.name));});

async function take(f){
  if(!/\.(xlsx|xlsm|csv)$/i.test(f.name)){status("الملف لازم يكون Excel (xlsx) أو CSV",true);return;}
  if(f.size>40*1024*1024){status("الملف أكبر من 40 ميجا — قسّمه أو تواصل معنا",true);return;}
  lastFile=new Uint8Array(await f.arrayBuffer()); lastName=f.name; mapping={}; analyse();
}
async function analyse(){
  try{ await boot(); status("جاري التحليل على جهازك…"); $("out").innerHTML="";
    const t0=performance.now();
    const r=await run(tool,{bytes:lastFile,name:lastName,mapping:JSON.stringify(mapping)});
    status(`تم التحليل في ${((performance.now()-t0)/1000).toFixed(1)} ثانية — الملف لم يغادر جهازك`);
    tool==="fin"?renderFin(r):renderSales(r);
  }catch(e){status("تعذر تحليل الملف: "+e,true);}
}

/* ---------- financial ---------- */
function renderFin(r){
  const ps=r.periods, last=ps[ps.length-1], t=r.totals[last], R={}; r.ratios.forEach(x=>R[x.key]=x);
  const g=R.revenue_growth.values[ps.length-1];
  let h=`<div class="kp"><div><span>صافي المبيعات</span><b>${N(t.revenue_net)}</b><span>${g==null?"":"نمو "+P(g)}</span></div>
  <div><span>صافي الربح</span><b>${N(t.net_income)}</b><span>هامش ${P(R.net_margin.values[ps.length-1])}</span></div>
  <div><span>نسبة التداول</span><b>${N(R.current_ratio.values[ps.length-1],2)}</b><span>الأصول المتداولة ÷ الالتزامات المتداولة</span></div>
  <div><span>العائد على حقوق الملكية</span><b>${P(R.roe.values[ps.length-1])}</b><span>${ESC(last)}</span></div></div>`;
  const bad=r.checks.filter(c=>!c.ok);
  if(bad.length) h+=`<div class="warn"><b>تنبيه على البيانات:</b><br>${bad.map(c=>`${ESC(c.period)}: ${ESC(c.check)} — محسوب ${N(c.ours)} مقابل ${N(c.given)}، الفرق ${N(c.diff)}`).join("<br>")}<br><small>غالبًا فيه حساب اتربط ببند غلط أو ناقص — راجع جدول ربط الحسابات تحت.</small></div>`;
  if(r.notes.length) h+=`<div class="warn">${r.notes.map(ESC).join("<br>")}</div>`;
  h+=`<h3 class="s">الخلاصة</h3><ul class="nt">${r.commentary.map(c=>`<li><i class="${(VERD[c.level]||VERD.info)[1]}">${c.level==="good"?"●":c.level==="ok"?"◐":c.level==="weak"?"▲":"•"}</i><b>${ESC(c.area)}:</b> ${ESC(c.text)}</li>`).join("")}</ul>`;
  const groups=[...new Set(r.ratios.map(x=>x.group))];
  h+=`<h3 class="s">النسب المالية</h3>`;
  groups.forEach(gr=>{h+=`<table class="r"><thead><tr><th>${ESC(gr)}</th>${ps.map(p=>`<th>${ESC(p)}</th>`).join("")}<th>الحكم</th><th>الاتجاه</th></tr></thead><tbody>`+
    r.ratios.filter(x=>x.group===gr).map(x=>`<tr title="${ESC(x.formula)}"><td>${ESC(x.name)}<br><small class="muted">${ESC(x.formula)}</small></td>${x.values.map(v=>`<td class="n">${U[x.unit](v)}</td>`).join("")}<td class="${VERD[x.verdict][1]}">${VERD[x.verdict][0]}</td><td>${ESC(x.trend)}</td></tr>`).join("")+`</tbody></table>`;});
  const be=r.breakeven;
  h+=`<h3 class="s">نقطة التعادل (${ESC(be.period)})</h3><div class="kp"><div><span>مبيعات التعادل السنوية</span><b>${N(be.breakeven_sales)}</b><span>شهريًا ${N(be.breakeven_monthly)}</span></div>
  <div><span>هامش الأمان</span><b>${P(be.margin_of_safety)}</b><span>كم يمكن أن تقل المبيعات قبل الخسارة</span></div><div><span>نسبة هامش المساهمة</span><b>${P(be.contribution_margin_ratio)}</b><span></span></div>
  <div><span>الرافعة التشغيلية</span><b>${N(be.operating_leverage,2)}</b><span>زيادة 1٪ في المبيعات ترفع الربح بهذه النسبة</span></div></div>
  <p class="muted">افتراض: تكلفة المبيعات متغيرة بالكامل ونصف مصروفات البيع متغير والباقي ثابت.</p>`;
  h+=up("التحليل المالي المتقدم","قائمة التدفقات النقدية، مؤشرات التعثر وجودة الأرباح (Altman وPiotroski وBeneish)، توقعات 3–5 سنوات بثلاث سيناريوهات، محاكاة 10,000 سيناريو للمخاطر، وتقييم المنشأة — يقدمه فريق Trio في تقرير PDF وExcel.");
  ["is","bs"].forEach(st=>{const rows=r.statements[st]; if(!rows.length) return;
    h+=`<h3 class="s">${st==="is"?"قائمة الدخل":"قائمة المركز المالي"} كما فُهمت من الملف</h3><table class="r"><thead><tr><th>البند</th>${ps.map(p=>`<th>${ESC(p)}</th>`).join("")}</tr></thead><tbody>${rows.map(x=>`<tr><td>${ESC(x.label)}</td>${x.values.map(v=>`<td class="n">${N(v)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;});
  const opts=r.line_options;
  const rows=r.mapping.filter(m=>!m.total);
  const weak=rows.filter(m=>!m.line||m.conf<0.9);
  h+=`<h3 class="s">ربط الحسابات بالبنود</h3><p class="muted">${weak.length?`${weak.length} حساب يحتاج مراجعة (معروض أولًا). صحّح أي ربط ثم اضغط «أعد التحليل».`:"كل الحسابات اتربطت بثقة."}</p>
  <table class="r"><thead><tr><th>الحساب في الملف</th><th>البند</th><th>الثقة</th></tr></thead><tbody>`+
  weak.concat(rows.filter(m=>m.line&&m.conf>=0.9)).map((m,i)=>`<tr class="${i>=weak.length?"mrow-ok hide":""}"><td>${ESC(m.source)}</td><td><select class="mp" data-src="${ESC(m.source)}"><option value="">— غير مربوط —</option>${opts.map(o=>`<option value="${o.key}" ${o.key===m.line?"selected":""}>${ESC(o.label)}</option>`).join("")}</select></td><td>${m.line?Math.round(m.conf*100)+"٪":"—"}</td></tr>`).join("")+
  `</tbody></table><div class="row noprint"><button class="btn line" id="showAll" type="button" style="color:#04203f;border-color:#9fb6cc">عرض كل الحسابات</button><button class="btn brand" id="remap" type="button">أعد التحليل بالتصحيحات</button></div>`;
  h+=printBtn(); $("out").innerHTML=h;
  $("showAll").onclick=()=>document.querySelectorAll(".mrow-ok").forEach(x=>x.classList.toggle("hide"));
  $("remap").onclick=()=>{document.querySelectorAll("select.mp").forEach(s=>{const orig=r.mapping.find(m=>m.source===s.dataset.src); if(s.value&&(!orig||orig.line!==s.value)) mapping[s.dataset.src]=s.value;}); analyse();};
  wirePrint();
}

/* ---------- sales ---------- */
function bars(items,fmt){const mx=Math.max(...items.map(x=>Math.abs(x.value||0)),1);
  return `<div class="bars">${items.map(x=>`<div class="bar" title="${ESC(x.label)}: ${fmt(x.value)}"><span class="t">${ESC(x.label)}</span><span class="k" style="width:${(Math.abs(x.value||0)/mx*100).toFixed(1)}%"></span><span class="v">${fmt(x.value)}</span></div>`).join("")}</div>`;}
function lineChart(pts){ // pts: [{label,value,partial}]
  const W=760,H=240,L=64,R=16,T=14,B=34, xs=pts.map((_,i)=>L+(W-L-R)*(pts.length>1?i/(pts.length-1):0.5));
  const vals=pts.map(p=>p.value||0), mx=Math.max(...vals,1), y=v=>T+(H-T-B)*(1-v/mx);
  const ticks=[0,mx/2,mx].map(v=>`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="#e3e9f0"/><text x="${L-6}" y="${y(v)+4}" font-size="11" text-anchor="end" fill="#56677d">${N(v)}</text>`).join("");
  const step=Math.max(1,Math.ceil(pts.length/8));
  const xl=pts.map((p,i)=>i%step?"":`<text x="${xs[i]}" y="${H-12}" font-size="11" text-anchor="middle" fill="#56677d">${ESC(p.label)}</text>`).join("");
  const path=pts.map((p,i)=>(i?"L":"M")+xs[i].toFixed(1)+","+y(p.value||0).toFixed(1)).join("");
  const dots=pts.map((p,i)=>`<circle cx="${xs[i]}" cy="${y(p.value||0)}" r="4" fill="${p.partial?"#fff":"#257de0"}" stroke="#257de0" stroke-width="2"/>`).join("");
  const hits=pts.map((p,i)=>`<rect data-i="${i}" x="${xs[i]-(W-L-R)/Math.max(pts.length,1)/2}" y="${T}" width="${(W-L-R)/Math.max(pts.length,1)}" height="${H-T-B}" fill="transparent"/>`).join("");
  return `<div class="chart" data-pts='${ESC(JSON.stringify(pts))}'><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="المبيعات الشهرية">${ticks}${xl}<path d="${path}" fill="none" stroke="#257de0" stroke-width="2"/>${dots}<line class="cx" y1="${T}" y2="${H-B}" stroke="#9aa5b1" stroke-dasharray="3 3" visibility="hidden"/>${hits}</svg><div class="tip"></div></div>`;}
function wireCharts(){document.querySelectorAll(".chart").forEach(c=>{const pts=JSON.parse(c.dataset.pts), tip=c.querySelector(".tip"), svg=c.querySelector("svg"), cx=c.querySelector(".cx");
  c.querySelectorAll("rect[data-i]").forEach(r=>{r.onmouseenter=()=>{const i=+r.dataset.i,p=pts[i], x=+r.getAttribute("x")+ +r.getAttribute("width")/2;
    cx.setAttribute("x1",x);cx.setAttribute("x2",x);cx.setAttribute("visibility","visible");
    const k=svg.getBoundingClientRect().width/760; tip.style.left=(x*k)+"px"; tip.style.top="30px"; tip.style.display="block";
    tip.textContent=`${p.label}: ${N(p.value)}${p.partial?" (شهر غير مكتمل)":""}`;};
    r.onmouseleave=()=>{tip.style.display="none";cx.setAttribute("visibility","hidden");};});});}
function renderSales(r){
  const s=r.summary;
  let h=`<div class="kp"><div><span>إجمالي المبيعات</span><b>${N(s.revenue)}</b><span>${ESC(s.first)} → ${ESC(s.last)}</span></div>
  <div><span>عدد الفواتير</span><b>${N(s.invoices)}</b><span>متوسط الفاتورة ${N(s.aov)}</span></div>
  <div><span>متوسط المبيعات اليومية</span><b>${N(s.daily_revenue)}</b><span>${N(s.items_per_invoice,1)} صنف في الفاتورة</span></div>
  <div><span>العملاء المسجلون</span><b>${s.customers==null?"—":N(s.customers)}</b><span>${s.walk_in_share==null?"":"بيع بدون عميل مسجل "+P(s.walk_in_share)}</span></div>
  ${s.gross_margin==null?"":`<div><span>هامش الربح الإجمالي</span><b>${P(s.gross_margin)}</b><span>من عمود التكلفة</span></div>`}</div>`;
  h+=`<p class="muted">تم التعرف على الأعمدة: ${Object.entries(r.roles).map(([k,v])=>`${ESC(v)} ← ${({date:"التاريخ",invoice:"الفاتورة",customer:"العميل",item:"الصنف",category:"المجموعة",qty:"الكمية",price:"السعر",amount:"القيمة",cost:"التكلفة",branch:"الفرع"})[k]||k}`).join("، ")} · ${N(r.rows_out)} سطر صالح من ${N(r.rows_in)}</p>`;
  if(r.log.length) h+=`<details><summary class="muted">خطوات تنظيف البيانات (${r.log.length})</summary><table class="r">${r.log.map(x=>`<tr><td>${ESC(x.step)}</td><td class="n">${N(x.rows)}</td></tr>`).join("")}</table></details>`;
  h+=`<h3 class="s">المبيعات الشهرية</h3>`+lineChart(r.monthly.map(m=>({label:m.month,value:m.revenue,partial:m.partial})));
  if(r.monthly.some(m=>m.partial)) h+=`<p class="muted">النقطة المفرغة = شهر غير مكتمل في البيانات.</p>`;
  h+=`<table class="r"><thead><tr><th>الشهر</th><th>المبيعات</th><th>الفواتير</th><th>متوسط الفاتورة</th><th>عن الشهر السابق</th><th>عن نفس الشهر العام الماضي</th></tr></thead><tbody>${r.monthly.slice(-12).map(m=>`<tr><td>${ESC(m.month)}</td><td class="n">${N(m.revenue)}</td><td class="n">${N(m.invoices)}</td><td class="n">${N(m.aov)}</td><td class="n">${P(m.mom)}</td><td class="n">${P(m.yoy)}</td></tr>`).join("")}</tbody></table>`;
  h+=`<h3 class="s">متوسط المبيعات حسب اليوم</h3>`+bars(r.weekday,v=>N(v));
  if(r.hour.length) h+=`<h3 class="s">توزيع الفواتير على ساعات اليوم</h3>`+bars(r.hour,v=>P(v,0));
  [["top_item","أعلى الأصناف مبيعًا"],["top_category","المجموعات"],["top_branch","الفروع"]].forEach(([k,t])=>{if(r[k]&&r[k].length) h+=`<h3 class="s">${t}</h3>`+bars(r[k].map(x=>({label:x.label,value:x.revenue})),v=>N(v));});
  if(r.abc){h+=`<h3 class="s">تصنيف الأصناف ABC/XYZ</h3><div class="kp">${r.abc_counts.map(c=>`<div><span>الفئة ${c.cls}</span><b>${N(c.items)} صنف</b><span>${P(c.share)} من المبيعات</span></div>`).join("")}</div>
    <table class="r"><thead><tr><th>الصنف</th><th>المبيعات</th><th>النصيب</th><th>ABC</th><th>XYZ</th><th>التوصية</th></tr></thead><tbody>${r.abc.map(x=>`<tr><td>${ESC(x.item)}</td><td class="n">${N(x.revenue)}</td><td class="n">${P(x.share)}</td><td>${x.abc}</td><td>${x.xyz||""}</td><td><small>${ESC(x.tip||"")}</small></td></tr>`).join("")}</tbody></table>`;}
  h+=up("تحليل البيانات المتقدم","توقع المبيعات والكميات لكل صنف بدقة مختبرة، شرائح العملاء (RFM) ونسب رجوعهم، الأصناف التي تُشترى معًا، والأيام غير العادية — يقدمه فريق Trio في تقرير كامل.");
  h+=printBtn(); $("out").innerHTML=h; wireCharts(); wirePrint();
}
function up(t,d){return `<div class="up noprint"><h3>${t}</h3><p>${d}</p><a class="btn gold" href="https://wa.me/__WA__?text=${encodeURIComponent("أريد "+t)}" rel="noopener">اطلب التحليل المتقدم</a></div>`;}
function printBtn(){return `<div class="row noprint"><button class="btn brand" id="pr" type="button">حفظ التقرير PDF / طباعة</button></div>`;}
function wirePrint(){const b=$("pr"); if(b) b.onclick=()=>window.print();}
document.addEventListener("DOMContentLoaded",gate);
})();
"""

WORKER = r"""/* Trio analysis worker: Pyodide + the basic bundle, off the page's main thread. */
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
    const json = m.type === "fin" ? W.analyze_fin(path, m.mapping || "{}") : W.analyze_sales(path);
    postMessage({ type: "result", id: m.id, json });
  } catch (err) {
    let t = String(err && err.message || err);
    const last = t.trim().split("\n").filter(Boolean).pop() || t;
    postMessage({ type: "error", id: m.id, text: last.replace(/^\w+Error: /, "") });
  }
};
"""


def page():
    x = T["ar"]
    title = "أداة التحليل المالي وتحليل المبيعات أونلاين | Trio"
    desc = "ارفع ميزان المراجعة أو القوائم المالية أو ملف المبيعات واحصل على تحليل فوري: النسب المالية بحكم واتجاه، نقطة التعادل، المبيعات الشهرية، أعلى الأصناف وتصنيف ABC — والتحليل يتم على جهازك."
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Trio — أداة التحليل", "url": f"{SITE}/tools/", "applicationCategory": "BusinessApplication",
          "operatingSystem": "Web", "publisher": {"@id": f"{SITE}/#org"}, "description": desc}
    h = head("ar", x, title, desc, "/tools/", ld).replace("</head>", f"<style>{CSS}</style></head>")
    h = h.replace('<link rel="alternate" hreflang="en" href="https://triocorp.net/en/tools/"><link rel="alternate" hreflang="fr" href="https://triocorp.net/fr/tools/">', "")
    body = nav("ar", x, "services", "/").replace('href="/en/"', 'href="/en/services/"').replace('href="/fr/"', 'href="/fr/services/"')
    body += """<div class="hero"><h1>أداة التحليل أونلاين</h1><p>ارفع ملفك واحصل على تحليل فوري — <b>التحليل يتم على جهازك، والملف لا يُرفع لأي سيرفر.</b></p></div></div></header>
<main class="in"><div class="tool">
<div id="gate" class="hide" style="text-align:center;padding:16px 0"><h2 style="margin-top:0">سجّل دخولك لاستخدام الأداة</h2>
<p class="muted">الأداة مجانية خلال فترة الإطلاق لأصحاب الحسابات.</p>
<div class="row" style="justify-content:center"><a class="btn brand" href="/account/?next=/tools/">تسجيل الدخول</a><a class="btn gold" href="/account/?new=1&next=/tools/">إنشاء حساب مجاني</a></div></div>
<div id="app" class="hide">
<div class="tabs"><button class="on" data-t="fin" type="button">التحليل المالي</button><button data-t="sales" type="button">تحليل المبيعات</button></div>
<div id="hint-fin" class="muted">ارفع <b>ميزان المراجعة</b> (اسم الحساب + مدين ودائن، أو رصيد) أو <b>القوائم المالية</b> (البنود في صفوف والسنوات في أعمدة). سنتين في نفس الملف تعطي تحليلًا أدق (الاتجاه والمتوسطات).
 <a href="#" data-sample="/tools/samples/fin-sample.xlsx" data-name="قوائم مالية نموذجية.xlsx">جرّب بملف نموذجي</a></div>
<div id="hint-sales" class="muted hide">ارفع ملف المبيعات من أي برنامج: تاريخ + قيمة (أو كمية وسعر)، ويفضل رقم الفاتورة والصنف والعميل. الأعمدة تُعرف تلقائيًا بالعربي أو الإنجليزي.
 <a href="#" data-sample="/tools/samples/sales-sample.xlsx" data-name="مبيعات نموذجية.xlsx">جرّب بملف نموذجي</a></div>
<div class="drop" id="drop" style="margin-top:12px"><b>اسحب الملف هنا أو اضغط للاختيار</b><small>Excel (xlsx) أو CSV — حتى 40 ميجا</small><input type="file" id="file" accept=".xlsx,.xlsm,.csv" hidden></div>
<div class="status" id="status"></div>
<div id="out"></div></div></div></main>"""
    body += f"<script>{JS.replace('__V__', BUNDLE_V).replace('__WA__', '201228827915')}</script>"
    return h + body + foot(x)


if __name__ == "__main__":
    d = ROOT / "tools"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page(), encoding="utf-8")
    (d / "worker.js").write_text(WORKER, encoding="utf-8")
    print("ok")
