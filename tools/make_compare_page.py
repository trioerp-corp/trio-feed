"""Two players side by side: /football/compare/?a=<team>-<player>&b=<team>-<player> in Arabic, English and French.
Read from the Worker (/fc/season, /fc/players-<team>). Run after make_player_page.py: python tools/make_compare_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fc_shared as FC  # noqa: E402
from make_company_pages import SITE, T, head, nav  # noqa: E402
from make_football_page import CSS as FCSS  # noqa: E402
from make_player_page import S as PS  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402
from trio_ui import foot  # noqa: E402

S = {
    "ar": dict(title="قارن بين لاعبين في الدوري المصري | Trio", desc="اختر أي لاعبين في الدوري المصري وقارن أهدافهما وصناعتهما وتقييمهما هذا الموسم.", h1="قارن بين لاعبين", lead="اختر النادي ثم اللاعب في كل جانب.", back="قسم الكرة",
               team="النادي", player="اللاعب", comp="البطولة", age="العمر", height="الطول (م)", tro="البطولات", none="لا توجد أرقام للاعبين معًا في هذه البطولة."),
    "en": dict(title="Compare two Egyptian Premier League players | Trio", desc="Pick any two Egyptian Premier League players and compare their goals, assists and ratings this season.", h1="Compare two players", lead="Pick a club, then a player, on each side.", back="Football",
               team="Club", player="Player", comp="Competition", age="Age", height="Height (m)", tro="Trophies", none="No figures for both players in this competition."),
    "fr": dict(title="Comparer deux joueurs du championnat d’Égypte | Trio", desc="Choisissez deux joueurs du championnat d’Égypte et comparez leurs buts, passes et notes cette saison.", h1="Comparer deux joueurs", lead="Choisissez un club puis un joueur de chaque côté.", back="Football",
               team="Club", player="Joueur", comp="Compétition", age="Âge", height="Taille (m)", tro="Titres", none="Aucun chiffre commun dans cette compétition."),
}
CSS = FCSS + FC.CSS + """
.two2{display:grid;grid-template-columns:1fr 1fr;gap:24px}.two2 .cside{display:grid;gap:12px;justify-items:center;text-align:center;min-width:0}.two2 select{width:100%;max-width:330px}.two2 h3{margin:4px 0 0;font-size:22px}.two2 a{color:inherit}
.cx{max-width:820px;margin:auto}.cx>div{display:grid;grid-template-columns:1fr minmax(120px,240px) 1fr;gap:14px;align-items:center;padding:12px 0;border-bottom:1px solid var(--tline);text-align:center}.cx b{font-size:20px;font-variant-numeric:tabular-nums;border-radius:12px;padding:5px 0}.cx b.on{background:rgba(60,194,181,.28)}.cx span{color:var(--tmuted);font-size:15px}
@media(max-width:760px){.two2{gap:12px}}
"""
JS = r"""
(function(){
var L=__S__,P=__P__,LG="__LG__",C=__C__,F=FC(C,LG),$=F.$,esc=F.esc,S,sel={a:[0,0],b:[0,0]},rec={},comp="552",LOW={"Yellow Cards":1,"Red Cards":1,"Goals Conceded":1,"Big Chances Missed":1,"Shots Off Target":1},SKIP={"Appearances":1,"Shots Off Target":1,"Goals Conceded":1};
function st(n){return (P.st&&P.st[n])||n}
function nm(p){return F.ar?(p.name_ar||p.name):p.name}
function load(t){return rec[t]?Promise.resolve(rec[t]):F.get("players-"+t).then(function(d){return rec[t]=d.players})}
function get(k){var s=sel[k];return rec[s[0]]&&rec[s[0]][s[1]]}
function fill(k){var s=sel[k];return load(s[0]).then(function(d){var ps=Object.keys(d).map(function(i){return d[i]}).filter(function(p){return p.pos>0}).sort(function(x,y){return x.pos-y.pos||(x.num||99)-(y.num||99)});
 if(!d[s[1]]){var best=ps.slice().sort(function(x,y){return g(y)-g(x)})[0];s[1]=best?best.id:0}
 $("p"+k).innerHTML=ps.map(function(p){return '<option value="'+p.id+'"'+(p.id==s[1]?" selected":"")+">"+esc((p.num?p.num+". ":"")+nm(p))+"</option>"}).join("")})}
function g(p){var s=p.stats.filter(function(x){return x.comp===552})[0],v=0;if(s)s.items.forEach(function(i){if(i[0]==="Goals"||i[0]==="Assists")v+=parseFloat(i[1])||0});return v}
function items(p){var s=p.stats.filter(function(x){return String(x.comp)===comp})[0],o={};if(s)s.items.forEach(function(i){if(!(i[0]==="Rating"&&!parseFloat(i[1])))o[i[0]]=F.val(i[1])});return o}
function draw(){var a=get("a"),b=get("b");if(!a||!b)return;history.replaceState(null,"","?a="+sel.a.join("-")+"&b="+sel.b.join("-"));
 ["a","b"].forEach(function(k){var p=get(k),t=Object.keys(S.teams).filter(function(n){return S.teams[n].id==sel[k][0]})[0];$("s"+k).innerHTML=F.shirt(t&&S.teams[t].color,p.num,110)+"<h3>"+F.plink(p.id,sel[k][0],nm(p))+"</h3><small>"+esc((F.ar?p.role_ar:p.role)||"")+"</small>"});
 var cs={},ord=[];[a,b].forEach(function(p){p.stats.forEach(function(s){cs[s.comp]=(cs[s.comp]||0)+1;if(ord.indexOf(s.comp)<0)ord.push(s.comp)})});ord=ord.filter(function(c){return cs[c]===2});if(ord.indexOf(+comp)<0&&ord.length)comp=String(ord[0]);
 var name=function(c){return (P.comps&&P.comps[c])||(a.stats.filter(function(s){return s.comp===c})[0]||{}).name};
 $("comp").innerHTML=ord.map(function(c){return '<option value="'+c+'"'+(String(c)===comp?" selected":"")+">"+esc(name(c))+"</option>"}).join("");
 var x=items(a),y=items(b),r=[[L.age,a.age,b.age,0],[L.height,a.height,b.height,0],[L.tro,a.trophies_n,b.trophies_n,1]];
 Object.keys(x).concat(Object.keys(y)).filter(function(k,i,z){return z.indexOf(k)===i}).forEach(function(k){r.push([st(k),x[k],y[k],SKIP[k]?0:LOW[k]?-1:1])});
 $("out").innerHTML=(ord.length?"":'<p class="sk">'+esc(L.none)+"</p>")+r.filter(function(q){return q[1]!=null||q[2]!=null}).map(function(q){var u=parseFloat(q[1])||0,v=parseFloat(q[2])||0,w=q[3]*(u-v);return '<div><b dir="ltr" class="'+(w>0?"on":"")+'">'+esc(q[1]==null?"-":q[1])+"</b><span>"+esc(q[0])+'</span><b dir="ltr" class="'+(w<0?"on":"")+'">'+esc(q[2]==null?"-":q[2])+"</b></div>"}).join("")}
F.ready(function(){F.season().then(function(s){S=s;var q=new URLSearchParams(location.search),ts=Object.keys(S.teams).filter(function(n){return S.teams[n].id}).sort(function(a,b){return F.nm(a).localeCompare(F.nm(b))}),def=[8200,8201];
 ["a","b"].forEach(function(k,i){var m=/^(\d+)-(\d+)$/.exec(q.get(k)||"");sel[k]=m?[+m[1],+m[2]]:[def[i],0];if(k==="b"&&!m&&sel.a[0]===sel.b[0])sel.b=[8200,0];
  if(!ts.some(function(n){return S.teams[n].id===sel[k][0]}))sel[k]=[S.teams[ts[i]].id,0];
  $("t"+k).innerHTML=ts.map(function(n){return '<option value="'+S.teams[n].id+'"'+(S.teams[n].id===sel[k][0]?" selected":"")+">"+esc(F.nm(n))+"</option>"}).join("");
  $("t"+k).onchange=function(){sel[k]=[+this.value,0];fill(k).then(draw)};$("p"+k).onchange=function(){sel[k][1]=+this.value;draw()}});
 $("comp").onchange=function(){comp=this.value;draw()};return Promise.all([fill("a"),fill("b")]).then(draw)}).catch(function(e){$("out").innerHTML='<p class="sk">'+esc(C.fail)+"</p>";if(window.console)console.error(e)})});
})();
"""


def page(lg):
    x, s, p = T[lg], S[lg], PS[lg]
    pre = "" if lg == "ar" else "/" + lg
    js = (JS.replace("__S__", json.dumps(s, ensure_ascii=False)).replace("__P__", json.dumps(dict(st=p["st"], comps=p.get("comps", {})), ensure_ascii=False))
          .replace("__LG__", lg).replace("__C__", json.dumps(FC.C[lg], ensure_ascii=False)))
    side = lambda k: (f'<div class="cside"><div id="s{k}" class="cside"></div><select class="fselect" id="t{k}" aria-label="{s["team"]}"></select>'  # noqa: E731
                      f'<select class="fselect" id="p{k}" aria-label="{s["player"]}"></select></div>')
    body = (f'<section class="hero solo"><div class="tin"><div class="copy"><a href="{pre}/football/" style="color:var(--tsoft)">{"→" if lg == "ar" else "←"} {s["back"]}</a><h1 style="margin-top:14px">{s["h1"]}</h1><p>{s["lead"]}</p></div></div></section>'
            f'<main class="sec"><div class="tin"><div class="card line"><div class="two2">{side("a")}{side("b")}</div></div>'
            f'<div class="card line"><select class="fselect" id="comp" aria-label="{s["comp"]}"></select><div class="cx" id="out" style="margin-top:14px"><p class="sk">{FC.C[lg]["load"]}</p></div></div>'
            f'<p class="fc-src">{FC.C[lg]["src"]}</p></div></main>{FC.tag()}<script>{js}</script>')
    h = head(lg, x, s["title"], s["desc"], "/football/compare/", {"@context": "https://schema.org", "@type": "WebPage", "name": s["h1"], "url": f"{SITE}{pre}/football/compare/"})
    return h.replace("</head>", f"<style>{CSS}</style></head>") + nav(lg, x, "football", "/football/compare/") + body + foot(x, lg)


if __name__ == "__main__":
    for lg in ("ar", "en", "fr"):
        d = (ROOT if lg == "ar" else ROOT / lg) / "football" / "compare"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    print("ok")
