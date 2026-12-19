"""The company site: / (Trio), /erp/ (Trio ERP — coming soon), /services/ (financial services, data and sports analytics),
in Arabic, English and French. The program Trio Business lives at /business/. Run: python tools/make_company_pages.py"""
import html
import json
import pathlib
import re
import sys
import datetime as dt
from urllib.parse import quote

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_seo_pages import CSS, ROOT, SITE  # noqa: E402

WA = "201228827915"
SAME = ["https://www.instagram.com/trio.erp/", "https://www.facebook.com/profile.php?id=61596978482933"]
E = html.escape

T = {
    "ar": dict(
        dir="rtl", menu="القائمة", signin="تسجيل الدخول", me="حسابي", new="إنشاء حساب", nav=["الرئيسية", "Trio Business", "Trio ERP", "الخدمات المالية والتحليل"], soon="قريبًا", now="متاح الآن", more="اعرف أكثر",
        ask="تواصل على واتساب", foot="© Trio — حلول برمجية ومالية للمنشآت والشركات",
        home=dict(
            title="Trio — حلول برمجية ومالية للمنشآت والشركات | برنامج تريو",
            desc="Trio شركة حلول برمجية ومالية: Trio Business لإدارة المبيعات والمخازن والحسابات في المنشآت الصغيرة، وTrio ERP للشركات المتوسطة قريبًا، واستشارات وتحليل مالي وتحليل بيانات.",
            h1="حلول برمجية ومالية تنمو مع منشأتك",
            lead="Trio تبني أدوات تدير بها منشأتك بثقة: برنامج جاهز للمنشآت الصغيرة، ونظام متكامل للشركات المتوسطة، وخبرة مالية وتحليلية تحوّل أرقامك إلى قرارات.",
            cards=[
                ("Trio Business", "now", "برنامج كاشير ومبيعات ومخازن وحسابات للمنشآت الصغيرة: المطاعم والكافيهات، والصيدليات، ومتاجر الملابس والموبايلات، والسوبر ماركت، والعيادات. يعمل دون إنترنت.", "/business/"),
                ("Trio ERP", "soon", "نظام متكامل للشركات والمؤسسات المتوسطة: حسابات متعددة الشركات والفروع، ومشتريات ومخازن متعددة، وموارد بشرية ورواتب، وموافقات وموازنات وتقارير إدارية.", "/erp/"),
                ("الخدمات المالية والتحليل", "now", "استشارات مالية، وتحليل القوائم المالية، والموازنات والتوقعات، وتحليل البيانات ولوحات المتابعة، والتحليل الفني لأداء لاعبي كرة القدم.", "/services/"),
            ],
            why_t="لماذا Trio؟",
            why=[("خبرة مالية قبل البرمجة", "نبني البرامج من منظور محاسبي: كل عملية تُقيَّد في حسابها الصحيح، وكل رقم له مصدر."),
                 ("مصمّمة على نشاطك", "لكل نشاط شاشاته ومصطلحاته وتقاريره، لا شاشة عامة تناسب الجميع ولا تناسب أحدًا."),
                 ("تعمل في كل الظروف", "برامجنا تعمل دون إنترنت داخل المنشأة، وتزامن عند الاتصال، وتأخذ نسخًا احتياطية تلقائيًا."),
                 ("تكبر معك", "تبدأ بـ Trio Business، وعندما يكبر عملك تنتقل إلى Trio ERP وخدمات التحليل دون أن تبدأ من الصفر.")],
            cta_t="تحدّث مع Trio", cta="أخبرنا بما تحتاجه منشأتك، ونقترح عليك الحل المناسب."),
        erp=dict(
            title="Trio ERP — نظام متكامل للشركات والمؤسسات المتوسطة (قريبًا) | Trio",
            desc="Trio ERP نظام تخطيط موارد متكامل للشركات المتوسطة: حسابات متعددة الشركات، مشتريات ومخازن، موارد بشرية ورواتب، موافقات وموازنات وتقارير. سجّل اهتمامك.",
            h1="Trio ERP — للشركات والمؤسسات المتوسطة",
            lead="نظام واحد يربط حسابات الشركة ومشترياتها ومخازنها وموظفيها وقراراتها، بخبرة Trio المالية. يصدر قريبًا — سجّل اهتمامك لتكون من أوائل المستخدمين.",
            mods=[("الحسابات والمالية", "دليل حسابات مرن، وتعدد الشركات والفروع والعملات، ومراكز التكلفة، والإقفال الشهري والسنوي، والقوائم المالية."),
                  ("المشتريات والموردون", "طلبات الشراء وعروض الأسعار وأوامر الشراء، ودورات الموافقة، ومطابقة الفواتير بالاستلام."),
                  ("المخازن المتعددة", "مخازن ومواقع متعددة، والتحويلات والجرد، وتكلفة المخزون، وحدود الطلب على مستوى كل مخزن."),
                  ("المبيعات والعملاء", "عروض الأسعار والعقود والفواتير، وحدود الائتمان، والتحصيل ومتابعة المستحقات."),
                  ("الموارد البشرية والرواتب", "ملفات الموظفين والحضور والإجازات والرواتب والسلف والعهد، والتأمينات والضرائب."),
                  ("الموازنات والتقارير الإدارية", "موازنات تقديرية ومقارنتها بالفعلي، ولوحات متابعة للإدارة، وتقارير حسب كل إدارة.")],
            reg="سجّل اهتمامك", regmsg="أريد التسجيل في Trio ERP — اسم الشركة: ، عدد الموظفين: "),
        svc=dict(
            title="الخدمات المالية وتحليل البيانات والتحليل الرياضي | Trio",
            desc="استشارات مالية، وتحليل القوائم المالية والنسب والتدفقات، والموازنات والتوقعات، وتحليل البيانات ولوحات المتابعة، والتحليل الفني لأداء لاعبي كرة القدم من Trio.",
            h1="الخدمات المالية والتحليل",
            lead="خبرة مالية وأدوات تحليل تحوّل بياناتك إلى قرارات: للمنشآت والشركات والأندية.",
            groups=[
                ("الاستشارات والتحليل المالي", "now", [
                    "تحليل القوائم المالية: الربحية والسيولة والمديونية والكفاءة، ومقارنتها عبر السنوات.",
                    "تحليل التدفقات النقدية ونقطة التعادل وهوامش الربح لكل منتج أو نشاط.",
                    "الموازنات التقديرية والتوقعات المالية، ومتابعة الفعلي مقابل المخطط.",
                    "تنظيم الحسابات والدورة المستندية وإعداد التقارير الإدارية."]),
                ("تحليل البيانات ولوحات المتابعة", "now", [
                    "تجميع بياناتك من البرامج وملفات Excel في مكان واحد، وتنظيفها وتوحيدها.",
                    "لوحات متابعة لمؤشرات الأداء: المبيعات والتكاليف والمخزون والتحصيل.",
                    "تحليل اتجاهات المبيعات والعملاء والمنتجات، والتنبؤ بالطلب."]),
                ("أداة التحليل الأونلاين", "now", [
                    "ارفع ميزان المراجعة أو القوائم المالية أو ملف المبيعات، واحصل على تحليل فوري: النسب المالية بحكم واتجاه، نقطة التعادل، المبيعات الشهرية، أعلى الأصناف وتصنيف ABC.",
                    "التحليل يتم على جهازك — الملف لا يُرفع لأي سيرفر.",
                    "وللاحتياجات الأكبر: نموذج Trio المتقدم يديره فريقنا لمنشأتك."], "/tools/"),
                ("Trio Sports — التحليل الفني لأداء اللاعبين (كرة القدم)", "soon", [
                    "تحليل أداء اللاعب والفريق من أربعة مصادر معًا: أجهزة تتبع GPS، وفيديو المباريات، وإحصائيات المباريات والتدريب، وتقييمات المدرب.",
                    "الحمل البدني والسرعات والمسافات ومؤشرات الإجهاد، والأداء الفني لكل مركز، ومقارنة اللاعبين.",
                    "اشتراك لمتابعة تحليل أي لاعب أو فريق، وتقارير بعد كل مباراة.",
                    "محلل أداء من Trio يعمل مع فريقك بشكل خاص."]),
            ],
            req="اطلب الخدمة", reqmsg="أريد الاستفسار عن خدمة: "),
    ),
    "en": dict(
        dir="ltr", menu="Menu", signin="Sign in", me="My account", new="Create account", nav=["Home", "Trio Business", "Trio ERP", "Financial services & analytics"], soon="Coming soon", now="Available now", more="Learn more",
        ask="Contact us on WhatsApp", foot="© Trio — software and financial solutions for businesses",
        home=dict(
            title="Trio — software and financial solutions for businesses",
            desc="Trio builds software and financial solutions: Trio Business for small businesses' sales, inventory and accounting, Trio ERP for mid-sized companies (coming soon), and financial consulting and data analytics.",
            h1="Software and financial solutions that grow with your business",
            lead="Trio builds the tools to run your business with confidence: a ready program for small businesses, an integrated system for mid-sized companies, and financial and analytics expertise that turns your numbers into decisions.",
            cards=[
                ("Trio Business", "now", "Point of sale, inventory and accounting for small businesses: restaurants and cafés, pharmacies, clothing and mobile stores, supermarkets and clinics. Works offline.", "/en/business/"),
                ("Trio ERP", "soon", "An integrated system for mid-sized companies: multi-company accounting, purchasing and multiple warehouses, HR and payroll, approvals, budgets and management reports.", "/en/erp/"),
                ("Financial services & analytics", "now", "Financial consulting, financial statement analysis, budgets and forecasts, data analytics and dashboards, and football player performance analysis.", "/en/services/"),
            ],
            why_t="Why Trio?",
            why=[("Finance first", "We build software from an accountant's point of view: every transaction is posted correctly and every number has a source."),
                 ("Made for your activity", "Each activity gets its own screens, words and reports."),
                 ("Works in every condition", "Our programs run offline inside the business, sync when connected and back up automatically."),
                 ("Grows with you", "Start with Trio Business and move to Trio ERP and analytics services as you grow, without starting over.")],
            cta_t="Talk to Trio", cta="Tell us what your business needs and we will suggest the right solution."),
        erp=dict(
            title="Trio ERP — integrated system for mid-sized companies (coming soon) | Trio",
            desc="Trio ERP: multi-company accounting, purchasing and warehouses, HR and payroll, approvals, budgets and reports for mid-sized companies. Register your interest.",
            h1="Trio ERP — for mid-sized companies",
            lead="One system for your company's accounts, purchasing, warehouses, people and decisions, with Trio's financial expertise. Coming soon — register your interest to be among the first users.",
            mods=[("Accounting & finance", "Flexible chart of accounts, multiple companies, branches and currencies, cost centers, period closing and financial statements."),
                  ("Purchasing & suppliers", "Purchase requests, quotations and orders, approval workflows and three-way matching."),
                  ("Multiple warehouses", "Warehouses and locations, transfers and counts, inventory costing and reorder levels per warehouse."),
                  ("Sales & customers", "Quotations, contracts and invoices, credit limits, collection and receivables follow-up."),
                  ("HR & payroll", "Employee files, attendance, leave, payroll, advances and custody, social insurance and taxes."),
                  ("Budgets & management reports", "Budgets against actuals, management dashboards and reports per department.")],
            reg="Register your interest", regmsg="I want to register for Trio ERP — company: , employees: "),
        svc=dict(
            title="Financial services, data analytics and sports analytics | Trio",
            desc="Financial consulting, financial statement and cash-flow analysis, budgets and forecasts, data analytics and dashboards, and football player performance analysis by Trio.",
            h1="Financial services & analytics",
            lead="Financial expertise and analytics tools that turn your data into decisions — for businesses, companies and clubs.",
            groups=[
                ("Financial consulting & analysis", "now", [
                    "Financial statement analysis: profitability, liquidity, leverage and efficiency, compared over the years.",
                    "Cash-flow, break-even and margin analysis per product or activity.",
                    "Budgets and financial forecasts, with actuals against plan.",
                    "Accounting organization, document cycles and management reporting."]),
                ("Data analytics & dashboards", "now", [
                    "Bringing your data from programs and Excel files into one place, cleaned and unified.",
                    "KPI dashboards: sales, costs, inventory and collection.",
                    "Sales, customer and product trends, and demand forecasting."]),
                ("Online analysis tool", "now", [
                    "Upload a trial balance, financial statements or a sales file and get an instant analysis: ratios with verdicts, break-even, monthly sales, top items and ABC .",
                    "The analysis runs on your device — the file is never uploaded.",
                    "For bigger needs: Trio's advanced analysis model, run by our team for your business."], "/en/tools/"),
                ("Trio Sports — player performance analysis (football)", "soon", [
                    "Player and team analysis from four sources together: GPS trackers, match video, match and training statistics, and coach ratings.",
                    "Physical load, speeds, distances and fatigue indicators, technical performance per position, and player comparison.",
                    "A subscription to follow the analysis of any player or team, with a report after every match.",
                    "A Trio performance analyst working with your team."]),
            ],
            req="Request this service", reqmsg="I want to ask about: "),
    ),
    "fr": dict(
        dir="ltr", menu="Menu", signin="Se connecter", me="Mon compte", new="Créer un compte", nav=["Accueil", "Trio Business", "Trio ERP", "Services financiers et analyse"], soon="Bientôt", now="Disponible", more="En savoir plus",
        ask="Contactez-nous sur WhatsApp", foot="© Trio — solutions logicielles et financières pour les entreprises",
        home=dict(
            title="Trio — solutions logicielles et financières pour les entreprises",
            desc="Trio : Trio Business pour la caisse, le stock et la comptabilité des petites entreprises, Trio ERP pour les entreprises moyennes (bientôt), et conseil financier et analyse de données.",
            h1="Des solutions logicielles et financières qui grandissent avec vous",
            lead="Trio conçoit les outils pour gérer votre activité en confiance : un logiciel prêt pour les petites entreprises, un système intégré pour les entreprises moyennes, et une expertise financière et analytique qui transforme vos chiffres en décisions.",
            cards=[
                ("Trio Business", "now", "Caisse, stock et comptabilité pour les petites entreprises : restaurants et cafés, pharmacies, boutiques de vêtements et de téléphones, supermarchés et cliniques. Fonctionne hors ligne.", "/fr/business/"),
                ("Trio ERP", "soon", "Un système intégré pour les entreprises moyennes : comptabilité multi-sociétés, achats et entrepôts multiples, RH et paie, validations, budgets et rapports de gestion.", "/fr/erp/"),
                ("Services financiers et analyse", "now", "Conseil financier, analyse des états financiers, budgets et prévisions, analyse de données et tableaux de bord, et analyse de la performance des joueurs de football.", "/fr/services/"),
            ],
            why_t="Pourquoi Trio ?",
            why=[("La finance d'abord", "Nous concevons nos logiciels du point de vue du comptable : chaque opération est bien comptabilisée et chaque chiffre a une source."),
                 ("Conçu pour votre activité", "Chaque activité a ses écrans, ses termes et ses rapports."),
                 ("Fonctionne en toutes conditions", "Nos logiciels fonctionnent hors ligne, se synchronisent une fois connectés et se sauvegardent automatiquement."),
                 ("Grandit avec vous", "Commencez avec Trio Business, puis passez à Trio ERP et aux services d'analyse sans repartir de zéro.")],
            cta_t="Parlez avec Trio", cta="Dites-nous ce dont votre entreprise a besoin et nous vous proposerons la bonne solution."),
        erp=dict(
            title="Trio ERP — système intégré pour les entreprises moyennes (bientôt) | Trio",
            desc="Trio ERP : comptabilité multi-sociétés, achats et entrepôts, RH et paie, validations, budgets et rapports pour les entreprises moyennes. Inscrivez-vous.",
            h1="Trio ERP — pour les entreprises moyennes",
            lead="Un seul système pour la comptabilité, les achats, les entrepôts, le personnel et les décisions de votre entreprise, avec l'expertise financière de Trio. Bientôt disponible — inscrivez-vous pour être parmi les premiers.",
            mods=[("Comptabilité et finance", "Plan comptable flexible, multi-sociétés, succursales et devises, centres de coûts, clôtures et états financiers."),
                  ("Achats et fournisseurs", "Demandes d'achat, devis et commandes, circuits de validation et rapprochement des factures."),
                  ("Entrepôts multiples", "Entrepôts et emplacements, transferts et inventaires, coût du stock et seuils par entrepôt."),
                  ("Ventes et clients", "Devis, contrats et factures, plafonds de crédit, recouvrement et suivi des créances."),
                  ("RH et paie", "Dossiers du personnel, présence, congés, paie, avances, assurances sociales et impôts."),
                  ("Budgets et rapports de gestion", "Budgets face au réalisé, tableaux de bord de direction et rapports par service.")],
            reg="Inscrivez-vous", regmsg="Je souhaite m'inscrire à Trio ERP — entreprise : , employés : "),
        svc=dict(
            title="Services financiers, analyse de données et analyse sportive | Trio",
            desc="Conseil financier, analyse des états financiers et des flux de trésorerie, budgets et prévisions, analyse de données et tableaux de bord, et analyse de la performance des joueurs de football.",
            h1="Services financiers et analyse",
            lead="Une expertise financière et des outils d'analyse qui transforment vos données en décisions — pour les entreprises et les clubs.",
            groups=[
                ("Conseil et analyse financière", "now", [
                    "Analyse des états financiers : rentabilité, liquidité, endettement et efficacité, comparés sur plusieurs années.",
                    "Analyse des flux de trésorerie, du point mort et des marges par produit ou activité.",
                    "Budgets et prévisions financières, avec le suivi du réalisé.",
                    "Organisation comptable, circuit des documents et rapports de gestion."]),
                ("Analyse de données et tableaux de bord", "now", [
                    "Réunir vos données des logiciels et fichiers Excel en un seul endroit, nettoyées et unifiées.",
                    "Tableaux de bord des indicateurs : ventes, coûts, stock et recouvrement.",
                    "Tendances des ventes, clients et produits, et prévision de la demande."]),
                ("Outil d'analyse en ligne", "now", [
                    "Téléversez une balance, des états financiers ou un fichier de ventes et obtenez une analyse immédiate : ratios, point mort, ventes mensuelles, meilleurs articles et ABC .",
                    "L’analyse se fait sur votre appareil — le fichier n’est jamais envoyé.",
                    "Pour les besoins plus importants : le modèle d'analyse avancé de Trio, mené par notre équipe."], "/fr/tools/"),
                ("Trio Sports — analyse de la performance des joueurs (football)", "soon", [
                    "Analyse du joueur et de l'équipe à partir de quatre sources : traceurs GPS, vidéo des matchs, statistiques des matchs et entraînements, et évaluations de l'entraîneur.",
                    "Charge physique, vitesses, distances et indicateurs de fatigue, performance technique par poste et comparaison des joueurs.",
                    "Un abonnement pour suivre l'analyse de tout joueur ou équipe, avec un rapport après chaque match.",
                    "Un analyste de performance Trio au sein de votre équipe."]),
            ],
            req="Demander ce service", reqmsg="Je souhaite des informations sur : "),
    ),
}

EXTRA = """.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 0;flex-wrap:wrap}
.links{display:flex;gap:4px;flex-wrap:wrap;align-items:center}.links a{text-decoration:none;padding:6px 11px;border-radius:999px;font-size:15px;color:#d7e3f0}
.links a.on,.links a:hover{background:rgba(255,255,255,.12);color:#fff}.lng a{font-size:13px;padding:4px 9px}
.badge{display:inline-block;font-size:13px;font-weight:700;border-radius:999px;padding:2px 10px;margin-inline-start:8px;vertical-align:middle}
.b-now{background:#dff5ef;color:#0f7a5c}.b-soon{background:#fff1d6;color:#8a5a00}
.prod{display:flex;flex-direction:column}.prod p{flex:1}.prod .btn{align-self:flex-start;margin-top:14px}
.links a.acc{border:1.5px solid rgba(255,255,255,.35);margin-inline-start:4px}.links a.acc.new{background:#3cc2b5;color:#04213f;border-color:#3cc2b5;font-weight:700}
.links a.acc.new:hover{background:#5fd6ca;color:#04213f}
.links .pl{display:contents}
.burger{display:none;align-items:center;justify-content:center;width:40px;height:38px;border-radius:12px;border:1.5px solid rgba(255,255,255,.35);background:transparent;color:#fff;font-size:20px;cursor:pointer}
@media(max-width:760px){.top{flex-wrap:nowrap;position:relative}.links{flex-wrap:nowrap;gap:6px}.burger{display:inline-flex}
.links .pl{display:none;position:absolute;top:calc(100% - 4px);inset-inline:0;z-index:900;flex-direction:column;gap:2px;padding:8px;border-radius:16px;background:#0b2a4a;box-shadow:0 14px 30px rgba(0,0,0,.35)}
header.open .links .pl{display:flex}.links .pl a{padding:12px 14px;border-radius:12px}
.links a.acc .al-t{display:none}.links a.acc.new{display:none}}ul.tick{list-style:none;padding:0;margin:8px 0 0}ul.tick li{padding-inline-start:24px;position:relative;margin-bottom:6px;color:#3d536c}
footer{padding:26px 18px 34px;text-align:center}ul.tick li:before{content:"✔";position:absolute;inset-inline-start:0;color:#17698f;font-weight:700}"""


def head(lg, x, title, desc, path, ld):
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{"" if l == "ar" else "/" + l}{path}">' for l in ("ar", "en", "fr"))
    css = CSS if x["dir"] == "rtl" else CSS.replace("direction:rtl", "direction:ltr").replace("margin:4px 0 4px 10px", "margin:4px 10px 4px 0")
    url = f"{SITE}{'' if lg == 'ar' else '/' + lg}{path}"
    return f"""<!doctype html><html lang="{lg}" dir="{x['dir']}"><head><script>if(location.hostname==="trioerp.pages.dev")location.replace("{SITE}"+location.pathname+location.search+location.hash)</script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">{alt}<link rel="alternate" hreflang="x-default" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/promo.jpg"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@700;800&family=IBM+Plex+Sans+Arabic:wght@400;700&display=swap">
<style>{css}{EXTRA}</style><script src="/assets/acct.js" defer></script><script src="/assets/lang.js" defer></script><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>"""


def nav(lg, x, on, path):
    pre = "" if lg == "ar" else "/" + lg
    hrefs = [f"{pre}/", f"{pre}/business/", f"{pre}/erp/", f"{pre}/services/"]
    keys = ["home", "business", "erp", "services"]
    links = "".join(f'<a href="{h}"{" class=on" if k == on else ""}>{E(t)}</a>' for h, k, t in zip(hrefs, keys, x["nav"]))
    lng = "".join(f'<a href="{"" if l == "ar" else "/" + l}{path}"{" class=on" if l == lg else ""} hreflang="{l}">{n}</a>' for l, n in (("ar", "ع"), ("en", "EN"), ("fr", "FR")))
    q = "" if lg == "ar" else f"lang={lg}"
    acct = (f'<a id="acctLink" class="acc" data-me="{E(x["me"])}" href="/account/{"?" + q if q else ""}" title="{E(x["signin"])}"><span aria-hidden="true">👤</span><span class="al-t"> {E(x["signin"])}</span></a>'
            f'<a class="acc new" href="/account/?new=1{"&" + q if q else ""}">{E(x["new"])}</a>')
    return f"""<header><div class="in"><div class="top"><a class="logo" href="{pre}/" style="display:flex;align-items:center;gap:10px;font:800 22px Alexandria,sans-serif;text-decoration:none">
<img src="/img/i-160bdf9b.webp" alt="Trio" width="38" height="38">Trio</a><nav class="links"><span class="pl">{links}</span><span class="links lng">{lng}</span>{acct}<button class="burger" type="button" aria-label="{E(x["menu"])}" aria-expanded="false" onclick="var h=this.closest('header');h.classList.toggle('open');this.setAttribute('aria-expanded',h.classList.contains('open'))">☰</button></nav></div>"""


def wa(text):
    return f"https://wa.me/{WA}?text=" + quote(text)


def badge(x, k):
    return f'<span class="badge b-{k}">{E(x[k])}</span>'


def foot(x):
    return f'<footer class="in">{E(x["foot"])} · <a href="{SAME[0]}" rel="noopener me">Instagram</a> · <a href="{SAME[1]}" rel="noopener me">Facebook</a></footer></body></html>\n'


def home(lg, x):
    h = x["home"]
    org = {"@context": "https://schema.org", "@type": "Organization", "@id": f"{SITE}/#org", "name": "Trio", "url": f"{SITE}/", "logo": f"{SITE}/icon-512.png",
           "alternateName": ["تريو", "شركة تريو", "Trio Corp"], "sameAs": SAME, "description": h["desc"],
           "contactPoint": {"@type": "ContactPoint", "telephone": "+20-122-882-7915", "contactType": "sales", "availableLanguage": ["ar", "en", "fr"]}}
    org = [org, {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE}/#website", "name": "Trio", "alternateName": ["تريو", "Trio Corp", "triocorp.net"],
                 "url": f"{SITE}/", "inLanguage": lg, "publisher": {"@id": f"{SITE}/#org"}}]
    cards = "".join(f'<div class="card prod"><h3>{E(n)}{badge(x, k)}</h3><p>{E(d)}</p><a class="btn brand" href="{u}">{E(x["more"])}</a></div>' for n, k, d, u in h["cards"])
    why = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in h["why"])
    pre = "" if lg == "ar" else "/" + lg
    ret = f'<script>(function(){{var q=new URLSearchParams(location.search);if(/^ACC-[A-Z0-9]{{6}}$/.test(q.get("order")||""))location.replace("{pre}/thanks/"+location.search);else if(/^#(order|plans|packages|features|faq|how|services|lifetime|custom|visit|remote)$/.test(location.hash))location.replace("{pre}/business/"+location.hash)}})()</script>'
    return (head(lg, x, h["title"], h["desc"], "/", org) + ret + nav(lg, x, "home", "/") +
            f'<div class="hero"><h1>{E(h["h1"])}</h1><p>{E(h["lead"])}</p><a class="btn gold" href="{pre}/business/">Trio Business</a><a class="btn line" href="{pre}/services/">{E(x["nav"][3])}</a></div></div></header>'
            f'<main class="in"><div class="grid" style="margin-top:34px">{cards}</div><h2>{E(h["why_t"])}</h2><div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))">{why}</div>'
            f'<div class="cta"><h2>{E(h["cta_t"])}</h2><p>{E(h["cta"])}</p><a class="btn gold" href="{wa(h["cta_t"])}" rel="noopener">{E(x["ask"])}</a></div></main>' + foot(x))


def erp(lg, x):
    e = x["erp"]
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Trio ERP", "applicationCategory": "BusinessApplication",
          "description": e["desc"], "publisher": {"@id": f"{SITE}/#org"}, "url": f"{SITE}{'' if lg == 'ar' else '/' + lg}/erp/"}
    mods = "".join(f'<div class="card"><h3>{E(t)}</h3><p>{E(d)}</p></div>' for t, d in e["mods"])
    return (head(lg, x, e["title"], e["desc"], "/erp/", ld) + nav(lg, x, "erp", "/erp/") +
            f'<div class="hero"><h1>{E(e["h1"])} {badge(x, "soon")}</h1><p>{E(e["lead"])}</p><a class="btn gold" href="{wa(e["regmsg"])}" rel="noopener">{E(e["reg"])}</a></div></div></header>'
            f'<main class="in"><div class="grid" style="margin-top:34px">{mods}</div>'
            f'<div class="cta"><h2>{E(e["reg"])}</h2><p>{E(e["lead"])}</p><a class="btn gold" href="{wa(e["regmsg"])}" rel="noopener">{E(x["ask"])}</a></div></main>' + foot(x))


def services(lg, x):
    s = x["svc"]
    ld = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Trio", "url": f"{SITE}{'' if lg == 'ar' else '/' + lg}/services/",
          "parentOrganization": {"@id": f"{SITE}/#org"}, "description": s["desc"],
          "hasOfferCatalog": {"@type": "OfferCatalog", "name": s["h1"], "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": g[0]}} for g in s["groups"]]}}
    open_ = {"ar": "افتح الأداة", "en": "Open the tool", "fr": "Ouvrir l’outil"}[lg]
    groups = "".join(f'<div class="card prod"><h3>{E(g[0])}{badge(x, g[1])}</h3><ul class="tick">{"".join(f"<li>{E(i)}</li>" for i in g[2])}</ul>'
                     + (f'<a class="btn gold" href="{g[3]}">{open_}</a>' if len(g) > 3 else f'<a class="btn brand" href="{wa(s["reqmsg"] + g[0])}" rel="noopener">{E(s["req"])}</a>')
                     + '</div>' for g in s["groups"])
    return (head(lg, x, s["title"], s["desc"], "/services/", ld) + nav(lg, x, "services", "/services/") +
            f'<div class="hero"><h1>{E(s["h1"])}</h1><p>{E(s["lead"])}</p><a class="btn gold" href="{wa(s["reqmsg"])}" rel="noopener">{E(x["ask"])}</a></div></div></header>'
            f'<main class="in"><div class="grid" style="margin-top:34px;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))">{groups}</div></main>' + foot(x))


def sitemap():
    p = ROOT / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    paths = [f"{pre}{q}" for pre in ("", "/en", "/fr") for q in ("/", "/business/", "/erp/", "/services/")] + ["/tools/", "/en/tools/", "/fr/tools/"]
    for q in paths:
        s = re.sub(r"\s*<url><loc>" + re.escape(SITE + q) + r"</loc>.*?</url>", "", s, flags=re.S)
    add = "".join(f"<url><loc>{SITE}{q}</loc><lastmod>{today}</lastmod><priority>{'1.0' if q in ('/', '/business/') else '0.8'}</priority></url>\n" for q in paths)
    p.write_text(s.replace("</urlset>", add + "</urlset>"), encoding="utf-8")


if __name__ == "__main__":
    for lg, x in T.items():
        base = ROOT if lg == "ar" else ROOT / lg
        for sub, fn in (("", home), ("erp", erp), ("services", services)):
            d = base / sub if sub else base
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(fn(lg, x), encoding="utf-8")
    sitemap()
    print("ok")
