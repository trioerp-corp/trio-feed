"""One page per team: /football/team/?id=<365Scores id> in Arabic, English and French.
Squad, matches, technical analysis, news and chances — read from the Worker (/fc/teams, /fc/eg).
Run after make_football_page.py: python tools/make_team_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_company_pages import T, head, nav  # noqa: E402
from make_football_page import CSS as FCSS, S as FS  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402
from trio_ui import foot  # noqa: E402

S = {
    "ar": dict(title="بطاقة الفريق — توقعات الدوري المصري | Trio", desc="كل ما يخص الفريق: اللاعبون والمباريات والتحليل الفني والأخبار وفرصه في الدوري.",
               back="كل الفرق", rank="المركز", pts="نقاط", played="لعب", chances="فرصه في الموسم", title_p="البطل", group_p="مجموعة البطل", rel_p="الهبوط",
               next="مبارياته القادمة", results="نتائجه هذا الموسم", analysis="التحليل الفني", attack="الهجوم", defence="الدفاع",
               att_note="أهداف متوقعة يسجلها أمام فريق متوسط", def_note="أهداف متوقعة تدخل مرماه أمام فريق متوسط", of20="من 20 في الدوري",
               homerec="على ملعبه", awayrec="خارج ملعبه", w="فوز", d="تعادل", l="خسارة", gf="له", ga="عليه", clean="شباك نظيفة", scored="سجّل في",
               per_match="في المباراة", strength="قوته خلال الموسم", scorers="الهدافون", assists="صناعة الأهداف", squad="قائمة اللاعبين", staff="الجهاز الفني",
               pos={1: "حراسة المرمى", 2: "الدفاع", 3: "الوسط", 4: "الهجوم"}, age="العمر", num="الرقم", news="آخر الأخبار", news_note="عناوين من 365Scores — تفتح في موقعها",
               none="لا توجد بيانات بعد.", comps={"eg.1": "الدوري", "eg.cup": "كأس مصر", "eg.lcup": "كأس الرابطة", "eg.super": "السوبر", "caf.cl": "أبطال أفريقيا", "caf.cc": "الكونفدرالية"},
               notfound="لم نجد هذا الفريق.", of="من"),
    "en": dict(title="Team card — Egyptian Premier League predictions | Trio", desc="Everything about the team: players, matches, analysis, news and its chances this season.",
               back="All teams", rank="Position", pts="Pts", played="Played", chances="Season chances", title_p="Champion", group_p="Title group", rel_p="Relegation",
               next="Next matches", results="Results this season", analysis="Technical analysis", attack="Attack", defence="Defence",
               att_note="Expected goals scored against an average team", def_note="Expected goals conceded against an average team", of20="of 20 in the league",
               homerec="At home", awayrec="Away", w="W", d="D", l="L", gf="For", ga="Against", clean="Clean sheets", scored="Scored in",
               per_match="per match", strength="Strength through the season", scorers="Top scorers", assists="Assists", squad="Squad", staff="Technical staff",
               pos={1: "Goalkeepers", 2: "Defenders", 3: "Midfielders", 4: "Forwards"}, age="Age", num="No.", news="Latest news", news_note="Headlines from 365Scores (Arabic) — open on their site",
               none="No data yet.", comps={"eg.1": "League", "eg.cup": "Egypt Cup", "eg.lcup": "League Cup", "eg.super": "Super Cup", "caf.cl": "CAF CL", "caf.cc": "CAF CC"},
               notfound="We couldn’t find this team.", of="of"),
    "fr": dict(title="Fiche équipe — pronostics du championnat d’Égypte | Trio", desc="Tout sur l’équipe : joueurs, matchs, analyse, actualités et chances cette saison.",
               back="Toutes les équipes", rank="Classement", pts="Pts", played="Joués", chances="Chances cette saison", title_p="Champion", group_p="Poule du titre", rel_p="Relégation",
               next="Prochains matchs", results="Résultats cette saison", analysis="Analyse technique", attack="Attaque", defence="Défense",
               att_note="Buts attendus marqués face à une équipe moyenne", def_note="Buts attendus encaissés face à une équipe moyenne", of20="sur 20 du championnat",
               homerec="À domicile", awayrec="À l’extérieur", w="V", d="N", l="D", gf="Pour", ga="Contre", clean="Clean sheets", scored="A marqué dans",
               per_match="par match", strength="Force au fil de la saison", scorers="Buteurs", assists="Passes décisives", squad="Effectif", staff="Staff technique",
               pos={1: "Gardiens", 2: "Défenseurs", 3: "Milieux", 4: "Attaquants"}, age="Âge", num="N°", news="Dernières actualités", news_note="Titres de 365Scores (en arabe) — s’ouvrent sur leur site",
               none="Pas encore de données.", comps={"eg.1": "Championnat", "eg.cup": "Coupe d’Égypte", "eg.lcup": "Coupe de la Ligue", "eg.super": "Supercoupe", "caf.cl": "LdC CAF", "caf.cc": "Coupe CAF"},
               notfound="Équipe introuvable.", of="sur"),
}

CSS = FCSS + """
.th-top{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap}
.th-top .back{color:var(--tsoft);font-size:15px}.th-stats{display:flex;gap:28px;margin-top:14px;color:var(--tsoft);font-size:14px}.th-stats b{display:block;font-size:26px;color:#fff}
.ch3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.ch3 div{background:var(--tband);border-radius:20px;padding:16px 18px}.ch3 b{display:block;font-size:30px;line-height:1.2}.ch3 span{color:var(--tmuted);font-size:14px}
.an{display:grid;grid-template-columns:1fr 1fr;gap:16px}.meter{height:10px;background:#e6edf4;border-radius:6px;overflow:hidden;margin:8px 0 6px}.meter i{display:block;height:100%;background:var(--tteal);border-radius:6px}
.an h4{margin:0;font-size:16px}.an .big{font-size:28px;font-weight:600}.an small{color:var(--tmuted)}
.rec{width:100%;border-collapse:collapse;font-size:15px;margin-top:8px}.rec td,.rec th{padding:8px 6px;text-align:center;border-bottom:1px solid var(--tline)}.rec th{font-weight:500;color:var(--tmuted);font-size:13px}.rec td:first-child,.rec th:first-child{text-align:start}
.rs{display:grid;gap:0}.rs div{display:grid;grid-template-columns:90px 1fr auto auto auto 1fr 22px;gap:8px;align-items:center;padding:9px 0;border-bottom:1px solid var(--tline);font-size:15px}
.rs .c{font-size:12px;color:var(--tmuted)}.rs b{min-width:14px;text-align:center}.rs .aw{text-align:end}.rs .me{font-weight:600}
.dot{width:20px;height:20px;border-radius:6px;font:600 11px/20px var(--tf);color:#fff;text-align:center}.dot.W{background:#1f8a5b}.dot.D{background:#93a4b8}.dot.L{background:#c9504f}
.sq{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:6px 22px}.sq h4{grid-column:1/-1;margin:14px 0 4px;font-size:15px;color:var(--tmuted);font-weight:500}
.sq div{display:flex;gap:10px;align-items:center;padding:7px 0;border-bottom:1px solid var(--tline);font-size:15px}.sq .n{width:28px;color:var(--tmuted);font-variant-numeric:tabular-nums}.sq .r{margin-inline-start:auto;font-size:13px;color:var(--tmuted)}
.ld{display:grid;gap:6px}.ld div{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--tline);font-size:15px}.ld b{font-size:17px}
.nw{display:grid;gap:0}.nw a{display:block;padding:12px 0;border-bottom:1px solid var(--tline);color:var(--tink);text-decoration:none;font-size:16px;line-height:1.6}.nw a:hover{color:var(--tbrand)}.nw small{display:block;color:var(--tmuted);font-size:13px}
@media(max-width:900px){.an,.ch3{grid-template-columns:1fr}.rs div{grid-template-columns:1fr auto auto auto 1fr 22px}.rs .c{display:none}}
"""

JS = r"""
(function(){
var L=__S__,LG="__LG__",F=__F__;
function $(i){return document.getElementById(i)}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function nm(o,k){return LG==="ar"?(o[k+"_ar"]||o[k]):o[k]}
function f1(x){return (LG==="fr"?String(x).replace(".",","):x)+(LG==="fr"?" %":"%")}
function dt(s){var d=new Date(s.length>10?s+"Z":s);try{return d.toLocaleString(LG==="ar"?"ar-EG":LG,s.length>10?{weekday:"short",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"Africa/Cairo"}:{day:"numeric",month:"short"})}catch(e){return s}}
function sc(h,a){return LG==="ar"?a+" - "+h:h+" - "+a}
function card(m){return '<div class="mc"><div class="dt">'+esc(L.comps[m.comp]||"")+" · "+dt(m.date)+'</div><div class="tms"><span>'+esc(nm(m,"home"))+'</span><b>×</b><span>'+esc(nm(m,"away"))+'</span></div>'+
 '<div class="bar"><i class="h" style="flex:'+m.ph+'"></i><i class="d" style="flex:'+m.pd+'"></i><i class="a" style="flex:'+m.pa+'"></i></div>'+
 '<div class="pcts"><div><b>'+f1(Math.round(m.ph))+'</b>'+F.home+'</div><div><b>'+f1(Math.round(m.pd))+'</b>'+F.draw+'</div><div><b>'+f1(Math.round(m.pa))+'</b>'+F.away+'</div></div>'+
 '<div class="ls">'+F.likely+': <b dir="ltr">'+esc(sc.apply(null,String(m.score).split("-")))+'</b></div></div>'}
function rec(lbl,r){return '<tr><td>'+lbl+'</td><td>'+r.p+'</td><td>'+r.w+'</td><td>'+r.d+'</td><td>'+r.l+'</td><td>'+r.gf+'</td><td>'+r.ga+'</td></tr>'}
function chart(t,weeks){var c=t.table.curve||[],n=c.length;if(n<2)return"";var W=900,H=240,pl=LG==="ar"?14:50,pr=LG==="ar"?50:14,pt=12,pb=26;
 var lo=Math.min.apply(null,c.concat([0]))-0.1,hi=Math.max.apply(null,c.concat([0]))+0.1;
 var x=function(i){var r=i/(n-1);return LG==="ar"?W-pr-r*(W-pl-pr):pl+r*(W-pl-pr)},y=function(v){return pt+(hi-v)/(hi-lo)*(H-pt-pb)};
 var s='<svg class="chart" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" style="height:240px" role="img" aria-label="'+esc(L.strength)+'">';
 [lo,0,hi].forEach(function(v){var yy=y(v);s+='<line x1="'+pl+'" x2="'+(W-pr)+'" y1="'+yy+'" y2="'+yy+'" stroke="'+(v===0?"#b9c7d6":"#edf1f5")+'"/><text x="'+(LG==="ar"?W-4:4)+'" y="'+(yy-4)+'" text-anchor="'+(LG==="ar"?"end":"start")+'">'+(v>0?"+":"")+v.toFixed(1)+'</text>'});
 if(weeks&&weeks.length===n)[0,n-1].forEach(function(i,j){s+='<text x="'+x(i)+'" y="'+(H-6)+'" text-anchor="'+((j===0)===(LG!=="ar")?"start":"end")+'">'+weeks[i].slice(5)+'</text>'});
 return s+'<polyline fill="none" stroke="#04203f" stroke-width="2.5" stroke-linejoin="round" points="'+c.map(function(v,i){return x(i).toFixed(1)+","+y(v).toFixed(1)}).join(" ")+'"/></svg>'}
function rankOf(all,key,t,asc){var v=all.map(function(o){return o.table[key]}).sort(function(a,b){return asc?a-b:b-a});return v.indexOf(t.table[key])+1}
function render(t,all,eg){var tb=t.table,r=t.all,p=Math.max(1,r.p),pre=(LG==="ar"?"":"/"+LG)+"/football/player/?t="+t.id+"&id=";
 document.title=nm(t,"name")+" — "+document.title;
 $("tname").textContent=nm(t,"name");
 $("tstats").innerHTML='<span><b>'+t.rank+'</b>'+L.rank+'</span><span><b>'+tb.pts+'</b>'+L.pts+'</span><span><b>'+tb.played+'</b>'+L.played+'</span><span><b><span class="frm">'+tb.form.split("").map(function(c){return '<i class="'+c+'">'+F.form_map[c]+'</i>'}).join("")+'</span></b>'+F.c_form+'</span>';
 $("chances").innerHTML='<div><b>'+f1(tb.p_first)+'</b><span>'+L.title_p+'</span></div><div><b>'+f1(tb.p_top6!=null?tb.p_top6:tb.p_top4)+'</b><span>'+L.group_p+'</span></div><div><b>'+f1(tb.p_releg)+'</b><span>'+L.rel_p+'</span></div>';
 $("next").innerHTML=t.next.length?'<div class="cards">'+t.next.map(card).join("")+'</div>':'<p class="sk">'+F.up_none+'</p>';
 var att=tb.attack,def=tb.defence,mx=Math.max.apply(null,all.map(function(o){return o.table.attack})),md=Math.max.apply(null,all.map(function(o){return o.table.defence}));
 $("an").innerHTML='<div><h4>'+L.attack+'</h4><div class="big">'+att.toFixed(2)+'</div><div class="meter"><i style="width:'+Math.round(att/mx*100)+'%"></i></div><small>'+L.att_note+' · '+rankOf(all,"attack",t)+' '+L.of20+'</small></div>'+
  '<div><h4>'+L.defence+'</h4><div class="big">'+def.toFixed(2)+'</div><div class="meter"><i style="width:'+Math.round((1-def/md)*100+8)+'%"></i></div><small>'+L.def_note+' · '+rankOf(all,"defence",t,true)+' '+L.of20+'</small></div>'+
  '<div><table class="rec"><tr><th></th><th>'+F.c_p+'</th><th>'+L.w+'</th><th>'+L.d+'</th><th>'+L.l+'</th><th>'+L.gf+'</th><th>'+L.ga+'</th></tr>'+rec(L.homerec,t.home)+rec(L.awayrec,t.away)+'</table></div>'+
  '<div class="ld"><div><span>'+L.gf+' '+L.per_match+'</span><b>'+(r.gf/p).toFixed(2)+'</b></div><div><span>'+L.ga+' '+L.per_match+'</span><b>'+(r.ga/p).toFixed(2)+'</b></div><div><span>'+L.clean+'</span><b>'+t.clean+' '+L.of+' '+r.p+'</b></div><div><span>'+L.scored+'</span><b>'+t.scored_in+' '+L.of+' '+r.p+'</b></div></div>';
 $("curve").innerHTML=chart(t,eg&&eg.weeks);
 $("res").innerHTML=t.results.length?t.results.map(function(m){var me=nm(t,"name"),op=LG==="ar"?m.opp_ar:m.opp,h=m.home?me:op,a=m.home?op:me,hg=m.home?m.gf:m.ga,ag=m.home?m.ga:m.gf;
  return '<div><span class="c">'+dt(m.date)+' · '+esc(L.comps[m.comp]||"")+'</span><span class="'+(m.home?"me":"")+'">'+esc(h)+'</span><b>'+hg+'</b><i style="font-style:normal;color:var(--tmuted)">-</i><b>'+ag+'</b><span class="aw '+(m.home?"":"me")+'">'+esc(a)+'</span><span class="dot '+m.r+'">'+F.form_map[m.r]+'</span></div>'}).join(""):'<p class="sk">'+L.none+'</p>';
 function lead(list){return list.length?list.map(function(x){return '<div><a href="'+pre+x.id+'" style="color:inherit">'+esc(nm(x,"name"))+'</a><b>'+x.value+'</b></div>'}).join(""):'<p class="sk">'+L.none+'</p>'}
 $("goals").innerHTML=lead(t.goals);$("assists").innerHTML=lead(t.assists);
 var staff=t.squad.filter(function(a){return a.pos===0});
 $("staff").innerHTML=staff.length?staff.map(function(a){return '<div><span class="n">·</span><a href="'+pre+a.id+'" style="color:inherit">'+esc(nm(a,"name"))+'</a><span class="r">'+esc(nm(a,"role")||"")+(a.age?' · '+a.age:'')+'</span></div>'}).join(""):'<p class="sk">'+L.none+'</p>';
 var sq="";[1,2,3,4].forEach(function(p){var ps=t.squad.filter(function(a){return a.pos===p}).sort(function(a,b){return (a.num||99)-(b.num||99)});if(!ps.length)return;
  sq+='<h4>'+L.pos[p]+'</h4>'+ps.map(function(a){return '<div><span class="n">'+(a.num||"")+'</span><a href="'+pre+a.id+'" style="color:inherit">'+esc(nm(a,"name"))+'</a><span class="r">'+esc(nm(a,"role")||"")+(a.age?' · '+a.age:'')+'</span></div>'}).join("")});
 $("squad").innerHTML=sq||'<p class="sk">'+L.none+'</p>';
 $("news").innerHTML=t.news.length?t.news.map(function(n){return '<a href="'+esc(n.url)+'" target="_blank" rel="noopener nofollow">'+esc(n.title)+'<small>'+esc(n.source||"")+' · '+dt(n.date)+'</small></a>'}).join(""):'<p class="sk">'+L.none+'</p>'}
function go(){var id=new URLSearchParams(location.search).get("id")||"";var api=window.TrioAcct&&window.TrioAcct.api?window.TrioAcct.api():Promise.resolve("https://trio.trioerp-corp.workers.dev");
 api.then(function(b){return Promise.all([fetch(b+"/fc/teams").then(function(r){if(!r.ok)throw 0;return r.json()}),fetch(b+"/fc/eg").then(function(r){return r.ok?r.json():null}).catch(function(){return null})])}).then(function(x){
  var all=Object.keys(x[0].teams).map(function(k){return x[0].teams[k]}),t=x[0].teams[id];
  if(!t){$("tname").textContent=L.notfound;return}render(t,all,x[1])}).catch(function(){$("tname").textContent=F.fail})}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();
})();
"""


def page(lg):
    x, s, f = T[lg], S[lg], FS[lg]
    pre = "" if lg == "ar" else "/" + lg
    js = JS.replace("__S__", json.dumps(s, ensure_ascii=False)).replace("__LG__", lg).replace("__F__", json.dumps(f, ensure_ascii=False))
    body = (f'<section class="hero solo"><div class="tin"><div class="copy"><a class="back" href="{pre}/football/" style="color:var(--tsoft)">{"→" if lg == "ar" else "←"} {s["back"]}</a>'
            f'<h1 id="tname">{f["load"]}</h1><div class="th-stats" id="tstats"></div></div></div></section>'
            f'<main class="sec"><div class="tin">'
            f'<div class="card line"><h2>{s["chances"]}</h2><div class="ch3" id="chances"></div></div>'
            f'<div class="card cream"><h2>{s["next"]}</h2><div id="next"></div></div>'
            f'<div class="card line"><h2>{s["analysis"]}</h2><div class="an" id="an"></div><h3 style="margin-top:26px">{s["strength"]}</h3><div id="curve"></div></div>'
            f'<div class="card line"><h2>{s["results"]}</h2><div class="rs" id="res"></div></div>'
            f'<div class="two"><div class="card line"><h3>{s["scorers"]}</h3><div class="ld" id="goals"></div></div>'
            f'<div class="card line"><h3>{s["assists"]}</h3><div class="ld" id="assists"></div></div></div>'
            f'<div class="card line"><h2>{s["staff"]}</h2><div class="sq" id="staff"></div></div>'
            f'<div class="card line"><h2>{s["squad"]}</h2><div class="sq" id="squad"></div></div>'
            f'<div class="card cream"><h2>{s["news"]}</h2><p class="fc-up" style="color:var(--tmuted);margin:0 0 6px">{s["news_note"]}</p><div class="nw" id="news"></div></div>'
            f'</div></main><script>{js}</script>')
    h = head(lg, x, s["title"], s["desc"], "/football/team/", {"@context": "https://schema.org", "@type": "WebPage", "name": s["title"]})
    h = h.replace("</head>", f'<meta name="robots" content="noindex,follow"><style>{CSS}</style></head>')
    return h + nav(lg, x, "football", "/football/team/") + body + foot(x, lg)


if __name__ == "__main__":
    for lg in ("ar", "en", "fr"):
        d = (ROOT if lg == "ar" else ROOT / lg) / "football" / "team"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    print("ok")
