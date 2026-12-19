"""Football forecasts page: /football/ in Arabic, English and French (Trio colours).
The numbers come from the Worker (/fc/eg, /fc/caf, /fc/cups), refreshed twice a day by trio-core's football-data job.
Run: python tools/make_football_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_company_pages import SITE, T, head, nav  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402
from trio_ui import foot, ico  # noqa: E402

S = {
    "ar": dict(title="توقعات الدوري المصري 2026-27 — جدول متوقع ونسب كل مباراة | Trio",
               desc="توقعات Trio للدوري المصري الممتاز: فرصة كل فريق في اللقب ومجموعة البطل والهبوط، ونسب الفوز والتعادل في كل مباراة، والكؤوس المصرية وأبطال أفريقيا والكونفدرالية. تتحدث يوميًا.",
               h1="توقعات الدوري المصري", lead="نحاكي باقي الموسم 10,000 مرة كل يوم بنموذج Trio لقوة الهجوم والدفاع، ونعرض فرصة كل فريق في اللقب والهبوط ونسب كل مباراة.",
               upd="آخر تحديث", tbl="الجدول المتوقع", tbl_sub="10,000 محاكاة لباقي الموسم: 19 جولة، ثم أول 6 يلعبون على اللقب والباقون لتفادي الهبوط (يهبط 4)",
               c_team="الفريق", c_p="لعب", c_pts="نقاط", c_form="آخر 5", c_xp="نقاطه بعد 19 جولة", c_first="البطل", c_top4="مجموعة البطل", c_rel="الهبوط",
               up="مباريات الجولة القادمة", up_none="لا توجد مباريات قريبة الآن.", home="فوز المضيف", draw="تعادل", away="فوز الضيف", likely="النتيجة الأقرب",
               caf="البطولات الأفريقية", cl="دوري أبطال أفريقيا", cc="كأس الكونفدرالية", egc="الكؤوس المصرية", cup="كأس مصر", lcup="كأس الرابطة", sup="كأس السوبر", curve="قوة الفرق خلال الموسم",
               curve_sub="فارق الأهداف المتوقع أمام فريق متوسط على ملعب محايد، أسبوعًا بأسبوع", recent="آخر النتائج",
               how_t="كيف نحسب التوقعات؟",
               how=["نقيس قوة هجوم ودفاع كل فريق من نتائج مبارياته، والمباريات الأحدث وزنها أكبر.",
                    "نحسب احتمال كل نتيجة ممكنة لكل مباراة، ثم نلعب باقي الموسم 10,000 مرة.",
                    "هذه احتمالات وليست ضمانات، ولا علاقة لها بالمراهنات."],
               load="جاري تحميل التوقعات…", fail="تعذّر تحميل التوقعات الآن — حاول بعد قليل.", form_map={"W": "ف", "D": "ت", "L": "خ"},
               cta_t="تحليل أداء فريقك", cta="تقييم اللاعبين والحمل البدني وتحليل المباريات لفريقك — بفريق Trio.", cta_b="تواصل معنا"),
    "en": dict(title="Egyptian Premier League predictions 2026-27 — projected table and match odds | Trio",
               desc="Trio's Egyptian Premier League forecasts: each team's chances of the title, the title group and relegation, win-draw-loss odds for every match, plus the Egyptian and CAF cups. Updated daily.",
               h1="Egyptian Premier League predictions", lead="Every day we simulate the rest of the season 10,000 times with Trio's attack-and-defence model, and show each team's chances and every match's odds.",
               upd="Updated", tbl="Projected table", tbl_sub="10,000 simulations of the rest of the season: 19 rounds, then the top 6 play for the title and the rest to avoid relegation (4 go down)",
               c_team="Team", c_p="P", c_pts="Pts", c_form="Last 5", c_xp="Pts after 19", c_first="Champion", c_top4="Title group", c_rel="Relegation",
               up="Next round", up_none="No matches coming up right now.", home="Home win", draw="Draw", away="Away win", likely="Most likely",
               caf="African club competitions", cl="CAF Champions League", cc="CAF Confederation Cup", egc="Egyptian cups", cup="Egypt Cup", lcup="League Cup", sup="Super Cup", curve="Team strength through the season",
               curve_sub="Expected goal difference against an average team on a neutral ground, week by week", recent="Latest results",
               how_t="How the forecasts work",
               how=["We measure each team's attack and defence from its results, giving recent matches more weight.",
                    "We work out the chance of every possible score in every match, then play the rest of the season 10,000 times.",
                    "These are probabilities, not guarantees, and they have nothing to do with betting."],
               load="Loading the forecasts…", fail="The forecasts could not be loaded right now — try again shortly.", form_map={"W": "W", "D": "D", "L": "L"},
               cta_t="Analysis for your team", cta="Player ratings, physical load and match analysis for your club — by the Trio team.", cta_b="Contact us"),
    "fr": dict(title="Pronostics du championnat d’Égypte 2026-27 — classement projeté et cotes par match | Trio",
               desc="Les prévisions Trio pour le championnat d’Égypte : chances de titre, de poule du titre et de relégation, probabilités de chaque match, coupes d’Égypte et coupes africaines. Mises à jour chaque jour.",
               h1="Pronostics du championnat d’Égypte", lead="Chaque jour, nous simulons la fin de saison 10 000 fois avec le modèle Trio d’attaque et de défense, et montrons les chances de chaque équipe et de chaque match.",
               upd="Mis à jour", tbl="Classement projeté", tbl_sub="10 000 simulations de la fin de saison : 19 journées, puis les 6 premiers jouent le titre et les autres le maintien (4 relégués)",
               c_team="Équipe", c_p="J", c_pts="Pts", c_form="5 derniers", c_xp="Pts après 19", c_first="Champion", c_top4="Poule du titre", c_rel="Relégation",
               up="Prochaine journée", up_none="Aucun match à venir pour le moment.", home="Victoire domicile", draw="Nul", away="Victoire extérieur", likely="Score le plus probable",
               caf="Compétitions africaines", cl="Ligue des champions CAF", cc="Coupe de la Confédération", egc="Coupes d’Égypte", cup="Coupe d’Égypte", lcup="Coupe de la Ligue", sup="Supercoupe", curve="Force des équipes au fil de la saison",
               curve_sub="Différence de buts attendue face à une équipe moyenne sur terrain neutre, semaine par semaine", recent="Derniers résultats",
               how_t="Comment nous calculons",
               how=["Nous mesurons l’attaque et la défense de chaque équipe à partir de ses résultats, les matchs récents comptant davantage.",
                    "Nous calculons la probabilité de chaque score possible, puis rejouons la fin de saison 10 000 fois.",
                    "Ce sont des probabilités, pas des garanties, sans aucun lien avec les paris."],
               load="Chargement des pronostics…", fail="Impossible de charger les pronostics pour le moment — réessayez bientôt.", form_map={"W": "V", "D": "N", "L": "D"},
               cta_t="Analyse de votre équipe", cta="Notes des joueurs, charge physique et analyse des matchs pour votre club — par l’équipe Trio.", cta_b="Nous contacter"),
}

CSS = """
.fc-up{font-size:15px;color:var(--tsoft);margin-top:14px}
.fc-wrap{overflow-x:auto;margin:0 -8px;padding:0 8px}
table.fc{width:100%;border-collapse:collapse;font-size:15px;min-width:760px}
table.fc th{font-size:13px;font-weight:500;color:var(--tmuted);text-align:center;padding:10px 6px;border-bottom:1px solid var(--tline);white-space:nowrap}
table.fc th.l,table.fc td.l{text-align:start}
table.fc td{padding:11px 6px;border-bottom:1px solid #edf1f5;text-align:center;font-variant-numeric:tabular-nums}
table.fc td.n{color:var(--tmuted);width:28px}table.fc td.tm{font-weight:600;text-align:start;white-space:nowrap}
table.fc td.p{font-weight:600;border-radius:8px}
.frm{display:inline-flex;gap:3px}.frm i{width:20px;height:20px;border-radius:6px;font:600 11px/20px var(--tf);color:#fff;font-style:normal;display:inline-block}
.frm .W{background:#1f8a5b}.frm .D{background:#93a4b8}.frm .L{background:#c9504f}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.mc{background:#fff;border-radius:24px;padding:20px 22px;box-shadow:inset 0 0 0 1px var(--tline)}
.mc .dt{font-size:13px;color:var(--tmuted);margin-bottom:10px}
.mc .tms{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:center;font-weight:600;font-size:16px;margin-bottom:14px}
.mc .tms span:last-child{text-align:end}.mc .tms b{font-size:13px;font-weight:500;color:var(--tmuted)}
.bar{display:flex;gap:3px;height:10px;margin-bottom:8px}.bar i{border-radius:5px}
.bar .h{background:var(--tnavy)}.bar .d{background:#b9c7d6}.bar .a{background:var(--tteal)}
.pcts{display:grid;grid-template-columns:1fr 1fr 1fr;font-size:13px;color:var(--tmuted)}
.pcts b{display:block;font-size:18px;color:var(--tink)}.pcts div:nth-child(2){text-align:center}.pcts div:last-child{text-align:end}
.mc .ls{margin-top:12px;font-size:13px;color:var(--tmuted)}.mc .ls b{color:var(--tink)}
.tabs2{display:inline-flex;flex-wrap:wrap;background:#fff;border-radius:999px;padding:4px;margin-bottom:22px;box-shadow:inset 0 0 0 1px var(--tline)}
.tabs2 button{border:0;background:none;padding:9px 18px;border-radius:999px;font-size:15px;cursor:pointer;color:var(--tink)}
.tabs2 button.on{background:var(--tnavy);color:#fff}
.chart{width:100%;height:300px}.chart text{font-size:12px;fill:var(--tmuted)}
.legend{display:flex;gap:16px;flex-wrap:wrap;margin:10px 0 0;font-size:14px}.legend span{display:inline-flex;align-items:center;gap:8px}.legend i{width:14px;height:4px;border-radius:2px}
.pick{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.pick select{font-size:15px;padding:8px 12px;border-radius:14px;border:1px solid var(--tline);background:#fff;color:var(--tink)}
.res{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px 24px;font-size:15px}
.res div{display:grid;grid-template-columns:1fr auto auto auto 1fr;gap:8px;align-items:center;padding:8px 0;border-bottom:1px solid var(--tline)}.res b{font-variant-numeric:tabular-nums;min-width:14px;text-align:center}.res i{font-style:normal;color:var(--tmuted)}.res .aw{text-align:end}
.how li{display:flex;gap:12px;padding:10px 0;font-size:17px;line-height:1.7}.how li svg{color:var(--tteal);margin-top:4px}
.sk{color:var(--tmuted);padding:30px 0;text-align:center}
@media(max-width:900px){.mc{border-radius:20px}.chart{height:240px}}
"""

JS = r"""
(function(){
var L=__S__,LG="__LG__",A=function(){return window.TrioAcct};
function $(i){return document.getElementById(i)}
function nm(o,k){return LG==="ar"?(o[k+"_ar"]||o[k]):o[k]}
function f1(x){return (LG==="fr"?String(x).replace(".",","):x)+(LG==="fr"?" %":"%")}
function heat(v){var a=Math.min(1,v/100);return "background:rgba(60,194,181,"+(0.06+a*0.5).toFixed(2)+")"}
function dt(s){var d=new Date(s+"Z");try{return d.toLocaleString(LG==="ar"?"ar-EG":LG,{weekday:"short",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"Africa/Cairo"})}catch(e){return s}}
function card(m){return '<div class="mc"><div class="dt">'+dt(m.date)+'</div><div class="tms"><span>'+esc(nm(m,"home"))+'</span><b>×</b><span>'+esc(nm(m,"away"))+'</span></div>'+
 '<div class="bar"><i class="h" style="flex:'+m.ph+'"></i><i class="d" style="flex:'+m.pd+'"></i><i class="a" style="flex:'+m.pa+'"></i></div>'+
 '<div class="pcts"><div><b>'+f1(Math.round(m.ph))+'</b>'+L.home+'</div><div><b>'+f1(Math.round(m.pd))+'</b>'+L.draw+'</div><div><b>'+f1(Math.round(m.pa))+'</b>'+L.away+'</div></div>'+
 '<div class="ls">'+L.likely+': <b dir="ltr">'+esc(sc.apply(null,String(m.score).split("-")))+'</b></div></div>'}
function sc(h,a){return LG==="ar"?a+" - "+h:h+" - "+a}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function table(e){var h='<table class="fc"><thead><tr><th></th><th class="l">'+L.c_team+'</th><th>'+L.c_p+'</th><th>'+L.c_pts+'</th><th>'+L.c_form+'</th><th>'+L.c_xp+'</th><th>'+L.c_first+'</th><th>'+L.c_top4+'</th><th>'+L.c_rel+'</th></tr></thead><tbody>';
 e.table.forEach(function(t,i){var fm=t.form.split("").map(function(c){return '<i class="'+c+'">'+L.form_map[c]+'</i>'}).join("");
  h+='<tr><td class="n">'+(i+1)+'</td><td class="tm">'+(t.id?'<a href="'+(LG==="ar"?"":"/"+LG)+'/football/team/?id='+t.id+'" style="color:inherit">'+esc(nm(t,"team"))+'</a>':esc(nm(t,"team")))+'</td><td>'+t.played+'</td><td><b>'+t.pts+'</b></td><td><span class="frm">'+fm+'</span></td><td>'+(t.exp_pts1!=null?t.exp_pts1:t.exp_pts)+'</td>'+
   '<td class="p" style="'+heat(t.p_first)+'">'+f1(t.p_first)+'</td><td class="p" style="'+heat(t.p_top6!=null?t.p_top6:t.p_top4)+'">'+f1(t.p_top6!=null?t.p_top6:t.p_top4)+'</td><td class="p" style="'+(t.p_releg>0?"background:rgba(201,80,79,"+(0.06+Math.min(1,t.p_releg/100)*0.45).toFixed(2)+")":"")+'">'+f1(t.p_releg)+'</td></tr>'});
 return h+'</tbody></table>'}
var COL=["#04203f","#3cc2b5","#17698f"],sel=[];
function chart(e){var W=900,H=300,pl=LG==="ar"?14:44,pr=LG==="ar"?44:14,pt=14,pb=28,ws=e.weeks,n=ws.length;if(n<2){$("curve").innerHTML="";return}
 var ts=sel.map(function(k){return e.table.filter(function(t){return t.team===k})[0]}).filter(Boolean),all=[];ts.forEach(function(t){all=all.concat(t.curve)});
 var lo=Math.min.apply(null,all.concat([0]))-0.1,hi=Math.max.apply(null,all.concat([0]))+0.1;
 var x=function(i){var r=i/(n-1);return LG==="ar"?W-pr-r*(W-pl-pr):pl+r*(W-pl-pr)},y=function(v){return pt+(hi-v)/(hi-lo)*(H-pt-pb)};
 var s='<svg class="chart" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" role="img" aria-label="'+esc(L.curve)+'">';
 [lo,0,hi].forEach(function(v){var yy=y(v);s+='<line x1="'+pl+'" x2="'+(W-pr)+'" y1="'+yy+'" y2="'+yy+'" stroke="'+(v===0?"#b9c7d6":"#edf1f5")+'" stroke-width="1"/><text x="'+(LG==="ar"?W-4:4)+'" y="'+(yy-4)+'" text-anchor="'+(LG==="ar"?"end":"start")+'">'+(v>0?"+":"")+v.toFixed(1)+'</text>'});
 [0,Math.floor((n-1)/2),n-1].forEach(function(i,j){var an=j===1?"middle":((j===0)===(LG!=="ar")?"start":"end");s+='<text x="'+x(i)+'" y="'+(H-8)+'" text-anchor="'+an+'">'+ws[i].slice(5)+'</text>'});
 ts.forEach(function(t,k){s+='<polyline fill="none" stroke="'+COL[k]+'" stroke-width="2.5" stroke-linejoin="round" points="'+t.curve.map(function(v,i){return x(i).toFixed(1)+","+y(v).toFixed(1)}).join(" ")+'"/>'});
 $("curve").innerHTML=s+'</svg><div class="legend">'+ts.map(function(t,k){return '<span><i style="background:'+COL[k]+'"></i>'+esc(nm(t,"team"))+'</span>'}).join("")+'</div>'}
function picks(e){var o=e.table.map(function(t){return '<option value="'+esc(t.team)+'">'+esc(nm(t,"team"))+'</option>'}).join("");
 sel=e.table.slice(0,3).map(function(t){return t.team});
 $("pick").innerHTML=sel.map(function(v,k){return '<select data-k="'+k+'" aria-label="'+esc(L.c_team)+'">'+o+'</select>'}).join("");
 [].forEach.call($("pick").querySelectorAll("select"),function(s){s.value=sel[+s.dataset.k];s.onchange=function(){sel[+s.dataset.k]=s.value;chart(e)}});chart(e)}
function tabs(id,c,first){var box=$(id);if(!box)return;var bs=box.querySelectorAll(".tabs2 button"),out=box.querySelector(".tc");
 var show=function(k){var v=c&&c[k];out.innerHTML=(v&&v.length)?'<div class="cards">'+v.map(card).join("")+'</div>':'<p class="sk">'+L.up_none+'</p>';
  [].forEach.call(bs,function(b){b.classList.toggle("on",b.dataset.k===k)})};
 [].forEach.call(bs,function(b){b.onclick=function(){show(b.dataset.k)}});
 var k=first;if(c){for(var i=0;i<bs.length;i++){var v=c[bs[i].dataset.k];if(v&&v.length){k=bs[i].dataset.k;break}}}show(k)}
function go(){var api=A()&&A().api?A().api():Promise.resolve("https://trio.trioerp-corp.workers.dev");
 api.then(function(b){return Promise.all([fetch(b+"/fc/eg").then(function(r){if(!r.ok)throw 0;return r.json()}),fetch(b+"/fc/caf").then(function(r){return r.ok?r.json():null}).catch(function(){return null}),fetch(b+"/fc/cups").then(function(r){return r.ok?r.json():null}).catch(function(){return null})])}).then(function(x){var e=x[0],c=x[1];
  $("upd").textContent=L.upd+": "+dt(e.updated.replace("Z",""));
  $("tbl").innerHTML=table(e);
  $("next").innerHTML=e.upcoming.length?'<div class="cards">'+e.upcoming.map(card).join("")+'</div>':'<p class="sk">'+L.up_none+'</p>';
  $("recent").innerHTML=e.recent.map(function(r){return '<div><span>'+esc(nm(r,"home"))+'</span><b>'+r.hg+'</b><i>-</i><b>'+r.ag+'</b><span class="aw">'+esc(nm(r,"away"))+'</span></div>'}).join("");
  picks(e);
  tabs("caf",c,"cl");tabs("egc",x[2],"cup");
 }).catch(function(){$("tbl").innerHTML='<p class="sk">'+L.fail+'</p>'})}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();
})();
"""


def page(lg):
    x, s = T[lg], S[lg]
    pre = "" if lg == "ar" else "/" + lg
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": s["h1"], "description": s["desc"], "url": f"{SITE}{pre}/football/",
          "inLanguage": lg, "publisher": {"@id": f"{SITE}/#org"}}
    how = "".join(f"<li>{ico('check', 'ti s')}<span>{h}</span></li>" for h in s["how"])
    js = JS.replace("__S__", json.dumps(s, ensure_ascii=False)).replace("__LG__", lg)
    wa = f"https://wa.me/201228827915?text={s['cta_t']}"
    body = (f'<section class="hero solo"><div class="tin"><div class="copy"><h1>{s["h1"]}</h1><p>{s["lead"]}</p><p class="fc-up" id="upd">{s["load"]}</p></div></div></section>'
            f'<main class="sec"><div class="tin">'
            f'<div class="card line"><span class="eb">{ico("ball", "ti s")}{s["tbl_sub"]}</span><h2>{s["tbl"]}</h2><div class="fc-wrap" id="tbl"><p class="sk">{s["load"]}</p></div></div>'
            f'<div class="card cream"><h2>{s["up"]}</h2><div id="next"></div></div>'
            f'<div class="card line"><span class="eb">{ico("chart", "ti s")}{s["curve_sub"]}</span><h2>{s["curve"]}</h2><div class="pick" id="pick"></div><div id="curve"></div></div>'
            f'<div class="card cream" id="egc"><h2>{s["egc"]}</h2><div class="tabs2"><button type="button" data-k="cup" class="on">{s["cup"]}</button><button type="button" data-k="lcup">{s["lcup"]}</button><button type="button" data-k="super">{s["sup"]}</button></div><div class="tc"></div></div>'
            f'<div class="card line" id="caf"><h2>{s["caf"]}</h2><div class="tabs2"><button type="button" data-k="cl" class="on">{s["cl"]}</button><button type="button" data-k="cc">{s["cc"]}</button></div><div class="tc"></div></div>'
            f'<div class="two"><div class="card line"><h3>{s["recent"]}</h3><div class="res" id="recent"></div></div>'
            f'<div class="card navy"><h3>{s["how_t"]}</h3><ul class="tk how">{how}</ul></div></div>'
            f'<div class="card navy cap"><div><h2>{s["cta_t"]}</h2><p>{s["cta"]}</p></div><div><a class="tb light" href="{wa}" rel="noopener">{s["cta_b"]}</a></div></div>'
            f'</div></main><script>{js}</script>')
    h = head(lg, x, s["title"], s["desc"], "/football/", ld).replace("</head>", f"<style>{CSS}</style></head>")
    return h + nav(lg, x, "football", "/football/") + body + foot(x, lg)


if __name__ == "__main__":
    for lg in ("ar", "en", "fr"):
        d = (ROOT if lg == "ar" else ROOT / lg) / "football"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    print("ok")
