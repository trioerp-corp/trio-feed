"""The company site: / (Trio), /erp/ and /plan/ (Trio ERP, Trio Plan — services agreed with each company), /services/ (financial services, data and sports analytics),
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
from trio_ui import ARONLY, FONTS, ICONS, UI, foot, ico, nav  # noqa: E402,F401

WA = "201228827915"
SAME = ["https://www.instagram.com/trio.erp/", "https://www.facebook.com/profile.php?id=61596978482933"]
E = html.escape

T = {
    "ar": dict(
        dir="rtl", menu="القائمة", signin="تسجيل الدخول", me="حسابي", new="إنشاء حساب", nav=["الرئيسية", "Trio Business", "Trio ERP", "الخدمات المالية والتحليل"], soon="قريبًا", now="متاح الآن", more="اعرف أكثر",
        ask="تواصل على واتساب", foot="© Trio — حلول برمجية ومالية للمنشآت والشركات",
        home=dict(
            title="Trio (Trio ERP) — حلول برمجية ومالية للمنشآت والشركات | برنامج تريو",
            desc="Trio شركة حلول برمجية ومالية: Trio Business لإدارة المبيعات والمخازن والحسابات في المنشآت الصغيرة، وTrio ERP للشركات المتوسطة، وTrio Plan للموازنات، واستشارات وتحليل مالي وتحليل بيانات.",
            h1="حلول برمجية ومالية تنمو مع منشأتك",
            lead="Trio تبني أدوات تدير بها منشأتك بثقة: برنامج جاهز للمنشآت الصغيرة، ونظام متكامل للشركات المتوسطة، وخبرة مالية وتحليلية تحوّل أرقامك إلى قرارات.",
            why_t="لماذا Trio؟",
            why=[("خبرة مالية قبل البرمجة", "نبني البرامج من منظور محاسبي: كل عملية تُقيَّد في حسابها الصحيح، وكل رقم له مصدر."),
                 ("مصمّمة على نشاطك", "لكل نشاط شاشاته ومصطلحاته وتقاريره، لا شاشة عامة تناسب الجميع ولا تناسب أحدًا."),
                 ("تعمل في كل الظروف", "برامجنا تعمل دون إنترنت داخل المنشأة، وتزامن عند الاتصال، وتأخذ نسخًا احتياطية تلقائيًا."),
                 ("تكبر معك", "تبدأ بـ Trio Business، وعندما يكبر عملك تنتقل إلى Trio ERP وخدمات التحليل دون أن تبدأ من الصفر.")],
            cta_t="تحدّث مع Trio", cta="أخبرنا بما تحتاجه منشأتك، ونقترح عليك الحل المناسب."),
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
            title="Trio (Trio ERP) — software and financial solutions for businesses",
            desc="Trio builds software and financial solutions: Trio Business for small businesses' sales, inventory and accounting, Trio ERP for mid-sized companies, Trio Plan for budgeting, and financial consulting and data analytics.",
            h1="Software and financial solutions that grow with your business",
            lead="Trio builds the tools to run your business with confidence: a ready program for small businesses, an integrated system for mid-sized companies, and financial and analytics expertise that turns your numbers into decisions.",
            why_t="Why Trio?",
            why=[("Finance first", "We build software from an accountant's point of view: every transaction is posted correctly and every number has a source."),
                 ("Made for your activity", "Each activity gets its own screens, words and reports."),
                 ("Works in every condition", "Our programs run offline inside the business, sync when connected and back up automatically."),
                 ("Grows with you", "Start with Trio Business and move to Trio ERP and analytics services as you grow, without starting over.")],
            cta_t="Talk to Trio", cta="Tell us what your business needs and we will suggest the right solution."),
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
            title="Trio (Trio ERP) — solutions logicielles et financières pour les entreprises",
            desc="Trio : Trio Business pour la caisse, le stock et la comptabilité des petites entreprises, Trio ERP pour les entreprises moyennes, Trio Plan pour les budgets, et conseil financier et analyse de données.",
            h1="Des solutions logicielles et financières qui grandissent avec vous",
            lead="Trio conçoit les outils pour gérer votre activité en confiance : un logiciel prêt pour les petites entreprises, un système intégré pour les entreprises moyennes, et une expertise financière et analytique qui transforme vos chiffres en décisions.",
            why_t="Pourquoi Trio ?",
            why=[("La finance d'abord", "Nous concevons nos logiciels du point de vue du comptable : chaque opération est bien comptabilisée et chaque chiffre a une source."),
                 ("Conçu pour votre activité", "Chaque activité a ses écrans, ses termes et ses rapports."),
                 ("Fonctionne en toutes conditions", "Nos logiciels fonctionnent hors ligne, se synchronisent une fois connectés et se sauvegardent automatiquement."),
                 ("Grandit avec vous", "Commencez avec Trio Business, puis passez à Trio ERP et aux services d'analyse sans repartir de zéro.")],
            cta_t="Parlez avec Trio", cta="Dites-nous ce dont votre entreprise a besoin et nous vous proposerons la bonne solution."),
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

# Trio ERP and Trio Plan: services agreed with each company, never sold online
PROD = {'ar': {'erp': {'title': 'Trio ERP — نظام متكامل للشركات المتوسطة | Trio',
                'desc': 'Trio ERP نظام متكامل يعمل على خادم شركتك: حسابات متعددة الشركات والفروع، ومبيعات ومشتريات ومخازن، وخزينة وبنوك، وموارد بشرية ورواتب، وأصول وتقارير. تواصل معنا لتحديد '
                        'التفاصيل.',
                'h1': 'Trio ERP — نظام واحد لكل إدارات الشركة',
                'lead': 'حسابات الشركة ومبيعاتها ومشترياتها ومخازنها وموظفوها في نظام واحد، يعمل على خادم داخل شركتك وتفتحه أجهزة الشبكة دون حاجة إلى إنترنت.',
                'alt': 'لوحة مؤشرات الشركة في Trio ERP ببيانات شركة تجريبية',
                'mods': [('الحسابات العامة', 'دليل حسابات يُستورد من Excel، وشركات وفروع وعملات متعددة، ومراكز تكلفة، وإقفال الشهور، وميزان المراجعة وقائمة الدخل والمركز المالي.'),
                         ('المبيعات والعملاء', 'عروض أسعار وأوامر بيع وفواتير ومرتجعات، وحد ائتمان لكل عميل، وأعمار المديونيات، وعمولات المندوبين، ومستندات شحنات التصدير.'),
                         ('المشتريات والموردون', 'أوامر شراء وفواتير ومرتجعات، وكشف حساب لكل مورد، ومواعيد استحقاق ما عليك.'),
                         ('المخازن', 'مخازن في أكثر من موقع، وتحويلات بينها، وجرد، ومتوسط تكلفة، وتنبيه عند حد الطلب.'),
                         ('الخزينة والبنوك', 'سندات قبض وصرف، وشيكات واردة وصادرة، ومطابقة كشف البنك.'),
                         ('الموارد البشرية والرواتب', 'حضور وإضافي، وإجازات باعتماد المدير، وسلف على أقساط، ورواتب شهرية بقيدها وقسائمها.'),
                         ('الأصول الثابتة', 'سجل الأصول والإهلاك الشهري بقيده.'),
                         ('الإدارات والمهام', 'هيكل إداري، ومهام ومؤشرات أداء، ومحادثات داخلية، وأرشيف مستندات.'),
                         ('الصلاحيات والاعتماد', 'صلاحيات لكل دور وشركة، وحد اعتماد لكل مستخدم، وسجل بكل ما جرى، ونسخة احتياطية يومية.')],
                'agree': ['الأقسام التي ستعمل عليها أولًا',
                          'عدد المستخدمين والأجهزة والشركات والفروع',
                          'نقل الحسابات والأصناف والأرصدة الافتتاحية',
                          'التركيب على خادم الشركة وتدريب كل إدارة',
                          'التعديلات الخاصة بنشاطك وطريقة الدعم'],
                'msg': 'أريد مناقشة تنفيذ Trio ERP في شركتي.\nاسم الشركة: \nالنشاط: \nعدد المستخدمين: '},
        'plan': {'title': 'Trio Plan — الموازنات والتوقعات والتخطيط المالي للشركات | Trio',
                 'desc': 'Trio Plan برنامج موازنات وتخطيط مالي يعمل فوق نظامك الحالي: نسخ وسيناريوهات، ومعادلات، وتوقعات، وجمع الموازنة من الإدارات، ومقارنة الفعلي بالمخطط. تواصل معنا لتحديد '
                         'التفاصيل.',
                 'h1': 'Trio Plan — موازنة شركتك في مكان واحد بدل عشرات الملفات',
                 'lead': 'تبني الموازنة وتجمعها من الإدارات وتقارنها بالفعلي كل شهر. يعمل مع برنامج الحسابات الذي تستخدمه الآن، ولا تحتاج إلى تغييره.',
                 'alt': 'لوحة الموازنة في Trio Plan ببيانات شركة تجريبية',
                 'mods': [('نسخ وسيناريوهات', 'موازنة أصلية وسيناريوهات متفائلة ومتحفظة تُبنى عليها، وتغيّر ما يختلف فقط.'),
                          ('معادلات واضحة', 'بنود محسوبة بمعادلات تشبه Excel، تُكتب مرة واحدة لكل المنتجات والإدارات والشهور.'),
                          ('التوقعات', 'تقدير الشهور القادمة من تاريخك: متوسط أو اتجاه أو موسمية أو نسبة نمو، مع الطريقة المستخدمة أمامك.'),
                          ('جمع الموازنة من الإدارات', 'لكل مسؤول بنوده وموعده، ثم يرسلها للمراجعة فتُعتمد أو تُعاد إليه بملاحظة.'),
                          ('الفعلي مقابل المخطط', 'تقارير بالشهر والبند والفرق ونسبته، ولوحات متابعة تُبنى كما تريد، وتصدير إلى Excel.'),
                          ('الربط بحساباتك', 'يقرأ الأرقام الفعلية من Trio ERP، أو من ملف Excel أو CSV يصدر من أي برنامج حسابات.'),
                          ('نماذج جاهزة للقطاعات', 'نموذج بداية للزراعة والمقاولات والمطاعم والتصنيع والعيادات وغيرها، تعدّله على شركتك.'),
                          ('الرواتب المصرية', 'معادلات لضريبة المرتبات والتأمينات داخل خطة الموظفين.'),
                          ('السرية والصلاحيات', 'بنود مثل المرتبات لا يراها إلا من تحدده، ونسخ معتمدة لا تتغير، وسجل بكل تعديل.')],
                 'agree': ['البنود والإدارات والمنتجات التي تخطط بها',
                           'مصدر الأرقام الفعلية وطريقة ربطه',
                           'عدد المستخدمين وصلاحية كل منهم',
                           'نقل موازنتك الحالية من Excel',
                           'التدريب ومتابعة أول دورة موازنة'],
                 'msg': 'أريد مناقشة استخدام Trio Plan في شركتي.\nاسم الشركة: \nالنشاط: \nبرنامج الحسابات الحالي: '},
        'x': {'cta': 'تواصل معنا لتحديد التفاصيل',
              'see': 'ما الذي يقدمه؟',
              'at': 'نتفق على التفاصيل معًا',
              'ap': 'لا يُباع هذا البرنامج أونلاين، فلكل شركة احتياجها. نتواصل معك ونتفق على:',
              'ht': 'كيف نبدأ؟',
              'steps': [('نفهم شركتك', 'مكالمة أو زيارة نعرف فيها طريقة عملك وما تحتاجه.'),
                        ('عرض مكتوب', 'نطاق العمل والمدة والتكلفة، قبل أي التزام.'),
                        ('تركيب ونقل البيانات', 'نجهّز البرنامج بحساباتك وأرصدتك ونراجعها معك.'),
                        ('تدريب ومتابعة', 'ندرّب فريقك ونتابع معه بعد بدء العمل.')]}},
 'en': {'erp': {'title': 'Trio ERP — integrated system for mid-sized companies | Trio',
                'desc': "Trio ERP runs on your company's own server: multi-company accounting, sales, purchasing, warehouses, cash and banks, HR and payroll, assets and reports. Contact us to agree "
                        'the details.',
                'h1': 'Trio ERP — one system for every department',
                'lead': 'Accounts, sales, purchasing, warehouses and people in one system. It runs on a server inside your company and opens on every computer on the network, with no internet '
                        'needed.',
                'alt': "Company dashboard in Trio ERP with a sample company's data",
                'mods': [('General accounting',
                          'Chart of accounts imported from Excel, multiple companies, branches and currencies, cost centres, month closing, trial balance, income statement and balance sheet.'),
                         ('Sales & customers', "Quotations, orders, invoices and returns, a credit limit per customer, ageing, salespeople's commissions and export shipment papers."),
                         ('Purchasing & suppliers', 'Purchase orders, invoices and returns, a statement for each supplier and the due dates of what you owe.'),
                         ('Warehouses', 'Warehouses in several locations, transfers, counts, average cost and an alert at the reorder level.'),
                         ('Cash & banks', 'Receipts and payments, incoming and outgoing cheques, and bank statement matching.'),
                         ('HR & payroll', 'Attendance and overtime, leave approved by the manager, advances in instalments, and monthly payroll with its entry and payslips.'),
                         ('Fixed assets', 'An asset register with monthly depreciation and its entry.'),
                         ('Departments & tasks', 'Company structure, tasks and performance indicators, internal chat and a document archive.'),
                         ('Rights & approvals', 'Rights per role and company, an approval limit per user, a log of everything done and a daily backup.')],
                'agree': ['The departments to start with',
                          'Number of users, computers, companies and branches',
                          'Moving your accounts, items and opening balances',
                          'Installation on your server and training for each department',
                          'Changes your business needs, and how support works'],
                'msg': "I'd like to discuss Trio ERP for my company.\nCompany: \nActivity: \nNumber of users: "},
        'plan': {'title': 'Trio Plan — budgeting, forecasting and financial planning | Trio',
                 'desc': 'Trio Plan is budgeting and planning software that works with your current accounting system: versions, scenarios, formulas, forecasts, budget collection and actual against '
                         'plan. Contact us to agree the details.',
                 'h1': "Trio Plan — your company's budget in one place, not dozens of files",
                 'lead': "Build the budget, collect it from departments and compare it with actuals every month. It works with the accounting software you use today; you don't have to replace it.",
                 'alt': "Budget overview in Trio Plan with a sample company's data",
                 'mods': [('Versions & scenarios', 'A base budget with optimistic and cautious scenarios built on it, changing only what differs.'),
                          ('Clear formulas', 'Excel-like formulas written once for all products, departments and months.'),
                          ('Forecasts', 'Coming months estimated from your history: average, trend, seasonal or a growth rate, with the method shown.'),
                          ('Budget collection', 'Each person gets their lines and a due date, then submits them to be approved or returned with a comment.'),
                          ('Actual against plan', 'Reports by month and line with the variance, boards you arrange yourself, and export to Excel.'),
                          ('Linked to your accounts', 'Reads actuals from Trio ERP, or from an Excel or CSV file exported by any accounting software.'),
                          ('Ready industry models', 'A starting model for farming, contracting, restaurants, manufacturing, clinics and more, adapted to your company.'),
                          ('Egyptian payroll', 'Salary tax and social insurance formulas inside the headcount plan.'),
                          ('Privacy & rights', 'Lines such as salaries are seen only by those you choose, approved versions are locked, and every change is logged.')],
                 'agree': ['The lines, departments and products you plan by',
                           'Where actuals come from and how they are linked',
                           'Number of users and what each may do',
                           'Moving your current budget from Excel',
                           'Training and support through the first budget cycle'],
                 'msg': "I'd like to discuss Trio Plan for my company.\nCompany: \nActivity: \nCurrent accounting software: "},
        'x': {'cta': 'Contact us to agree the details',
              'see': 'What it does',
              'at': 'We agree the details together',
              'ap': "This program isn't sold online, because every company needs something different. We get in touch and agree on:",
              'ht': 'How we start',
              'steps': [('We learn your company', 'A call or a visit to see how you work and what you need.'),
                        ('A written proposal', 'Scope, duration and cost, before any commitment.'),
                        ('Setup and data', 'We prepare the program with your accounts and balances and check them with you.'),
                        ('Training and follow-up', 'We train your team and stay with them after they start.')]}},
 'fr': {'erp': {'title': 'Trio ERP — système intégré pour les entreprises moyennes | Trio',
                'desc': 'Trio ERP fonctionne sur le serveur de votre entreprise : comptabilité multi-sociétés, ventes, achats, stocks, trésorerie, RH et paie, immobilisations et rapports. '
                        'Contactez-nous pour convenir des détails.',
                'h1': 'Trio ERP — un seul système pour tous les services',
                'lead': 'Comptabilité, ventes, achats, stocks et personnel dans un seul système. Il fonctionne sur un serveur dans votre entreprise et s’ouvre sur les postes du réseau, sans '
                        'internet.',
                'alt': 'Tableau de bord de Trio ERP avec les données d’une société d’exemple',
                'mods': [('Comptabilité générale',
                          'Plan comptable importé d’Excel, plusieurs sociétés, agences et devises, centres de coûts, clôture mensuelle, balance, compte de résultat et bilan.'),
                         ('Ventes et clients', 'Devis, commandes, factures et retours, plafond de crédit par client, balance âgée, commissions et documents d’expédition export.'),
                         ('Achats et fournisseurs', 'Commandes, factures et retours, relevé par fournisseur et échéances de vos dettes.'),
                         ('Stocks', 'Entrepôts sur plusieurs sites, transferts, inventaires, coût moyen et alerte au seuil de commande.'),
                         ('Caisse et banques', 'Encaissements et paiements, chèques reçus et émis, rapprochement bancaire.'),
                         ('RH et paie', 'Présence et heures supplémentaires, congés validés par le responsable, avances échelonnées, paie mensuelle avec écriture et bulletins.'),
                         ('Immobilisations', 'Registre des immobilisations et amortissement mensuel avec son écriture.'),
                         ('Services et tâches', 'Organigramme, tâches et indicateurs, messagerie interne et archives.'),
                         ('Droits et validations', 'Droits par rôle et par société, plafond de validation par utilisateur, journal des actions et sauvegarde quotidienne.')],
                'agree': ['Les services par lesquels commencer',
                          'Nombre d’utilisateurs, de postes, de sociétés et d’agences',
                          'Reprise des comptes, articles et soldes d’ouverture',
                          'Installation sur votre serveur et formation de chaque service',
                          'Adaptations à votre activité et modalités d’assistance'],
                'msg': 'Je souhaite discuter de Trio ERP pour mon entreprise.\nEntreprise : \nActivité : \nNombre d’utilisateurs : '},
        'plan': {'title': 'Trio Plan — budgets, prévisions et planification financière | Trio',
                 'desc': 'Trio Plan : budgets et planification avec votre logiciel comptable actuel. Versions, scénarios, formules, prévisions, collecte des budgets et comparaison au réalisé. '
                         'Contactez-nous pour convenir des détails.',
                 'h1': 'Trio Plan — le budget de votre entreprise en un seul endroit',
                 'lead': 'Construisez le budget, collectez-le auprès des services et comparez-le au réalisé chaque mois. Il fonctionne avec votre logiciel comptable actuel, sans le remplacer. '
                         'Interface en arabe et en anglais.',
                 'alt': 'Aperçu du budget dans Trio Plan avec les données d’une société d’exemple',
                 'mods': [('Versions et scénarios', 'Un budget de base et des scénarios optimistes ou prudents qui ne changent que ce qui diffère.'),
                          ('Formules claires', 'Des formules proches d’Excel, écrites une fois pour tous les produits, services et mois.'),
                          ('Prévisions', 'Les mois à venir estimés d’après votre historique : moyenne, tendance, saisonnalité ou croissance, avec la méthode affichée.'),
                          ('Collecte du budget', 'Chacun reçoit ses lignes et son échéance, puis les soumet pour validation ou retour commenté.'),
                          ('Réalisé et budget', 'Rapports par mois et par ligne avec les écarts, tableaux de bord à composer et export Excel.'),
                          ('Relié à vos comptes', 'Lit le réalisé depuis Trio ERP ou un fichier Excel ou CSV de tout logiciel comptable.'),
                          ('Modèles par secteur', 'Un modèle de départ pour l’agriculture, le BTP, la restauration, l’industrie, les cliniques et d’autres.'),
                          ('Paie égyptienne', 'Formules d’impôt sur les salaires et d’assurances sociales dans le plan des effectifs.'),
                          ('Confidentialité et droits', 'Les lignes comme les salaires ne sont vues que par les personnes choisies, et chaque modification est journalisée.')],
                 'agree': ['Les lignes, services et produits de votre plan',
                           'L’origine du réalisé et sa liaison',
                           'Nombre d’utilisateurs et droits de chacun',
                           'Reprise de votre budget Excel actuel',
                           'Formation et suivi du premier cycle budgétaire'],
                 'msg': 'Je souhaite discuter de Trio Plan pour mon entreprise.\nEntreprise : \nActivité : \nLogiciel comptable actuel : '},
        'x': {'cta': 'Contactez-nous pour les détails',
              'see': 'Ce qu’il fait',
              'at': 'Nous convenons des détails ensemble',
              'ap': 'Ce logiciel n’est pas vendu en ligne, car chaque entreprise a ses besoins. Nous vous contactons et convenons de :',
              'ht': 'Comment commencer',
              'steps': [('Comprendre votre entreprise', 'Un appel ou une visite pour voir votre façon de travailler.'),
                        ('Une proposition écrite', 'Périmètre, durée et coût, avant tout engagement.'),
                        ('Installation et données', 'Nous préparons le logiciel avec vos comptes et soldes et les vérifions avec vous.'),
                        ('Formation et suivi', 'Nous formons votre équipe et l’accompagnons après le démarrage.')]}}}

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
               f5_t="Trio ERP", f5_h="نظام واحد لكل إدارات الشركة.", f5_a="تعرّف على البرنامج", f6_t="Trio Plan", f6_h="موازنة شركتك وتوقعاتها في مكان واحد.",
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
               f5_t="Trio ERP", f5_h="One system for every department.", f5_a="See the program", f6_t="Trio Plan", f6_h="Your budget and forecasts in one place.",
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
               f5_t="Trio ERP", f5_h="Un seul système pour tous les services.", f5_a="Découvrir le logiciel", f6_t="Trio Plan", f6_h="Vos budgets et prévisions en un seul endroit.",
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
        style = f'<style>{css}{EXTRA}</style><link rel="stylesheet" href="/assets/trio-legacy.css?v=1">'
    return f"""<!doctype html><html lang="{lg}" dir="{x['dir']}"><head><script>if(location.hostname==="trioerp.pages.dev")location.replace("{SITE}"+location.pathname+location.search+location.hash)</script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">{alt}<link rel="alternate" hreflang="x-default" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/promo.jpg"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#04203f"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={FONTS[lg]}&display=swap">
{style}<link rel="stylesheet" href="/assets/trio.css?v=3"><script src="/assets/acct.js?v=2" defer></script><script src="/assets/lang.js?v=3" defer></script><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body{' class="v2"' if v2 else ''}>"""


def wa(text):
    return f"https://wa.me/{WA}?text=" + quote(text)


def badge(x, k):
    return f'<span class="badge b-{k}">{E(x[k])}</span>'


def home(lg, x):
    h, c = x["home"], HOME[lg]
    ui = c["ui"]
    org = {"@context": "https://schema.org", "@type": "Organization", "@id": f"{SITE}/#org", "name": "Trio", "url": f"{SITE}/", "logo": f"{SITE}/icon-512.png",
           "alternateName": ["تريو", "شركة تريو", "Trio ERP", "تريو ERP", "Trio Corp"], "sameAs": SAME, "description": h["desc"],
           "contactPoint": {"@type": "ContactPoint", "telephone": "+20-122-882-7915", "contactType": "sales", "availableLanguage": ["ar", "en", "fr"]}}
    org = [org, {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE}/#website", "name": "Trio", "alternateName": ["تريو", "Trio ERP", "Trio Corp", "triocorp.net"],
                 "url": f"{SITE}/", "inLanguage": lg, "publisher": {"@id": f"{SITE}/#org"}}]
    pre = "" if lg == "ar" else "/" + lg
    ret = f'<script>(function(){{var q=new URLSearchParams(location.search);if(/^ACC-[A-Z0-9]{{6}}$/.test(q.get("order")||""))location.replace("{pre}/thanks/"+location.search);else if(/^#(order|plans|packages|features|faq|how|services|lifetime|custom|visit|remote)$/.test(location.hash))location.replace("{pre}/business/"+location.hash)}})()</script>'
    rows = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in ui["rows"])
    side = "".join(f'<span{" class=on" if k == 0 else ""}>{E(t)}</span>' for k, t in enumerate(ui["side"]))
    tiles = "".join(f'<a class="tile" href="{t if lg == "ar" else pre + t}">{ico(i)}<span>{E(n)}</span></a>' for i, n, t in c["tiles"])
    ratios = "".join(f'<div class="rr"><span>{E(a)}</span><i><b style="width:{w}%"></b></i><em>{E(v)}</em></div>' for a, v, w in ui["r"])
    lst = "".join(f"<li>{ico('check', 'ti s')}{E(t)}</li>" for t in c["f3_l"])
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
            f'<div class="two">' + "".join(f'<div class="card line pc"><span class="eb">{ico(i, "ti s")}{E(t)}</span><h3>{E(d)}</h3><img src="/img/trio-{k}-{"ar" if lg == "ar" else "en"}.webp" width="1200" height="{hh}" alt="" loading="lazy"><a class="tb outline" href="{pre}/{k}/">{E(c["f5_a"])}</a></div>' for k, i, t, d, hh in (("erp", "grid", c["f5_t"], c["f5_h"], 667 if lg == "ar" else 628), ("plan", "chart", c["f6_t"], c["f6_h"], 701 if lg == "ar" else 628))) + '</div>'
            f'<div class="why">{why}</div>'
            f'<div class="card navy cap"><div><h2>{E(c["cap_h"])}</h2><p>{E(c["cap_p"])}</p></div><form onsubmit="{E(capjs)}"><input name="p" type="tel" inputmode="tel" autocomplete="tel" placeholder="{E(c["cap_in"])}" aria-label="{E(c["cap_in"])}" required><button class="tb light" type="submit">{E(c["cap_b"])}</button></form></div>'
            f'</div></main>')
    return head(lg, x, h["title"], h["desc"], "/", org) + ret + nav(lg, x, "home", "/") + body + foot(x, lg)


MOD_ICONS = {"erp": ["acc", "cart", "buy", "box", "wallet", "team", "brief", "branch", "lock"], "plan": ["branch", "doc", "chart", "team", "acc", "grid", "brief", "wallet", "lock"]}
SVC_ICONS = ["chart", "grid", "doc", "ball"]


def product(lg, x, key):
    """A program offered as a service: what it does, how we start, and what is agreed. No price and no online purchase."""
    e, c = PROD[lg][key], PROD[lg]["x"]
    name, path = {"erp": ("Trio ERP", "/erp/"), "plan": ("Trio Plan", "/plan/")}[key]
    img, h = f"/img/trio-{key}-{'ar' if lg == 'ar' else 'en'}.webp", {("erp", "ar"): 667, ("erp", "en"): 628, ("plan", "ar"): 701, ("plan", "en"): 628}[(key, "ar" if lg == "ar" else "en")]
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": name, "applicationCategory": "BusinessApplication", "operatingSystem": "Windows",
          "description": e["desc"], "publisher": {"@id": f"{SITE}/#org"}, "url": f"{SITE}{'' if lg == 'ar' else '/' + lg}{path}"}
    mods = "".join(f'<div class="mod">{ico(i)}<h3>{E(t)}</h3><p>{E(d)}</p></div>' for i, (t, d) in zip(MOD_ICONS[key], e["mods"]))
    steps = "".join(f'<li><b>{E(t)}</b><span>{E(d)}</span></li>' for t, d in c["steps"])
    agree = "".join(f"<li>{ico('check', 'ti s')}{E(t)}</li>" for t in e["agree"])
    btn = f'<a class="tb light" href="{wa(e["msg"])}" rel="noopener">{E(c["cta"])}</a>'
    return (head(lg, x, e["title"], e["desc"], path, ld) + nav(lg, x, key, path) +
            f'<section class="hero shot"><div class="tin"><div class="copy"><h1>{E(e["h1"])}</h1><p>{E(e["lead"])}</p><div class="ctas">{btn}<a class="tb ghost" href="#mods">{E(c["see"])}</a></div></div>'
            f'<img src="{img}" width="1200" height="{h}" alt="{E(e["alt"])}" fetchpriority="high"></div></section>'
            f'<main class="sec"><div class="tin"><div class="mods" id="mods">{mods}</div>'
            f'<div class="card line"><h2>{E(c["ht"])}</h2><ol class="steps">{steps}</ol></div>'
            f'<div class="card navy split"><div><h2>{E(c["at"])}</h2><p>{E(c["ap"])}</p>{btn}</div><ul class="tk">{agree}</ul></div></div></main>' + foot(x, lg))


def erp(lg, x):
    return product(lg, x, "erp")


def plan(lg, x):
    return product(lg, x, "plan")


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
    paths = [f"{pre}{q}" for pre in ("", "/en", "/fr") for q in ("/", "/business/", "/erp/", "/plan/", "/services/")] + ["/tools/", "/en/tools/", "/fr/tools/", "/football/", "/en/football/", "/fr/football/", "/football/compare/", "/en/football/compare/", "/fr/football/compare/"]
    for q in paths:
        s = re.sub(r"\s*<url><loc>" + re.escape(SITE + q) + r"</loc>.*?</url>", "", s, flags=re.S)
    add = "".join(f"<url><loc>{SITE}{q}</loc><lastmod>{today}</lastmod><priority>{'1.0' if q in ('/', '/business/') else '0.8'}</priority></url>\n" for q in paths)
    p.write_text(s.replace("</urlset>", add + "</urlset>"), encoding="utf-8")


if __name__ == "__main__":
    for lg, x in T.items():
        base = ROOT if lg == "ar" else ROOT / lg
        for sub, fn in (("", home), ("erp", erp), ("plan", plan), ("services", services)):
            d = base / sub if sub else base
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(fn(lg, x), encoding="utf-8")
    sitemap()
    print("ok")
