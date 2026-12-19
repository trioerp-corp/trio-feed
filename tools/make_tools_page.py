"""The client online analysis tool: /tools/ (Arabic). The analysis runs in the visitor's browser (Pyodide):
the files never leave the device. Runtime and bundle are built by trio-core/tools/build_web.py into site/tools/.
Run: python tools/make_tools_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_company_pages import SITE, T, foot, head, nav, wa  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402

BUNDLE_V = "5"  # bump when trio_basic.zip changes (cache busting)

CSS = """
.tool{background:#fff;border:1px solid #dce5ef;border-radius:18px;padding:22px;margin:26px 0;box-shadow:0 8px 30px rgba(4,32,63,.06)}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}.tabs button{font:700 15px 'IBM Plex Sans Arabic',sans-serif;border:1.5px solid #cfdbe8;background:#f4f7fb;color:#04203f;border-radius:999px;padding:9px 18px;cursor:pointer}
.tabs button.on{background:#04203f;color:#fff;border-color:#04203f}
.drop{border:2px dashed #9fb6cc;border-radius:14px;padding:26px;text-align:center;background:#f8fbfe;cursor:pointer;transition:.2s}.drop.hover{border-color:#17698f;background:#eef6fb}
.drop b{display:block;font-size:17px;margin-bottom:4px}.drop small{color:#56677d}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px}.muted{color:#56677d;font-size:14px}
.status{margin-top:12px;font-size:15px;color:#17698f;min-height:22px}.status.err{color:#b42318}
.kp{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin:14px 0}.kp div{border:1px solid #dce5ef;border-radius:12px;padding:10px 12px;background:#fff}
.kp b{display:block;font-size:22px;direction:ltr;unicode-bidi:plaintext;text-align:left}[dir=rtl] .kp b{text-align:right}.kp span{font-size:13px;color:#56677d}
table.r{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 18px}table.r th,table.r td{border-bottom:1px solid #e6edf4;padding:7px 8px;text-align:right;vertical-align:top}
table.r thead th{background:#f4f7fb;font-weight:700}table.r td.n{direction:ltr;text-align:left;font-variant-numeric:tabular-nums;white-space:nowrap}
.v-good{color:#0f7a5c;font-weight:700}.v-ok{color:#8a5a00;font-weight:700}.v-weak{color:#b42318;font-weight:700}
ul.nt{list-style:none;padding:0}ul.nt li{padding:8px 0;border-bottom:1px dashed #e3e9f0}ul.nt li i{font-style:normal;display:inline-block;width:20px}
.bars{margin:8px 0 18px}.bar{display:grid;grid-template-columns:minmax(110px,32%) 1fr auto;gap:8px;align-items:center;padding:3px 4px;border-radius:6px}
.bar:hover{background:#f1f6fb}.bar .t{font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.bar .k{height:14px;border-radius:4px 0 0 4px;background:#257de0;min-width:2px}
.bar .v{font-size:13px;direction:ltr;font-variant-numeric:tabular-nums;color:#0a1f3c}
.chart{position:relative;margin:6px 0 18px}.chart svg{width:100%;height:auto;display:block;direction:ltr}.tip{position:absolute;pointer-events:none;background:#04203f;color:#fff;font-size:13px;border-radius:8px;padding:5px 9px;white-space:nowrap;transform:translate(-50%,-110%);display:none}
.warn{background:#fff7e6;border:1px solid #f3d9a4;border-radius:12px;padding:10px 12px;margin:10px 0}
.up{background:#04203f;color:#e9f1f8;border-radius:16px;padding:18px 20px;margin:20px 0}.up h3{color:#3cc2b5;margin:0 0 6px}.up a{color:#fff}
select.mp{font:inherit;font-size:13px;padding:4px;border-radius:8px;border:1px solid #cfdbe8;max-width:220px}
.hide{display:none!important}h3.s{margin:22px 0 6px;font-size:19px}
@media print{header,footer,.tabs,.drop,.row,.up,.noprint{display:none!important}.tool{border:0;box-shadow:none;padding:0}}
"""

STR = {'ar': {'loading_pct': 'جاري تجهيز أداة التحليل على جهازك… {p}٪ (أول مرة فقط)', 'load_py': 'جاري تحميل محرك التحليل…', 'load_libs': 'جاري تحميل مكتبات التحليل…', 'ready': 'جاهز ✔ — اختر ملفك', 'loading': 'جاري تجهيز أداة التحليل على جهازك… (أول مرة فقط، حوالي 20 ميجا)', 'bad_type': 'الملف لازم يكون Excel (xlsx) أو CSV', 'too_big': 'الملف أكبر من 40 ميجا — قسّمه أو تواصل معنا', 'running': 'جاري التحليل على جهازك…', 'done': 'تم التحليل في {s} ثانية — الملف لم يغادر جهازك', 'failed': 'تعذر تحليل الملف: ', 'net_sales': 'صافي المبيعات', 'growth': 'نمو ', 'net_profit': 'صافي الربح', 'margin': 'هامش ', 'current_ratio': 'نسبة التداول', 'cr_hint': 'الأصول المتداولة ÷ الالتزامات المتداولة', 'roe': 'العائد على حقوق الملكية', 'data_warn': 'تنبيه على البيانات:', 'calc': 'محسوب', 'vs': 'مقابل', 'diff': 'الفرق', 'warn_hint': 'غالبًا فيه حساب اتربط ببند غلط أو ناقص — راجع جدول ربط الحسابات تحت.', 'summary': 'الخلاصة', 'ratios': 'النسب المالية', 'verdict': 'الحكم', 'trend': 'الاتجاه', 'good': '● جيد', 'ok': '◐ مقبول', 'weak': '▲ ضعيف', 'no_int': 'لا توجد فوائد', 'days': ' يوم', 'be': 'نقطة التعادل', 'be_sales': 'مبيعات التعادل السنوية', 'monthly_': 'شهريًا ', 'mos': 'هامش الأمان', 'mos_hint': 'كم يمكن أن تقل المبيعات قبل الخسارة', 'cmr': 'نسبة هامش المساهمة', 'ol': 'الرافعة التشغيلية', 'ol_hint': 'زيادة 1٪ في المبيعات ترفع الربح بهذه النسبة', 'be_note': 'افتراض: تكلفة المبيعات متغيرة بالكامل ونصف مصروفات البيع متغير والباقي ثابت.', 'adv_fin': 'التحليل المالي المتقدم', 'adv_fin_d': 'قائمة التدفقات النقدية، مؤشرات التعثر وجودة الأرباح (Altman وPiotroski وBeneish)، توقعات 3–5 سنوات بثلاث سيناريوهات، محاكاة 10,000 سيناريو للمخاطر، وتقييم المنشأة — يقدمه فريق Trio في تقرير PDF وExcel.', 'is_': 'قائمة الدخل', 'bs_': 'قائمة المركز المالي', 'as_read': 'كما فُهمت من الملف', 'item': 'البند', 'mapping': 'ربط الحسابات بالبنود', 'map_weak': '{n} حساب يحتاج مراجعة (معروض أولًا). صحّح أي ربط ثم اضغط «أعد التحليل».', 'map_ok': 'كل الحسابات اتربطت بثقة.', 'acc_in_file': 'الحساب في الملف', 'line': 'البند', 'conf': 'الثقة', 'unmapped': '— غير مربوط —', 'show_all': 'عرض كل الحسابات', 'remap': 'أعد التحليل بالتصحيحات', 'total_sales': 'إجمالي المبيعات', 'invoices': 'عدد الفواتير', 'aov': 'متوسط الفاتورة ', 'daily': 'متوسط المبيعات اليومية', 'per_inv': ' صنف في الفاتورة', 'customers': 'العملاء المسجلون', 'walkin': 'بيع بدون عميل مسجل ', 'gm': 'هامش الربح الإجمالي', 'gm_hint': 'من عمود التكلفة', 'cols': 'تم التعرف على الأعمدة: ', 'valid': ' سطر صالح من ', 'clean_steps': 'خطوات تنظيف البيانات', 'monthly': 'المبيعات الشهرية', 'partial_note': 'النقطة المفرغة = شهر غير مكتمل في البيانات.', 'partial': ' (شهر غير مكتمل)', 'month': 'الشهر', 'sales': 'المبيعات', 'inv': 'الفواتير', 'mom': 'عن الشهر السابق', 'yoy': 'عن نفس الشهر العام الماضي', 'by_day': 'متوسط المبيعات حسب اليوم', 'by_hour': 'توزيع الفواتير على ساعات اليوم', 'top_item': 'أعلى الأصناف مبيعًا', 'top_category': 'المجموعات', 'top_branch': 'الفروع', 'abc': 'تصنيف الأصناف ABC/XYZ', 'cls': 'الفئة ', 'items_': ' صنف', 'of_sales': ' من المبيعات', 'share': 'النصيب', 'tip': 'التوصية', 'adv_data': 'تحليل البيانات المتقدم', 'adv_data_d': 'توقع المبيعات والكميات لكل صنف بدقة مختبرة، شرائح العملاء (RFM) ونسب رجوعهم، الأصناف التي تُشترى معًا، والأيام غير العادية — يقدمه فريق Trio في تقرير كامل.', 'ask_adv': 'اطلب التحليل المتقدم', 'want': 'أريد ', 'print_': 'حفظ التقرير PDF / طباعة', 'chart_label': 'المبيعات الشهرية', 'roles': {'date': 'التاريخ', 'invoice': 'الفاتورة', 'customer': 'العميل', 'item': 'الصنف', 'category': 'المجموعة', 'qty': 'الكمية', 'price': 'السعر', 'amount': 'القيمة', 'cost': 'التكلفة', 'branch': 'الفرع'}, 'pct': '٪', 'pro_h': 'التقرير المتقدم', 'pro_lead': 'تحليل كامل بالنموذج القوي (التدفقات النقدية، مؤشرات التعثر، التوقعات ومحاكاة المخاطر والتقييم — أو توقع المبيعات وشرائح العملاء والأصناف المرتبطة) في تقرير PDF وملف Excel. يُجهَّز خلال دقائق ويصلك هنا وعلى بريدك.', 'pro_no': 'التقرير المتقدم متاح للمشتركين.', 'pro_ask': 'اطلب الاشتراك', 'pro_kind_fin': 'تحليل مالي متقدم', 'pro_kind_sales': 'تحليل مبيعات متقدم', 'pro_file': 'الملف', 'pro_wacc': 'تكلفة رأس المال (اختياري، ٪) للتقييم', 'pro_g': 'النمو الدائم (اختياري، ٪)', 'pro_send': 'أرسل للتحليل', 'pro_sending': 'جاري الإرسال…', 'pro_sent': 'تم الاستلام ✔ — سيظهر التقرير هنا عند جاهزيته', 'pro_list': 'طلباتك', 'pro_none': 'لا توجد طلبات بعد.', 'st_queued': 'في الانتظار', 'st_running': 'جاري التحليل', 'st_done': 'جاهز', 'st_failed': 'تعذر', 'dl_pdf': 'تحميل PDF', 'dl_xlsx': 'تحميل Excel', 'pro_left': 'المتبقي: {n} تقرير', 'pro_until': 'الاشتراك حتى {d}', 'pro_lang_note': ''}, 'en': {'loading_pct': 'Preparing the analysis tool on your device… {p}% (first time only)', 'load_py': 'Loading the analysis engine…', 'load_libs': 'Loading the analysis libraries…', 'ready': 'Ready ✔ — choose your file', 'loading': 'Preparing the analysis tool on your device… (first time only, about 20 MB)', 'bad_type': 'The file must be Excel (xlsx) or CSV', 'too_big': 'The file is over 40 MB — split it or contact us', 'running': 'Analysing on your device…', 'done': 'Analysed in {s} s — the file never left your device', 'failed': 'Could not analyse the file: ', 'net_sales': 'Net sales', 'growth': 'growth ', 'net_profit': 'Net profit', 'margin': 'margin ', 'current_ratio': 'Current ratio', 'cr_hint': 'Current assets ÷ current liabilities', 'roe': 'Return on equity', 'data_warn': 'Data warning:', 'calc': 'computed', 'vs': 'vs', 'diff': 'difference', 'warn_hint': 'An account is probably mapped to the wrong line or missing — check the mapping table below.', 'summary': 'Summary', 'ratios': 'Financial ratios', 'verdict': 'Verdict', 'trend': 'Trend', 'good': '● Good', 'ok': '◐ Fair', 'weak': '▲ Weak', 'no_int': 'no interest', 'days': ' days', 'be': 'Break-even', 'be_sales': 'Annual break-even sales', 'monthly_': 'monthly ', 'mos': 'Margin of safety', 'mos_hint': 'how far sales can fall before a loss', 'cmr': 'Contribution margin ratio', 'ol': 'Operating leverage', 'ol_hint': 'a 1% rise in sales lifts profit by this many %', 'be_note': 'Assumption: cost of sales fully variable, half of selling expenses variable, the rest fixed.', 'adv_fin': 'Advanced financial analysis', 'adv_fin_d': 'Cash-flow statement, distress and earnings-quality scores (Altman, Piotroski, Beneish), 3–5 year forecasts in three scenarios, a 10,000-scenario risk simulation and a valuation — prepared by the Trio team as a PDF and Excel report.', 'is_': 'Income statement', 'bs_': 'Balance sheet', 'as_read': 'as read from the file', 'item': 'Line', 'mapping': 'Account mapping', 'map_weak': '{n} account(s) need a look (shown first). Correct any mapping, then press “Re-run”.', 'map_ok': 'All accounts were mapped with confidence.', 'acc_in_file': 'Account in the file', 'line': 'Line', 'conf': 'Confidence', 'unmapped': '— not mapped —', 'show_all': 'Show all accounts', 'remap': 'Re-run with corrections', 'total_sales': 'Total sales', 'invoices': 'Invoices', 'aov': 'average invoice ', 'daily': 'Average daily sales', 'per_inv': ' items per invoice', 'customers': 'Registered customers', 'walkin': 'sales without a registered customer ', 'gm': 'Gross margin', 'gm_hint': 'from the cost column', 'cols': 'Columns recognised: ', 'valid': ' valid lines of ', 'clean_steps': 'Data cleaning steps', 'monthly': 'Monthly sales', 'partial_note': 'Hollow point = incomplete month in the data.', 'partial': ' (incomplete month)', 'month': 'Month', 'sales': 'Sales', 'inv': 'Invoices', 'mom': 'vs previous month', 'yoy': 'vs same month last year', 'by_day': 'Average sales by weekday', 'by_hour': 'Invoices by hour of day', 'top_item': 'Top-selling items', 'top_category': 'Categories', 'top_branch': 'Branches', 'abc': 'ABC/XYZ item classification', 'cls': 'Class ', 'items_': ' items', 'of_sales': ' of sales', 'share': 'Share', 'tip': 'Recommendation', 'adv_data': 'Advanced data analysis', 'adv_data_d': 'Tested sales and quantity forecasts per item, customer segments (RFM) and retention, items bought together and unusual days — a full report by the Trio team.', 'ask_adv': 'Request the advanced analysis', 'want': 'I would like: ', 'print_': 'Save report as PDF / print', 'chart_label': 'Monthly sales', 'roles': {'date': 'date', 'invoice': 'invoice', 'customer': 'customer', 'item': 'item', 'category': 'category', 'qty': 'quantity', 'price': 'price', 'amount': 'amount', 'cost': 'cost', 'branch': 'branch'}, 'pct': '%', 'pro_h': 'Advanced report', 'pro_lead': 'A full analysis with the advanced model (cash flow, distress scores, forecasts, risk simulation and valuation — or sales forecasts, customer segments and items bought together) as a PDF and an Excel file. Ready within minutes, here and by email.', 'pro_no': 'The advanced report is available to subscribers.', 'pro_ask': 'Ask to subscribe', 'pro_kind_fin': 'Advanced financial analysis', 'pro_kind_sales': 'Advanced sales analysis', 'pro_file': 'File', 'pro_wacc': 'Cost of capital (optional, %) for the valuation', 'pro_g': 'Terminal growth (optional, %)', 'pro_send': 'Send for analysis', 'pro_sending': 'Sending…', 'pro_sent': 'Received ✔ — the report will appear here when ready', 'pro_list': 'Your requests', 'pro_none': 'No requests yet.', 'st_queued': 'Waiting', 'st_running': 'Analysing', 'st_done': 'Ready', 'st_failed': 'Failed', 'dl_pdf': 'Download PDF', 'dl_xlsx': 'Download Excel', 'pro_left': 'Remaining: {n} report(s)', 'pro_until': 'Subscription until {d}', 'pro_lang_note': 'Advanced reports are currently written in Arabic.'}, 'fr': {'loading_pct': 'Préparation de l’outil sur votre appareil… {p} % (la première fois seulement)', 'load_py': 'Chargement du moteur d’analyse…', 'load_libs': 'Chargement des bibliothèques d’analyse…', 'ready': 'Prêt ✔ — choisissez votre fichier', 'loading': 'Préparation de l’outil sur votre appareil… (la première fois seulement, environ 20 Mo)', 'bad_type': 'Le fichier doit être Excel (xlsx) ou CSV', 'too_big': 'Le fichier dépasse 40 Mo — découpez-le ou contactez-nous', 'running': 'Analyse sur votre appareil…', 'done': 'Analysé en {s} s — le fichier n’a pas quitté votre appareil', 'failed': 'Analyse impossible : ', 'net_sales': 'Ventes nettes', 'growth': 'croissance ', 'net_profit': 'Résultat net', 'margin': 'marge ', 'current_ratio': 'Liquidité générale', 'cr_hint': 'Actif courant ÷ passif courant', 'roe': 'Rentabilité des capitaux propres', 'data_warn': 'Alerte sur les données :', 'calc': 'calculé', 'vs': 'contre', 'diff': 'écart', 'warn_hint': 'Un compte est sans doute mal affecté ou manquant — voir la table de correspondance ci-dessous.', 'summary': 'Synthèse', 'ratios': 'Ratios financiers', 'verdict': 'Avis', 'trend': 'Tendance', 'good': '● Bon', 'ok': '◐ Correct', 'weak': '▲ Faible', 'no_int': 'pas d’intérêts', 'days': ' jours', 'be': 'Point mort', 'be_sales': 'Chiffre d’affaires du point mort', 'monthly_': 'par mois ', 'mos': 'Marge de sécurité', 'mos_hint': 'baisse possible des ventes avant perte', 'cmr': 'Taux de marge sur coûts variables', 'ol': 'Levier opérationnel', 'ol_hint': '+1 % de ventes augmente le résultat de ce nombre de %', 'be_note': 'Hypothèse : coût des ventes entièrement variable, la moitié des frais commerciaux variable, le reste fixe.', 'adv_fin': 'Analyse financière avancée', 'adv_fin_d': 'Tableau des flux de trésorerie, scores de défaillance et de qualité des résultats (Altman, Piotroski, Beneish), prévisions à 3–5 ans en trois scénarios, simulation de 10 000 scénarios de risque et valorisation — rapport PDF et Excel par l’équipe Trio.', 'is_': 'Compte de résultat', 'bs_': 'Bilan', 'as_read': 'tel que lu dans le fichier', 'item': 'Poste', 'mapping': 'Correspondance des comptes', 'map_weak': '{n} compte(s) à vérifier (affichés en premier). Corrigez puis cliquez « Relancer ».', 'map_ok': 'Tous les comptes ont été affectés avec confiance.', 'acc_in_file': 'Compte du fichier', 'line': 'Poste', 'conf': 'Confiance', 'unmapped': '— non affecté —', 'show_all': 'Afficher tous les comptes', 'remap': 'Relancer avec les corrections', 'total_sales': 'Ventes totales', 'invoices': 'Factures', 'aov': 'panier moyen ', 'daily': 'Ventes moyennes par jour', 'per_inv': ' articles par facture', 'customers': 'Clients enregistrés', 'walkin': 'ventes sans client enregistré ', 'gm': 'Marge brute', 'gm_hint': 'd’après la colonne coût', 'cols': 'Colonnes reconnues : ', 'valid': ' lignes valides sur ', 'clean_steps': 'Étapes de nettoyage', 'monthly': 'Ventes mensuelles', 'partial_note': 'Point creux = mois incomplet dans les données.', 'partial': ' (mois incomplet)', 'month': 'Mois', 'sales': 'Ventes', 'inv': 'Factures', 'mom': 'vs mois précédent', 'yoy': 'vs même mois l’an dernier', 'by_day': 'Ventes moyennes par jour de semaine', 'by_hour': 'Factures par heure', 'top_item': 'Meilleures ventes', 'top_category': 'Catégories', 'top_branch': 'Points de vente', 'abc': 'Classement ABC/XYZ des articles', 'cls': 'Classe ', 'items_': ' articles', 'of_sales': ' des ventes', 'share': 'Part', 'tip': 'Recommandation', 'adv_data': 'Analyse de données avancée', 'adv_data_d': 'Prévisions testées des ventes et des quantités par article, segments clients (RFM) et fidélité, articles achetés ensemble et jours inhabituels — rapport complet par l’équipe Trio.', 'ask_adv': 'Demander l’analyse avancée', 'want': 'Je souhaite : ', 'print_': 'Enregistrer en PDF / imprimer', 'chart_label': 'Ventes mensuelles', 'roles': {'date': 'date', 'invoice': 'facture', 'customer': 'client', 'item': 'article', 'category': 'catégorie', 'qty': 'quantité', 'price': 'prix', 'amount': 'montant', 'cost': 'coût', 'branch': 'point de vente'}, 'pct': ' %', 'pro_h': 'Rapport avancé', 'pro_lead': 'Une analyse complète avec le modèle avancé (flux de trésorerie, scores de défaillance, prévisions, simulation des risques et valorisation — ou prévisions des ventes, segments clients et articles achetés ensemble) en PDF et Excel. Prêt en quelques minutes, ici et par e-mail.', 'pro_no': 'Le rapport avancé est réservé aux abonnés.', 'pro_ask': 'Demander un abonnement', 'pro_kind_fin': 'Analyse financière avancée', 'pro_kind_sales': 'Analyse des ventes avancée', 'pro_file': 'Fichier', 'pro_wacc': 'Coût du capital (facultatif, %) pour la valorisation', 'pro_g': 'Croissance à l’infini (facultatif, %)', 'pro_send': 'Envoyer pour analyse', 'pro_sending': 'Envoi…', 'pro_sent': 'Reçu ✔ — le rapport apparaîtra ici une fois prêt', 'pro_list': 'Vos demandes', 'pro_none': 'Aucune demande pour l’instant.', 'st_queued': 'En attente', 'st_running': 'Analyse en cours', 'st_done': 'Prêt', 'st_failed': 'Échec', 'dl_pdf': 'Télécharger le PDF', 'dl_xlsx': 'Télécharger l’Excel', 'pro_left': 'Reste : {n} rapport(s)', 'pro_until': 'Abonnement jusqu’au {d}', 'pro_lang_note': 'Les rapports avancés sont pour l’instant rédigés en arabe.'}}

JS = r"""
(function(){
const S=__S__, LANG="__LANG__";
const $=id=>document.getElementById(id);
const ESC=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const N=(v,d=0)=>v==null||v==="inf"||v==="-inf"||isNaN(v)?"—":Number(v).toLocaleString("en-US",{maximumFractionDigits:d,minimumFractionDigits:d});
const P=(v,d=1)=>v==null||isNaN(v)?"—":(v*100).toLocaleString("en-US",{maximumFractionDigits:d,minimumFractionDigits:d})+S.pct;
const U={"%":v=>P(v),"x":v=>v==="inf"?S.no_int:N(v,2),"d":v=>v==null?"—":N(v)+S.days,"n":v=>N(v)};
const VERD={good:[S.good,"v-good"],ok:[S.ok,"v-ok"],weak:[S.weak,"v-weak"],na:["—",""],info:["",""]};
let tool="fin", worker=null, ready=null, lastFile=null, lastName="", mapping={};

function gate(){
  const A=window.TrioAcct, signed=!!(A&&A.token());
  $("gate").classList.toggle("hide",signed); $("app").classList.toggle("hide",!signed);
  if(signed){ boot(); proWire(); proLoad(); }
}
function boot(){
  if(ready) return ready;
  worker=new Worker("/tools/worker.js?v=__V__");
  ready=new Promise((res,rej)=>{
    worker.onmessage=e=>{const m=e.data; if(m.type==="ready"){status(S.ready);res();} else if(m.type==="progress"){status(m.key==="loading_pct"?S.loading_pct.replace("{p}",m.pct):(S[m.key]||m.text||S.loading));} else if(m.type==="error"&&!m.id){status(m.text,true);rej(m.text);} else if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id];}};
  });
  status(S.loading);
  worker.postMessage({type:"init",bundle:"/tools/trio_basic.zip?v=__V__",lang:LANG});
  return ready;
}
const pend={}; let seq=0;
function run(cmd,payload){return new Promise((res,rej)=>{const id=++seq; pend[id]=m=>m.type==="result"?res(JSON.parse(m.json)):rej(m.text); worker.postMessage(Object.assign({type:cmd,id},payload));});}
function status(t,err){const s=$("status"); s.textContent=t; s.classList.toggle("err",!!err);}

document.querySelectorAll(".tabs button").forEach(b=>b.onclick=()=>{tool=b.dataset.t; document.querySelectorAll(".tabs button").forEach(x=>x.classList.toggle("on",x===b));
  $("hint-fin").classList.toggle("hide",tool!=="fin"); $("hint-sales").classList.toggle("hide",tool!=="sales"); $("out").innerHTML=""; mapping={}; if(ready) status(S.ready);});
const drop=$("drop"), inp=$("file");
drop.onclick=()=>inp.click();
["dragover","dragenter"].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add("hover");}));
["dragleave","drop"].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.remove("hover");}));
drop.addEventListener("drop",ev=>{if(ev.dataTransfer.files[0]) take(ev.dataTransfer.files[0]);});
inp.onchange=()=>{if(inp.files[0]) take(inp.files[0]);};
document.querySelectorAll("[data-sample]").forEach(a=>a.onclick=async e=>{e.preventDefault(); const r=await fetch(a.dataset.sample); const b=await r.blob(); take(new File([b],a.dataset.name));});

async function take(f){
  if(!/\.(xlsx|xlsm|csv)$/i.test(f.name)){status(S.bad_type,true);return;}
  if(f.size>40*1024*1024){status(S.too_big,true);return;}
  lastFile=new Uint8Array(await f.arrayBuffer()); lastName=f.name; mapping={}; analyse();
}
async function analyse(){
  try{ await boot(); status(S.running); $("out").innerHTML="";
    const t0=performance.now();
    const r=await run(tool,{bytes:lastFile,name:lastName,mapping:JSON.stringify(mapping),lang:LANG});
    status(S.done.replace("{s}",((performance.now()-t0)/1000).toFixed(1)));
    tool==="fin"?renderFin(r):renderSales(r);
  }catch(e){status(S.failed+e,true);}
}

/* ---------- financial ---------- */
function renderFin(r){
  const ps=r.periods, last=ps[ps.length-1], t=r.totals[last], R={}; r.ratios.forEach(x=>R[x.key]=x);
  const g=R.revenue_growth.values[ps.length-1];
  let h=`<div class="kp"><div><span>${S.net_sales}</span><b>${N(t.revenue_net)}</b><span>${g==null?"":S.growth+P(g)}</span></div>
  <div><span>${S.net_profit}</span><b>${N(t.net_income)}</b><span>${S.margin}${P(R.net_margin.values[ps.length-1])}</span></div>
  <div><span>${S.current_ratio}</span><b>${N(R.current_ratio.values[ps.length-1],2)}</b><span>${S.cr_hint}</span></div>
  <div><span>${S.roe}</span><b>${P(R.roe.values[ps.length-1])}</b><span>${ESC(last)}</span></div></div>`;
  const bad=r.checks.filter(c=>!c.ok);
  if(bad.length) h+=`<div class="warn"><b>${S.data_warn}</b><br>${bad.map(c=>`${ESC(c.period)}: ${ESC(c.check)} — ${S.calc} ${N(c.ours)} ${S.vs} ${N(c.given)}، ${S.diff} ${N(c.diff)}`).join("<br>")}<br><small>${S.warn_hint}</small></div>`;
  if(r.notes.length) h+=`<div class="warn">${r.notes.map(ESC).join("<br>")}</div>`;
  h+=`<h3 class="s">${S.summary}</h3><ul class="nt">${r.commentary.map(c=>`<li><i class="${(VERD[c.level]||VERD.info)[1]}">${c.level==="good"?"●":c.level==="ok"?"◐":c.level==="weak"?"▲":"•"}</i><b>${ESC(c.area)}:</b> ${ESC(c.text)}</li>`).join("")}</ul>`;
  const groups=[...new Set(r.ratios.map(x=>x.group))];
  h+=`<h3 class="s">${S.ratios}</h3>`;
  groups.forEach(gr=>{h+=`<table class="r"><thead><tr><th>${ESC(gr)}</th>${ps.map(p=>`<th>${ESC(p)}</th>`).join("")}<th>${S.verdict}</th><th>${S.trend}</th></tr></thead><tbody>`+
    r.ratios.filter(x=>x.group===gr).map(x=>`<tr title="${ESC(x.formula)}"><td>${ESC(x.name)}<br><small class="muted">${ESC(x.formula)}</small></td>${x.values.map(v=>`<td class="n">${U[x.unit](v)}</td>`).join("")}<td class="${VERD[x.verdict][1]}">${VERD[x.verdict][0]}</td><td>${ESC(x.trend)}</td></tr>`).join("")+`</tbody></table>`;});
  const be=r.breakeven;
  h+=`<h3 class="s">${S.be} (${ESC(be.period)})</h3><div class="kp"><div><span>${S.be_sales}</span><b>${N(be.breakeven_sales)}</b><span>${S.monthly_}${N(be.breakeven_monthly)}</span></div>
  <div><span>${S.mos}</span><b>${P(be.margin_of_safety)}</b><span>${S.mos_hint}</span></div><div><span>${S.cmr}</span><b>${P(be.contribution_margin_ratio)}</b><span></span></div>
  <div><span>${S.ol}</span><b>${N(be.operating_leverage,2)}</b><span>${S.ol_hint}</span></div></div>
  <p class="muted">${S.be_note}</p>`;
  h+=up(S.adv_fin,S.adv_fin_d);
  ["is","bs"].forEach(st=>{const rows=r.statements[st]; if(!rows.length) return;
    h+=`<h3 class="s">${st==="is"?S.is_:S.bs_} ${S.as_read}</h3><table class="r"><thead><tr><th>${S.item}</th>${ps.map(p=>`<th>${ESC(p)}</th>`).join("")}</tr></thead><tbody>${rows.map(x=>`<tr><td>${ESC(x.label)}</td>${x.values.map(v=>`<td class="n">${N(v)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;});
  const opts=r.line_options;
  const rows=r.mapping.filter(m=>!m.total);
  const weak=rows.filter(m=>!m.line||m.conf<0.9);
  h+=`<h3 class="s">${S.mapping}</h3><p class="muted">${weak.length?S.map_weak.replace("{n}",weak.length):S.map_ok}</p>
  <table class="r"><thead><tr><th>${S.acc_in_file}</th><th>${S.line}</th><th>${S.conf}</th></tr></thead><tbody>`+
  weak.concat(rows.filter(m=>m.line&&m.conf>=0.9)).map((m,i)=>`<tr class="${i>=weak.length?"mrow-ok hide":""}"><td>${ESC(m.source)}</td><td><select class="mp" data-src="${ESC(m.source)}"><option value="">${S.unmapped}</option>${opts.map(o=>`<option value="${o.key}" ${o.key===m.line?"selected":""}>${ESC(o.label)}</option>`).join("")}</select></td><td>${m.line?Math.round(m.conf*100)+S.pct:"—"}</td></tr>`).join("")+
  `</tbody></table><div class="row noprint"><button class="btn line" id="showAll" type="button" style="color:#04203f;border-color:#9fb6cc">${S.show_all}</button><button class="btn brand" id="remap" type="button">${S.remap}</button></div>`;
  h+=printBtn(); $("out").innerHTML=h;
  $("showAll").onclick=()=>document.querySelectorAll(".mrow-ok").forEach(x=>x.classList.toggle("hide"));
  $("remap").onclick=()=>{document.querySelectorAll("select.mp").forEach(s=>{const orig=r.mapping.find(m=>m.source===s.dataset.src); if(s.value&&(!orig||orig.line!==s.value)) mapping[s.dataset.src]=s.value;}); analyse();};
  wirePrint();
}

/* ---------- sales ---------- */
function bars(items,fmt){const mx=Math.max(...items.map(x=>Math.abs(x.value||0)),1);
  return `<div class="bars">${items.map(x=>`<div class="bar" title="${ESC(x.label)}: ${fmt(x.value)}"><span class="t">${ESC(x.label)}</span><span class="k" style="width:${(Math.abs(x.value||0)/mx*100).toFixed(1)}%"></span><span class="v">${fmt(x.value)}</span></div>`).join("")}</div>`;}
function lineChart(pts){ // pts: [{label,value,partial}]
  const W=760,H=240,L=64,R=16,T=14,B=34, xs=pts.map((_,i)=>L+(W-L-R)*(pts.length>1?i/(pts.length-1):0.5));
  const vals=pts.map(p=>p.value||0), mx=Math.max(...vals,1), y=v=>T+(H-T-B)*(1-v/mx);
  const ticks=[0,mx/2,mx].map(v=>`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="#e3e9f0"/><text x="${L-6}" y="${y(v)+4}" font-size="11" text-anchor="end" fill="#56677d">${N(v)}</text>`).join("");
  const step=Math.max(1,Math.ceil(pts.length/8));
  const xl=pts.map((p,i)=>i%step?"":`<text x="${xs[i]}" y="${H-12}" font-size="11" text-anchor="middle" fill="#56677d">${ESC(p.label)}</text>`).join("");
  const path=pts.map((p,i)=>(i?"L":"M")+xs[i].toFixed(1)+","+y(p.value||0).toFixed(1)).join("");
  const dots=pts.map((p,i)=>`<circle cx="${xs[i]}" cy="${y(p.value||0)}" r="4" fill="${p.partial?"#fff":"#257de0"}" stroke="#257de0" stroke-width="2"/>`).join("");
  const hits=pts.map((p,i)=>`<rect data-i="${i}" x="${xs[i]-(W-L-R)/Math.max(pts.length,1)/2}" y="${T}" width="${(W-L-R)/Math.max(pts.length,1)}" height="${H-T-B}" fill="transparent"/>`).join("");
  return `<div class="chart" data-pts='${ESC(JSON.stringify(pts))}'><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${S.chart_label}">${ticks}${xl}<path d="${path}" fill="none" stroke="#257de0" stroke-width="2"/>${dots}<line class="cx" y1="${T}" y2="${H-B}" stroke="#9aa5b1" stroke-dasharray="3 3" visibility="hidden"/>${hits}</svg><div class="tip"></div></div>`;}
function wireCharts(){document.querySelectorAll(".chart").forEach(c=>{const pts=JSON.parse(c.dataset.pts), tip=c.querySelector(".tip"), svg=c.querySelector("svg"), cx=c.querySelector(".cx");
  c.querySelectorAll("rect[data-i]").forEach(r=>{r.onmouseenter=()=>{const i=+r.dataset.i,p=pts[i], x=+r.getAttribute("x")+ +r.getAttribute("width")/2;
    cx.setAttribute("x1",x);cx.setAttribute("x2",x);cx.setAttribute("visibility","visible");
    const k=svg.getBoundingClientRect().width/760; tip.style.left=(x*k)+"px"; tip.style.top="30px"; tip.style.display="block";
    tip.textContent=`${p.label}: ${N(p.value)}${p.partial?S.partial:""}`;};
    r.onmouseleave=()=>{tip.style.display="none";cx.setAttribute("visibility","hidden");};});});}
function renderSales(r){
  const s=r.summary;
  let h=`<div class="kp"><div><span>${S.total_sales}</span><b>${N(s.revenue)}</b><span>${ESC(s.first)} → ${ESC(s.last)}</span></div>
  <div><span>${S.invoices}</span><b>${N(s.invoices)}</b><span>${S.aov}${N(s.aov)}</span></div>
  <div><span>${S.daily}</span><b>${N(s.daily_revenue)}</b><span>${N(s.items_per_invoice,1)}${S.per_inv}</span></div>
  <div><span>${S.customers}</span><b>${s.customers==null?"—":N(s.customers)}</b><span>${s.walk_in_share==null?"":S.walkin+P(s.walk_in_share)}</span></div>
  ${s.gross_margin==null?"":`<div><span>${S.gm}</span><b>${P(s.gross_margin)}</b><span>${S.gm_hint}</span></div>`}</div>`;
  h+=`<p class="muted">${S.cols}${Object.entries(r.roles).map(([k,v])=>`${ESC(v)} ← ${S.roles[k]||k}`).join(LANG==="ar"?"، ":", ")} · ${N(r.rows_out)}${S.valid}${N(r.rows_in)}</p>`;
  if(r.log.length) h+=`<details><summary class="muted">${S.clean_steps} (${r.log.length})</summary><table class="r">${r.log.map(x=>`<tr><td>${ESC(x.step)}</td><td class="n">${N(x.rows)}</td></tr>`).join("")}</table></details>`;
  h+=`<h3 class="s">${S.monthly}</h3>`+lineChart(r.monthly.map(m=>({label:m.month,value:m.revenue,partial:m.partial})));
  if(r.monthly.some(m=>m.partial)) h+=`<p class="muted">${S.partial_note}</p>`;
  h+=`<table class="r"><thead><tr><th>${S.month}</th><th>${S.sales}</th><th>${S.inv}</th><th>${S.aov}</th><th>${S.mom}</th><th>${S.yoy}</th></tr></thead><tbody>${r.monthly.slice(-12).map(m=>`<tr><td>${ESC(m.month)}</td><td class="n">${N(m.revenue)}</td><td class="n">${N(m.invoices)}</td><td class="n">${N(m.aov)}</td><td class="n">${P(m.mom)}</td><td class="n">${P(m.yoy)}</td></tr>`).join("")}</tbody></table>`;
  h+=`<h3 class="s">${S.by_day}</h3>`+bars(r.weekday,v=>N(v));
  if(r.hour.length) h+=`<h3 class="s">${S.by_hour}</h3>`+bars(r.hour,v=>P(v,0));
  [["top_item",S.top_item],["top_category",S.top_category],["top_branch",S.top_branch]].forEach(([k,t])=>{if(r[k]&&r[k].length) h+=`<h3 class="s">${t}</h3>`+bars(r[k].map(x=>({label:x.label,value:x.revenue})),v=>N(v));});
  if(r.abc){h+=`<h3 class="s">${S.abc}</h3><div class="kp">${r.abc_counts.map(c=>`<div><span>${S.cls}${c.cls}</span><b>${N(c.items)}${S.items_}</b><span>${P(c.share)}${S.of_sales}</span></div>`).join("")}</div>
    <table class="r"><thead><tr><th>${S.roles.item}</th><th>${S.sales}</th><th>${S.share}</th><th>ABC</th><th>XYZ</th><th>${S.tip}</th></tr></thead><tbody>${r.abc.map(x=>`<tr><td>${ESC(x.item)}</td><td class="n">${N(x.revenue)}</td><td class="n">${P(x.share)}</td><td>${x.abc}</td><td>${x.xyz||""}</td><td><small>${ESC(x.tip||"")}</small></td></tr>`).join("")}</tbody></table>`;}
  h+=up(S.adv_data,S.adv_data_d);
  h+=printBtn(); $("out").innerHTML=h; wireCharts(); wirePrint();
}
/* ---------- advanced report (pro model on GitHub Actions through the Trio Worker) ---------- */
let proTimer=null;
async function anApi(path,opt){const A=window.TrioAcct, base=await A.api(); const h={"Authorization":"Bearer "+A.token()}; if(opt&&opt.body) h["Content-Type"]="application/json";
  const r=await fetch(base+"/an"+path,Object.assign({headers:h},opt||{})); if(!r.ok){let d={};try{d=await r.json()}catch(e){} const e=new Error(d.error||r.status); e.status=r.status; throw e;} return r;}
function proFmt(j){const st={queued:S.st_queued,running:S.st_running,done:S.st_done,failed:S.st_failed}[j.status]||j.status;
  const cls=j.status==="done"?"v-good":j.status==="failed"?"v-weak":"v-ok";
  return `<tr><td>${ESC(j.name)}<br><small class="muted">${ESC(j.kind==="fin"?S.pro_kind_fin:S.pro_kind_sales)} · ${ESC((j.created||"").slice(0,16).replace("T"," "))}</small></td><td class="${cls}">${st}${j.error?`<br><small>${ESC(j.error)}</small>`:""}</td>
  <td>${(j.files||[]).map(f=>`<button class="btn brand" type="button" data-dl="${j.id}/${f}" data-nm="${ESC(j.name.replace(/\.[^.]+$/,""))}.${f}" style="padding:6px 12px;font-size:14px">${f==="pdf"?S.dl_pdf:S.dl_xlsx}</button>`).join(" ")}</td></tr>`;}
async function proLoad(){
  try{const d=await (await anApi("/jobs")).json(); const p=d.plan||{};
    $("proOn").classList.toggle("hide",!p.pro); $("proOff").classList.toggle("hide",!!p.pro);
    $("proPlan").textContent=[p.until?S.pro_until.replace("{d}",p.until):"",p.left!=null&&p.left!==undefined&&p.quota?S.pro_left.replace("{n}",p.left):""].filter(Boolean).join(" · ");
    $("proJobs").innerHTML=d.jobs.length?`<table class="r"><tbody>${d.jobs.map(proFmt).join("")}</tbody></table>`:`<p class="muted">${S.pro_none}</p>`;
    document.querySelectorAll("[data-dl]").forEach(b=>b.onclick=async()=>{const r=await anApi("/jobs/"+b.dataset.dl); const u=URL.createObjectURL(await r.blob());
      const a=document.createElement("a"); a.href=u; a.download="Trio - "+b.dataset.nm; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(u),5000);});
    clearTimeout(proTimer); if(d.jobs.some(j=>j.status==="queued"||j.status==="running")) proTimer=setTimeout(proLoad,15000);
    $("pro").classList.remove("hide");
  }catch(e){ if(e.status===401) return; $("pro").classList.add("hide"); }
}
function proWire(){
  $("proKind").onchange=()=>$("proFinOpts").classList.toggle("hide",$("proKind").value!=="fin");
  $("proForm").onsubmit=async ev=>{ev.preventDefault(); const f=$("proFile").files[0]; if(!f) return;
    const msg=$("proMsg"); msg.textContent=S.pro_sending; msg.className="status";
    const b64=await new Promise((res,rej)=>{const r=new FileReader(); r.onload=()=>res(String(r.result).split(",")[1]); r.onerror=rej; r.readAsDataURL(f);});
    const body={kind:$("proKind").value,name:f.name,data:b64,lang:LANG};
    const w=parseFloat($("proWacc").value), g=parseFloat($("proG").value); if(w>0) body.wacc=w/100; if(!isNaN(g)) body.growth=g/100;
    try{await anApi("/jobs",{method:"POST",body:JSON.stringify(body)}); msg.textContent=S.pro_sent; $("proForm").reset(); proLoad();}
    catch(e){msg.textContent=String(e.message||e); msg.className="status err";}};
}
function up(t,d){return `<div class="up noprint"><h3>${t}</h3><p>${d}</p><a class="btn gold" href="https://wa.me/__WA__?text=${encodeURIComponent(S.want+t)}" rel="noopener">${S.ask_adv}</a></div>`;}
function printBtn(){return `<div class="row noprint"><button class="btn brand" id="pr" type="button">${S.print_}</button></div>`;}
function wirePrint(){const b=$("pr"); if(b) b.onclick=()=>window.print();}
document.addEventListener("DOMContentLoaded",gate);
})();
"""

WORKER = r"""/* Trio analysis worker: Pyodide + the basic bundle, off the page's main thread. */
importScripts("/tools/py/pyodide.js");
let py = null;
const PRE = __PRE__;
async function prefetch() {
  // download the big files once with a visible percentage; pyodide then reads them from the browser cache
  const total = PRE.reduce((a, f) => a + f[1], 0);
  let got = 0, last = -1;
  await Promise.all(PRE.map(async ([name]) => {
    const r = await fetch("/tools/py/" + name);
    if (!r.ok || !r.body) return;
    const rd = r.body.getReader();
    for (;;) {
      const { done, value } = await rd.read();
      if (done) break;
      got += value.length;
      const pc = Math.min(99, Math.floor(got * 100 / total));
      if (pc !== last) { last = pc; postMessage({ type: "progress", key: "loading_pct", pct: pc }); }
    }
  }));
}
async function init(bundle) {
  try { await prefetch(); } catch (e) {}
  postMessage({ type: "progress", key: "load_py" });
  py = await loadPyodide({ indexURL: "/tools/py/" });
  postMessage({ type: "progress", key: "load_libs" });
  await py.loadPackage(["numpy", "pandas"]);
  const z = new Uint8Array(await (await fetch(bundle)).arrayBuffer());
  py.unpackArchive(z, "zip", { extractDir: "/lib/trio" });
  py.runPython("import sys; sys.path.insert(0, '/lib/trio'); import trio_web");
  py.FS.mkdirTree("/work");
  postMessage({ type: "ready" });
}
onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.type === "init") return await init(m.bundle);
    const ext = (m.name.match(/\.(xlsx|xlsm|csv)$/i) || [".csv"])[0].toLowerCase();
    const path = "/work/in" + ext;
    py.FS.writeFile(path, m.bytes);
    const W = py.pyimport("trio_web");
    const json = m.type === "fin" ? W.analyze_fin(path, m.mapping || "{}", m.lang || "ar") : W.analyze_sales(path, m.lang || "ar");
    postMessage({ type: "result", id: m.id, json });
  } catch (err) {
    let t = String(err && err.message || err);
    const last = t.trim().split("\n").filter(Boolean).pop() || t;
    postMessage({ type: "error", id: m.id, text: last.replace(/^[\w.]*(Error|ToolError): /, "") });
  }
};
"""


PAGE = {
    "ar": dict(title="أداة التحليل المالي وتحليل المبيعات أونلاين | Trio",
               desc="ارفع ميزان المراجعة أو القوائم المالية أو ملف المبيعات واحصل على تحليل فوري: النسب المالية بحكم واتجاه، نقطة التعادل، المبيعات الشهرية، أعلى الأصناف وتصنيف ABC — والتحليل يتم على جهازك.",
               h1="أداة التحليل أونلاين", lead="ارفع ملفك واحصل على تحليل فوري — <b>التحليل يتم على جهازك، والملف لا يُرفع لأي سيرفر.</b>",
               gate="سجّل دخولك لاستخدام الأداة", free="الأداة مجانية خلال فترة الإطلاق لأصحاب الحسابات.", signin="تسجيل الدخول", signup="إنشاء حساب مجاني",
               t_fin="التحليل المالي", t_sales="تحليل المبيعات",
               h_fin="ارفع <b>ميزان المراجعة</b> (اسم الحساب + مدين ودائن، أو رصيد) أو <b>القوائم المالية</b> (البنود في صفوف والسنوات في أعمدة). سنتين في نفس الملف تعطي تحليلًا أدق (الاتجاه والمتوسطات).",
               h_sales="ارفع ملف المبيعات من أي برنامج: تاريخ + قيمة (أو كمية وسعر)، ويفضل رقم الفاتورة والصنف والعميل. الأعمدة تُعرف تلقائيًا بالعربي أو الإنجليزي.",
               sample="جرّب بملف نموذجي", s_fin="قوائم مالية نموذجية.xlsx", s_sales="مبيعات نموذجية.xlsx", drop="اسحب الملف هنا أو اضغط للاختيار", drop2="Excel (xlsx) أو CSV — حتى 40 ميجا",
               app="Trio — أداة التحليل"),
    "en": dict(title="Online financial and sales analysis tool | Trio",
               desc="Upload a trial balance, financial statements or a sales file and get an instant analysis: ratios with verdicts and trends, break-even, monthly sales, top items and ABC — all computed on your device.",
               h1="Online analysis tool", lead="Upload your file and get an instant analysis — <b>it runs on your device; the file is never uploaded to a server.</b>",
               gate="Sign in to use the tool", free="The tool is free for account holders during the launch period.", signin="Sign in", signup="Create a free account",
               t_fin="Financial analysis", t_sales="Sales analysis",
               h_fin="Upload a <b>trial balance</b> (account name + debit and credit, or a balance) or <b>financial statements</b> (lines in rows, years in columns). Two years in one file give a better analysis (trends and averages). Arabic or English account names.",
               h_sales="Upload a sales export from any program: date + amount (or quantity and price); invoice number, item and customer help. Columns are recognised automatically in English or Arabic.",
               sample="Try a sample file", s_fin="sample-statements.xlsx", s_sales="sample-sales.xlsx", drop="Drop the file here or click to choose", drop2="Excel (xlsx) or CSV — up to 40 MB",
               app="Trio — analysis tool"),
    "fr": dict(title="Outil d’analyse financière et des ventes en ligne | Trio",
               desc="Téléversez une balance, des états financiers ou un fichier de ventes et obtenez une analyse immédiate : ratios avec avis et tendance, point mort, ventes mensuelles, meilleurs articles et ABC — calculés sur votre appareil.",
               h1="Outil d’analyse en ligne", lead="Déposez votre fichier et obtenez une analyse immédiate — <b>tout se fait sur votre appareil ; le fichier n’est jamais envoyé.</b>",
               gate="Connectez-vous pour utiliser l’outil", free="L’outil est gratuit pour les titulaires d’un compte pendant le lancement.", signin="Se connecter", signup="Créer un compte gratuit",
               t_fin="Analyse financière", t_sales="Analyse des ventes",
               h_fin="Déposez une <b>balance</b> (intitulé + débit et crédit, ou solde) ou des <b>états financiers</b> (postes en lignes, années en colonnes). Deux exercices dans le même fichier donnent une meilleure analyse. Intitulés en français, anglais ou arabe.",
               h_sales="Déposez un export des ventes de n’importe quel logiciel : date + montant (ou quantité et prix) ; numéro de facture, article et client sont utiles. Colonnes reconnues automatiquement.",
               sample="Essayer avec un fichier exemple", s_fin="exemple-etats.xlsx", s_sales="exemple-ventes.xlsx", drop="Déposez le fichier ici ou cliquez pour choisir", drop2="Excel (xlsx) ou CSV — jusqu’à 40 Mo",
               app="Trio — outil d’analyse"),
}


def page(lg="ar"):
    x, t = T[lg], PAGE[lg]
    pre = "" if lg == "ar" else "/" + lg
    q = "" if lg == "ar" else f"&lang={lg}"
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": t["app"], "url": f"{SITE}{pre}/tools/", "applicationCategory": "BusinessApplication",
          "operatingSystem": "Web", "publisher": {"@id": f"{SITE}/#org"}, "description": t["desc"], "inLanguage": lg}
    h = head(lg, x, t["title"], t["desc"], "/tools/", ld, v2=False).replace("</head>", f"<style>{CSS}</style></head>")
    body = nav(lg, x, "tools", "/tools/")
    body += f"""<section class="thero"><div class="tin"><h1>{t['h1']}</h1><p>{t['lead']}</p></div></section>
<main class="in"><div class="tool">
<div id="gate" class="hide" style="text-align:center;padding:16px 0"><h2 style="margin-top:0">{t['gate']}</h2>
<p class="muted">{t['free']}</p>
<div class="row" style="justify-content:center"><a class="btn brand" href="/account/?next={pre}/tools/{q}">{t['signin']}</a><a class="btn gold" href="/account/?new=1&next={pre}/tools/{q}">{t['signup']}</a></div></div>
<div id="app" class="hide">
<div class="tabs"><button class="on" data-t="fin" type="button">{t['t_fin']}</button><button data-t="sales" type="button">{t['t_sales']}</button></div>
<div id="hint-fin" class="muted">{t['h_fin']}
 <a href="#" data-sample="/tools/samples/fin-sample.xlsx" data-name="{t['s_fin']}">{t['sample']}</a></div>
<div id="hint-sales" class="muted hide">{t['h_sales']}
 <a href="#" data-sample="/tools/samples/sales-sample.xlsx" data-name="{t['s_sales']}">{t['sample']}</a></div>
<div class="drop" id="drop" style="margin-top:12px"><b>{t['drop']}</b><small>{t['drop2']}</small><input type="file" id="file" accept=".xlsx,.xlsm,.csv" hidden></div>
<div class="status" id="status"></div>
<div id="out"></div></div></div>
<div class="tool hide noprint" id="pro"><h2 style="margin-top:0">{STR[lg]['pro_h']}</h2><p class="muted">{STR[lg]['pro_lead']} {STR[lg]['pro_lang_note']}</p>
<div id="proOff" class="hide"><p><b>{STR[lg]['pro_no']}</b></p><a class="btn gold" href="https://wa.me/201228827915?text={STR[lg]['pro_h']}" rel="noopener">{STR[lg]['pro_ask']}</a></div>
<div id="proOn" class="hide"><p class="muted" id="proPlan"></p>
<form id="proForm" class="row" style="align-items:flex-end">
<label class="muted">{STR[lg]['pro_h']}<br><select id="proKind" class="mp" style="max-width:none;font-size:15px;padding:8px"><option value="fin">{STR[lg]['pro_kind_fin']}</option><option value="sales">{STR[lg]['pro_kind_sales']}</option></select></label>
<label class="muted">{STR[lg]['pro_file']}<br><input type="file" id="proFile" accept=".xlsx,.xlsm,.csv" required></label>
<span id="proFinOpts" class="row" style="margin:0"><label class="muted">{STR[lg]['pro_wacc']}<br><input id="proWacc" type="number" step="0.1" min="2" max="80" style="width:110px;padding:7px;border:1px solid #cfdbe8;border-radius:8px"></label>
<label class="muted">{STR[lg]['pro_g']}<br><input id="proG" type="number" step="0.1" min="-5" max="20" style="width:110px;padding:7px;border:1px solid #cfdbe8;border-radius:8px"></label></span>
<button class="btn brand" type="submit">{STR[lg]['pro_send']}</button></form><div class="status" id="proMsg"></div></div>
<h3 class="s">{STR[lg]['pro_list']}</h3><div id="proJobs"></div></div></main>"""
    import json as _j
    body += "<script>" + JS.replace("__V__", BUNDLE_V).replace("__WA__", "201228827915").replace("__S__", _j.dumps(STR[lg], ensure_ascii=False)).replace("__LANG__", lg) + "</script>"
    return h + body + foot(x, lg)


if __name__ == "__main__":
    for lg in ("ar", "en", "fr"):
        d = ROOT / ("tools" if lg == "ar" else f"{lg}/tools")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lg), encoding="utf-8")
    pre = [(f.name, f.stat().st_size) for f in sorted((ROOT / "tools" / "py").iterdir())
           if f.suffix in (".wasm", ".whl", ".zip") or f.name == "pyodide.asm.js"]
    (ROOT / "tools" / "worker.js").write_text(WORKER.replace("__PRE__", json.dumps(pre)), encoding="utf-8")
    print("ok")
