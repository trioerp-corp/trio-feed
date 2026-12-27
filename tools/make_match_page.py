"""One page per match: /football/match/?id=<id> in Arabic, English and French.
Before: odds, expected line-ups, absentees, channel, earlier meetings. After: events, line-ups with ratings, numbers and shots.
Read from the Worker (/fc/season, /fc/m-<id>). Run after make_team_page.py: python tools/make_match_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fc_shared as FC  # noqa: E402
from make_company_pages import T, head, nav  # noqa: E402
from make_football_page import CSS as FCSS  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402
from trio_ui import foot  # noqa: E402

S = {
    "ar": dict(title="تفاصيل المباراة | Trio", desc="التوقعات والتشكيل والأحداث والإحصاءات والمواجهات السابقة لكل مباراة.", back="كل المباريات", notfound="لم نجد هذه المباراة.",
               pred="توقعات المباراة", predw="ما توقعناه قبل المباراة", o25="3 أهداف أو أكثر", bt="الفريقان يسجلان", xg="الأهداف المتوقعة", events="أحداث المباراة", lineup="التشكيل", prob="التشكيل المتوقع، وقد يتغير حتى إعلانه رسميًا.",
               subs="البدلاء", out="الغائبون", coach="المدرب", inj="إصابة", sus="إيقاف", stats="أرقام المباراة", shots="خريطة التسديدات", shots_n="حجم الدائرة يعني خطورة الفرصة، والممتلئة هدف.", h2h="المواجهات السابقة", hw="فوز {t}", dr="تعادل",
               form="آخر 5 مباريات", venue="الملعب", ref="الحكم", tv="القناة", ht="الشوط الأول", soon="يظهر التشكيل والقناة والغيابات قبل المباراة بنحو 10 أيام.", og="هدف ذاتي", pen="ركلة جزاء", inn="دخل", outn="خرج",
               now="التوقع الآن", pre="قبل المباراة", more="هدف آخر على الأقل", end="النتيجة النهائية الأقرب", tl="كيف تغيّر التوقع مع أحداث المباراة", tl_n="كل خط رأسي هدف، والمتقطع بطاقة حمراء. يعتمد التوقع على النتيجة والوقت المتبقي والبطاقات الحمراء وقوة الفريقين.", st={10: "الاستحواذ", 76: "الأهداف المتوقعة", 3: "التسديدات", 4: "على المرمى", 5: "خارج المرمى", 24: "فرص خطيرة", 36: "فرص خطيرة ضائعة", 146: "تسديدات من داخل المنطقة", 8: "ركنيات", 9: "تسلل", 12: "أخطاء", 21: "تمريرات", 19: "تمريرات صحيحة",
                   80: "تمريرات في الثلث الأخير", 52: "عرضيات صحيحة", 54: "مراوغات ناجحة", 150: "ثنائيات ناجحة", 51: "تدخلات ناجحة", 41: "اعتراضات", 23: "تصديات الحارس", 1: "إنذارات", 2: "طرد"}),
    "en": dict(title="Match details | Trio", desc="Forecast, line-ups, events, stats and earlier meetings for every match.", back="All matches", notfound="We couldn’t find this match.",
               pred="Match forecast", predw="What we forecast before the match", o25="3 goals or more", bt="Both teams score", xg="Expected goals", events="Match events", lineup="Line-ups", prob="Expected line-ups; they may change until the official announcement.",
               subs="Substitutes", out="Missing", coach="Coach", inj="Injured", sus="Suspended", stats="Match stats", shots="Shot map", shots_n="A bigger circle is a better chance; a filled one is a goal.", h2h="Earlier meetings", hw="{t} won", dr="Draws",
               form="Last 5 matches", venue="Stadium", ref="Referee", tv="Channel", ht="Half-time", soon="Line-ups, channel and absences appear about 10 days before the match.", og="own goal", pen="penalty", inn="On", outn="Off",
               now="Forecast right now", pre="Before the match", more="At least one more goal", end="Most likely final score", tl="How the forecast moved with the match", tl_n="Each vertical line is a goal, a dashed one a red card. The forecast uses the score, the time left, red cards and the strength of both sides.", st={10: "Possession", 76: "Expected goals", 3: "Shots", 4: "On target", 5: "Off target", 24: "Big chances", 36: "Big chances missed", 146: "Shots inside the box", 8: "Corners", 9: "Offsides", 12: "Fouls", 21: "Passes", 19: "Accurate passes",
                   80: "Passes into final third", 52: "Accurate crosses", 54: "Successful dribbles", 150: "Duels won", 51: "Tackles won", 41: "Interceptions", 23: "Saves", 1: "Yellow cards", 2: "Red cards"}),
    "fr": dict(title="Détails du match | Trio", desc="Pronostic, compositions, événements, statistiques et confrontations de chaque match.", back="Tous les matchs", notfound="Match introuvable.",
               pred="Pronostic du match", predw="Notre pronostic d’avant-match", o25="3 buts ou plus", bt="Les deux équipes marquent", xg="Buts attendus", events="Événements", lineup="Compositions", prob="Compositions probables, susceptibles de changer jusqu’à l’annonce officielle.",
               subs="Remplaçants", out="Absents", coach="Entraîneur", inj="Blessé", sus="Suspendu", stats="Statistiques", shots="Carte des tirs", shots_n="Plus le cercle est grand, plus l’occasion est nette ; plein, c’est un but.", h2h="Confrontations", hw="Victoires {t}", dr="Nuls",
               form="5 derniers matchs", venue="Stade", ref="Arbitre", tv="Chaîne", ht="Mi-temps", soon="Compositions, chaîne et absences apparaissent environ 10 jours avant le match.", og="contre son camp", pen="penalty", inn="Entrée", outn="Sortie",
               now="Prévision en ce moment", pre="Avant le match", more="Au moins un autre but", end="Score final le plus probable", tl="L’évolution de la prévision pendant le match", tl_n="Chaque trait vertical est un but, un trait pointillé un carton rouge. La prévision tient compte du score, du temps restant, des cartons rouges et de la force des équipes.", st={10: "Possession", 76: "Buts attendus", 3: "Tirs", 4: "Cadrés", 5: "Non cadrés", 24: "Grosses occasions", 36: "Grosses occasions manquées", 146: "Tirs dans la surface", 8: "Corners", 9: "Hors-jeu", 12: "Fautes", 21: "Passes", 19: "Passes réussies",
                   80: "Passes dans le dernier tiers", 52: "Centres réussis", 54: "Dribbles réussis", 150: "Duels gagnés", 51: "Tacles gagnés", 41: "Interceptions", 23: "Arrêts", 1: "Cartons jaunes", 2: "Cartons rouges"}),
}

CSS = FCSS + FC.CSS + """
.sb>div{min-width:0}.sb{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:22px;align-items:center;margin-top:18px}.sb>div{display:grid;justify-items:center;gap:8px;text-align:center}.v2 .hero .sb h1{font-size:clamp(19px,3.2vw,36px)!important;margin:0;line-height:1.35}.sb a{color:#fff;text-decoration:none}
.sb .sc{font-size:clamp(38px,7vw,72px);font-weight:700;color:#fff;font-variant-numeric:tabular-nums;white-space:nowrap;line-height:1.1}.sb .sc.k{font-size:clamp(26px,4.4vw,44px)}.sb small{color:var(--tsoft);font-size:15px;display:block}
.minfo{display:flex;gap:10px 30px;flex-wrap:wrap;justify-content:center;margin-top:24px;color:var(--tsoft);font-size:15px}.minfo b{color:#fff;font-weight:500}
.pbig .bar{height:16px}.pbig .pcts b{font-size:30px}.pbig .pcts{font-size:15px}.pk{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:12px;margin-top:22px}.pk div{background:var(--tband);border-radius:18px;padding:14px 16px;font-size:14px;color:var(--tmuted)}.pk b{display:block;font-size:22px;color:var(--tink)}
.lvd.big{font-size:18px;color:#ff9d92!important}.ftl svg{display:block;width:100%;height:210px;border-radius:18px}.ftl .tx{display:flex;justify-content:space-between;font-size:13px;color:var(--tmuted);margin-top:6px}.ftl .h,.flg .h{fill:var(--tnavy);background:var(--tnavy)}.ftl .d,.flg .d{fill:#b9c7d6;background:#b9c7d6}.ftl .a,.flg .a{fill:var(--tteal);background:var(--tteal)}.flg{display:flex;gap:8px 22px;flex-wrap:wrap;margin:14px 0 10px;font-size:15px}.flg i{display:inline-block;width:14px;height:14px;border-radius:4px;margin-inline-end:7px;vertical-align:-2px}
.evs{max-width:760px;margin:auto}.ev{display:grid;grid-template-columns:minmax(0,1fr) 64px minmax(0,1fr);gap:12px;align-items:center;padding:9px 0;font-size:16px}.ev>span:first-child{text-align:end}.ev .m{text-align:center;font-weight:600;color:var(--tmuted);background:var(--tband);border-radius:999px;padding:5px 0;font-size:14px;font-variant-numeric:tabular-nums}
.ev small{display:block;color:var(--tmuted)}.ei{display:inline-block;width:12px;height:16px;border-radius:3px;vertical-align:-2px;margin-inline:0 7px}.ei.y{background:#f2c230}.ei.r{background:#c9504f}.ei.g,.ei.p,.ei.og{width:16px;border-radius:50%;background:#1f8a5b}.ei.og{background:#c9504f}.ei.s{width:0;height:0;border-radius:0;background:none;border-inline:7px solid transparent;border-bottom:11px solid #17698f}.ei.e-w{background:#93a4b8;height:4px;vertical-align:3px;width:16px}
.pitch{position:relative;background:#1f7a55;border-radius:22px;aspect-ratio:10/13;overflow:hidden;max-width:560px;margin:0 auto;width:100%}.pitch>svg{position:absolute;inset:0;width:100%;height:100%}
.fpl{position:absolute;transform:translate(-50%,-50%);display:grid;justify-items:center;width:19%;text-decoration:none;color:#fff!important;font-size:12.5px;line-height:1.25;text-align:center;font-weight:500}.fpl span{text-shadow:0 1px 3px rgba(0,30,15,.7)}.fpl .shirt{width:38px;height:38px}.fpl em{position:absolute;top:-6px;right:calc(50% - 32px);font-style:normal;font-size:11px;font-weight:700;border-radius:7px;padding:1px 5px;color:#fff}
.r8{background:#137a4b}.fpl em.r8{background:#fff;color:#0b5a35}.r7{background:#3a8f3a}.r6{background:#a86a00}.r5{background:#b3403f}
.lus{display:grid;grid-template-columns:1fr 1fr;gap:28px}.lus h4{margin:0 0 12px;font-size:18px;display:flex;justify-content:space-between}.lus h4 small{color:var(--tmuted);font-weight:500}.pls{list-style:none;margin:0 0 18px;padding:0}.pls li{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid var(--tline);font-size:15px}.pls em{font-style:normal;font-weight:700;font-size:13px;color:#fff;border-radius:7px;padding:2px 7px;align-self:center}.pls small{color:var(--tmuted)}.lus h5{margin:18px 0 2px;font-size:14px;color:var(--tmuted);font-weight:500}
.sts{max-width:760px;margin:auto}.sts>div{padding:9px 0}.v2 .sts p,.sts p{line-height:1.35;gap:8px;display:grid;grid-template-columns:90px 1fr 90px;margin:0 0 6px;font-size:16px;text-align:center}.sts p b:first-child{text-align:start}.sts p b:last-child{text-align:end}.sts .b2{display:grid;grid-template-columns:1fr 1fr;gap:4px}.sts .b2 i{height:8px;background:var(--tband);border-radius:5px;display:flex}.sts .b2 i:first-child{justify-content:flex-end}.sts .b2 u{border-radius:5px;background:#b9c7d6;display:block}.sts .b2 u.on{background:var(--tteal)}
.h2s{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:14px;text-align:center}.h2s div{background:#fff;border-radius:18px;padding:14px}.h2s b{display:block;font-size:30px}
.h2r{display:grid;grid-template-columns:110px minmax(0,1fr) 64px minmax(0,1fr);gap:10px;padding:10px 0;border-bottom:1px solid var(--tline);font-size:15px;align-items:center}.h2r b{text-align:center;font-size:15px}.h2r span:nth-child(2){text-align:end}.h2r small{color:var(--tmuted)}
.fm2{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-top:22px;font-size:15px}.fm2 span{display:inline-flex;gap:10px;align-items:center}
@media(max-width:760px){.v2 .sts p,.sts p{grid-template-columns:70px 1fr 70px}.fpl{font-size:11.5px}.sb{gap:10px}.sb .shirt{width:54px;height:54px}.lus{grid-template-columns:1fr}.h2r{grid-template-columns:minmax(0,1fr) 54px minmax(0,1fr)}.h2r small{grid-column:1/-1}.ev{font-size:15px;grid-template-columns:minmax(0,1fr) 54px minmax(0,1fr)}}
"""

JS = r"""
(function(){
var L=__S__,LG="__LG__",C=__C__,F=FC(C,LG),$=F.$,esc=F.esc;
function show(id,html){$(id).innerHTML=html;$(id+"c").style.display=html?"":"none"}
function rc(r){return r>=8?"r8":r>=7?"r7":r>=6?"r6":"r5"}
/* the forecast at every minute, rebuilt from the goals and red cards */
function line(g,m,h,a){if(!g.p||!m||!(g.lv?g.lv.o:F.done(g))||(!F.done(g)&&!g.lv))return "";
 var end=g.lv?Math.min(90,F.clock(g.lv)):90,ev=m.events.filter(function(e){return /^(g|p|og|r)$/.test(e.k)&&e.m<=90}),gl=ev.filter(function(e){return e.k!=="r"}),tot=g.lv?g.lv.s:[g.hg,g.ag];
 if(end<2||[0,1].some(function(t){return gl.filter(function(e){return e.t===t}).length!==tot[t]}))return "";
 var P=[],t;for(t=0;t<=end;t++){var s=[0,0],r=[0,0];ev.forEach(function(e){if(e.m<=t)(e.k==="r"?r:s)[e.t]++});P.push(F.odds(g,s,r,t).p)}
 if(F.done(g))P[90]=[+(tot[0]>tot[1]),+(tot[0]===tot[1]),+(tot[0]<tot[1])];
 var X=function(t){return (t/90*600).toFixed(1)},Y=function(v){return (v*200).toFixed(1)},ar=function(f,b){return "M"+P.map(function(p,i){return X(i)+" "+Y(f(p))}).join("L")+"L"+P.map(function(p,i){return X(i)+" "+Y(b(p))}).reverse().join("L")+"Z"};
 var l=P[P.length-1];return '<div class="ftl" dir="ltr"><svg viewBox="0 0 600 200" preserveAspectRatio="none" role="img" aria-label="'+esc(L.tl)+'"><rect width="600" height="200" fill="var(--tband)"/><path class="h" d="'+ar(function(){return 0},function(p){return p[0]})+'"/><path class="d" d="'+ar(function(p){return p[0]},function(p){return p[0]+p[1]})+'"/><path class="a" d="'+ar(function(p){return p[0]+p[1]},function(){return 1})+'"/>'+
  '<path d="M300 0V200" stroke="#fff" stroke-opacity=".45" vector-effect="non-scaling-stroke"/>'+ev.map(function(e){return '<path d="M'+X(e.m)+' 0V200" stroke="'+(e.k==="r"?"#c9504f":"#04203f")+'" stroke-width="2" vector-effect="non-scaling-stroke"'+(e.k==="r"?' stroke-dasharray="5 4"':"")+"/>"}).join("")+'</svg><div class="tx"><span>0′</span><span>45′</span><span>90′</span></div></div><div class="flg"><span><i class="h"></i>'+esc(h)+'</span><span><i class="d"></i>'+esc(C.draw)+'</span><span><i class="a"></i>'+esc(a)+'</span></div><p class="fc-src">'+esc(L.tl_n)+"</p>"}
function render(g,m,S){var lv=g.lv;var h=F.nm(g.h),a=F.nm(g.a),N=F.ar?1:0,hs=S.teams[g.h],as=S.teams[g.a],hc=hs.color||(m&&m.home.color),ac=as.color||(m&&m.away.color);
 if(F.hex(hc)===F.hex(ac))ac=F.lum(F.hex(hc))>.6?"#04203f":"#ffffff";
 document.title=h+" × "+a+" | Trio";
 var side=function(t,c){return "<div>"+F.shirt(c,"",92)+"<h1>"+F.tlink(t)+"</h1></div>"},st=F.stage(g);
 $("sb").innerHTML=side(g.h,hc)+'<div><div class="sc'+(F.done(g)||lv?"":" k")+'">'+(lv?lv.s[0]+" - "+lv.s[1]:F.done(g)?g.hg+" - "+g.ag:g.pp?esc(C.pp):F.time(g.d))+"</div><small>"+(lv?'<b class="lvd big">'+esc(F.lab(lv))+"</b>":F.done(g)&&m&&m.ht?esc(L.ht)+" "+m.ht[0]+" - "+m.ht[1]:g.pp?"":F.day(g.d))+"</small></div>"+side(g.a,ac);
 var inf=['<span><b>'+esc(C.comps[g.c]||"")+(st?" · "+esc(st):"")+"</b></span>"];if(F.done(g))inf.push("<span>"+F.fmt(g.d,{weekday:"long",day:"numeric",month:"long",year:"numeric"})+"</span>");
 if(m&&m.venue&&m.venue[N])inf.push("<span>"+esc(L.venue)+": <b>"+esc(m.venue[N])+"</b></span>");if(m&&m.ref)inf.push("<span>"+esc(L.ref)+": <b>"+esc(m.ref[N])+"</b></span>");if(m&&m.tv&&m.tv.length)inf.push("<span>"+esc(L.tv)+": <b>"+m.tv.map(function(v){return esc(v[N])}).join(F.ar?"، ":", ")+"</b></span>");
 $("info").innerHTML=inf.join("");
 if(g.p){var pp=lv&&lv.p||g.p;$("predt").textContent=lv&&lv.p?L.now+" ("+F.lab(lv)+")":F.done(g)?L.predw:L.pred;var k=[];if(lv&&lv.o){k=[[lv.o.sc.join(" - "),L.end],[F.pc(Math.round(lv.o.more*100)),L.more],['<span style="white-space:nowrap;font-size:15px">'+g.p.map(F.pc).join(" · ")+'</span>',L.pre]]}else{if(g.sc)k.push([g.sc.split("-").join(" - "),C.likely]);if(g.xg)k.push([g.xg[0].toFixed(1)+" - "+g.xg[1].toFixed(1),L.xg]);if(g.o25!=null)k.push([F.pc(g.o25),L.o25]);if(g.bt!=null)k.push([F.pc(g.bt),L.bt])}
  var fm=function(t){return "<span>"+esc(F.nm(t))+" "+F.dots(F.form(t,5,function(x){return x.d<g.d}))+"</span>"};
  show("pred",'<div class="pbig">'+F.bar(pp)+'<div class="pcts"><div><b>'+F.pc(pp[0])+"</b>"+esc(L.hw.replace("{t}",h))+"</div><div><b>"+F.pc(pp[1])+"</b>"+esc(C.draw)+"</div><div><b>"+F.pc(pp[2])+"</b>"+esc(L.hw.replace("{t}",a))+"</div></div></div>"+(k.length?'<div class="pk">'+k.map(function(x){return "<div><b>"+x[0]+"</b>"+esc(x[1])+"</div>"}).join("")+"</div>":"")+'<h3 style="margin:26px 0 0;font-size:18px">'+esc(L.form)+'</h3><div class="fm2" style="margin-top:10px">'+fm(g.h)+fm(g.a)+"</div>")}
 if(!m){if(!F.done(g))show("note",'<p class="fc-src">'+esc(L.soon)+"</p>");return}
 var P=function(id){return (m.people[id]||["",""])},tm=[hs.id,as.id],pn=function(id,t){return id==null?"":F.plink(id,tm[t],P(id)[N]||"")};
 show("tl",line(g,m,h,a));
 if(m.events.length){var x=[0,0];show("events",'<div class="evs">'+m.events.map(function(e){var goal=e.k==="g"||e.k==="p"||e.k==="og",own=e.t,sub="";if(goal)x[e.t]++;
   if(e.k==="s")sub='<small>'+esc(L.outn)+": "+pn(e.q,own)+"</small>";else if(goal)sub="<small>"+(e.k==="og"?esc(L.og):e.k==="p"?esc(L.pen):e.q!=null?pn(e.q,own):"")+"</small>";
   var b='<i class="ei '+(e.k==="w"?"e-w":e.k)+'"></i>'+(goal?"<b>"+pn(e.p,own)+"</b>":pn(e.p,own))+(goal?' <b style="white-space:nowrap" dir="'+(F.ar?"rtl":"ltr")+'">('+x[0]+" - "+x[1]+")</b>":"")+sub;
   return '<div class="ev"><span>'+(e.t===0?b:"")+'</span><span class="m">'+e.m+(e.x?"+"+e.x:"")+"′</span><span>"+(e.t===1?b:"")+"</span></div>"}).join("")+"</div>")}
 var lus=[m.home,m.away];if(lus[0].lu&&lus[1].lu&&(lus[0].lu.xi.length||lus[1].lu.xi.length)){
  var pit=function(i){var lu=lus[i].lu,c=[hc,ac][i];if(!lu.xi.length||lu.xi.some(function(p){return p.l==null}))return "";
   return '<div class="pitch" dir="ltr"><svg viewBox="0 0 100 130" preserveAspectRatio="none" fill="none" stroke="rgba(255,255,255,.35)" stroke-width=".5"><rect x="4" y="4" width="92" height="122"/><path d="M28 126V108H72V126M40 126V119H60V126M4 20H96"/><path d="M38 108a14 10 0 0 1 24 0"/></svg>'+lu.xi.map(function(p){var n=P(p.p),tag=p.p>0&&tm[i]?"a":"span",w=p.w==null?50:p.w,nmx=String(n[N]||"").split(" ");nmx=nmx.length>2?nmx[0]+" "+nmx[nmx.length-1]:nmx.join(" ");
    return "<"+tag+(tag==="a"?' href="'+F.pre+"player/?t="+tm[i]+"&id="+p.p+'"':"")+' class="fpl" dir="'+(F.ar?"rtl":"ltr")+'" style="left:'+(11+w*0.78)+"%;top:"+(90-p.l*0.79)+'%">'+F.shirt(c,n[2],38)+(p.r?'<em class="'+rc(p.r)+'">'+p.r.toFixed(1)+"</em>":"")+"<span>"+esc(nmx)+"</span></"+tag+">"}).join("")+"</div>"};
  var li=function(a,i,o){return a.map(function(p){var n=P(p.p),ex=o?'<small>'+esc(p.k==="inj"?L.inj:L.sus)+(F.ar&&/[\u0600-\u06ff]/.test(p.why)?" · "+esc(p.why):"")+"</small>":p.r?'<em class="'+rc(p.r)+'">'+p.r.toFixed(1)+"</em>":"";return "<li><span>"+(n[2]?"<small>"+n[2]+"</small> ":"")+pn(p.p,i)+"</span>"+ex+"</li>"}).join("")};
  show("lineup",(lus[0].lu.ok&&lus[1].lu.ok?"":'<p class="fc-src" style="margin-bottom:16px">'+esc(L.prob)+"</p>")+'<div class="lus">'+[0,1].map(function(i){var lu=lus[i].lu,pp=pit(i);
   return "<div><h4><span>"+esc([h,a][i])+'</span><small dir="ltr">'+esc(lu.f)+"</small></h4>"+(pp||'<ul class="pls">'+li(lu.xi,i)+"</ul>")+(lu.coach!=null?"<h5>"+esc(L.coach)+'</h5><div>'+pn(lu.coach,i)+"</div>":"")+(lu.sub.length?"<h5>"+esc(L.subs)+'</h5><ul class="pls">'+li(lu.sub,i)+"</ul>":"")+(lu.out.length?"<h5>"+esc(L.out)+'</h5><ul class="pls">'+li(lu.out,i,1)+"</ul>":"")+"</div>"}).join("")+"</div>")}
 if(m.stats&&m.stats.length)show("stats",'<div class="sts">'+m.stats.map(function(s){var v=function(z){return parseFloat(String(z==null?0:z).replace(/^(\d+)\/.*$/,"$1"))||0},p=v(s[1]),q=v(s[2]),t=(p+q)||1,sh=function(z){return z==null?"0":String(z).replace(/\s*\(.*\)$/,"")};
   return '<div><p><b dir="ltr">'+esc(sh(s[1]))+"</b><span>"+esc(L.st[s[0]]||s[0])+'</span><b dir="ltr">'+esc(sh(s[2]))+'</b></p><div class="b2"><i><u class="'+(p>q?"on":"")+'" style="width:'+(p/t*100)+'%"></u></i><i><u class="'+(q>p?"on":"")+'" style="width:'+(q/t*100)+'%"></u></i></div></div>'}).join("")+"</div>");
 var sh=(m.shots||[]).filter(function(s){return s.l!=null&&s.w!=null});if(sh.length>3){var one=function(i){var c=F.hex([hc,ac][i]);if(F.lum(c)>.8)c="#04203f";
   return '<div><h4>'+esc([h,a][i])+"<small>"+sh.filter(function(s){return s.t===i}).length+'</small></h4><svg viewBox="0 0 100 62" style="width:100%;height:auto;background:var(--tband);border-radius:18px" role="img" aria-label="'+esc(L.shots)+'"><g fill="none" stroke="#b9c7d6" stroke-width=".5"><path d="M3 3H97V60M3 3V60M21 3V30H79V3M37 3V12H63V3"/><path d="M40 30a11 8 0 0 0 20 0"/></g>'+
   sh.filter(function(s){return s.t===i}).map(function(s){var goal=s.o===0;return '<circle cx="'+(3+s.l*.94).toFixed(1)+'" cy="'+Math.min(59,3+(100-s.w)*1.14).toFixed(1)+'" r="'+(1.3+Math.sqrt(s.xg||0)*4).toFixed(1)+'" fill="'+(goal?c:"none")+'" stroke="'+c+'" stroke-width=".7"><title>'+esc((P(s.p)[N]||"")+" "+(s.m||"")+(s.xg!=null?" · xG "+s.xg:""))+"</title></circle>"}).join("")+"</svg></div>"};
  show("shots",'<p class="fc-src" style="margin-bottom:14px">'+esc(L.shots_n)+'</p><div class="lus">'+one(0)+one(1)+"</div>")}
 if(m.h2h&&m.h2h.length){var w=[0,0,0];m.h2h.forEach(function(q){var hh=q[1]===m.home.id,d=q[2]-q[3];if(!d)w[1]++;else w[(d>0)===hh?0:2]++});var nn=function(i){return i===m.home.id?h:a};
  show("h2h",'<div class="h2s"><div><b>'+w[0]+"</b>"+esc(L.hw.replace("{t}",h))+"</div><div><b>"+w[1]+"</b>"+esc(L.dr)+"</div><div><b>"+w[2]+"</b>"+esc(L.hw.replace("{t}",a))+"</div></div>"+m.h2h.map(function(q){return '<div class="h2r"><small>'+F.fmt(q[0],{day:"numeric",month:"short",year:"numeric"})+"</small><span>"+esc(nn(q[1]))+"</span><b>"+q[2]+" - "+q[3]+"</b><span>"+esc(nn(q[4]))+"</span></div>"}).join(""))}}
F.ready(function(){var id=(new URLSearchParams(location.search).get("id")||"").replace(/\D/g,"");Promise.all([F.season(),F.get("m-"+(id||"0"),1)]).then(function(x){var g=x[0].byId[id];if(!g){$("sb").innerHTML="<div></div><h1>"+esc(L.notfound)+"</h1><div></div>";return}var m=x[1];render(g,m,x[0]);F.live(function(v){if(v){if(!m)m={home:{},away:{},people:{},events:[]};m.events=v.events;m.shots=v.shots;if(v.stats.length)m.stats=v.stats;Object.keys(v.people).forEach(function(k){m.people[k]=v.people[k]})}render(g,m,x[0])},id)}).catch(function(e){$("sb").innerHTML="<div></div><h1>"+esc(C.fail)+"</h1><div></div>";if(window.console)console.error(e)})});
})();
"""


def page(lg):
    x, s = T[lg], S[lg]
    pre = "" if lg == "ar" else "/" + lg
    js = JS.replace("__S__", json.dumps(s, ensure_ascii=False)).replace("__LG__", lg).replace("__C__", json.dumps(FC.C[lg], ensure_ascii=False))
    card = lambda k, t, c="line": f'<div class="card {c}" id="{k}c" style="display:none"><h2{" id=predt" if k == "pred" else ""}>{t}</h2><div id="{k}"></div></div>'  # noqa: E731
    body = (f'<section class="hero solo"><div class="tin"><a href="{pre}/football/" style="color:var(--tsoft)">{"→" if lg == "ar" else "←"} {s["back"]}</a>'
            f'<div class="sb" id="sb"><div></div><h1>{FC.C[lg]["load"]}</h1><div></div></div><div class="minfo" id="info"></div></div></section>'
            f'<main class="sec"><div class="tin"><div id="notec" style="display:none"><div id="note"></div></div>'
            + card("pred", s["pred"]) + card("tl", s["tl"]) + card("events", s["events"]) + card("lineup", s["lineup"]) + card("stats", s["stats"]) + card("shots", s["shots"]) + card("h2h", s["h2h"], "cream")
            + f'<p class="fc-src">{FC.C[lg]["src"]}</p></div></main>{FC.tag()}<script>{js}</script>')
    h = head(lg, x, s["title"], s["desc"], "/football/match/", {"@context": "https://schema.org", "@type": "WebPage", "name": s["title"]})
    h = h.replace("</head>", f'<meta name="robots" content="noindex,follow"><style>{CSS}</style></head>')
    return h + nav(lg, x, "football", "/football/match/") + body + foot(x, lg)


if __name__ == "__main__":
    for lg in ("ar", "en", "fr"):
        d = (ROOT if lg == "ar" else ROOT / lg) / "football" / "match"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    print("ok")
