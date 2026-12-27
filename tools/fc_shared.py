"""What the football pages share: texts, styles and site/assets/football.js (data, names, dates, match rows, calendar file, shirts).
Pages: make_football_page.py, make_team_page.py, make_player_page.py, make_match_page.py, make_compare_page.py."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_seo_pages import ROOT  # noqa: E402

V = "4"  # raise it when football.js or its styles change

C = {
    "ar": dict(comps={"eg.1": "الدوري", "eg.cup": "كأس مصر", "eg.lcup": "كأس الرابطة", "eg.super": "كأس السوبر", "caf.cl": "أبطال أفريقيا", "caf.cc": "الكونفدرالية"},
               round="الجولة", stages={"Round of 32": "دور الـ32", "Round of 16": "دور الـ16", "Quarter Finals": "ربع النهائي", "Semi Finals": "نصف النهائي", "Final": "النهائي",
                                       "Qualification": "التمهيدي", "Qualifications": "التمهيدي", "Group Stage": "المجموعات", "Group": "المجموعة"},
               grp={"A": "أ", "B": "ب", "C": "ج", "D": "د"}, pp="مؤجلة", odds="نسب الفوز والتعادل", f={"W": "ف", "D": "ت", "L": "خ"},
               home="فوز المضيف", draw="تعادل", away="فوز الضيف", likely="النتيجة الأقرب", none="لا توجد مباريات هنا الآن.", load="جاري التحميل…", fail="تعذّر تحميل البيانات الآن. حاول بعد قليل.",
               today="اليوم", tomorrow="غدًا", details="تفاصيل المباراة", src="البيانات من 365Scores، والتوقعات من نموذج Trio. أثناء المباريات تتحدث النتيجة والتوقع كل دقيقة تقريبًا.", ht="الاستراحة", pens="ركلات الترجيح", live="مباشر"),
    "en": dict(comps={"eg.1": "League", "eg.cup": "Egypt Cup", "eg.lcup": "League Cup", "eg.super": "Super Cup", "caf.cl": "CAF Champions League", "caf.cc": "CAF Confederation Cup"},
               round="Round", stages={"Quarter Finals": "Quarter-finals", "Semi Finals": "Semi-finals", "Qualification": "Qualifying", "Qualifications": "Qualifying", "Group Stage": "Groups"}, grp={},
               pp="Postponed", odds="Win and draw chances", f={"W": "W", "D": "D", "L": "L"},
               home="Home win", draw="Draw", away="Away win", likely="Most likely", none="No matches here right now.", load="Loading…", fail="The data could not be loaded right now. Try again shortly.",
               today="Today", tomorrow="Tomorrow", details="Match details", src="Data from 365Scores, forecasts from Trio’s model. During matches the score and the forecast update about once a minute.", ht="Half-time", pens="Penalties", live="Live"),
    "fr": dict(comps={"eg.1": "Championnat", "eg.cup": "Coupe d’Égypte", "eg.lcup": "Coupe de la Ligue", "eg.super": "Supercoupe", "caf.cl": "Ligue des champions CAF", "caf.cc": "Coupe de la Confédération"},
               round="Journée", stages={"Round of 32": "16es de finale", "Round of 16": "8es de finale", "Quarter Finals": "Quarts de finale", "Semi Finals": "Demi-finales", "Final": "Finale",
                                        "Qualification": "Qualifications", "Group Stage": "Groupes", "Group": "Groupe"}, grp={},
               pp="Reporté", odds="Chances de victoire et de nul", f={"W": "V", "D": "N", "L": "D"},
               home="Victoire domicile", draw="Nul", away="Victoire extérieur", likely="Score le plus probable", none="Aucun match ici pour le moment.", load="Chargement…", fail="Impossible de charger les données. Réessayez bientôt.",
               today="Aujourd’hui", tomorrow="Demain", details="Détails du match", src="Données 365Scores, prévisions du modèle Trio. Pendant les matchs, le score et la prévision s’actualisent environ chaque minute.", ht="Mi-temps", pens="Tirs au but", live="En direct"),
}

CSS = """
.lvd{display:inline-flex;align-items:center;gap:6px;color:#c0392b;font-weight:700;font-variant-numeric:tabular-nums}.lvd:before{content:"";width:8px;height:8px;border-radius:50%;background:currentColor;animation:lvp 1.6s infinite}@keyframes lvp{50%{opacity:.25}}@media(prefers-reduced-motion:reduce){.lvd:before{animation:none}}.mr.lv .c{color:#c0392b}
.mday{font-size:14px;font-weight:600;color:var(--tmuted);margin:22px 0 2px}.mday:first-child{margin-top:4px}
.mr{display:grid;grid-template-columns:minmax(0,1fr) 128px minmax(0,1fr) 150px;gap:12px;align-items:center;padding:13px 0;border-bottom:1px solid var(--tline);color:var(--tink);text-decoration:none;font-size:16px}
.mr:hover .t{color:var(--tbrand)}.mr .t{font-weight:500;overflow-wrap:anywhere}.mr .t:first-child{text-align:end}.mr .me{font-weight:700}
.mr .c{text-align:center;font-weight:700;font-variant-numeric:tabular-nums;font-size:18px;white-space:nowrap}.mr .c small{display:block;white-space:normal;line-height:1.3;font-size:12px;font-weight:400;color:var(--tmuted)}.mr .c.k{font-size:16px;font-weight:600;color:var(--tbrand)}
.mr .o{font-size:12.5px;color:var(--tmuted)}.mr .o .bar{height:7px;margin:0 0 5px}.mr .o span{display:flex;justify-content:space-between;font-variant-numeric:tabular-nums}
.mr .o em{font-style:normal;display:block;text-align:end}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 18px}.chips button,.chips a{border:0;background:#fff;box-shadow:inset 0 0 0 1px var(--tline);color:var(--tink);border-radius:999px;padding:10px 17px;font:500 15px/1.3 inherit;font-family:inherit;cursor:pointer;text-decoration:none}
.chips .on{background:var(--tnavy);color:#fff;box-shadow:none}.chips button:focus-visible,.mr:focus-visible{outline:3px solid var(--tteal);outline-offset:2px}
.pager{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:6px}.pager b{font-size:19px}.pager button{border:0;background:var(--tband);color:var(--tink);min-width:46px;height:46px;border-radius:50%;font-size:20px;cursor:pointer}.pager button:disabled{opacity:.35;cursor:default}
.gt{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:18px;margin-bottom:20px}.gt h4{margin:0 0 4px;font-size:16px}
.mini{width:100%;border-collapse:collapse;font-size:15px}.mini th{font-weight:500;font-size:13px;color:var(--tmuted);padding:7px 4px;text-align:center}.mini td{padding:9px 4px;border-top:1px solid var(--tline);text-align:center;font-variant-numeric:tabular-nums}.mini th:first-child,.mini td:first-child{text-align:start}.mini a{color:inherit}
.shirt{display:block}.fc-src{font-size:14px;color:var(--tmuted);margin:4px 0 0}
.frm i{text-align:center}.v2 .fc-src,.fc-src{font-size:14.5px;line-height:1.7}
.fselect{font:inherit;font-size:16px;padding:11px 14px;border-radius:14px;border:1px solid var(--tline);background:#fff;color:var(--tink);max-width:100%}
@media(max-width:760px){.mr{grid-template-columns:minmax(0,1fr) 88px minmax(0,1fr);gap:8px;font-size:15px}.mr .o{grid-column:1/-1;display:grid;grid-template-columns:1fr auto;gap:10px;align-items:center}.mr .o .bar{margin:0}.mr .o span{gap:10px}.mr .o.x{display:none}}
"""

JS = r"""/* Trio football pages: shared data and drawing. Written by tools/fc_shared.py */
window.FC=function(C,LG){
var ar=LG==="ar",pre=(ar?"":"/"+LG)+"/football/",S=null;
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function base(){return window.TrioAcct&&window.TrioAcct.api?window.TrioAcct.api():Promise.resolve("https://trio.trioerp-corp.workers.dev")}
function get(k,opt){return base().then(function(b){return fetch(b+"/fc/"+k)}).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).catch(function(e){if(opt)return null;throw e})}
function season(){return S?Promise.resolve(S):get("season").then(function(s){S=s;s.byId={};s.of={};s.games.forEach(function(g){s.byId[g.id]=g;[g.h,g.a].forEach(function(t){(s.of[t]=s.of[t]||[]).push(g)})});return s})}
function nm(t){var o=S&&S.teams[t];return ar&&o?o.ar:t}
function tid(t){var o=S&&S.teams[t];return o&&o.id}
function D(s){return new Date(s.length>10?s+(s.length===16?":00Z":"Z"):s+"T12:00:00Z")}
function fmt(s,o){o.timeZone="Africa/Cairo";try{return D(s).toLocaleString(ar?"ar-EG-u-nu-latn":LG==="fr"?"fr-FR":"en-GB",o)}catch(e){return s}}
function day(s){var k=function(d){return d.toLocaleDateString("en-CA",{timeZone:"Africa/Cairo"})},t=k(D(s));
 if(t===k(new Date()))return C.today;if(t===k(new Date(Date.now()+864e5)))return C.tomorrow;return fmt(s,{weekday:"long",day:"numeric",month:"long",year:"numeric"})}
function key(s){return D(s).toLocaleDateString("en-CA",{timeZone:"Africa/Cairo"})}
function time(s){return fmt(s,{hour:"2-digit",minute:"2-digit"})}
function pc(x){return ar?x+"%":LG==="fr"?x+" %":x+"%"}
function stage(g){var s=g.s||"",m=/^Group ([A-Z])$/.exec(s),a=[];
 if(m)a.push((C.stages.Group||"Group")+" "+(C.grp[m[1]]||m[1]));else if(s)a.push(C.stages[s]||s);if(g.r&&(g.c==="eg.1"||m||/^caf/.test(g.c)))a.push(C.round+" "+g.r);return a.join(" · ")}
function bar(p){return '<div class="bar" role="img" aria-label="'+esc(C.odds)+": "+p.join(" / ")+'"><i class="h" style="flex:'+p[0]+'"></i><i class="d" style="flex:'+p[1]+'"></i><i class="a" style="flex:'+p[2]+'"></i></div>'}
function done(g){return g.hg!=null}
/* ---- live: the match as it stands now, and the forecast from this minute on.
   Share of a match's goals still to come at each minute, red cards (the side with ten scores less, the other more) and the side
   behind pushing: checked on 120 league matches of this season (log-loss 1.02 before kick-off, 0.78 over minutes 15 to 85). */
function rem(t){var P=[[0,1],[45,.58],[75,.26],[90,.03]];if(t>=90)return .03;for(var i=1;i<4;i++)if(t<=P[i][0])return P[i-1][1]+(P[i][1]-P[i-1][1])*(t-P[i-1][0])/(P[i][0]-P[i-1][0])}
function pois(l){var a=[Math.exp(-l)],k;for(k=1;k<9;k++)a[k]=a[k-1]*l/k;return a}
function wdl(l,m,d){var a=pois(l),b=pois(m),r=[0,0,0],i,j,t=0;for(i=0;i<9;i++)for(j=0;j<9;j++){var q=a[i]*b[j],x=i-j+d;r[x>0?0:x?2:1]+=q;t+=q}return [r[0]/t,r[1]/t,r[2]/t]}
function rates(g){if(g._l)return g._l;if(g.xg)return g._l=g.xg;var p=g.p,s=p[0]+p[1]+p[2],b=null,i,j;for(i=2;i<34;i++)for(j=2;j<34;j++){var q=wdl(i/10,j/10,0),e=.05*Math.pow((i+j)/10-2.25,2);for(var k=0;k<3;k++)e+=Math.pow(q[k]-p[k]/s,2);if(!b||e<b[0])b=[e,i/10,j/10]}return g._l=[b[1],b[2]]}
/* s: score, r: red cards, t: minutes played; et: extra time */
function odds(g,s,r,t,et){if(!g.p)return null;var l=rates(g),R=et?Math.max(.02,(120-Math.min(t,120))/90):rem(t),d=s[0]-s[1],u=[0,1].map(function(i){return l[i]*R*Math.pow(.67,r[i])*Math.pow(1.25,r[1-i])*((i?-d:d)>0?.95:d?1.12:1)}),
 q=wdl(u[0],u[1],d),z=wdl(l[0],l[1],0),n=g.p[0]+g.p[1]+g.p[2],t2=0,w=et?0:R;q=q.map(function(x,i){x*=Math.pow(g.p[i]/n/z[i],w);t2+=x;return x}).map(function(x){return x/t2});
 var a=pois(u[0]),b=pois(u[1]),best=[0,0],i,j;for(i=0;i<9;i++)for(j=0;j<9;j++)if(a[i]*b[j]>a[best[0]]*b[best[1]])best=[i,j];return{p:q,more:1-Math.exp(-u[0]-u[1]),sc:[s[0]+best[0],s[1]+best[1]]}}
function whole(q){var a=q.map(function(x){return Math.round(x*100)}),i=q.indexOf(Math.max.apply(null,q));a[i]+=100-a[0]-a[1]-a[2];return a}
function clock(v){return v.ph==="ht"?45:v.ph==="1"?Math.min(v.t,45):v.t}
function set(g,v){if(v.ph==="end"){if(g.hg==null){g.hg=v.s[0];g.ag=v.s[1]}g.lv=null;return}var o=v.ph==="pen"||v.ph==="x"?null:odds(g,v.s,v.r,clock(v),v.ph==="et");g.lv={ph:v.ph,t:v.t,d:v.d,s:v.s,r:v.r,o:o,p:o&&whole(o.p)}}
function lab(v){return v.ph==="ht"?C.ht:v.ph==="pen"?C.pens:v.ph==="x"?C.live:(v.d||v.t)+"′"}
function due(one){var n=Date.now();return (one?[S.byId[one]]:S.games).some(function(g){var k=+D(g.d);return !done(g)&&!g.pp&&g.d.length>10&&k<n+3e5&&k>n-126e5})}
/* one light request a minute (two on the match page), only while a match is on and the page is being looked at */
function live(on,one){var busy=0,last=0;function go(){if(busy||document.hidden||!due(one)&&last)return;if(Date.now()-last<(one?25e3:55e3))return;busy=1;last=Date.now();get("live"+(one?"-"+one:""),1).then(function(x){busy=0;if(!x)return;var ch=0;
  (one?[x]:x.games).forEach(function(v){var g=S.byId[v.id];if(!g||done(g)&&!g.lv)return;var b=JSON.stringify([g.lv,g.hg]);set(g,v);if(one||JSON.stringify([g.lv,g.hg])!==b){ch=1;paint(g)}});if(ch)on(one?x:null)})}
 if(due(one)||(one?[S.byId[one]]:S.games).some(function(g){var k=+D(g.d);return !done(g)&&!g.pp&&k<Date.now()&&k>Date.now()-1728e5}))go();else last=1;setInterval(go,15e3);document.addEventListener("visibilitychange",go)}
function paint(g){[].forEach.call(document.querySelectorAll('.mr[data-g="'+g.id+'"]'),function(e){var o=OPT[e.dataset.o]||{},t=document.createElement("div");t.innerHTML=row(g,o);e.replaceWith(t.firstChild)})}
var OPT=[];
function row(g,o){o=o||{};var n=OPT.indexOf(o);if(n<0)n=OPT.push(o)-1;var me=o.me,v=g.lv,c=v?v.s[0]+" - "+v.s[1]:done(g)?g.hg+" - "+g.ag:g.pp?C.pp:time(g.d),sub=[];
 if(!o.nocomp)sub.push(C.comps[g.c]||g.c);var st=stage(g);if(st)sub.push(st);
 return '<a class="mr'+(v?" lv":"")+'" data-g="'+g.id+'" data-o="'+n+'" href="'+pre+"match/?id="+g.id+'"><span class="t'+(g.h===me?" me":"")+'">'+esc(nm(g.h))+'</span><span class="c'+(done(g)||v?"":" k")+'">'+c+"<small>"+(v?'<b class="lvd">'+esc(lab(v))+"</b>":esc(sub[0]||""))+'</small></span><span class="t'+(g.a===me?" me":"")+'">'+esc(nm(g.a))+"</span>"+
 (done(g)?'<span class="o'+(o.end?"":" x")+'">'+(o.end?o.end(g):esc(sub.slice(1).join(" · ")))+"</span>":v&&!v.p?'<span class="o x"></span>':g.p?'<span class="o">'+bar(v?v.p:g.p)+"<span><b>"+pc((v||g).p[0])+"</b><b>"+pc((v||g).p[1])+"</b><b>"+pc((v||g).p[2])+"</b></span></span>":'<span class="o x"></span>')+"</a>"}
function list(gs,o){var h="",k="";gs.forEach(function(g){var d=g.pp?"pp":key(g.d);if(d!==k){k=d;h+='<div class="mday">'+(g.pp?C.pp:day(g.d))+"</div>"}h+=row(g,o)});return h||'<p class="sk">'+C.none+"</p>"}
function form(t,n,f){return (S.of[t]||[]).filter(function(g){return done(g)&&(!f||f(g))}).slice(-n).map(function(g){var a=g.h===t?g.hg-g.ag:g.ag-g.hg;return a>0?"W":a<0?"L":"D"})}
function dots(a){return '<span class="frm">'+a.map(function(c){return '<i class="'+c+'">'+C.f[c]+"</i>"}).join("")+"</span>"}
/* "4(2Pk)" is four goals, two of them penalties: the total is enough */
function val(v){return String(v==null?"":v).replace(/\s*\(\d+\s*Pk\)/i,"")}
function tlink(t){var i=tid(t);return i?'<a href="'+pre+"team/?id="+i+'">'+esc(nm(t))+"</a>":esc(nm(t))}
function plink(id,team,name){return id>0&&team?'<a href="'+pre+"player/?t="+team+"&id="+id+'" style="color:inherit">'+esc(name)+"</a>":esc(name)}
function lum(h){var n=parseInt(h.slice(1),16);return (0.299*(n>>16)+0.587*(n>>8&255)+0.114*(n&255))/255}
function hex(c){return /^#[0-9a-f]{6}$/i.test(c||"")?c:"#17698f"}
/* a plain shirt in the club's colour: ours to use, no badge and no photograph */
function shirt(color,num,size){color=hex(color);var ink=lum(color)>.62?"#04203f":"#fff";
 return '<svg class="shirt" width="'+size+'" height="'+size+'" viewBox="0 0 100 100" aria-hidden="true"><path d="M32 12 L10 26 L18 46 L28 41 V90 H72 V41 L82 46 L90 26 L68 12 C64 22 36 22 32 12Z" fill="'+color+'" stroke="'+(lum(color)>.85?"#b9c7d6":"rgba(255,255,255,.35)")+'" stroke-width="2" stroke-linejoin="round"/><text x="50" y="67" text-anchor="middle" font-size="32" font-weight="700" fill="'+ink+'" style="font-family:inherit">'+esc(num==null?"":num)+"</text></svg>"}
function table(gs,only){var r={};Object.keys(S.teams).forEach(function(t){if(S.teams[t].id)r[t]={t:t,p:0,w:0,d:0,l:0,gf:0,ga:0,pts:0}});
 gs.forEach(function(g){[[g.h,g.hg,g.ag,"h"],[g.a,g.ag,g.hg,"a"]].forEach(function(x){var o=r[x[0]];if(!o||(only&&only!==x[3]))return;o.p++;o.gf+=x[1];o.ga+=x[2];if(x[1]>x[2]){o.w++;o.pts+=3}else if(x[1]===x[2]){o.d++;o.pts++}else o.l++})});
 return Object.keys(r).map(function(t){return r[t]}).sort(function(a,b){return b.pts-a.pts||(b.gf-b.ga)-(a.gf-a.ga)||b.gf-a.gf||a.t.localeCompare(b.t)})}
function ics(name,gs){var z=function(d){return d.toISOString().replace(/[-:]/g,"").slice(0,15)+"Z"},q=function(s){return String(s).replace(/([\\;,])/g,"\\$1")},l=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Trio//Football//AR","CALSCALE:GREGORIAN","X-WR-CALNAME:"+q(name)];
 gs.forEach(function(g){var d=D(g.d);l.push("BEGIN:VEVENT","UID:match-"+g.id+"@triocorp.net","DTSTAMP:"+z(new Date()),"DTSTART:"+z(d),"DTEND:"+z(new Date(+d+72e5)),"SUMMARY:"+q(nm(g.h)+" × "+nm(g.a)),"DESCRIPTION:"+q((C.comps[g.c]||"")+(stage(g)?" - "+stage(g):"")),"URL:https://triocorp.net"+pre+"match/?id="+g.id,"END:VEVENT")});
 l.push("END:VCALENDAR");var a=document.createElement("a");a.href=URL.createObjectURL(new Blob([l.join("\r\n")],{type:"text/calendar;charset=utf-8"}));a.download="trio-matches.ics";document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},5000)}
function chips(el,items,cur,on){el.innerHTML=items.map(function(i){return '<button type="button" data-k="'+esc(i[0])+'" aria-pressed="'+(i[0]===cur)+'" class="'+(i[0]===cur?"on":"")+'">'+esc(i[1])+"</button>"}).join("");
 [].forEach.call(el.children,function(b){b.onclick=function(){[].forEach.call(el.children,function(x){var y=x===b;x.classList.toggle("on",y);x.setAttribute("aria-pressed",y)});on(b.dataset.k)}})}
function fav(v){try{if(v===undefined)return localStorage.getItem("fc-club");if(v)localStorage.setItem("fc-club",v);else localStorage.removeItem("fc-club")}catch(e){}return v||null}
function $(i){return document.getElementById(i)}
function ready(f){if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",f);else f()}
return{live:live,odds:odds,whole:whole,clock:clock,lab:lab,esc:esc,val:val,get:get,season:season,nm:nm,tid:tid,D:D,fmt:fmt,day:day,key:key,time:time,pc:pc,stage:stage,bar:bar,done:done,row:row,list:list,form:form,dots:dots,tlink:tlink,plink:plink,shirt:shirt,hex:hex,lum:lum,table:table,ics:ics,chips:chips,fav:fav,$:$,ready:ready,pre:pre,ar:ar}};
"""


def tag():
    return f'<script src="/assets/football.js?v={V}"></script>'


def write():
    (ROOT / "assets" / "football.js").write_text(JS, encoding="utf-8")


if __name__ == "__main__":
    write()
    print("ok")
