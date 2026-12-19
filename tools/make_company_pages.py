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


ICONS = {
    "pos": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4M7 8h6M7 11h4"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-7"/>',
    "brief": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
    "ball": '<circle cx="12" cy="12" r="9"/><path d="M12 7l4 3-1.5 4.5h-5L8 10z"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "pill": '<path d="M10.5 3.5a5 5 0 0 1 7 7l-7 7a5 5 0 0 1-7-7z"/><path d="M7 7l10 10"/>',
    "cart": '<circle cx="9" cy="20" r="1.3"/><circle cx="18" cy="20" r="1.3"/><path d="M2 3h3l2.5 12h11l2-8H6.2"/>',
    "cup": '<path d="M4 8h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M17 10h1.5a2.5 2.5 0 0 1 0 5H17M8 2v3M12 2v3"/>',
    "fork": '<path d="M7 3v8a2 2 0 0 0 2 2v8M5 3v5a2 2 0 0 0 2 2M9 3v5a2 2 0 0 1-2 2M17 21V3c-2 1-3 4-3 8h3"/>',
    "shirt": '<path d="M8 3l-5 3 2 4 2-1v12h10V9l2 1 2-4-5-3a4 4 0 0 1-8 0z"/>',
    "clinic": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 8v8M8 12h8"/>',
    "game": '<rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 10v4M5 12h4M15.5 11.5h.01M18 13.5h.01"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18h2"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "off": '<path d="M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0"/><circle cx="12" cy="19.5" r="1"/><path d="M3 3l18 18"/>',
    "acc": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>', "buy": '<path d="M3 7h18l-2 12H5z"/><path d="M8 7a4 4 0 0 1 8 0"/>',
    "box": '<path d="M3 7l9-4 9 4-9 4z"/><path d="M3 7v10l9 4 9-4V7M12 11v10"/>',
    "team": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14a5.5 5.5 0 0 1 3.5 6"/>',
    "wallet": '<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M16 13h2M3 10h18M6 6l9-3 2 3"/>',
    "branch": '<circle cx="6" cy="5" r="2"/><circle cx="18" cy="7" r="2"/><circle cx="6" cy="19" r="2"/><path d="M6 7v10M18 9c0 5-12 3-12 8"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "wa": '<path d="M21 12a8.5 8.5 0 0 1-12.6 7.4L3 21l1.6-5.3A8.5 8.5 0 1 1 21 12z"/><path d="M9 9.5c.5 2 2.5 4.5 5 5.5l1-1.2"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
}


def ico(n, cls="ti"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[n]}</svg>'


FONTS = {"ar": "Readex+Pro:wght@300..700", "en": "Geist:wght@300..700", "fr": "Manrope:wght@400..800"}

# header, footer and home-page copy of the 2026 redesign
UI = {
    "ar": dict(nav=["Trio Business", "Trio ERP", "الخدمات المالية", "أداة التحليل"], start="ابدأ مجانًا",
               fcols=[("المنتجات", [("Trio Business", "/business/"), ("Trio ERP", "/erp/"), ("أداة التحليل", "/tools/")]),
                      ("الخدمات", [("الخدمات المالية", "/services/"), ("تحليل البيانات", "/services/"), ("تحليل كرة القدم", "/services/")]),
                      ("الشركة", [("المدونة", "/blog/"), ("انضم كمندوب", "/account/"), ("حسابي", "/account/")]),
                      ("الدعم", [("01228827915", "tel:+201228827915"), ("واتساب", "WA"), ("الشروط", "/terms/"), ("الخصوصية", "/privacy/")])],
               legal="© 2026 Trio. جميع الحقوق محفوظة."),
    "en": dict(nav=["Trio Business", "Trio ERP", "Financial services", "Analysis tool"], start="Get started",
               fcols=[("Products", [("Trio Business", "/business/"), ("Trio ERP", "/erp/"), ("Analysis tool", "/tools/")]),
                      ("Services", [("Financial services", "/services/"), ("Data analysis", "/services/"), ("Football analytics", "/services/")]),
                      ("Company", [("Blog", "/blog/"), ("Become a rep", "/account/"), ("My account", "/account/")]),
                      ("Support", [("+20 122 882 7915", "tel:+201228827915"), ("WhatsApp", "WA"), ("Terms", "/terms/"), ("Privacy", "/privacy/")])],
               legal="© 2026 Trio. All rights reserved."),
    "fr": dict(nav=["Trio Business", "Trio ERP", "Services financiers", "Outil d’analyse"], start="Essai gratuit",
               fcols=[("Produits", [("Trio Business", "/business/"), ("Trio ERP", "/erp/"), ("Outil d’analyse", "/tools/")]),
                      ("Services", [("Services financiers", "/services/"), ("Analyse de données", "/services/"), ("Analyse football", "/services/")]),
                      ("Entreprise", [("Blog", "/blog/"), ("Devenir commercial", "/account/"), ("Mon compte", "/account/")]),
                      ("Assistance", [("+20 122 882 7915", "tel:+201228827915"), ("WhatsApp", "WA"), ("Conditions", "/terms/"), ("Confidentialité", "/privacy/")])],
               legal="© 2026 Trio. Tous droits réservés."),
}
ARONLY = ("/blog/",)  # pages that exist in Arabic only

HOME = {
    "ar": dict(h1="كل ما تحتاجه منشأتك لتبيع وتحسب وتقرّر.", lead="برنامج مبيعات ومخازن وحسابات يعمل على جهازك، وأداة تحليل مالي أونلاين، وفريق متخصص في الموازنات والتوقعات.",
               c1="جرّب Trio Business مجانًا", c2="حلّل ملفك الآن", tiles_t="برنامج واحد يتشكّل حسب نشاطك",
               tiles=[("pill", "صيدلية", "/pharmacy-software/"), ("cart", "سوبر ماركت", "/supermarket-pos/"), ("cup", "كافيه", "/cafe-pos/"), ("fork", "مطعم", "/restaurant-pos/"),
                      ("shirt", "ملابس", "/clothing-store-software/"), ("clinic", "عيادة", "/clinic-software/"), ("game", "صالة ألعاب", "/gaming-center-software/"), ("phone", "موبايلات", "/mobile-shop-software/")],
               f1_h="البيع والمخزن والحسابات في شاشة واحدة.", f1_p="فاتورة في ثوانٍ، وتنبيه قبل نفاد الأصناف، وأرباح اليوم على موبايلك. يعمل بدون إنترنت، وتجربته مجانية 14 يومًا بكل الإمكانيات.", f1_a="تفاصيل البرنامج",
               f2_t="أداة التحليل", f2_h="ارفع ميزان المراجعة، واقرأ قصة أرقامك.", f2_p="النسب المالية، ونقطة التعادل، وتوقع المبيعات خلال ثوانٍ. التحليل يتم على جهازك، والملف لا يغادره.", f2_a="افتح الأداة",
               f3_h="الخدمات المالية", f3_p="فريق Trio يعمل معك على:", f3_l=["الموازنات والتوقعات", "تقييم المنشآت ودراسات الجدوى", "لوحات متابعة لأرقامك", "تحليل البيانات والمبيعات"], f3_a="اطلب خدمة",
               f4_h="تحليل كرة القدم", f4_p="تقييم أداء اللاعبين، وتوقعات المباريات والدوري المبنية على بيانات الموسم.", f4_a="اعرف أكثر",
               f4_t=("المضيف", "تعادل", "الضيف"), f4_n="مثال توضيحي لشكل التوقع",
               f5_t="Trio ERP · قريبًا", f5_h="نظام متكامل للشركات المتوسطة.", f5_a="سجّل اهتمامك",
               f5_apps=[("acc", "المحاسبة"), ("buy", "المشتريات"), ("box", "المخازن"), ("team", "الموارد البشرية"), ("wallet", "الرواتب"), ("chart", "الموازنات"), ("branch", "الفروع"), ("doc", "التقارير")],
               why=[("off", "يعمل بدون إنترنت", "البيع لا يتوقف لو انقطع الاتصال."), ("lock", "بياناتك عندك", "لا نحتفظ بملفاتك ولا نشاركها."), ("wa", "دعم بالعربية", "تدريب وتواصل مباشر على واتساب.")],
               cap_h="تحدّث مع فريق Trio", cap_p="اكتب رقمك ونتواصل معك لنعرف نشاطك ونقترح الأنسب.", cap_in="رقم الهاتف", cap_b="تواصلوا معي", cap_msg="أريد التواصل مع فريق Trio. رقمي: ",
               ui=dict(k1="مبيعات اليوم", v1="18,420 ج.م", k2="الفواتير", v2="63", k3="أصناف أوشكت على النفاد", v3="7", rows=[("فاتورة 1042", "420 ج.م"), ("فاتورة 1041", "1,250 ج.م"), ("فاتورة 1040", "85 ج.م")],
                       an="هامش صافي الربح", av="12.4٪", an2="أيام التحصيل", av2="48 يومًا", side=["المبيعات", "نقطة البيع", "المخزن", "العملاء", "التقارير"],
                       r=[("هامش صافي الربح", "12.4٪", 62), ("نسبة التداول", "1.86", 74), ("أيام التحصيل", "48", 40), ("العائد على حقوق الملكية", "17.9٪", 55)],
                       verdict="الربحية جيدة، لكن التحصيل أبطأ من المعتاد في نشاطك.")),
    "en": dict(h1="Everything your business needs to sell, count and decide.", lead="Sales, inventory and accounting software that runs on your computer, an online financial analysis tool, and a team for budgets and forecasts.",
               c1="Try Trio Business free", c2="Analyse your file", tiles_t="One program, shaped around your business",
               tiles=[("pill", "Pharmacy", "/business/"), ("cart", "Supermarket", "/business/"), ("cup", "Café", "/business/"), ("fork", "Restaurant", "/business/"),
                      ("shirt", "Clothing", "/business/"), ("clinic", "Clinic", "/business/"), ("game", "Gaming hall", "/business/"), ("phone", "Mobile phones", "/business/")],
               f1_h="Sales, stock and accounts on one screen.", f1_p="An invoice in seconds, an alert before items run out, and today's profit on your phone. Works offline, with a free 14-day full trial.", f1_a="See the program",
               f2_t="Analysis tool", f2_h="Upload a trial balance. Read the story behind it.", f2_p="Ratios, break-even and a sales forecast in seconds. The analysis runs on your device and the file never leaves it.", f2_a="Open the tool",
               f3_h="Financial services", f3_p="The Trio team works with you on:", f3_l=["Budgets and forecasts", "Valuations and feasibility studies", "Dashboards for your numbers", "Data and sales analysis"], f3_a="Request a service",
               f4_h="Football analytics", f4_p="Player performance ratings, and match and league forecasts built on the season's data.", f4_a="Learn more",
               f4_t=("Home", "Draw", "Away"), f4_n="Illustrative example of a forecast",
               f5_t="Trio ERP · coming soon", f5_h="An integrated system for mid-sized companies.", f5_a="Register interest",
               f5_apps=[("acc", "Accounting"), ("buy", "Purchasing"), ("box", "Inventory"), ("team", "HR"), ("wallet", "Payroll"), ("chart", "Budgets"), ("branch", "Branches"), ("doc", "Reports")],
               why=[("off", "Works offline", "Selling never stops when the connection drops."), ("lock", "Your data stays yours", "We don't keep or share your files."), ("wa", "Support that answers", "Training and direct WhatsApp contact.")],
               cap_h="Talk to the Trio team", cap_p="Leave your number and we'll get in touch to learn about your business and suggest the right fit.", cap_in="Phone number", cap_b="Contact me", cap_msg="I'd like to talk to the Trio team. My number: ",
               ui=dict(k1="Sales today", v1="EGP 18,420", k2="Invoices", v2="63", k3="Items running low", v3="7", rows=[("Invoice 1042", "EGP 420"), ("Invoice 1041", "EGP 1,250"), ("Invoice 1040", "EGP 85")],
                       an="Net profit margin", av="12.4%", an2="Days to collect", av2="48 days", side=["Sales", "Point of sale", "Inventory", "Customers", "Reports"],
                       r=[("Net profit margin", "12.4%", 62), ("Current ratio", "1.86", 74), ("Days to collect", "48", 40), ("Return on equity", "17.9%", 55)],
                       verdict="Profitability is healthy, but collection is slower than usual for your sector.")),
    "fr": dict(h1="Tout ce qu’il faut à votre entreprise pour vendre, compter et décider.", lead="Un logiciel de ventes, de stock et de comptabilité installé sur votre ordinateur, un outil d’analyse financière en ligne et une équipe pour vos budgets et prévisions.",
               c1="Essayer Trio Business", c2="Analyser votre fichier", tiles_t="Un seul logiciel, adapté à votre activité",
               tiles=[("pill", "Pharmacie", "/business/"), ("cart", "Supermarché", "/business/"), ("cup", "Café", "/business/"), ("fork", "Restaurant", "/business/"),
                      ("shirt", "Vêtements", "/business/"), ("clinic", "Clinique", "/business/"), ("game", "Salle de jeux", "/business/"), ("phone", "Téléphonie", "/business/")],
               f1_h="Ventes, stock et comptes sur un seul écran.", f1_p="Une facture en quelques secondes, une alerte avant la rupture et le bénéfice du jour sur votre téléphone. Fonctionne hors ligne, avec un essai complet gratuit de 14 jours.", f1_a="Découvrir le logiciel",
               f2_t="Outil d’analyse", f2_h="Déposez une balance, lisez l’histoire de vos chiffres.", f2_p="Ratios, seuil de rentabilité et prévision des ventes en quelques secondes. L’analyse se fait sur votre appareil, le fichier ne le quitte jamais.", f2_a="Ouvrir l’outil",
               f3_h="Services financiers", f3_p="L’équipe Trio vous accompagne pour :", f3_l=["Budgets et prévisions", "Évaluations et études de faisabilité", "Tableaux de bord de vos chiffres", "Analyse de données et des ventes"], f3_a="Demander un service",
               f4_h="Analyse football", f4_p="Évaluation des joueurs et prévisions des matchs et du championnat à partir des données de la saison.", f4_a="En savoir plus",
               f4_t=("Domicile", "Nul", "Extérieur"), f4_n="Exemple illustratif de prévision",
               f5_t="Trio ERP · bientôt", f5_h="Un système intégré pour les entreprises moyennes.", f5_a="Manifester votre intérêt",
               f5_apps=[("acc", "Comptabilité"), ("buy", "Achats"), ("box", "Stocks"), ("team", "RH"), ("wallet", "Paie"), ("chart", "Budgets"), ("branch", "Agences"), ("doc", "Rapports")],
               why=[("off", "Fonctionne hors ligne", "Les ventes continuent même sans connexion."), ("lock", "Vos données restent à vous", "Nous ne gardons ni ne partageons vos fichiers."), ("wa", "Un support qui répond", "Formation et contact direct sur WhatsApp.")],
               cap_h="Parlez à l’équipe Trio", cap_p="Laissez votre numéro : nous vous contactons pour comprendre votre activité et proposer la bonne solution.", cap_in="Numéro de téléphone", cap_b="Me contacter", cap_msg="Je souhaite parler à l’équipe Trio. Mon numéro : ",
               ui=dict(k1="Ventes du jour", v1="18 420 EGP", k2="Factures", v2="63", k3="Articles bientôt épuisés", v3="7", rows=[("Facture 1042", "420 EGP"), ("Facture 1041", "1 250 EGP"), ("Facture 1040", "85 EGP")],
                       an="Marge nette", av="12,4 %", an2="Délai d’encaissement", av2="48 jours", side=["Ventes", "Caisse", "Stock", "Clients", "Rapports"],
                       r=[("Marge nette", "12,4 %", 62), ("Ratio de liquidité", "1,86", 74), ("Délai d’encaissement", "48", 40), ("Rentabilité des capitaux", "17,9 %", 55)],
                       verdict="La rentabilité est bonne, mais l’encaissement est plus lent que d’habitude dans votre secteur.")),
}


def head(lg, x, title, desc, path, ld, v2=True):
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{"" if l == "ar" else "/" + l}{path}">' for l in ("ar", "en", "fr"))
    url = f"{SITE}{'' if lg == 'ar' else '/' + lg}{path}"
    if v2:
        style = ""
    else:
        css = CSS if x["dir"] == "rtl" else CSS.replace("direction:rtl", "direction:ltr").replace("margin:4px 0 4px 10px", "margin:4px 10px 4px 0")
        style = f"<style>{css}{EXTRA}</style>"
    return f"""<!doctype html><html lang="{lg}" dir="{x['dir']}"><head><script>if(location.hostname==="trioerp.pages.dev")location.replace("{SITE}"+location.pathname+location.search+location.hash)</script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">{alt}<link rel="alternate" hreflang="x-default" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/promo.jpg"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#04203f"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={FONTS[lg]}&display=swap">
{style}<link rel="stylesheet" href="/assets/trio.css?v=1"><script src="/assets/acct.js" defer></script><script src="/assets/lang.js" defer></script><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body{' class="v2"' if v2 else ''}>"""


def nav(lg, x, on, path):
    pre = "" if lg == "ar" else "/" + lg
    u = UI[lg]
    keys = ["business", "erp", "services", "tools"]
    hrefs = [f"{pre}/business/", f"{pre}/erp/", f"{pre}/services/", f"{pre}/tools/"]
    links = "".join(f'<a href="{h}"{" class=on" if k == on else ""}>{E(t)}</a>' for h, k, t in zip(hrefs, keys, u["nav"]))
    lng = "".join(f'<a href="{"" if l == "ar" else "/" + l}{path}"{" class=on" if l == lg else ""} hreflang="{l}">{n}</a>' for l, n in (("ar", "ع"), ("en", "EN"), ("fr", "FR")))
    q = "" if lg == "ar" else f"lang={lg}"
    return (f'<header class="tnav"><div class="tin"><a class="tlogo" href="{pre}/"><img src="/img/i-160bdf9b.webp" alt="Trio" width="34" height="34">Trio</a>'
            f'<nav class="tlinks" aria-label="Trio">{links}</nav><div class="tact"><span class="lng">{lng}</span>'
            f'<a id="acctLink" class="tsign" data-me="{E(x["me"])}" href="/account/{"?" + q if q else ""}">{E(x["signin"])}</a>'
            f'<a class="tb dark tstart" href="/account/?new=1{"&" + q if q else ""}">{E(u["start"])}</a>'
            f'<button class="tburger" type="button" aria-label="{E(x["menu"])}" aria-expanded="false" onclick="var h=this.closest(\'.tnav\');h.classList.toggle(\'open\');this.setAttribute(\'aria-expanded\',h.classList.contains(\'open\'))">{ico("menu", "ti s")}</button></div></div></header>')


def wa(text):
    return f"https://wa.me/{WA}?text=" + quote(text)


def badge(x, k):
    return f'<span class="badge b-{k}">{E(x[k])}</span>'


def foot(x, lg=None):
    lg = lg or {"rtl": "ar"}.get(x["dir"]) or ("fr" if x.get("menu") == "Menu" and x.get("signin") == "Se connecter" else "en")
    u, pre = UI[lg], ("" if lg == "ar" else "/" + lg)
    def href(h):
        if h == "WA":
            return wa("Trio")
        if h.startswith("tel:") or h in ARONLY or h == "/account/":
            return h + (f"?lang={lg}" if h == "/account/" and lg != "ar" else "")
        return pre + h
    cols = "".join(f'<div><h5>{E(t)}</h5>{"".join(f"<a href=\"{href(h)}\">{E(n)}</a>" for n, h in l)}</div>' for t, l in u["fcols"])
    return (f'<footer class="tfoot"><div class="tin"><a class="tlogo" href="{pre}/"><img src="/img/i-160bdf9b.webp" alt="" width="34" height="34">Trio</a><div class="tfc">{cols}</div>'
            f'<p class="tlegal"><span>{E(u["legal"])}</span><span><a href="{SAME[0]}" rel="noopener me">Instagram</a> · <a href="{SAME[1]}" rel="noopener me">Facebook</a></span></p></div></footer></body></html>\n')


def home(lg, x):
    h, c = x["home"], HOME[lg]
    ui = c["ui"]
    org = {"@context": "https://schema.org", "@type": "Organization", "@id": f"{SITE}/#org", "name": "Trio", "url": f"{SITE}/", "logo": f"{SITE}/icon-512.png",
           "alternateName": ["تريو", "شركة تريو", "Trio Corp"], "sameAs": SAME, "description": h["desc"],
           "contactPoint": {"@type": "ContactPoint", "telephone": "+20-122-882-7915", "contactType": "sales", "availableLanguage": ["ar", "en", "fr"]}}
    org = [org, {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE}/#website", "name": "Trio", "alternateName": ["تريو", "Trio Corp", "triocorp.net"],
                 "url": f"{SITE}/", "inLanguage": lg, "publisher": {"@id": f"{SITE}/#org"}}]
    pre = "" if lg == "ar" else "/" + lg
    ret = f'<script>(function(){{var q=new URLSearchParams(location.search);if(/^ACC-[A-Z0-9]{{6}}$/.test(q.get("order")||""))location.replace("{pre}/thanks/"+location.search);else if(/^#(order|plans|packages|features|faq|how|services|lifetime|custom|visit|remote)$/.test(location.hash))location.replace("{pre}/business/"+location.hash)}})()</script>'
    rows = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in ui["rows"])
    side = "".join(f'<span{" class=on" if k == 0 else ""}>{E(t)}</span>' for k, t in enumerate(ui["side"]))
    tiles = "".join(f'<a class="tile" href="{t if lg == "ar" else pre + t}">{ico(i)}<span>{E(n)}</span></a>' for i, n, t in c["tiles"])
    ratios = "".join(f'<div class="rr"><span>{E(a)}</span><i><b style="width:{w}%"></b></i><em>{E(v)}</em></div>' for a, v, w in ui["r"])
    lst = "".join(f"<li>{ico('check', 'ti s')}{E(t)}</li>" for t in c["f3_l"])
    apps = "".join(f'<div class="app">{ico(i)}<span>{E(n)}</span></div>' for i, n in c["f5_apps"])
    why = "".join(f'<div class="w">{ico(i)}<div><b>{E(t)}</b><span>{E(d)}</span></div></div>' for i, t, d in c["why"])
    p1, p2, p3 = ("52٪", "26٪", "22٪") if lg == "ar" else (("52 %", "26 %", "22 %") if lg == "fr" else ("52%", "26%", "22%"))
    kp3 = (f'<div><small>{E(ui["k1"])}</small><strong>{E(ui["v1"])}</strong></div><div><small>{E(ui["k2"])}</small><strong>{E(ui["v2"])}</strong></div>'
           f'<div><small>{E(ui["k3"])}</small><strong>{E(ui["v3"])}</strong></div>')
    kp2 = f'<div><small>{E(ui["k1"])}</small><strong>{E(ui["v1"])}</strong></div><div><small>{E(ui["k3"])}</small><strong>{E(ui["v3"])}</strong></div>'
    capjs = f"var v=this.p.value.trim();window.open('{wa('')}'+encodeURIComponent({json.dumps(c['cap_msg'])}+v),'_blank','noopener');return false"
    body = (f'<section class="hero"><div class="tin"><div class="copy"><h1>{E(c["h1"])}</h1><p>{E(c["lead"])}</p><div class="ctas"><a class="tb light" href="{pre}/business/">{E(c["c1"])}</a><a class="tb ghost" href="{pre}/tools/">{E(c["c2"])}</a></div></div>'
            f'<div class="comp" aria-hidden="true"><div class="win"><div class="side"><b>Trio Business</b>{side}</div><div class="main"><div class="kp">{kp3}</div><table class="mt">{rows}</table></div></div>'
            f'<div class="float"><small>{E(ui["an"])}</small><strong>{E(ui["av"])}</strong><svg viewBox="0 0 120 36" class="spark"><path d="M0 30 L20 26 L40 28 L60 18 L80 20 L100 9 L120 6"/></svg><small>{E(ui["an2"])}: <b>{E(ui["av2"])}</b></small></div></div></div></section>'
            f'<section class="band"><div class="tin"><h2 class="sm">{E(c["tiles_t"])}</h2><div class="tiles">{tiles}</div></div></section>'
            f'<main class="sec"><div class="tin">'
            f'<div class="card cream split"><div><span class="eb">{ico("pos", "ti s")}Trio Business</span><h2>{E(c["f1_h"])}</h2><p>{E(c["f1_p"])}</p><a class="tb dark" href="{pre}/business/">{E(c["f1_a"])}</a></div><div class="mini" aria-hidden="true"><div class="kp">{kp2}</div><table class="mt">{rows}</table></div></div>'
            f'<div class="card line split"><div><span class="eb">{ico("chart", "ti s")}{E(c["f2_t"])}</span><h2>{E(c["f2_h"])}</h2><p>{E(c["f2_p"])}</p><a class="tb outline" href="{pre}/tools/">{E(c["f2_a"])}</a></div><div class="sheet" aria-hidden="true">{ratios}<p class="verdict">{E(ui["verdict"])}</p></div></div>'
            f'<div class="two"><div class="card cream"><span class="eb">{ico("brief", "ti s")}{E(c["f3_h"])}</span><h3>{E(c["f3_p"])}</h3><ul class="tk">{lst}</ul><a class="tb dark" href="{wa(c["f3_h"])}" rel="noopener">{E(c["f3_a"])}</a></div>'
            f'<div class="card navy"><span class="eb">{ico("ball", "ti s")}{E(c["f4_h"])}</span><h3>{E(c["f4_p"])}</h3><div class="match"><div class="tm"><b>{E(c["f4_t"][0])}</b><span>{p1}</span></div><div class="tm d"><b>{E(c["f4_t"][1])}</b><span>{p2}</span></div><div class="tm"><b>{E(c["f4_t"][2])}</b><span>{p3}</span></div></div>'
            f'<div class="bar3"><i style="flex:52"></i><i style="flex:26"></i><i style="flex:22"></i></div><p class="note">{E(c["f4_n"])}</p><a class="tb light" href="{pre}/services/">{E(c["f4_a"])}</a></div></div>'
            f'<div class="card line erp"><div><span class="eb">{ico("grid", "ti s")}{E(c["f5_t"])}</span><h2>{E(c["f5_h"])}</h2><a class="tb outline" href="{pre}/erp/">{E(c["f5_a"])}</a></div><div class="apps">{apps}</div></div>'
            f'<div class="why">{why}</div>'
            f'<div class="card navy cap"><div><h2>{E(c["cap_h"])}</h2><p>{E(c["cap_p"])}</p></div><form onsubmit="{E(capjs)}"><input name="p" type="tel" inputmode="tel" autocomplete="tel" placeholder="{E(c["cap_in"])}" aria-label="{E(c["cap_in"])}" required><button class="tb light" type="submit">{E(c["cap_b"])}</button></form></div>'
            f'</div></main>')
    return head(lg, x, h["title"], h["desc"], "/", org) + ret + nav(lg, x, "home", "/") + body + foot(x, lg)


ERP_ICONS = ["acc", "buy", "box", "cart", "team", "chart"]
SVC_ICONS = ["chart", "grid", "doc", "ball"]


def erp(lg, x):
    e = x["erp"]
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Trio ERP", "applicationCategory": "BusinessApplication",
          "description": e["desc"], "publisher": {"@id": f"{SITE}/#org"}, "url": f"{SITE}{'' if lg == 'ar' else '/' + lg}/erp/"}
    mods = "".join(f'<div class="mod">{ico(i)}<h3>{E(t)}</h3><p>{E(d)}</p></div>' for i, (t, d) in zip(ERP_ICONS, e["mods"]))
    return (head(lg, x, e["title"], e["desc"], "/erp/", ld) + nav(lg, x, "erp", "/erp/") +
            f'<section class="hero solo"><div class="tin"><div class="copy"><h1>{E(e["h1"])}<span class="soonb">{E(x["soon"])}</span></h1><p>{E(e["lead"])}</p><div class="ctas"><a class="tb light" href="{wa(e["regmsg"])}" rel="noopener">{E(e["reg"])}</a></div></div></div></section>'
            f'<main class="sec"><div class="tin"><div class="mods">{mods}</div>'
            f'<div class="card navy cap"><div><h2>{E(e["reg"])}</h2><p>{E(e["lead"])}</p></div><div><a class="tb light" href="{wa(e["regmsg"])}" rel="noopener">{E(x["ask"])}</a></div></div></div></main>' + foot(x, lg))


def services(lg, x):
    s = x["svc"]
    pre = "" if lg == "ar" else "/" + lg
    ld = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Trio", "url": f"{SITE}{pre}/services/",
          "parentOrganization": {"@id": f"{SITE}/#org"}, "description": s["desc"],
          "hasOfferCatalog": {"@type": "OfferCatalog", "name": s["h1"], "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": g[0]}} for g in s["groups"]]}}
    open_ = {"ar": "افتح الأداة", "en": "Open the tool", "fr": "Ouvrir l’outil"}[lg]
    cards = []
    for k, (g, i) in enumerate(zip(s["groups"], SVC_ICONS)):
        kind = ["cream", "line", "cream", "navy"][k % 4]
        lst = "".join(f"<li>{ico('check', 'ti s')}{E(t)}</li>" for t in g[2])
        soon = f'<span class="soonb">{E(x["soon"])}</span>' if g[1] == "soon" else ""
        btn = (f'<a class="tb {"light" if kind == "navy" else "dark"}" href="{pre}{g[3]}">{open_}</a>' if len(g) > 3
               else f'<a class="tb {"light" if kind == "navy" else "dark"}" href="{wa(s["reqmsg"] + g[0])}" rel="noopener">{E(s["req"])}</a>')
        cards.append(f'<div class="card {kind} split"><div><span class="eb">{ico(i, "ti s")}{E(x["now"] if g[1] == "now" else x["soon"])}</span><h2>{E(g[0])}{soon}</h2>{btn}</div><ul class="tk">{lst}</ul></div>')
    return (head(lg, x, s["title"], s["desc"], "/services/", ld) + nav(lg, x, "services", "/services/") +
            f'<section class="hero solo"><div class="tin"><div class="copy"><h1>{E(s["h1"])}</h1><p>{E(s["lead"])}</p><div class="ctas"><a class="tb light" href="{wa(s["reqmsg"])}" rel="noopener">{E(x["ask"])}</a><a class="tb ghost" href="{pre}/tools/">{open_}</a></div></div></div></section>'
            f'<main class="sec"><div class="tin">{"".join(cards)}</div></main>' + foot(x, lg))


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
