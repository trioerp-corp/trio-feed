"""One page per player or coach: /football/player/?id=<athlete>&t=<team> in Arabic, English and French.
Details, this season's numbers, last matches, trophies and career moves — read from the Worker (/fc/players-<team>).
Run after make_team_page.py: python tools/make_player_page.py"""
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
    "ar": dict(title="بطاقة اللاعب — Trio", desc="بيانات اللاعب أو المدرب: أرقامه هذا الموسم وآخر مبارياته وبطولاته ومسيرته.", back="الفريق",
               coach="المدير الفني", staff="الجهاز الفني", num="الرقم", age="العمر", nat="الجنسية", height="الطول", foot="القدم المفضلة", born="تاريخ الميلاد",
               cmpb="قارنه بلاعب آخر", season="أرقامه هذا الموسم", last="آخر مبارياته", trophies="البطولات", moves="المسيرة", none="لا توجد بيانات بعد.", years="سنة", m="م",
               didnt="لم يشارك", source="البيانات من 365Scores.", notfound="لم نجد هذا اللاعب.", trophies_n="بطولات",
               st={"Appearances": "المباريات", "Goals": "الأهداف", "Assists": "صناعة الأهداف", "Yellow Cards": "إنذارات", "Red Cards": "طرد",
                   "Total Shots": "التسديدات", "Shots On Target": "على المرمى", "Minutes": "الدقائق", "Minutes Played": "الدقائق", "Rating": "التقييم",
                   "Clean Sheets": "شباك نظيفة", "Saves": "تصديات", "Goals Conceded": "أهداف دخلت مرماه", "Key Passes": "تمريرات مفتاحية",
                   "Shots Off Target": "خارج المرمى", "Big Chances Missed": "فرص خطيرة ضائعة", "Big Chances Scored": "فرص خطيرة مسجلة", "Big Chances Created": "صناعة فرص خطيرة", "Expected Goals": "الأهداف المتوقعة", "Expected Assists": "صناعة متوقعة", "Goals Conceded Per Game": "أهداف عليه في المباراة", "Saves Per Game": "تصديات في المباراة", "Penalties Saved": "تصدٍّ لركلات جزاء",
                   "Passes Completed": "تمريرات صحيحة", "Tackles Won": "افتكاك", "Dribbles Completed": "مراوغات ناجحة", "Penalties Scored": "ركلات جزاء"},
               comps={552: "الدوري المصري", 553: "كأس مصر", 7808: "كأس الرابطة", 5595: "السوبر المصري", 624: "دوري أبطال أفريقيا", 627: "كأس الكونفدرالية"},
               mv={"Transfer": "انتقال", "Loan": "إعارة", "Back from loan": "عودة من إعارة", "Appointed": "تعيين", "Free transfer": "انتقال حر"}),
    "en": dict(title="Player card — Trio", desc="The player or coach: this season’s numbers, last matches, trophies and career.", back="Team",
               coach="Head coach", staff="Technical staff", num="No.", age="Age", nat="Nationality", height="Height", foot="Preferred foot", born="Born",
               cmpb="Compare with another player", season="This season", last="Last matches", trophies="Trophies", moves="Career", none="No data yet.", years="years", m="m",
               didnt="Did not play", source="Data from 365Scores.", notfound="We couldn’t find this player.", trophies_n="trophies", st={}, mv={}),
    "fr": dict(title="Fiche joueur — Trio", desc="Le joueur ou l’entraîneur : ses chiffres cette saison, ses derniers matchs, ses titres et sa carrière.", back="Équipe",
               coach="Entraîneur principal", staff="Staff technique", num="N°", age="Âge", nat="Nationalité", height="Taille", foot="Pied fort", born="Né le",
               cmpb="Comparer à un autre joueur", season="Cette saison", last="Derniers matchs", trophies="Palmarès", moves="Carrière", none="Pas encore de données.", years="ans", m="m",
               didnt="N’a pas joué", source="Données 365Scores.", notfound="Joueur introuvable.", trophies_n="titres",
               st={"Appearances": "Matchs", "Goals": "Buts", "Assists": "Passes décisives", "Yellow Cards": "Cartons jaunes", "Red Cards": "Cartons rouges",
                   "Total Shots": "Tirs", "Shots On Target": "Tirs cadrés", "Minutes": "Minutes", "Minutes Played": "Minutes", "Rating": "Note", "Clean Sheets": "Clean sheets",
                   "Saves": "Arrêts", "Goals Conceded": "Buts encaissés", "Shots Off Target": "Tirs non cadrés", "Big Chances Missed": "Grosses occasions manquées", "Big Chances Scored": "Grosses occasions marquées", "Big Chances Created": "Grosses occasions créées"},
               comps={552: "Championnat d’Égypte", 553: "Coupe d’Égypte", 7808: "Coupe de la Ligue", 5595: "Supercoupe", 624: "Ligue des champions CAF", 627: "Coupe de la Confédération"},
               mv={"Transfer": "Transfert", "Loan": "Prêt", "Back from loan": "Retour de prêt", "Appointed": "Nommé", "Free transfer": "Transfert libre"}),
}

NAT = {'ar': {'Egypt': 'مصر',
        'Nigeria': 'نيجيريا',
        'Palestine': 'فلسطين',
        'Morocco': 'المغرب',
        'Tunisia': 'تونس',
        'Algeria': 'الجزائر',
        'Ghana': 'غانا',
        'Ivory Coast': 'كوت ديفوار',
        'Cameroon': 'الكاميرون',
        'Uganda': 'أوغندا',
        'Mauritania': 'موريتانيا',
        'Guinea': 'غينيا',
        'Togo': 'توغو',
        'Zambia': 'زامبيا',
        'Benin': 'بنين',
        'Senegal': 'السنغال',
        'Sierra Leone': 'سيراليون',
        'France': 'فرنسا',
        'Brazil': 'البرازيل',
        'South Africa': 'جنوب أفريقيا',
        'Angola': 'أنغولا',
        'Eritrea': 'إريتريا',
        'Tanzania': 'تنزانيا',
        'Netherlands': 'هولندا',
        'Iraq': 'العراق',
        'Slovenia': 'سلوفينيا',
        'Republic of the Congo': 'الكونغو',
        'DR Congo': 'الكونغو الديمقراطية',
        'Liberia': 'ليبيريا',
        'Jordan': 'الأردن',
        'Lebanon': 'لبنان',
        'Rwanda': 'رواندا',
        'Burkina Faso': 'بوركينا فاسو',
        'Mali': 'مالي',
        'Libya': 'ليبيا',
        'Sudan': 'السودان',
        'Kenya': 'كينيا',
        'Ethiopia': 'إثيوبيا',
        'Gabon': 'الغابون',
        'Portugal': 'البرتغال',
        'Spain': 'إسبانيا',
        'Germany': 'ألمانيا',
        'Switzerland': 'سويسرا',
        'Serbia': 'صربيا',
        'Denmark': 'الدنمارك',
        'Belgium': 'بلجيكا',
        'Saudi Arabia': 'السعودية',
        'Syria': 'سوريا',
        'Colombia': 'كولومبيا',
        'Argentina': 'الأرجنتين'},
 'fr': {'Egypt': 'Égypte',
        'Morocco': 'Maroc',
        'Tunisia': 'Tunisie',
        'Algeria': 'Algérie',
        'Ivory Coast': 'Côte d’Ivoire',
        'Cameroon': 'Cameroun',
        'Uganda': 'Ouganda',
        'Mauritania': 'Mauritanie',
        'Guinea': 'Guinée',
        'Zambia': 'Zambie',
        'Benin': 'Bénin',
        'Senegal': 'Sénégal',
        'Brazil': 'Brésil',
        'South Africa': 'Afrique du Sud',
        'Eritrea': 'Érythrée',
        'Tanzania': 'Tanzanie',
        'Netherlands': 'Pays-Bas',
        'Iraq': 'Irak',
        'Slovenia': 'Slovénie',
        'Republic of the Congo': 'Congo',
        'DR Congo': 'RD Congo',
        'Jordan': 'Jordanie',
        'Lebanon': 'Liban',
        'Germany': 'Allemagne',
        'Spain': 'Espagne',
        'Libya': 'Libye',
        'Sudan': 'Soudan'}}
CUP = {'ar': {'Egypt Cup': 'كأس مصر',
        'Premier League (Egypt)': 'الدوري المصري',
        'CAF Super Cup': 'السوبر الأفريقي',
        'Super Cup (Egypt)': 'السوبر المصري',
        'Egypt League Cup': 'كأس الرابطة',
        'CAF Champions League': 'دوري أبطال أفريقيا',
        'CAF Confederation Cup': 'كأس الكونفدرالية',
        'Second Division (Egypt)': 'دوري الدرجة الثانية المصري',
        'African Cup Of Nations U23': 'كأس أفريقيا تحت 23 سنة',
        'Botola Pro': 'الدوري المغربي',
        'Africa Cup of Nations Qualification': 'تصفيات كأس أمم أفريقيا',
        'Africa Cup of Nations': 'كأس أمم أفريقيا',
        'GFF U17 Gulf Cup': 'كأس الخليج تحت 17 سنة',
        'African Nations Championship': 'كأس أفريقيا للمحليين',
        'FIFA Arab Cup': 'كأس العرب',
        'FIFA World Cup': 'كأس العالم',
        'U17 World Cup': 'كأس العالم تحت 17 سنة',
        'Joan Gamper Trophy': 'كأس خوان غامبر',
        'Friendly International': 'مباراة دولية ودية',
        'Second Division': 'دوري الدرجة الثانية'},
 'fr': {'Egypt Cup': 'Coupe d’Égypte',
        'Premier League (Egypt)': 'Championnat d’Égypte',
        'CAF Super Cup': 'Supercoupe de la CAF',
        'Super Cup (Egypt)': 'Supercoupe d’Égypte',
        'Egypt League Cup': 'Coupe de la Ligue',
        'CAF Champions League': 'Ligue des champions CAF',
        'CAF Confederation Cup': 'Coupe de la Confédération',
        'Africa Cup of Nations Qualification': 'Qualifications CAN',
        'Africa Cup of Nations': 'CAN',
        'FIFA World Cup': 'Coupe du monde'}}
S["ar"]["st"].update({'Touches': 'اللمسات',
 'Expected Goals Conceded': 'أهداف متوقعة عليه',
 'Expected Goals On Target Conceded': 'أهداف متوقعة عليه من تسديدات على المرمى',
 'Goals In Box': 'أهداف من داخل المنطقة',
 'Expected Goals On Target': 'أهداف متوقعة من تسديدات على المرمى'})
for _k in S:
    S[_k].update(nats=NAT.get(_k, {}), cups=CUP.get(_k, {}))
S["ar"]["feet"] = {"Right": "اليمنى", "Left": "اليسرى", "Both": "كلتاهما"}
S["fr"]["feet"] = {"Right": "Droit", "Left": "Gauche", "Both": "Les deux"}

CSS = FCSS + FC.CSS + """
.ph .face{position:relative;width:132px;height:132px;border-radius:32px;background:rgba(255,255,255,.1);display:grid;place-items:center;overflow:hidden;flex:none}.ph .face img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top}.ph .cred{color:var(--tsoft);font-size:12.5px;margin-top:8px}
.ph{display:flex;gap:22px;align-items:center;flex-wrap:wrap}.ph .sub{color:var(--tsoft);font-size:16px;margin-top:6px}
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}.facts div{background:var(--tband);border-radius:18px;padding:14px 16px}.facts b{display:block;font-size:20px}.facts span{color:var(--tmuted);font-size:13px}
.stg{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px;margin-top:10px}.stg div{border:1px solid var(--tline);border-radius:16px;padding:12px 14px}.stg b{display:block;font-size:24px}.stg span{color:var(--tmuted);font-size:13px}
.lm div{display:grid;grid-template-columns:90px 1fr auto auto auto 1fr;gap:8px;align-items:center;padding:9px 0;border-bottom:1px solid var(--tline);font-size:15px}.lm small{color:var(--tmuted)}.lm .aw{text-align:end}
.lm p{grid-column:1/-1;margin:0;color:var(--tmuted);font-size:13px}
.two>*{min-width:0}.plist{min-width:0;list-style:none;margin:0;padding:0}.plist span{min-width:0;overflow-wrap:anywhere}.plist li{flex-wrap:wrap;display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid var(--tline);font-size:15px}.plist small{color:var(--tmuted)}
@media(max-width:900px){.lm div{grid-template-columns:1fr auto auto auto 1fr}.lm small.d{display:none}}
"""

JS = r"""
(function(){
var L=__S__,LG="__LG__",F=__F__;
function $(i){return document.getElementById(i)}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function st(n){return (L.st&&L.st[n])||n}
var TN={};function tn(n){return (LG==="ar"&&TN[n])||n}
function cn(id,n){return (L.comps&&L.comps[id])||n}
function cup(n){var m=L.cups||{},b=String(n||"").replace(/ \([^)]*\)$/,"");return m[n]||m[b]||(LG==="en"?n:b)}
var CX=[["CAF Champions League","624"],["CAF Confederation Cup","627"],["Egypt League Cup","7808"],["Egypt Cup","553"],["Egyptian Super Cup","5595"],["Premier League","552"]];
function cd(s){if(LG==="en"||!s)return s;for(var i=0;i<CX.length;i++)if(s.indexOf(CX[i][0])===0)return (L.comps[CX[i][1]]||CX[i][0])+s.slice(CX[i][0].length).replace("Group Stage",LG==="ar"?"دور المجموعات":"phase de groupes");var u=s.split(" - ");u[0]=cup(u[0]);return u.join(" - ").replace(/Round of (\d+)/,LG==="ar"?"دور الـ$1":"1/$1 de finale")}
var RF={"Central Midfield":"Milieu central","Centre Back":"Défenseur central","Centre Forward":"Avant-centre","Goalkeeper":"Gardien","Left Forward":"Ailier gauche","Left Back":"Latéral gauche","Attacking Midfield":"Milieu offensif","Right Forward":"Ailier droit","Right Back":"Latéral droit","Defensive Midfield":"Milieu défensif","Coach":"Entraîneur","Assistant Coach":"Entraîneur adjoint","Secondary striker":"Second attaquant","Manager":"Manager"};
var X=window.FC({},LG);
function dt(s){try{return new Date(s).toLocaleDateString(LG==="ar"?"ar-EG-u-nu-latn":LG,{day:"numeric",month:"short",year:"numeric"})}catch(e){return s}}
/* a photograph shows only when one with permission is in /football/photos/ (see docs/PHOTOS.md); otherwise the club shirt */
function face(p,coach,color){$("pface").innerHTML=X.shirt(color,coach?"":p.num>0?p.num:"",108);
 fetch("/football/photos/photos.json").then(function(r){return r.ok?r.json():{}}).then(function(o){var x=o[p.id];if(!x||!/^[\w.-]+$/.test(x.file))return;var i=new Image();i.alt=$("pname").textContent;i.onload=function(){$("pface").appendChild(i);if(x.credit){var c=$("pcred");c.textContent="";var t=c;if(/^https:\/\//.test(x.link||"")){t=document.createElement("a");t.href=x.link;t.rel="noopener";t.target="_blank";t.style.color="inherit";c.appendChild(t)}t.textContent=x.credit}};i.src="/football/photos/"+x.file}).catch(function(){})}
function render(p,team,color){var nm=LG==="ar"?(p.name_ar||p.name):p.name,coach=p.pos===0;document.title=nm+" — "+document.title;
 $("pname").textContent=nm;face(p,coach,color);
 var role=LG==="ar"?(p.role_ar||p.role):LG==="fr"?(RF[p.role]||p.role):p.role;$("psub").textContent=(coach?L.coach:(role||""))+(team?" · "+team:"");
 var fx=[];if(!coach&&p.num>0)fx.push([p.num,L.num]);if(p.age)fx.push([p.age+" "+L.years,L.age]);if(p.nat)fx.push([(L.nats&&L.nats[p.nat])||p.nat,L.nat]);if(p.height)fx.push([p.height+" "+L.m,L.height]);
 if(p.foot)fx.push([(L.feet&&L.feet[p.foot])||p.foot,L.foot]);if(p.birth)fx.push([p.birth,L.born]);if(p.trophies_n)fx.push([p.trophies_n,L.trophies_n]);
 $("facts").innerHTML=fx.map(function(x){return "<div><b>"+esc(x[0])+"</b><span>"+esc(x[1])+"</span></div>"}).join("");
 $("season").innerHTML=p.stats.length?p.stats.map(function(s){return "<h3 style=\"margin:14px 0 0\">"+esc(cn(s.comp,cup(s.name)))+'</h3><div class="stg">'+s.items.filter(function(i){return !(i[0]==="Rating"&&!parseFloat(i[1]))}).map(function(i){return "<div><b>"+esc(X.val(i[1]))+"</b><span>"+esc(st(i[0]))+"</span></div>"}).join("")+"</div>"}).join(""):'<p class="sk">'+L.none+"</p>";
 $("last").innerHTML=p.last.length?p.last.map(function(g){var sc=g.hg==null?"":g.hg;return '<div><small class="d">'+dt(g.date)+'</small><span>'+esc(tn(g.home))+'</span><b>'+(g.hg==null?"":Math.round(g.hg))+'</b><i style="font-style:normal;color:var(--tmuted)">-</i><b>'+(g.ag==null?"":Math.round(g.ag))+'</b><span class="aw">'+esc(tn(g.away))+"</span><p>"+esc(cd(g.comp||""))+((g.stats=g.stats.filter(function(s){return s[0]})).length?" · "+g.stats.map(function(s){return esc(st(s[0]))+": "+esc(s[1])}).join(" · "):"")+"</p></div>"}).join(""):'<p class="sk">'+L.none+"</p>";
 $("trophies").innerHTML=p.trophies.length?p.trophies.map(function(t){return "<li><span>"+esc(cup(t[0]))+"</span><b>×"+esc(t[1])+"</b></li>"}).join(""):'<p class="sk">'+L.none+"</p>";
 $("moves").innerHTML=p.moves.length?p.moves.map(function(m){return "<li><span>"+esc(tn(m.team))+" <small>· "+esc((L.mv&&L.mv[m.title])||m.title||"")+(m.price?" · "+esc(m.price):"")+"</small></span><small>"+dt(m.date)+"</small></li>"}).join(""):'<p class="sk">'+L.none+"</p>"}
function go(){var q=new URLSearchParams(location.search),id=q.get("id"),t=q.get("t");var back=$("back");if(t)back.href=back.getAttribute("href")+"?id="+t;
 var api=window.TrioAcct&&window.TrioAcct.api?window.TrioAcct.api():Promise.resolve("https://trio.trioerp-corp.workers.dev");
 api.then(function(b){return Promise.all([fetch(b+"/fc/players-"+t).then(function(r){if(!r.ok)throw 0;return r.json()}),fetch(b+"/fc/teams").then(function(r){return r.ok?r.json():null}).catch(function(){return null}),fetch(b+"/fc/season").then(function(r){return r.ok?r.json():null}).catch(function(){return null})])}).then(function(x){
  if(x[1])Object.keys(x[1].teams).forEach(function(k){var tm=x[1].teams[k];TN[tm.name]=tm.name_ar;(tm.results||[]).forEach(function(r){TN[r.opp]=r.opp_ar})});
  var p=x[0].players[id];if(!p){$("pname").textContent=L.notfound;return}var tm=x[1]&&x[1].teams[t],sc=tm&&x[2]&&x[2].teams[tm.name];render(p,tm?(LG==="ar"?tm.name_ar:tm.name):"",sc&&sc.color);$("cmp").href=$("cmp").getAttribute("href")+"?a="+t+"-"+id}).catch(function(){$("pname").textContent=F.fail})}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();
})();
"""


def page(lg):
    x, s, f = T[lg], S[lg], FS[lg]
    pre = "" if lg == "ar" else "/" + lg
    js = JS.replace("__S__", json.dumps(s, ensure_ascii=False)).replace("__LG__", lg).replace("__F__", json.dumps(f, ensure_ascii=False))
    arrow = "→" if lg == "ar" else "←"
    body = (f'<section class="hero solo"><div class="tin"><div class="copy"><a id="back" href="{pre}/football/team/" style="color:var(--tsoft)">{arrow} {s["back"]}</a>'
            f'<div class="ph" style="margin-top:14px"><div class="face" id="pface"></div><div><h1 id="pname" style="margin:0">{f["load"]}</h1><div class="sub" id="psub"></div><div class="cred" id="pcred"></div></div></div></div></div></section>'
            f'<main class="sec"><div class="tin">'
            f'<div class="card line"><div class="facts" id="facts"></div><p style="margin:20px 0 0"><a class="tb outline" id="cmp" href="{pre}/football/compare/">{s["cmpb"]}</a></p></div>'
            f'<div class="card line"><h2>{s["season"]}</h2><div id="season"></div></div>'
            f'<div class="card cream"><h2>{s["last"]}</h2><div class="lm" id="last"></div></div>'
            f'<div class="two"><div class="card line"><h3>{s["trophies"]}</h3><ul class="plist" id="trophies"></ul></div>'
            f'<div class="card line"><h3>{s["moves"]}</h3><ul class="plist" id="moves"></ul></div></div>'
            f'<p class="fc-up" style="color:var(--tmuted)">{s["source"]}</p></div></main>{FC.tag()}<script>{js}</script>')
    h = head(lg, x, s["title"], s["desc"], "/football/player/", {"@context": "https://schema.org", "@type": "WebPage", "name": s["title"]})
    h = h.replace("</head>", f'<meta name="robots" content="noindex,follow"><style>{CSS}</style></head>')
    return h + nav(lg, x, "football", "/football/player/") + body + foot(x, lg)


if __name__ == "__main__":
    for lg in ("ar", "en", "fr"):
        d = (ROOT if lg == "ar" else ROOT / lg) / "football" / "player"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    print("ok")
