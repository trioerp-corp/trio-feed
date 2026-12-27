"""One page per team: /football/team/?id=<365Scores id> in Arabic, English and French.
Squad, matches, technical analysis, news and chances — read from the Worker (/fc/teams, /fc/eg).
Run after make_football_page.py: python tools/make_team_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_company_pages import T, head, nav  # noqa: E402
import fc_shared as FC  # noqa: E402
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

EX = {
    "ar": dict(all="كل مبارياته حتى نهاية الموسم", up="القادمة", dn="المنتهية", every="الكل", allc="كل البطولات", cal="أضف المباريات القادمة إلى تقويم هاتفك", h="على ملعبه", a="خارج ملعبه",
               left="{n} مباراة قادمة معلنة", stage2="بعد الجولة 19 ينقسم الدوري إلى مجموعتين، وتُضاف مباريات المرحلة الثانية هنا فور إعلانها.",
               run="صعوبة مبارياته القادمة", easy="أسهل", hard="أصعب", nextm="المباراة القادمة", absent="الغائبون عن المباراة القادمة", inj="إصابة", sus="إيقاف", noabs="لا غيابات معلنة.", tvn="القناة"),
    "en": dict(all="Every match to the end of the season", up="Coming up", dn="Finished", every="All", allc="All competitions", cal="Add the coming matches to your phone’s calendar", h="Home", a="Away",
               left="{n} matches announced", stage2="After round 19 the league splits into two groups; second-stage matches are added here as soon as they are announced.",
               run="How hard the next matches are", easy="Easier", hard="Harder", nextm="Next match", absent="Missing the next match", inj="Injured", sus="Suspended", noabs="No absences announced.", tvn="Channel"),
    "fr": dict(all="Tous les matchs jusqu’à la fin de la saison", up="À venir", dn="Terminés", every="Tous", allc="Toutes les compétitions", cal="Ajouter les prochains matchs au calendrier du téléphone", h="Domicile", a="Extérieur",
               left="{n} matchs annoncés", stage2="Après la 19e journée, le championnat se divise en deux groupes ; les matchs de la deuxième phase sont ajoutés ici dès leur annonce.",
               run="Difficulté des prochains matchs", easy="Plus facile", hard="Plus difficile", nextm="Prochain match", absent="Absents du prochain match", inj="Blessé", sus="Suspendu", noabs="Aucune absence annoncée.", tvn="Chaîne"),
}

CSS = FCSS + FC.CSS + """
.fbar{display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:space-between;margin-bottom:8px}.fbar .chips{margin:0}
.runx{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px}.runx a{flex:0 0 118px;border-radius:16px;padding:12px;color:var(--tink);text-decoration:none;font-size:14px;line-height:1.45}.runx b{display:block;font-size:15px;overflow-wrap:anywhere}
.abs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:0 30px}.abs div{padding:10px 0;border-bottom:1px solid var(--tline)}.abs small{display:block;color:var(--tmuted)}
.thd{display:flex;gap:18px;align-items:center}.thd>div{min-width:0}#cal{white-space:normal;max-width:100%;height:auto;min-height:48px;padding-block:10px;line-height:1.35;text-align:center}
.th-top{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap}
.th-top .back{color:var(--tsoft);font-size:15px}.th-stats{display:flex;flex-wrap:wrap;gap:12px 28px;margin-top:14px;color:var(--tsoft);font-size:14px}.th-stats b{display:block;font-size:26px;color:#fff}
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
var L=__S__,LG="__LG__",F=__F__,C=__C__,X=FC(C,LG),$=X.$,esc=X.esc,S;
var RF={"Central Midfield":"Milieu central","Centre Back":"Défenseur central","Centre Forward":"Avant-centre","Goalkeeper":"Gardien","Left Forward":"Ailier gauche","Left Back":"Latéral gauche","Attacking Midfield":"Milieu offensif","Right Forward":"Ailier droit","Right Back":"Latéral droit","Defensive Midfield":"Milieu défensif","Coach":"Entraîneur","Assistant Coach":"Entraîneur adjoint","Secondary striker":"Second attaquant","Manager":"Manager"};
function nm(o,k){return k==="role"&&LG==="fr"?(RF[o.role]||o.role):LG==="ar"?(o[k+"_ar"]||o[k]):o[k]}
function f1(x){return (LG==="fr"?String(x).replace(".",","):x)+(LG==="fr"?" %":"%")}
function dt(s){var d=new Date(s.length>10?s+"Z":s);try{return d.toLocaleString(LG==="ar"?"ar-EG-u-nu-latn":LG,s.length>10?{weekday:"short",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"Africa/Cairo"}:{day:"numeric",month:"short"})}catch(e){return s}}
function rec(lbl,r){return '<tr><td>'+lbl+'</td><td>'+r.p+'</td><td>'+r.w+'</td><td>'+r.d+'</td><td>'+r.l+'</td><td>'+r.gf+'</td><td>'+r.ga+'</td></tr>'}
function chart(t,weeks){var c=t.table.curve||[],n=c.length;if(n<2)return"";var W=900,H=240,pl=LG==="ar"?14:50,pr=LG==="ar"?50:14,pt=12,pb=26;
 var lo=Math.min.apply(null,c.concat([0]))-0.1,hi=Math.max.apply(null,c.concat([0]))+0.1;
 var x=function(i){var r=i/(n-1);return LG==="ar"?W-pr-r*(W-pl-pr):pl+r*(W-pl-pr)},y=function(v){return pt+(hi-v)/(hi-lo)*(H-pt-pb)};
 var s='<svg class="chart" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" style="height:240px" role="img" aria-label="'+esc(L.strength)+'">';
 [lo,0,hi].forEach(function(v){var yy=y(v);s+='<line x1="'+pl+'" x2="'+(W-pr)+'" y1="'+yy+'" y2="'+yy+'" stroke="'+(v===0?"#b9c7d6":"#edf1f5")+'"/><text x="'+(LG==="ar"?W-4:4)+'" y="'+(yy-4)+'" text-anchor="'+(LG==="ar"?"end":"start")+'">'+(v>0?"+":"")+v.toFixed(1)+'</text>'});
 if(weeks&&weeks.length===n)[0,n-1].forEach(function(i,j){s+='<text x="'+x(i)+'" y="'+(H-6)+'" text-anchor="'+((j===0)===(LG!=="ar")?"start":"end")+'">'+weeks[i].slice(5)+'</text>'});
 return s+'<polyline fill="none" stroke="#04203f" stroke-width="2.5" stroke-linejoin="round" points="'+c.map(function(v,i){return x(i).toFixed(1)+","+y(v).toFixed(1)}).join(" ")+'"/></svg>'}
function rankOf(all,key,t,asc){var v=all.map(function(o){return o.table[key]}).sort(function(a,b){return asc?a-b:b-a});return v.indexOf(t.table[key])+1}
function endcell(me){return function(g){var h=g.h===me,d=h?g.hg-g.ag:g.ag-g.hg,k=d>0?"W":d<0?"L":"D";return '<em><span class="frm" style="display:inline-flex"><i class="'+k+'">'+C.f[k]+"</i></span></em>"}}
function fixtures(t){var me=t.name,gs=(S.of[me]||[]).slice().sort(function(a,b){return a.d<b.d?-1:1}),up=gs.filter(function(g){return !X.done(g)}),nx=up.filter(function(g){return !g.pp});
 $("tshirt").innerHTML=X.shirt((S.teams[me]||{}).color,"",92);
 $("fcount").textContent=L.left.replace("{n}",nx.length);$("cal").style.display=nx.length?"":"none";$("cal").onclick=function(){X.ics(nm(t,"name"),nx)};
 var st="up",c="",cs=[];gs.forEach(function(g){if(cs.indexOf(g.c)<0)cs.push(g.c)});
 $("fcomp").innerHTML='<option value="">'+esc(L.allc)+"</option>"+cs.map(function(k){return '<option value="'+k+'">'+esc(C.comps[k]||k)+"</option>"}).join("");$("fcomp").onchange=function(){c=this.value;show()};
 function show(){var r=gs.filter(function(g){return (!c||g.c===c)&&(st==="all"||(st==="up")===!X.done(g))});if(st==="dn")r.reverse();$("next").innerHTML=X.list(r,{me:me,end:endcell(me)})}
 X.chips($("fst"),[["up",L.up+" ("+up.length+")"],["dn",L.dn+" ("+(gs.length-up.length)+")"],["all",L.every]],st,function(k){st=k;show()});show();
 var q=nx.slice(0,8).map(function(g){var h=g.h===me;return{g:g,o:h?g.a:g.h,h:h,w:g.p?(h?g.p[0]:g.p[2]):null}}).filter(function(x){return x.w!=null});
 $("run").innerHTML=q.map(function(x){var d=Math.max(-1,Math.min(1,(x.w-40)/35));return '<a href="'+X.pre+"match/?id="+x.g.id+'" style="background:rgba('+(d>0?"60,194,181":"201,80,79")+","+(0.1+Math.abs(d)*0.4).toFixed(2)+')"><b>'+esc(X.nm(x.o))+"</b>"+esc(x.h?L.h:L.a)+"<br>"+esc(X.fmt(x.g.d,{day:"numeric",month:"short"}))+" · "+X.pc(x.w)+"</a>"}).join("");$("runc").style.display=q.length>1?"":"none";
 if(nx[0])X.get("m-"+nx[0].id,1).then(function(m){if(!m)return;var s=m.home.id===t.id?m.home:m.away,o=(s.lu&&s.lu.out)||[];$("absc").style.display="";
  $("abs").innerHTML='<div class="mday">'+X.day(nx[0].d)+"</div>"+X.row(nx[0],{me:me})+(m.tv&&m.tv.length?'<p class="fc-src">'+esc(L.tvn)+": "+m.tv.map(function(v){return esc(v[LG==="ar"?1:0])}).join(LG==="ar"?"، ":", ")+"</p>":"")+'<h3 style="margin:22px 0 0;font-size:18px">'+esc(L.absent)+"</h3>"+(o.length?'<div class="abs" style="margin-top:10px">'+o.map(function(p){var n=m.people[p.p]||["",""];return "<div>"+X.plink(p.p,t.id,n[LG==="ar"?1:0])+"<small>"+esc(p.k==="inj"?L.inj:L.sus)+(LG==="ar"&&/[\u0600-\u06ff]/.test(p.why)?" · "+esc(p.why):"")+"</small></div>"}).join("")+"</div>":'<p class="sk" style="padding:14px 0">'+esc(L.noabs)+"</p>")})}
function render(t,all,eg){var tb=t.table,r=t.all,p=Math.max(1,r.p),pre=(LG==="ar"?"":"/"+LG)+"/football/player/?t="+t.id+"&id=";
 document.title=nm(t,"name")+" — "+document.title;
 $("tname").textContent=nm(t,"name");
 $("tstats").innerHTML='<span><b>'+t.rank+'</b>'+L.rank+'</span><span><b>'+tb.pts+'</b>'+L.pts+'</span><span><b>'+tb.played+'</b>'+L.played+'</span><span><b><span class="frm">'+tb.form.split("").map(function(c){return '<i class="'+c+'">'+F.form_map[c]+'</i>'}).join("")+'</span></b>'+F.c_form+'</span>';
 $("chances").innerHTML='<div><b>'+f1(tb.p_first)+'</b><span>'+L.title_p+'</span></div><div><b>'+f1(tb.p_top6!=null?tb.p_top6:tb.p_top4)+'</b><span>'+L.group_p+'</span></div><div><b>'+f1(tb.p_releg)+'</b><span>'+L.rel_p+'</span></div>';
 fixtures(t);X.live(function(){});
 var att=tb.attack,def=tb.defence,mx=Math.max.apply(null,all.map(function(o){return o.table.attack})),md=Math.max.apply(null,all.map(function(o){return o.table.defence}));
 $("an").innerHTML='<div><h4>'+L.attack+'</h4><div class="big">'+att.toFixed(2)+'</div><div class="meter"><i style="width:'+Math.round(att/mx*100)+'%"></i></div><small>'+L.att_note+' · '+rankOf(all,"attack",t)+' '+L.of20+'</small></div>'+
  '<div><h4>'+L.defence+'</h4><div class="big">'+def.toFixed(2)+'</div><div class="meter"><i style="width:'+Math.round((1-def/md)*100+8)+'%"></i></div><small>'+L.def_note+' · '+rankOf(all,"defence",t,true)+' '+L.of20+'</small></div>'+
  '<div><table class="rec"><tr><th></th><th>'+F.c_p+'</th><th>'+L.w+'</th><th>'+L.d+'</th><th>'+L.l+'</th><th>'+L.gf+'</th><th>'+L.ga+'</th></tr>'+rec(L.homerec,t.home)+rec(L.awayrec,t.away)+'</table></div>'+
  '<div class="ld"><div><span>'+L.gf+' '+L.per_match+'</span><b>'+(r.gf/p).toFixed(2)+'</b></div><div><span>'+L.ga+' '+L.per_match+'</span><b>'+(r.ga/p).toFixed(2)+'</b></div><div><span>'+L.clean+'</span><b>'+t.clean+' '+L.of+' '+r.p+'</b></div><div><span>'+L.scored+'</span><b>'+t.scored_in+' '+L.of+' '+r.p+'</b></div></div>';
 $("curve").innerHTML=chart(t,eg&&eg.weeks);
 function lead(list){return list.length?list.map(function(x){return '<div><a href="'+pre+x.id+'" style="color:inherit">'+esc(nm(x,"name"))+'</a><b>'+x.value+'</b></div>'}).join(""):'<p class="sk">'+L.none+'</p>'}
 $("goals").innerHTML=lead(t.goals);$("assists").innerHTML=lead(t.assists);
 var staff=t.squad.filter(function(a){return a.pos===0});
 $("staff").innerHTML=staff.length?staff.map(function(a){return '<div><span class="n">·</span><a href="'+pre+a.id+'" style="color:inherit">'+esc(nm(a,"name"))+'</a><span class="r">'+esc(nm(a,"role")||"")+(a.age?' · '+a.age:'')+'</span></div>'}).join(""):'<p class="sk">'+L.none+'</p>';
 var sq="";[1,2,3,4].forEach(function(p){var ps=t.squad.filter(function(a){return a.pos===p}).sort(function(a,b){return (a.num>0?a.num:99)-(b.num>0?b.num:99)});if(!ps.length)return;
  sq+='<h4>'+L.pos[p]+'</h4>'+ps.map(function(a){return '<div><span class="n">'+(a.num>0?a.num:"")+'</span><a href="'+pre+a.id+'" style="color:inherit">'+esc(nm(a,"name"))+'</a><span class="r">'+esc(nm(a,"role")||"")+(a.age?' · '+a.age:'')+'</span></div>'}).join("")});
 $("squad").innerHTML=sq||'<p class="sk">'+L.none+'</p>';
 $("news").innerHTML=t.news.length?t.news.map(function(n){return '<a href="'+esc(n.url)+'" target="_blank" rel="noopener nofollow">'+esc(n.title)+'<small>'+esc(n.source||"")+' · '+dt(n.date)+'</small></a>'}).join(""):'<p class="sk">'+L.none+'</p>'}
function go(){var id=new URLSearchParams(location.search).get("id")||"";
 Promise.all([X.get("teams"),X.get("eg",1),X.season()]).then(function(x){S=x[2];
  var all=Object.keys(x[0].teams).map(function(k){return x[0].teams[k]}),t=x[0].teams[id];
  if(!t){$("tname").textContent=L.notfound;return}render(t,all,x[1])}).catch(function(e){$("tname").textContent=F.fail;if(window.console)console.error(e)})}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();
})();
"""


def page(lg):
    x, s, f = T[lg], {**S[lg], **EX[lg]}, FS[lg]
    pre = "" if lg == "ar" else "/" + lg
    js = JS.replace("__S__", json.dumps(s, ensure_ascii=False)).replace("__LG__", lg).replace("__F__", json.dumps(f, ensure_ascii=False)).replace("__C__", json.dumps(FC.C[lg], ensure_ascii=False))
    body = (f'<section class="hero solo"><div class="tin"><div class="copy"><a class="back" href="{pre}/football/" style="color:var(--tsoft)">{"→" if lg == "ar" else "←"} {s["back"]}</a>'
            f'<div class="thd" style="margin-top:14px"><div id="tshirt"></div><div><h1 id="tname" style="margin:0">{f["load"]}</h1><div class="th-stats" id="tstats"></div></div></div></div></div></section>'
            f'<main class="sec"><div class="tin">'
            f'<div class="card cream" id="absc" style="display:none"><h2>{s["nextm"]}</h2><div id="abs"></div></div>'
            f'<div class="card line" id="fixtures"><h2>{s["all"]}</h2><div class="fbar"><div class="chips" id="fst"></div><select class="fselect" id="fcomp" aria-label="{s["allc"]}"></select></div>'
            f'<p class="fc-src"><span id="fcount"></span>. {s["stage2"]}</p><p style="margin:14px 0"><button type="button" class="tb outline" id="cal">{s["cal"]}</button></p><div id="next"><p class="sk">{f["load"]}</p></div></div>'
            f'<div class="card line" id="runc"><h2>{s["run"]}</h2><div class="runx" id="run"></div></div>'
            f'<div class="card line"><h2>{s["chances"]}</h2><div class="ch3" id="chances"></div></div>'
            f'<div class="card line"><h2>{s["analysis"]}</h2><div class="an" id="an"></div><h3 style="margin-top:26px">{s["strength"]}</h3><div id="curve"></div></div>'
            f'<div class="two"><div class="card line"><h3>{s["scorers"]}</h3><div class="ld" id="goals"></div></div>'
            f'<div class="card line"><h3>{s["assists"]}</h3><div class="ld" id="assists"></div></div></div>'
            f'<div class="card line"><h2>{s["staff"]}</h2><div class="sq" id="staff"></div></div>'
            f'<div class="card line"><h2>{s["squad"]}</h2><div class="sq" id="squad"></div></div>'
            f'<div class="card cream"><h2>{s["news"]}</h2><p class="fc-up" style="color:var(--tmuted);margin:0 0 6px">{s["news_note"]}</p><div class="nw" id="news"></div></div>'
            f'<p class="fc-src">{FC.C[lg]["src"]}</p></div></main>{FC.tag()}<script>{js}</script>')
    h = head(lg, x, s["title"], s["desc"], "/football/team/", {"@context": "https://schema.org", "@type": "WebPage", "name": s["title"]})
    h = h.replace("</head>", f'<meta name="robots" content="noindex,follow"><style>{CSS}</style></head>')
    return h + nav(lg, x, "football", "/football/team/") + body + foot(x, lg)


if __name__ == "__main__":
    for lg in ("ar", "en", "fr"):
        d = (ROOT if lg == "ar" else ROOT / lg) / "football" / "team"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    print("ok")
