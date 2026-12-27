"""Football forecasts page: /football/ in Arabic, English and French (Trio colours).
The numbers come from the Worker (/fc/eg, /fc/season, /fc/league), refreshed several times a day by trio-core's football-data job.
Run: python tools/make_football_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_company_pages import SITE, T, head, nav  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402
import fc_shared as FC  # noqa: E402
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

M = {  # match centre, tables, leaders, transfers, news and the forecasts' record
    "ar": dict(title="الدوري المصري 2026-27: المباريات والترتيب والتوقعات | Trio",
               desc="جدول مباريات الدوري المصري والكؤوس وأبطال أفريقيا حتى نهاية الموسم، والترتيب والهدافون والتشكيلات والانتقالات، ونسبة فوز كل فريق في كل مباراة. يتحدث عدة مرات يوميًا.",
               h1="الدوري المصري: المباريات والترتيب والتوقعات", lead="كل مباريات الموسم وتفاصيلها، والهدافون والانتقالات، ونسبة فوز كل فريق في كل مباراة قادمة.",
               nav=[("matches", "المباريات"), ("table", "الترتيب"), ("leaders", "الأرقام"), ("strength", "قوة الفرق"), ("moves", "الانتقالات"), ("news", "الأخبار"), ("record", "سجل توقعاتنا")],
               club="ناديك", now="مباريات جارية الآن", club_p="اختر ناديك لتظهر مباراته القادمة هنا كل مرة.", club_s="اختر النادي", club_go="بطاقة النادي", club_next="المباراة القادمة", club_last="آخر نتيجة",
               mt="مباريات الموسم", prev="الجولة السابقة", nxt="الجولة التالية", coming="القادمة", finished="المنتهية", groups="المجموعات",
               tt="الترتيب", tabs=[("proj", "المتوقع"), ("all", "الحالي"), ("h", "على ملعبه"), ("a", "خارج ملعبه"), ("last", "آخر 5"), ("run", "صعوبة الباقي")],
               run_n="متوسط قوة المنافسين في المباريات الباقية من المرحلة الأولى. الأصعب أولًا.", run_c=("الباقي", "على ملعبه", "الصعوبة"), all_n="ترتيب المرحلة الأولى حتى الآن.",
               cols=("الفريق", "لعب", "ف", "ت", "خ", "له", "عليه", "نقاط"), lt="أرقام اللاعبين والأندية", l_p="اللاعبون", l_c="الأندية",
               ls={"Goals": "الأهداف", "Assists": "صناعة الأهداف", "Goals and Assists": "أهداف وصناعة", "Expected Goals": "الأهداف المتوقعة", "Expected Assists": "صناعة متوقعة", "365 Ratings": "تقييم 365", "Clean Sheets": "شباك نظيفة",
                   "Saves Per Game": "تصديات في المباراة", "Tackles Won Per Game": "افتكاك في المباراة", "Interceptions Per Game": "اعتراضات في المباراة", "Yellow Cards": "إنذارات", "Red Cards": "طرد",
                   "Goals Per Game": "أهداف في المباراة", "Conceded Per Game": "أهداف عليه في المباراة", "Possession": "الاستحواذ", "Corners Per Game": "ركنيات في المباراة"},
               cmp="قارن بين لاعبين", tr="الانتقالات والعقود", tr_all="كل الأندية", tk={"1": "انتقال", "2": "انتقال", "3": "إعارة", "4": "عودة من إعارة", "6": "مدرب جديد", "7": "رحيل مدرب", "8": "تمديد عقد"},
               free="بدون نادٍ", until="حتى", more="عرض المزيد", nw="آخر الأخبار", nw_n="العناوين من 365Scores، وتُفتح في موقعها.",
               rt="سجل توقعاتنا", r1="توقعنا الفائز أو التعادل في {hit} مباراة من {n} في الدوري هذا الموسم.", r2="وحين رجّحنا نتيجة بنسبة 50% أو أكثر، تحققت في {sh} مرة من {sn}.",
               r3="كل توقع محسوب من نتائج ما قبل أسبوع المباراة فقط.", rb="دقة النِّسب", rbn="خطأ التوقع (الأقل أفضل): نموذجنا {a}، ومن يكرر متوسط الدوري في كل مباراة {b}."),
    "en": dict(title="Egyptian Premier League 2026-27: fixtures, table and predictions | Trio",
               desc="Every Egyptian Premier League, cup and CAF fixture to the end of the season, with the table, top scorers, line-ups, transfers and each team's chances in every match. Updated several times a day.",
               h1="Egyptian Premier League: fixtures, table and predictions", lead="Every match of the season and its details, top scorers and transfers, and each team’s chances in every match to come.",
               nav=[("matches", "Matches"), ("table", "Table"), ("leaders", "Stats"), ("strength", "Team strength"), ("moves", "Transfers"), ("news", "News"), ("record", "Our record")],
               club="Your club", now="Being played now", club_p="Pick your club and its next match will show here every time.", club_s="Pick a club", club_go="Club card", club_next="Next match", club_last="Last result",
               mt="The season’s matches", prev="Previous round", nxt="Next round", coming="Coming up", finished="Finished", groups="Groups",
               tt="Table", tabs=[("proj", "Projected"), ("all", "Now"), ("h", "Home"), ("a", "Away"), ("last", "Last 5"), ("run", "Run-in")],
               run_n="Average strength of the opponents left in the first stage, hardest first.", run_c=("Left", "At home", "Difficulty"), all_n="First-stage table so far.",
               cols=("Team", "P", "W", "D", "L", "GF", "GA", "Pts"), lt="Player and club stats", l_p="Players", l_c="Clubs", ls={"365 Ratings": "365 rating"},
               cmp="Compare two players", tr="Transfers and contracts", tr_all="All clubs", tk={"1": "Transfer", "2": "Transfer", "3": "Loan", "4": "Back from loan", "6": "New coach", "7": "Coach left", "8": "New contract"},
               free="No club", until="until", more="Show more", nw="Latest news", nw_n="Headlines from 365Scores (in Arabic); they open on its site.",
               rt="Our forecasts’ record", r1="We called the winner or the draw in {hit} of {n} league matches this season.", r2="When we gave a result a chance of 50% or more, it happened {sh} times out of {sn}.",
               r3="Each forecast is worked out only from results before the week of the match.", rb="How good the odds are", rbn="Forecast error (lower is better): our model {a}, repeating the league average for every match {b}."),
    "fr": dict(title="Championnat d’Égypte 2026-27 : calendrier, classement et pronostics | Trio",
               desc="Tous les matchs du championnat d’Égypte, des coupes et des compétitions CAF jusqu’à la fin de la saison, avec classement, buteurs, compositions, transferts et probabilités de chaque match.",
               h1="Championnat d’Égypte : calendrier, classement et pronostics", lead="Tous les matchs de la saison et leurs détails, les buteurs et les transferts, et les chances de chaque équipe dans chaque match à venir.",
               nav=[("matches", "Matchs"), ("table", "Classement"), ("leaders", "Statistiques"), ("strength", "Force"), ("moves", "Transferts"), ("news", "Actualités"), ("record", "Notre bilan")],
               club="Votre club", now="Matchs en cours", club_p="Choisissez votre club : son prochain match s’affichera ici à chaque visite.", club_s="Choisir un club", club_go="Fiche du club", club_next="Prochain match", club_last="Dernier résultat",
               mt="Les matchs de la saison", prev="Journée précédente", nxt="Journée suivante", coming="À venir", finished="Terminés", groups="Groupes",
               tt="Classement", tabs=[("proj", "Projeté"), ("all", "Actuel"), ("h", "Domicile"), ("a", "Extérieur"), ("last", "5 derniers"), ("run", "Fin de parcours")],
               run_n="Force moyenne des adversaires restants de la première phase, du plus dur au plus facile.", run_c=("Restants", "À domicile", "Difficulté"), all_n="Classement de la première phase à ce jour.",
               cols=("Équipe", "J", "V", "N", "D", "BP", "BC", "Pts"), lt="Statistiques des joueurs et des clubs", l_p="Joueurs", l_c="Clubs",
               ls={"Goals": "Buts", "Assists": "Passes décisives", "Goals and Assists": "Buts et passes", "Expected Goals": "Buts attendus", "Expected Assists": "Passes attendues", "365 Ratings": "Note 365", "Clean Sheets": "Matchs sans encaisser",
                   "Saves Per Game": "Arrêts par match", "Tackles Won Per Game": "Tacles gagnés par match", "Interceptions Per Game": "Interceptions par match", "Yellow Cards": "Cartons jaunes", "Red Cards": "Cartons rouges",
                   "Goals Per Game": "Buts par match", "Conceded Per Game": "Encaissés par match", "Possession": "Possession", "Corners Per Game": "Corners par match"},
               cmp="Comparer deux joueurs", tr="Transferts et contrats", tr_all="Tous les clubs", tk={"1": "Transfert", "2": "Transfert", "3": "Prêt", "4": "Retour de prêt", "6": "Nouvel entraîneur", "7": "Départ d’entraîneur", "8": "Prolongation"},
               free="Sans club", until="jusqu’en", more="Afficher plus", nw="Dernières actualités", nw_n="Titres de 365Scores (en arabe), ouverts sur son site.",
               rt="Bilan de nos pronostics", r1="Nous avons trouvé le vainqueur ou le nul dans {hit} matchs de championnat sur {n} cette saison.", r2="Quand nous donnions 50 % ou plus à un résultat, il s’est produit {sh} fois sur {sn}.",
               r3="Chaque pronostic est calculé uniquement à partir des résultats antérieurs à la semaine du match.", rb="Qualité des probabilités", rbn="Erreur de prévision (plus bas = mieux) : notre modèle {a}, la moyenne du championnat répétée à chaque match {b}."),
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
.snav{position:sticky;top:0;z-index:5;background:var(--tband);box-shadow:0 1px 0 var(--tline);overflow-x:auto;scrollbar-width:none}.snav .tin{display:flex;gap:4px;padding-top:8px;padding-bottom:8px}
.snav a{white-space:nowrap;color:var(--tink);text-decoration:none;font-size:15px;font-weight:500;padding:9px 14px;border-radius:999px}.snav a:hover{background:#fff}
[id]{scroll-margin-top:80px}
.club{display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:center}.club p{margin:4px 0 12px;color:var(--tmuted)}.club .ctop{display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.lead2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:0 44px}.lrow{display:grid;grid-template-columns:26px 34px 1fr auto;gap:10px;align-items:center;padding:9px 0;border-bottom:1px solid var(--tline);font-size:16px}.lrow i{font-style:normal;color:var(--tmuted);font-variant-numeric:tabular-nums}.lrow small{display:block;color:var(--tmuted);font-size:13px}.lrow b{font-size:19px;font-variant-numeric:tabular-nums}
.trow{display:grid;grid-template-columns:110px 1fr auto;gap:14px;align-items:baseline;padding:11px 0;border-bottom:1px solid var(--tline);font-size:16px}.trow small{color:var(--tmuted);font-size:13.5px}.trow span b{font-weight:600}
.nw2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:0 44px}.nw2 a{display:block;padding:13px 0;border-bottom:1px solid var(--tline);color:var(--tink);text-decoration:none;line-height:1.6;font-size:16px}.nw2 a:hover{color:var(--tbrand)}.nw2 small{display:block;color:var(--tmuted);font-size:13px}
.diff{display:inline-block;min-width:58px;border-radius:8px;padding:4px 8px;font-weight:600}
.recd{font-size:20px;line-height:1.8;max-width:62ch}.recd b{font-size:26px}
@media(max-width:760px){.club{grid-template-columns:1fr}.club .shirt{display:none}.trow{grid-template-columns:1fr auto}.trow>small:first-child{grid-column:1/-1}}
@media(max-width:900px){.mc{border-radius:20px}.chart{height:240px}}
"""

JS = r"""
(function(){
var L=__S__,LG="__LG__",C=__C__,F=FC(C,LG),$=F.$,esc=F.esc,S,E,G;
function nm(o,k){return F.ar?(o[k+"_ar"]||o[k]):o[k]}
function f1(x){return (LG==="fr"?String(x).replace(".",","):x)+(LG==="fr"?" %":"%")}
function heat(v){var a=Math.min(1,v/100);return "background:rgba(60,194,181,"+(0.06+a*0.5).toFixed(2)+")"}
function proj(e){var h='<table class="fc"><thead><tr><th></th><th class="l">'+L.c_team+'</th><th>'+L.c_p+'</th><th>'+L.c_pts+'</th><th>'+L.c_form+'</th><th>'+L.c_xp+'</th><th>'+L.c_first+'</th><th>'+L.c_top4+'</th><th>'+L.c_rel+'</th></tr></thead><tbody>';
 e.table.forEach(function(t,i){var fm=t.form.split("").map(function(c){return '<i class="'+c+'">'+L.form_map[c]+'</i>'}).join("");
  h+='<tr><td class="n">'+(i+1)+'</td><td class="tm">'+(t.id?'<a href="'+(LG==="ar"?"":"/"+LG)+'/football/team/?id='+t.id+'" style="color:inherit">'+esc(nm(t,"team"))+'</a>':esc(nm(t,"team")))+'</td><td>'+t.played+'</td><td><b>'+t.pts+'</b></td><td><span class="frm">'+fm+'</span></td><td>'+(t.exp_pts1!=null?t.exp_pts1:t.exp_pts)+'</td>'+
   '<td class="p" style="'+heat(t.p_first)+'">'+f1(t.p_first)+'</td><td class="p" style="'+heat(t.p_top6!=null?t.p_top6:t.p_top4)+'">'+f1(t.p_top6!=null?t.p_top6:t.p_top4)+'</td><td class="p" style="'+(t.p_releg>0?"background:rgba(201,80,79,"+(0.06+Math.min(1,t.p_releg/100)*0.45).toFixed(2)+")":"")+'">'+f1(t.p_releg)+'</td></tr>'});
 return h+'</tbody></table>'}
var COL=["#04203f","#3cc2b5","#17698f"],sel=[];
function chart(e){var W=Math.max(280,$("curve").clientWidth||900),H=innerWidth<900?240:300,pl=LG==="ar"?14:44,pr=LG==="ar"?44:14,pt=14,pb=28,ws=e.weeks,n=ws.length;if(n<2){$("curve").innerHTML="";return}
 var ts=sel.map(function(k){return e.table.filter(function(t){return t.team===k})[0]}).filter(Boolean),all=[];ts.forEach(function(t){all=all.concat(t.curve)});
 var lo=Math.min.apply(null,all.concat([0]))-0.1,hi=Math.max.apply(null,all.concat([0]))+0.1;
 var x=function(i){var r=i/(n-1);return LG==="ar"?W-pr-r*(W-pl-pr):pl+r*(W-pl-pr)},y=function(v){return pt+(hi-v)/(hi-lo)*(H-pt-pb)};
 var s='<svg class="chart" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" role="img" aria-label="'+esc(L.curve)+'">';
 [lo,0,hi].forEach(function(v){var yy=y(v);s+='<line x1="'+pl+'" x2="'+(W-pr)+'" y1="'+yy+'" y2="'+yy+'" stroke="'+(v===0?"#b9c7d6":"#edf1f5")+'" stroke-width="1"/><text x="'+(LG==="ar"?W-4:4)+'" y="'+(yy-4)+'" style="direction:ltr" text-anchor="'+(LG==="ar"?"end":"start")+'">'+(v>0?"+":"")+v.toFixed(1)+'</text>'});
 [0,Math.floor((n-1)/2),n-1].forEach(function(i,j){var an=j===1?"middle":((j===0)===(LG!=="ar")?"start":"end");s+='<text x="'+x(i)+'" y="'+(H-8)+'" style="direction:ltr" text-anchor="'+an+'">'+ws[i].slice(5)+'</text>'});
 ts.forEach(function(t,k){s+='<polyline fill="none" stroke="'+COL[k]+'" stroke-width="2.5" stroke-linejoin="round" points="'+t.curve.map(function(v,i){return x(i).toFixed(1)+","+y(v).toFixed(1)}).join(" ")+'"/>'});
 $("curve").innerHTML=s+'</svg><div class="legend">'+ts.map(function(t,k){return '<span><i style="background:'+COL[k]+'"></i>'+esc(nm(t,"team"))+'</span>'}).join("")+'</div>'}
function picks(e){var o=e.table.map(function(t){return '<option value="'+esc(t.team)+'">'+esc(nm(t,"team"))+'</option>'}).join("");
 sel=e.table.slice(0,3).map(function(t){return t.team});
 $("pick").innerHTML=sel.map(function(v,k){return '<select data-k="'+k+'" aria-label="'+esc(L.c_team)+'">'+o+'</select>'}).join("");
 [].forEach.call($("pick").querySelectorAll("select"),function(s){s.value=sel[+s.dataset.k];s.onchange=function(){sel[+s.dataset.k]=s.value;chart(e)}});chart(e)}

function club(){var t=F.fav(),o=Object.keys(S.teams).filter(function(k){return S.teams[k].id}).sort(function(a,b){return F.nm(a).localeCompare(F.nm(b))});if(t&&!F.tid(t))t=null;
 $("clubsel").innerHTML='<option value="">'+esc(L.club_s)+"</option>"+o.map(function(k){return '<option value="'+esc(k)+'"'+(k===t?" selected":"")+">"+esc(F.nm(k))+"</option>"}).join("");
 $("clubsel").onchange=function(){F.fav(this.value||null);club()};
 $("clubshirt").innerHTML=F.shirt(t&&S.teams[t].color,"",84);$("clubgo").style.display=t?"":"none";if(!t){$("clubout").innerHTML="<p>"+esc(L.club_p)+"</p>";return}
 $("clubgo").href=F.pre+"team/?id="+F.tid(t);var g=S.of[t],n=g.filter(function(x){return !F.done(x)&&!x.pp})[0],l=g.filter(F.done).slice(-1)[0];
 $("clubout").innerHTML=(n?'<div class="mday">'+esc(L.club_next)+" · "+F.day(n.d)+"</div>"+F.row(n,{me:t}):"")+(l?'<div class="mday">'+esc(L.club_last)+" · "+F.day(l.d)+"</div>"+F.row(l,{me:t}):"")}
function mini(rows){var c=L.cols;return '<table class="mini"><thead><tr>'+[c[0],c[1],c[2],c[3],c[4],c[7]].map(function(x){return "<th>"+esc(x)+"</th>"}).join("")+"</tr></thead><tbody>"+rows.map(function(r){return "<tr><td>"+F.tlink(r.t)+"</td><td>"+r.p+"</td><td>"+r.w+"</td><td>"+r.d+"</td><td>"+r.l+"</td><td><b>"+r.pts+"</b></td></tr>"}).join("")+"</tbody></table>"}
function matches(k){var gs=S.games.filter(function(g){return g.c===k}).sort(function(a,b){return (a.pp||0)-(b.pp||0)||(a.d<b.d?-1:1)}),box=$("mlist");
 if(k==="eg.1"){var rs=[];gs.forEach(function(g){var r=+g.r;if(r&&rs.indexOf(r)<0)rs.push(r)});rs.sort(function(a,b){return a-b});
  var nx=gs.filter(function(g){return !F.done(g)&&!g.pp})[0],i=nx?rs.indexOf(+nx.r):rs.length-1;
  var show=function(){box.innerHTML='<div class="pager"><button type="button" aria-label="'+esc(L.prev)+'"'+(i<=0?" disabled":"")+">"+(F.ar?"›":"‹")+"</button><b>"+esc(C.round)+" "+rs[i]+'</b><button type="button" aria-label="'+esc(L.nxt)+'"'+(i>=rs.length-1?" disabled":"")+">"+(F.ar?"‹":"›")+"</button></div>"+F.list(gs.filter(function(g){return +g.r===rs[i]}),{nocomp:1});
   var b=box.querySelectorAll(".pager button");b[0].onclick=function(){i--;show()};b[1].onclick=function(){i++;show()}};show();return}
 var t=S.tables[k]||[],up=gs.filter(function(g){return !F.done(g)}),dn=gs.filter(F.done).reverse();
 box.innerHTML=(t.length?'<div class="gt">'+t.map(function(g){var ts=g.map(function(r){return r.t}),q=gs.filter(function(m){return /^Group [A-Z]$/.test(m.s||"")&&ts.indexOf(m.h)>-1&&ts.indexOf(m.a)>-1})[0];return "<div>"+(q?"<h4>"+esc(F.stage({s:q.s,c:q.c}))+"</h4>":"")+mini(g)+"</div>"}).join("")+"</div>":"")+"<h3>"+esc(L.coming)+"</h3>"+F.list(up,{nocomp:1})+(dn.length?'<h3 style="margin-top:30px">'+esc(L.finished)+"</h3>"+F.list(dn,{nocomp:1}):"")}
function tables(k){var box=$("tbl"),lg=S.games.filter(function(g){return g.c==="eg.1"}),dn=lg.filter(F.done),c=L.cols,note="";
 if(k==="proj"){box.innerHTML=proj(E);$("tnote").textContent=L.tbl_sub;return}
 if(k==="run"){var r=E.table.map(function(t){var q=(S.of[t.team]||[]).filter(function(g){return g.c==="eg.1"&&!F.done(g)}),h=q.filter(function(g){return g.h===t.team}).length;
   return{t:t.team,n:q.length,h:h,v:q.length?q.reduce(function(s,g){return s+(S.teams[g.h===t.team?g.a:g.h].q||0)},0)/q.length:0}}).sort(function(a,b){return b.v-a.v});var mx=Math.max.apply(null,r.map(function(x){return Math.abs(x.v)}))||1;
  box.innerHTML='<table class="fc" style="min-width:0"><thead><tr><th></th><th class="l">'+c[0]+"</th>"+L.run_c.map(function(x){return "<th>"+esc(x)+"</th>"}).join("")+"</tr></thead><tbody>"+r.map(function(x,i){return '<tr><td class="n">'+(i+1)+'</td><td class="tm">'+F.tlink(x.t)+"</td><td>"+x.n+"</td><td>"+x.h+'</td><td><span class="diff" dir="ltr" style="background:rgba('+(x.v>0?"201,80,79":"60,194,181")+","+(0.08+Math.abs(x.v)/mx*0.42).toFixed(2)+')">'+(x.v>0?"+":"")+x.v.toFixed(2)+"</span></td></tr>"}).join("")+"</tbody></table>";$("tnote").textContent=L.run_n;return}
 var rows;if(k==="last"){rows=F.table([],"");rows.forEach(function(x){S.of[x.t].filter(function(g){return g.c==="eg.1"&&F.done(g)}).slice(-5).forEach(function(g){var h=g.h===x.t,a=h?g.hg:g.ag,b=h?g.ag:g.hg;x.p++;x.gf+=a;x.ga+=b;if(a>b){x.w++;x.pts+=3}else if(a===b){x.d++;x.pts++}else x.l++})});rows.sort(function(a,b){return b.pts-a.pts||(b.gf-b.ga)-(a.gf-a.ga)||b.gf-a.gf})}
 else rows=F.table(dn,k==="all"?"":k);
 box.innerHTML='<table class="fc"><thead><tr><th></th><th class="l">'+c[0]+"</th>"+c.slice(1).map(function(x){return "<th>"+esc(x)+"</th>"}).join("")+"<th>"+esc(L.c_form)+"</th></tr></thead><tbody>"+rows.map(function(x,i){var fm=F.form(x.t,5,function(g){return g.c==="eg.1"&&(k==="h"?g.h===x.t:k==="a"?g.a===x.t:true)});
  return '<tr><td class="n">'+(i+1)+'</td><td class="tm">'+F.tlink(x.t)+"</td><td>"+x.p+"</td><td>"+x.w+"</td><td>"+x.d+"</td><td>"+x.l+"</td><td>"+x.gf+"</td><td>"+x.ga+"</td><td><b>"+x.pts+"</b></td><td>"+F.dots(fm)+"</td></tr>"}).join("")+"</tbody></table>";$("tnote").textContent=k==="all"?L.all_n:""}
function leaders(){var ld=G&&G.leaders;if(!ld){$("leaders").style.display="none";return}
 var P=["Goals","Assists","Goals and Assists","365 Ratings","Expected Goals","Expected Assists","Clean Sheets","Saves Per Game","Tackles Won Per Game","Interceptions Per Game","Yellow Cards","Red Cards"],K=["Goals Per Game","Conceded Per Game","Clean Sheets","Possession","Corners Per Game","Yellow Cards","Red Cards"],part="players";
 var byId={};Object.keys(S.teams).forEach(function(t){if(S.teams[t].id)byId[S.teams[t].id]=t});
 var show=function(k){var r=(ld[part][k]||[]).slice(0,part==="players"?10:20),h=r.map(function(x,i){var t=byId[x.team],n=F.ar?x.ar:x.en;
   return '<div class="lrow"><i>'+(i+1)+"</i>"+F.shirt(t&&S.teams[t].color,"",32)+"<span>"+(part==="players"?F.plink(x.id,t&&x.team,n)+"<small>"+esc(t?F.nm(t):"")+"</small>":(t?F.tlink(t):esc(n)))+"</span><b>"+esc(x.v)+"</b></div>"}),m=Math.ceil(h.length/2);
  $("lout").innerHTML='<div class="lead2"><div>'+h.slice(0,m).join("")+"</div><div>"+h.slice(m).join("")+"</div></div>"};
 var kinds=function(){var a=(part==="players"?P:K).filter(function(k){return ld[part][k]&&ld[part][k].length});F.chips($("lkind"),a.map(function(k){return [k,L.ls[k]||k]}),a[0],show);show(a[0])};
 F.chips($("lpart"),[["players",L.l_p],["clubs",L.l_c]],"players",function(k){part=k;kinds()});kinds()}
function moves(){var t=G&&G.transfers;if(!t||!t.length){$("moves").style.display="none";return}
 var ids={};Object.keys(S.teams).forEach(function(k){if(S.teams[k].id)ids[S.teams[k].id]=k});var n=15,c="";
 var side=function(x){return x[0]&&ids[x[0]]?F.tlink(ids[x[0]]):esc(x[0]===13784?L.free:(F.ar?x[2]:x[1])||L.free)};
 var show=function(){var r=t.filter(function(x){return x.sure!==false&&(!c||x.from[0]==c||x.to[0]==c)});$("mout").innerHTML=r.slice(0,n).map(function(x){var k=String(x.k),mine=ids[x.to[0]]?x.to[0]:ids[x.from[0]]?x.from[0]:0;
   return '<div class="trow"><small>'+F.fmt(x.date,{day:"numeric",month:"short",year:"numeric"})+"</small><span><b>"+esc(F.ar?x.ar:x.en)+"</b><small> · "+(k==="8"?side(x.to):k==="7"?side(x.from):side(x.from)+(F.ar?" ← ":" → ")+side(x.to))+"</small></span><small>"+esc(L.tk[k]||L.tk["1"])+(x.price?" · "+'<span dir="ltr">'+esc(x.price)+"</span>":"")+(x.until?" · "+esc(L.until)+" "+esc(x.until):"")+"</small></div>"}).join("")||'<p class="sk">'+esc(C.none)+"</p>";
  $("mmore").style.display=r.length>n?"":"none"};
 $("mclub").innerHTML='<option value="">'+esc(L.tr_all)+"</option>"+Object.keys(ids).sort(function(a,b){return F.nm(ids[a]).localeCompare(F.nm(ids[b]))}).map(function(i){return '<option value="'+i+'">'+esc(F.nm(ids[i]))+"</option>"}).join("");
 $("mclub").onchange=function(){c=this.value;n=15;show()};$("mmore").onclick=function(){n+=20;show()};show()}
function news(){var n=G&&G.news;if(!n||!n.length){$("news").style.display="none";return}
 $("nout").innerHTML=n.filter(function(x){return /^https:\/\//.test(x.url||"")}).slice(0,10).map(function(x){return '<a href="'+esc(x.url)+'" target="_blank" rel="noopener nofollow">'+esc(x.title)+"<small>"+esc(x.source||"")+" · "+F.fmt(x.date,{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})+"</small></a>"}).join("")}
function record(){var t=S.track;if(!t||t.n<20){$("record").style.display="none";return}var fill=function(s,o){return esc(s).replace(/\{(\w+)\}/g,function(_,k){return "<b>"+o[k]+"</b>"})};
 $("rout").innerHTML='<p class="recd">'+fill(L.r1,{hit:t.hit,n:t.n})+(t.sure_n>=8?"<br>"+fill(L.r2,{sh:t.sure_hit,sn:t.sure_n}):"")+'</p><p class="fc-src">'+esc(L.r3)+" "+esc(L.rbn).replace("{a}",'<b dir="ltr">'+t.rps+"</b>").replace("{b}",'<b dir="ltr">'+t.rps_base+"</b>")+"</p>"}
F.ready(function(){Promise.all([F.season(),F.get("eg"),F.get("league",1)]).then(function(x){S=x[0];E=x[1];G=x[2];
  $("upd").textContent=L.upd+": "+F.fmt(E.updated.replace("Z","").slice(0,16),{weekday:"short",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"});
  club();var cs=["eg.1","caf.cl","caf.cc","eg.cup","eg.lcup","eg.super"].filter(function(k){return S.games.some(function(g){return g.c===k})});
  F.chips($("mcomp"),cs.map(function(k){return [k,C.comps[k]]}),"eg.1",matches);matches("eg.1");var now=function(){var a=S.games.filter(function(g){return g.lv});$("livec").style.display=a.length?"":"none";$("live").innerHTML=a.map(function(g){return F.row(g)}).join("");club()};F.live(now);
  F.chips($("ttab"),L.tabs,"proj",tables);tables("proj");picks(E);leaders();moves();news();record()}).catch(function(e){$("mlist").innerHTML='<p class="sk">'+esc(C.fail)+"</p>";$("tbl").innerHTML="";$("upd").textContent=C.fail;if(window.console)console.error(e)})});
})();
"""


def page(lg):
    x, s = T[lg], {**S[lg], **M[lg]}
    pre = "" if lg == "ar" else "/" + lg
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": s["h1"], "description": s["desc"], "url": f"{SITE}{pre}/football/",
          "inLanguage": lg, "publisher": {"@id": f"{SITE}/#org"}}
    how = "".join(f"<li>{ico('check', 'ti s')}<span>{h}</span></li>" for h in s["how"])
    js = (JS.replace("__S__", json.dumps(s, ensure_ascii=False)).replace("__LG__", lg).replace("__C__", json.dumps(FC.C[lg], ensure_ascii=False)))
    wa = f"https://wa.me/201228827915?text={s['cta_t']}"
    sk = f'<p class="sk">{s["load"]}</p>'
    body = (f'<section class="hero solo"><div class="tin"><div class="copy"><h1>{s["h1"]}</h1><p>{s["lead"]}</p><p class="fc-up" id="upd">{s["load"]}</p></div></div></section>'
            f'<nav class="snav" aria-label="{s["h1"]}"><div class="tin">{"".join(f"""<a href="#{k}">{t}</a>""" for k, t in s["nav"])}</div></nav>'
            f'<main class="sec"><div class="tin">'
            f'<div class="card line" id="livec" style="display:none"><h2>{s["now"]}</h2><div id="live"></div></div>'
            f'<div class="card cream club"><div id="clubshirt"></div><div><div class="ctop"><h3 style="margin:0">{s["club"]}</h3><select class="fselect" id="clubsel" aria-label="{s["club"]}"></select><a class="tb outline" id="clubgo" href="#" style="display:none">{s["club_go"]}</a></div><div id="clubout"></div></div></div>'
            f'<div class="card line" id="matches"><h2>{s["mt"]}</h2><div class="chips" id="mcomp"></div><div id="mlist">{sk}</div></div>'
            f'<div class="card line" id="table"><h2>{s["tt"]}</h2><div class="chips" id="ttab"></div><p class="fc-src" id="tnote"></p><div class="fc-wrap" id="tbl">{sk}</div></div>'
            f'<div class="card line" id="leaders"><h2>{s["lt"]}</h2><div class="chips" id="lpart" style="margin-bottom:10px"></div><div class="chips" id="lkind"></div><div id="lout">{sk}</div><p style="margin:22px 0 0"><a class="tb outline" href="{pre}/football/compare/">{s["cmp"]}</a></p></div>'
            f'<div class="card line" id="strength"><span class="eb">{ico("chart", "ti s")}{s["curve_sub"]}</span><h2>{s["curve"]}</h2><div class="pick" id="pick"></div><div id="curve"></div></div>'
            f'<div class="card line" id="moves"><h2>{s["tr"]}</h2><select class="fselect" id="mclub" aria-label="{s["tr_all"]}"></select><div id="mout">{sk}</div><p style="margin:18px 0 0"><button type="button" class="tb outline" id="mmore">{s["more"]}</button></p></div>'
            f'<div class="card cream" id="news"><h2>{s["nw"]}</h2><p class="fc-src">{s["nw_n"]}</p><div class="nw2" id="nout"></div></div>'
            f'<div class="card line" id="record"><h2>{s["rt"]}</h2><div id="rout"></div></div>'
            f'<div class="card navy"><h3>{s["how_t"]}</h3><ul class="tk how">{how}</ul></div>'
            f'<div class="card navy cap"><div><h2>{s["cta_t"]}</h2><p>{s["cta"]}</p></div><div><a class="tb light" href="{wa}" rel="noopener">{s["cta_b"]}</a></div></div>'
            f'<p class="fc-src">{FC.C[lg]["src"]}</p></div></main>{FC.tag()}<script>{js}</script>')
    h = head(lg, x, s["title"], s["desc"], "/football/", ld).replace("</head>", f"<style>{CSS}{FC.CSS}</style></head>")
    return h + nav(lg, x, "football", "/football/") + body + foot(x, lg)


if __name__ == "__main__":
    FC.write()
    for lg in ("ar", "en", "fr"):
        d = (ROOT if lg == "ar" else ROOT / lg) / "football"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    print("ok")
