"""The client online analysis tool: /tools/ (Arabic, English, French). The analysis runs in the visitor's browser with
site/tools/engine.js (plain JavaScript, no library): the files never leave the device. Checked by tools/test_engine.js.
Run: python tools/make_tools_page.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_company_pages import SITE, T, foot, head, nav, wa  # noqa: E402
from make_seo_pages import ROOT  # noqa: E402

BUNDLE_V = "7"  # bump when engine.js or worker.js changes (cache busting)

CSS = """
.tool{background:#fff;border:1px solid #dce5ef;border-radius:18px;padding:22px;margin:26px 0;box-shadow:0 8px 30px rgba(4,32,63,.06)}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}.tabs button{font:700 15px var(--tf),sans-serif;border:1.5px solid #cfdbe8;background:#f4f7fb;color:#04203f;border-radius:999px;padding:9px 18px;cursor:pointer}
.tabs button.on{background:#04203f;color:#fff;border-color:#04203f}
.drop{border:2px dashed #9fb6cc;border-radius:14px;padding:26px;text-align:center;background:#f8fbfe;cursor:pointer;transition:.2s}.drop.hover{border-color:#17698f;background:#eef6fb}
.drop b{display:block;font-size:17px;margin-bottom:4px}.drop small{color:#56677d}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px}.muted{color:#56677d;font-size:14px}
.status{margin-top:12px;font-size:15px;color:#17698f;min-height:22px}.status.err{color:#b42318}
.kp{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin:14px 0}.kp div{border:1px solid #dce5ef;border-radius:12px;padding:10px 12px;background:#fff}
.kp b{display:block;font-size:22px;direction:ltr;unicode-bidi:plaintext;text-align:left}[dir=rtl] .kp b{text-align:right}.kp span{font-size:13px;color:#56677d}
table.r{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 18px}table.r th,table.r td{border-bottom:1px solid #e6edf4;padding:7px 8px;text-align:start;vertical-align:top}
table.r thead th{background:#f4f7fb;font-weight:700}table.r td.n{direction:ltr;text-align:left;font-variant-numeric:tabular-nums;white-space:nowrap}
.v-good{color:#0b6b4a;font-weight:700}.v-ok{color:#8a5a00;font-weight:700}.v-weak{color:#c62828;font-weight:700}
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
#out{scroll-margin-top:96px}table.r td.n{unicode-bidi:plaintext}.nw{white-space:nowrap}
.opts{display:flex;gap:12px;flex-wrap:wrap;margin:14px 0 4px}.opts label{font-size:13px;color:#56677d;display:flex;flex-direction:column;gap:4px}.opts select,.opts input{font:inherit;font-size:15px;color:#04203f;padding:8px 10px;border:1px solid #cfdbe8;border-radius:9px;background:#fff}.opts select{min-width:230px;max-width:100%}.opts input{width:120px}
.ar{width:1em;height:1em;vertical-align:-.12em;flex:none}.g{fill:#0f8a5f}.m{fill:#b7791f}.b{fill:#c62828}
.vd{display:inline-flex;gap:6px;align-items:center;white-space:nowrap}
.ov{display:grid;grid-template-columns:auto 1fr;gap:4px 20px;align-items:center;border-radius:16px;padding:20px;margin:16px 0;border:1px solid}.ov .ar{width:74px;height:74px}.ov h2{margin:0;font-size:25px;color:#04203f}.ov p{margin:4px 0 0;color:#33475f;font-size:15px}.ov .sc{font-weight:700;color:#04203f;font-variant-numeric:tabular-nums}
.ov.good{background:#eefaf4;border-color:#a9dcc5}.ov.ok{background:#fff8ea;border-color:#ecd29b}.ov.weak{background:#fdf0ef;border-color:#efb5b0}.ov.na{background:#f4f7fb;border-color:#dce5ef}
.pl{display:grid;gap:8px;margin:14px 0}.pl div{display:grid;grid-template-columns:minmax(120px,190px) 1fr 74px;gap:10px;align-items:center;font-size:15px}.pl i{height:10px;border-radius:5px;background:#e6edf4;overflow:hidden;display:block}.pl i u{display:block;height:100%;border-radius:5px}.pl .good u{background:#0f8a5f}.pl .ok u{background:#b7791f}.pl .weak u{background:#c62828}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:4px 28px}ul.pt{list-style:none;padding:0;margin:4px 0 12px}ul.pt li{display:flex;gap:9px;padding:8px 0;border-bottom:1px solid #edf2f7;font-size:15px;line-height:1.65}ul.pt .ar{margin-top:.38em}
ol.ac{padding-inline-start:22px;margin:4px 0 14px}ol.ac li{padding:6px 0;line-height:1.7}
.wf{margin:8px 0 18px}.wf div{display:grid;grid-template-columns:minmax(120px,34%) 1fr 118px;gap:10px;align-items:center;padding:4px 0;font-size:14px}.wf b{font-weight:700}.wf s{position:relative;height:16px;text-decoration:none;display:block;direction:ltr}.wf s u{position:absolute;top:0;bottom:0;border-radius:3px;}.wf .n{direction:ltr;text-align:end;font-variant-numeric:tabular-nums}
.tw{overflow-x:auto}small.why{display:block;color:#56677d;line-height:1.55;margin-top:2px;white-space:normal}
details.how{border:1px solid #dce5ef;border-radius:12px;padding:10px 14px;margin:16px 0}details.how summary{cursor:pointer;font-weight:700;color:#04203f}details.how li{margin:6px 0;line-height:1.7}
@media(max-width:640px){.tool{padding:15px}.ov{gap:4px 14px;padding:15px}.ov .ar{width:48px;height:48px}.ov h2{font-size:20px}.wf div{grid-template-columns:minmax(96px,34%) 1fr 92px;font-size:13px}.kp{grid-template-columns:1fr 1fr}.kp b{font-size:18px}.pl div{grid-template-columns:110px 1fr 62px;font-size:14px}.opts select{min-width:0;width:100%}.opts label:first-child{width:100%}
table.rt thead{display:none}table.rt,table.rt tbody{display:block}table.rt tr{display:grid;grid-template-columns:repeat(auto-fit,minmax(86px,1fr));border-bottom:1px solid #e6edf4;padding:8px 0}table.rt td{border:0;padding:3px 4px}table.rt td:first-child,table.rt td.w{grid-column:1/-1}table.rt td[data-l]::before{content:attr(data-l);display:block;font-size:12px;color:#56677d;direction:inherit}}
@media print{.ov,.pl u,.wf u{-webkit-print-color-adjust:exact;print-color-adjust:exact}.opts{display:none!important}}
"""

STR = {'ar': {'ready': 'جاهز، اختر ملفك', 'loading': 'جارٍ التجهيز…', 'bad_type': 'يجب أن يكون الملف بصيغة Excel (xlsx) أو CSV', 'too_big': 'الملف أكبر من 40 ميجابايت؛ قسّمه أو تواصل معنا', 'running': 'جارٍ التحليل على جهازك…', 'done': 'تم التحليل في {s} ثانية، والملف لم يغادر جهازك', 'failed': 'تعذر تحليل الملف: ', 'net_sales': 'صافي المبيعات', 'growth': 'نمو ', 'net_profit': 'صافي الربح', 'margin': 'هامش ', 'current_ratio': 'نسبة التداول', 'roe': 'العائد على حقوق الملكية', 'data_warn': 'تنبيه على البيانات:', 'calc': 'محسوب', 'vs': 'مقابل', 'diff': 'الفرق', 'warn_hint': 'غالبًا رُبط أحد الحسابات ببند غير صحيح أو أن حسابًا ناقص؛ راجع جدول ربط الحسابات أدناه.', 'summary': 'الخلاصة', 'ratios': 'النسب المالية', 'verdict': 'الحكم', 'trend': 'الاتجاه', 'good': 'قوي', 'ok': 'مقبول', 'weak': 'ضعيف', 'no_int': 'لا توجد فوائد', 'days': ' يوم', 'be': 'نقطة التعادل', 'be_sales': 'مبيعات التعادل السنوية', 'monthly_': 'شهريًا ', 'mos': 'هامش الأمان', 'mos_hint': 'كم يمكن أن تقل المبيعات قبل الخسارة', 'cmr': 'نسبة هامش المساهمة', 'ol': 'الرافعة التشغيلية', 'ol_hint': 'زيادة 1٪ في المبيعات ترفع الربح بهذه النسبة', 'be_note': 'افتراض: تكلفة المبيعات متغيرة بالكامل ونصف مصروفات البيع متغير والباقي ثابت.', 'adv_fin': 'التحليل المالي المتقدم', 'adv_fin_d': 'قائمة التدفقات النقدية، مؤشرات التعثر وجودة الأرباح (Altman وPiotroski وBeneish)، توقعات 3–5 سنوات بثلاث سيناريوهات، محاكاة 10,000 سيناريو للمخاطر، وتقييم المنشأة — يقدمه فريق Trio في تقرير PDF وExcel.', 'is_': 'قائمة الدخل', 'bs_': 'قائمة المركز المالي', 'as_read': 'كما فُهمت من الملف', 'item': 'البند', 'mapping': 'ربط الحسابات بالبنود', 'map_weak': 'عدد الحسابات التي تحتاج مراجعة: {n} (معروضة أولًا). صحّح أي ربط ثم اضغط «أعد التحليل».', 'map_ok': 'رُبطت كل الحسابات بثقة.', 'acc_in_file': 'الحساب في الملف', 'line': 'البند', 'conf': 'الثقة', 'unmapped': '— غير مربوط —', 'show_all': 'عرض كل الحسابات', 'remap': 'أعد التحليل بالتصحيحات', 'total_sales': 'إجمالي المبيعات', 'invoices': 'عدد الفواتير', 'aov': 'متوسط الفاتورة ', 'daily': 'متوسط المبيعات اليومية', 'per_inv': ' صنف في الفاتورة', 'customers': 'العملاء المسجلون', 'walkin': 'بيع بدون عميل مسجل ', 'gm': 'هامش الربح الإجمالي', 'gm_hint': 'من عمود التكلفة', 'cols': 'تم التعرف على الأعمدة: ', 'valid': ' سطر صالح من ', 'clean_steps': 'خطوات تنظيف البيانات', 'monthly': 'المبيعات الشهرية', 'partial_note': 'النقطة المفرغة = شهر غير مكتمل في البيانات.', 'partial': ' (شهر غير مكتمل)', 'month': 'الشهر', 'sales': 'المبيعات', 'inv': 'الفواتير', 'mom': 'عن الشهر السابق', 'yoy': 'عن الشهر نفسه من العام الماضي', 'by_day': 'متوسط المبيعات حسب اليوم', 'by_hour': 'توزيع الفواتير على ساعات اليوم', 'top_item': 'أعلى الأصناف مبيعًا', 'top_category': 'المجموعات', 'top_branch': 'الفروع', 'abc': 'تصنيف الأصناف ABC/XYZ', 'cls': 'الفئة ', 'items_': ' صنف', 'of_sales': ' من المبيعات', 'share': 'النصيب', 'tip': 'التوصية', 'adv_data': 'تحليل البيانات المتقدم', 'adv_data_d': 'توقع المبيعات والكميات لكل صنف بدقة مختبرة، شرائح العملاء (RFM) ونسب رجوعهم، الأصناف التي تُشترى معًا، والأيام غير العادية — يقدمه فريق Trio في تقرير كامل.', 'ask_adv': 'اطلب التحليل المتقدم', 'want': 'أريد ', 'print_': 'حفظ التقرير PDF / طباعة', 'chart_label': 'المبيعات الشهرية', 'roles': {'date': 'التاريخ', 'invoice': 'الفاتورة', 'customer': 'العميل', 'item': 'الصنف', 'category': 'المجموعة', 'qty': 'الكمية', 'price': 'السعر', 'amount': 'القيمة', 'cost': 'التكلفة', 'branch': 'الفرع'}, 'pct': '٪', 'pro_h': 'التقرير المتقدم', 'pro_lead': 'تحليل كامل بالنموذج القوي (التدفقات النقدية، مؤشرات التعثر، التوقعات ومحاكاة المخاطر والتقييم — أو توقع المبيعات وشرائح العملاء والأصناف المرتبطة) في تقرير PDF وملف Excel. يُجهَّز خلال دقائق ويصلك هنا وعلى بريدك.', 'pro_no': 'التقرير المتقدم خدمة تُقدَّم عند الطلب. راسلنا ونتفق معك على التفاصيل.', 'pro_ask': 'اطلب الخدمة', 'pro_kind_fin': 'تحليل مالي متقدم', 'pro_kind_sales': 'تحليل مبيعات متقدم', 'pro_file': 'الملف', 'pro_wacc': 'تكلفة رأس المال (اختياري، ٪) للتقييم', 'pro_g': 'النمو الدائم (اختياري، ٪)', 'pro_send': 'أرسل للتحليل', 'pro_sending': 'جارٍ الإرسال…', 'pro_sent': 'تم الاستلام ✔ — سيظهر التقرير هنا عند جاهزيته', 'pro_list': 'طلباتك', 'pro_none': 'لا توجد طلبات بعد.', 'st_queued': 'في الانتظار', 'st_running': 'جارٍ التحليل', 'st_done': 'جاهز', 'st_failed': 'تعذر', 'dl_pdf': 'تحميل PDF', 'dl_xlsx': 'تحميل Excel', 'pro_left': 'المتبقي: {n} تقرير', 'pro_until': 'الاشتراك حتى {d}', 'pro_lang_note': '', 'conf_high': 'ثقة عالية', 'conf_mid': 'ثقة متوسطة', 'conf_low': 'حكم مبدئي: ثقة منخفضة', 'conf_t': 'درجة الثقة في الحكم', 'out_of': 'من 100', 'strengths': 'نقاط القوة', 'weaknesses': 'نقاط الضعف', 'flags': 'إشارات تحذير', 'actions': 'ما الذي تفعله أولًا؟', 'actions_d': 'مرتبة حسب أثرها المالي.', 'no_weak': 'لا توجد نقاط ضعف واضحة.', 'no_str': 'لا توجد نقاط قوة واضحة بعد.', 'bridge_f': 'لماذا تغيّر الربح؟', 'bridge_s': 'لماذا تغيّرت المبيعات؟', 'basis': 'الأساس', 'score': 'الدرجة', 'up': 'تحسّن', 'down': 'تراجع', 'same': 'ثابت', 'longer': 'أطول', 'shorter': 'أقصر', 'verdicts': 'الحكم على المبيعات', 'movers_up': 'أكثر الأصناف نموًا', 'movers_down': 'أكثر الأصناف تراجعًا', 'cap_note': 'خُفّض الحكم بسبب إشارة تحذير لا يعوّضها حسن باقي المؤشرات.', 'activity': 'النشاط', 'safe': 'العائد الآمن البديل ٪', 'infl': 'التضخم السنوي ٪', 'opt_note': 'اختر نشاطك ليُقارَن ملفك بأمثاله. القيمتان الافتراضيتان لمصر: سعر الإيداع لدى البنك المركزي (ديسمبر 2026) والتضخم السنوي (نوفمبر 2026)، وعدّلهما لبلدك أو لسنة الملف.', 'how': 'على أي أساس نحكم؟', 'how_l': ['المقارنة بالسوق المصري: هوامش الربح تُقارن بالقيمة الوسطى لشركات مصرية مدرجة في البورصة من نشاطك، وتظهر أسماؤها مع الحكم (بيانات منشورة جُمعت في 2026). وفترات التحصيل والسداد لا يُنشر لها متوسط مصري حسب النشاط، فيُحكم عليها بمهل الائتمان التجاري المعتادة. الشركات المدرجة أكبر من معظم الأنشطة، فهي مرجع وليست حدًا ملزمًا.', 'النمو يُقاس بعد استبعاد التضخم، والعائد على المال يُقارن بعائد آمن بلا مخاطرة.', 'الاتجاه: التراجع الواضح عن العام السابق يخفض التقدير، والتحسن لا يرفعه فوق ما يستحقه المستوى نفسه.', 'إشارات لا يخفيها أي متوسط: الخسارة، وحقوق الملكية السالبة، والعجز عن تغطية الفوائد؛ كل منها يضع سقفًا للحكم العام.', 'درجة ثقة تنخفض إذا كانت البيانات ناقصة أو لا تتطابق مع مجاميعها.', 'هذا التحليل يساعد على الفهم، ولا يغني عن رأي محاسبك أو مراجعك قبل القرارات الكبيرة.']}, 'en': {'ready': 'Ready, choose your file', 'loading': 'Getting ready…', 'bad_type': 'The file must be Excel (xlsx) or CSV', 'too_big': 'The file is over 40 MB — split it or contact us', 'running': 'Analysing on your device…', 'done': 'Analysed in {s} s — the file never left your device', 'failed': 'Could not analyse the file: ', 'net_sales': 'Net sales', 'growth': 'growth ', 'net_profit': 'Net profit', 'margin': 'margin ', 'current_ratio': 'Current ratio', 'roe': 'Return on equity', 'data_warn': 'Data warning:', 'calc': 'computed', 'vs': 'vs', 'diff': 'difference', 'warn_hint': 'An account is probably mapped to the wrong line or missing — check the mapping table below.', 'summary': 'Summary', 'ratios': 'Financial ratios', 'verdict': 'Verdict', 'trend': 'Trend', 'good': 'Strong', 'ok': 'Fair', 'weak': 'Weak', 'no_int': 'no interest', 'days': ' days', 'be': 'Break-even', 'be_sales': 'Annual break-even sales', 'monthly_': 'monthly ', 'mos': 'Margin of safety', 'mos_hint': 'how far sales can fall before a loss', 'cmr': 'Contribution margin ratio', 'ol': 'Operating leverage', 'ol_hint': 'a 1% rise in sales lifts profit by this many %', 'be_note': 'Assumption: cost of sales fully variable, half of selling expenses variable, the rest fixed.', 'adv_fin': 'Advanced financial analysis', 'adv_fin_d': 'Cash-flow statement, distress and earnings-quality scores (Altman, Piotroski, Beneish), 3–5 year forecasts in three scenarios, a 10,000-scenario risk simulation and a valuation — prepared by the Trio team as a PDF and Excel report.', 'is_': 'Income statement', 'bs_': 'Balance sheet', 'as_read': 'as read from the file', 'item': 'Line', 'mapping': 'Account mapping', 'map_weak': '{n} account(s) need a look (shown first). Correct any mapping, then press “Re-run”.', 'map_ok': 'All accounts were mapped with confidence.', 'acc_in_file': 'Account in the file', 'line': 'Line', 'conf': 'Confidence', 'unmapped': '— not mapped —', 'show_all': 'Show all accounts', 'remap': 'Re-run with corrections', 'total_sales': 'Total sales', 'invoices': 'Invoices', 'aov': 'average invoice ', 'daily': 'Average daily sales', 'per_inv': ' items per invoice', 'customers': 'Registered customers', 'walkin': 'sales without a registered customer ', 'gm': 'Gross margin', 'gm_hint': 'from the cost column', 'cols': 'Columns recognised: ', 'valid': ' valid lines of ', 'clean_steps': 'Data cleaning steps', 'monthly': 'Monthly sales', 'partial_note': 'Hollow point = incomplete month in the data.', 'partial': ' (incomplete month)', 'month': 'Month', 'sales': 'Sales', 'inv': 'Invoices', 'mom': 'vs previous month', 'yoy': 'vs same month last year', 'by_day': 'Average sales by weekday', 'by_hour': 'Invoices by hour of day', 'top_item': 'Top-selling items', 'top_category': 'Categories', 'top_branch': 'Branches', 'abc': 'ABC/XYZ item classification', 'cls': 'Class ', 'items_': ' items', 'of_sales': ' of sales', 'share': 'Share', 'tip': 'Recommendation', 'adv_data': 'Advanced data analysis', 'adv_data_d': 'Tested sales and quantity forecasts per item, customer segments (RFM) and retention, items bought together and unusual days — a full report by the Trio team.', 'ask_adv': 'Request the advanced analysis', 'want': 'I would like: ', 'print_': 'Save report as PDF / print', 'chart_label': 'Monthly sales', 'roles': {'date': 'date', 'invoice': 'invoice', 'customer': 'customer', 'item': 'item', 'category': 'category', 'qty': 'quantity', 'price': 'price', 'amount': 'amount', 'cost': 'cost', 'branch': 'branch'}, 'pct': '%', 'pro_h': 'Advanced report', 'pro_lead': 'A full analysis with the advanced model (cash flow, distress scores, forecasts, risk simulation and valuation — or sales forecasts, customer segments and items bought together) as a PDF and an Excel file. Ready within minutes, here and by email.', 'pro_no': 'The advanced report is a service available on request. Message us and we will agree the details with you.', 'pro_ask': 'Request the service', 'pro_kind_fin': 'Advanced financial analysis', 'pro_kind_sales': 'Advanced sales analysis', 'pro_file': 'File', 'pro_wacc': 'Cost of capital (optional, %) for the valuation', 'pro_g': 'Terminal growth (optional, %)', 'pro_send': 'Send for analysis', 'pro_sending': 'Sending…', 'pro_sent': 'Received ✔ — the report will appear here when ready', 'pro_list': 'Your requests', 'pro_none': 'No requests yet.', 'st_queued': 'Waiting', 'st_running': 'Analysing', 'st_done': 'Ready', 'st_failed': 'Failed', 'dl_pdf': 'Download PDF', 'dl_xlsx': 'Download Excel', 'pro_left': 'Remaining: {n} report(s)', 'pro_until': 'Subscription until {d}', 'pro_lang_note': 'Advanced reports are currently written in Arabic.', 'conf_high': 'High confidence', 'conf_mid': 'Medium confidence', 'conf_low': 'Provisional verdict: low confidence', 'conf_t': 'Confidence in the verdict', 'out_of': 'of 100', 'strengths': 'Strengths', 'weaknesses': 'Weaknesses', 'flags': 'Warning signs', 'actions': 'What to do first', 'actions_d': 'Ordered by the money each is worth.', 'no_weak': 'No clear weaknesses.', 'no_str': 'No clear strengths yet.', 'bridge_f': 'Why did profit change?', 'bridge_s': 'Why did sales change?', 'basis': 'Basis', 'score': 'Score', 'up': 'Better', 'down': 'Worse', 'same': 'Steady', 'longer': 'Longer', 'shorter': 'Shorter', 'verdicts': 'Sales verdicts', 'movers_up': 'Items growing most', 'movers_down': 'Items falling most', 'cap_note': 'The verdict was lowered by a warning sign that good figures elsewhere cannot offset.', 'activity': 'Business', 'safe': 'Safe return %', 'infl': 'Annual inflation %', 'opt_note': 'Choose your business so the file is compared with similar ones. The two defaults are for Egypt: the central bank deposit rate (December 2026) and annual inflation (November 2026). Change them for your country or the year of the file.', 'how': 'What are the verdicts based on?', 'how_l': ['Comparison with the Egyptian market: margins are set against the median of listed Egyptian companies in your business, named beside the verdict (published data gathered in 2026). No Egyptian averages of collection and payment days are published by activity, so those are judged by usual trade-credit terms. Listed companies are larger than most businesses: a reference, not a limit.', 'Growth is measured after inflation, and the return on money against a safe, risk-free return.', 'The trend: a clear decline from last year lowers a grade; an improvement never lifts it above what the level itself deserves.', 'Facts no average can hide: a loss, negative equity, interest not covered. Each puts a ceiling on the overall verdict.', 'A confidence level that falls when data is missing or does not agree with its own totals.', 'The analysis helps you understand; it does not replace your accountant or auditor before big decisions.']}, 'fr': {'ready': 'Prêt, choisissez votre fichier', 'loading': 'Préparation…', 'bad_type': 'Le fichier doit être Excel (xlsx) ou CSV', 'too_big': 'Le fichier dépasse 40 Mo — découpez-le ou contactez-nous', 'running': 'Analyse sur votre appareil…', 'done': 'Analysé en {s} s — le fichier n’a pas quitté votre appareil', 'failed': 'Analyse impossible : ', 'net_sales': 'Ventes nettes', 'growth': 'croissance ', 'net_profit': 'Résultat net', 'margin': 'marge ', 'current_ratio': 'Liquidité générale', 'roe': 'Rentabilité des capitaux propres', 'data_warn': 'Alerte sur les données :', 'calc': 'calculé', 'vs': 'contre', 'diff': 'écart', 'warn_hint': 'Un compte est sans doute mal affecté ou manquant — voir la table de correspondance ci-dessous.', 'summary': 'Synthèse', 'ratios': 'Ratios financiers', 'verdict': 'Avis', 'trend': 'Tendance', 'good': 'Solide', 'ok': 'Correct', 'weak': 'Faible', 'no_int': 'pas d’intérêts', 'days': ' jours', 'be': 'Point mort', 'be_sales': 'Chiffre d’affaires du point mort', 'monthly_': 'par mois ', 'mos': 'Marge de sécurité', 'mos_hint': 'baisse possible des ventes avant perte', 'cmr': 'Taux de marge sur coûts variables', 'ol': 'Levier opérationnel', 'ol_hint': '+1 % de ventes augmente le résultat de ce nombre de %', 'be_note': 'Hypothèse : coût des ventes entièrement variable, la moitié des frais commerciaux variable, le reste fixe.', 'adv_fin': 'Analyse financière avancée', 'adv_fin_d': 'Tableau des flux de trésorerie, scores de défaillance et de qualité des résultats (Altman, Piotroski, Beneish), prévisions à 3–5 ans en trois scénarios, simulation de 10 000 scénarios de risque et valorisation — rapport PDF et Excel par l’équipe Trio.', 'is_': 'Compte de résultat', 'bs_': 'Bilan', 'as_read': 'tel que lu dans le fichier', 'item': 'Poste', 'mapping': 'Correspondance des comptes', 'map_weak': '{n} compte(s) à vérifier (affichés en premier). Corrigez puis cliquez « Relancer ».', 'map_ok': 'Tous les comptes ont été affectés avec confiance.', 'acc_in_file': 'Compte du fichier', 'line': 'Poste', 'conf': 'Confiance', 'unmapped': '— non affecté —', 'show_all': 'Afficher tous les comptes', 'remap': 'Relancer avec les corrections', 'total_sales': 'Ventes totales', 'invoices': 'Factures', 'aov': 'panier moyen ', 'daily': 'Ventes moyennes par jour', 'per_inv': ' articles par facture', 'customers': 'Clients enregistrés', 'walkin': 'ventes sans client enregistré ', 'gm': 'Marge brute', 'gm_hint': 'd’après la colonne coût', 'cols': 'Colonnes reconnues : ', 'valid': ' lignes valides sur ', 'clean_steps': 'Étapes de nettoyage', 'monthly': 'Ventes mensuelles', 'partial_note': 'Point creux = mois incomplet dans les données.', 'partial': ' (mois incomplet)', 'month': 'Mois', 'sales': 'Ventes', 'inv': 'Factures', 'mom': 'vs mois précédent', 'yoy': 'vs même mois l’an dernier', 'by_day': 'Ventes moyennes par jour de semaine', 'by_hour': 'Factures par heure', 'top_item': 'Meilleures ventes', 'top_category': 'Catégories', 'top_branch': 'Points de vente', 'abc': 'Classement ABC/XYZ des articles', 'cls': 'Classe ', 'items_': ' articles', 'of_sales': ' des ventes', 'share': 'Part', 'tip': 'Recommandation', 'adv_data': 'Analyse de données avancée', 'adv_data_d': 'Prévisions testées des ventes et des quantités par article, segments clients (RFM) et fidélité, articles achetés ensemble et jours inhabituels — rapport complet par l’équipe Trio.', 'ask_adv': 'Demander l’analyse avancée', 'want': 'Je souhaite : ', 'print_': 'Enregistrer en PDF / imprimer', 'chart_label': 'Ventes mensuelles', 'roles': {'date': 'date', 'invoice': 'facture', 'customer': 'client', 'item': 'article', 'category': 'catégorie', 'qty': 'quantité', 'price': 'prix', 'amount': 'montant', 'cost': 'coût', 'branch': 'point de vente'}, 'pct': ' %', 'pro_h': 'Rapport avancé', 'pro_lead': 'Une analyse complète avec le modèle avancé (flux de trésorerie, scores de défaillance, prévisions, simulation des risques et valorisation — ou prévisions des ventes, segments clients et articles achetés ensemble) en PDF et Excel. Prêt en quelques minutes, ici et par e-mail.', 'pro_no': 'Le rapport avancé est un service sur demande. Écrivez-nous et nous conviendrons des détails avec vous.', 'pro_ask': 'Demander le service', 'pro_kind_fin': 'Analyse financière avancée', 'pro_kind_sales': 'Analyse des ventes avancée', 'pro_file': 'Fichier', 'pro_wacc': 'Coût du capital (facultatif, %) pour la valorisation', 'pro_g': 'Croissance à l’infini (facultatif, %)', 'pro_send': 'Envoyer pour analyse', 'pro_sending': 'Envoi…', 'pro_sent': 'Reçu ✔ — le rapport apparaîtra ici une fois prêt', 'pro_list': 'Vos demandes', 'pro_none': 'Aucune demande pour l’instant.', 'st_queued': 'En attente', 'st_running': 'Analyse en cours', 'st_done': 'Prêt', 'st_failed': 'Échec', 'dl_pdf': 'Télécharger le PDF', 'dl_xlsx': 'Télécharger l’Excel', 'pro_left': 'Reste : {n} rapport(s)', 'pro_until': 'Abonnement jusqu’au {d}', 'pro_lang_note': 'Les rapports avancés sont pour l’instant rédigés en arabe.', 'conf_high': 'Confiance élevée', 'conf_mid': 'Confiance moyenne', 'conf_low': 'Avis provisoire : confiance faible', 'conf_t': 'Confiance dans l’avis', 'out_of': 'sur 100', 'strengths': 'Points forts', 'weaknesses': 'Points faibles', 'flags': 'Signaux d’alerte', 'actions': 'Que faire en premier ?', 'actions_d': 'Classé selon l’enjeu financier.', 'no_weak': 'Aucun point faible net.', 'no_str': 'Pas encore de point fort net.', 'bridge_f': 'Pourquoi le résultat a-t-il changé ?', 'bridge_s': 'Pourquoi les ventes ont-elles changé ?', 'basis': 'Référence', 'score': 'Note', 'up': 'Mieux', 'down': 'Moins bien', 'same': 'Stable', 'longer': 'Plus long', 'shorter': 'Plus court', 'verdicts': 'Avis sur les ventes', 'movers_up': 'Articles en plus forte hausse', 'movers_down': 'Articles en plus forte baisse', 'cap_note': 'Avis abaissé par un signal d’alerte que les autres chiffres ne compensent pas.', 'activity': 'Activité', 'safe': 'Rendement sûr %', 'infl': 'Inflation annuelle %', 'opt_note': 'Choisissez votre activité pour être comparé à des entreprises semblables. Les deux valeurs par défaut concernent l’Égypte : taux de dépôt de la banque centrale (décembre 2026) et inflation annuelle (novembre 2026). Adaptez-les à votre pays ou à l’année du fichier.', 'how': 'Sur quoi reposent les avis ?', 'how_l': ['Comparaison avec le marché égyptien : les marges sont rapportées à la médiane de sociétés égyptiennes cotées de votre activité, nommées près de l’avis (données publiées, réunies en 2026). Faute de moyennes égyptiennes publiées par activité pour les délais clients et fournisseurs, ceux-ci sont jugés selon les délais commerciaux usuels. Ces sociétés sont plus grandes que la plupart des entreprises : un repère, pas une limite.', 'La croissance est mesurée après inflation, et le rendement comparé à un placement sans risque.', 'La tendance : un net recul abaisse la note ; une amélioration ne la relève jamais au-delà de ce que mérite le niveau.', 'Des faits qu’aucune moyenne ne cache : perte, capitaux propres négatifs, intérêts non couverts. Chacun plafonne l’avis global.', 'Un niveau de confiance qui baisse si des données manquent ou ne concordent pas.', 'L’analyse aide à comprendre ; elle ne remplace pas votre comptable avant une décision importante.']}}

JS = r"""
(function(){
const S=__S__, LANG="__LANG__";
const $=id=>document.getElementById(id);
const ESC=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const N=(v,d=0)=>v==null||v==="inf"||v==="-inf"||isNaN(v)?"—":Number(v).toLocaleString("en-US",{maximumFractionDigits:d,minimumFractionDigits:d});
const P=(v,d=1)=>v==null||isNaN(v)?"—":(v*100).toLocaleString("en-US",{maximumFractionDigits:d,minimumFractionDigits:d})+S.pct;
const U={"%":v=>P(v),"x":v=>v==="inf"?S.no_int:N(v,2),"d":v=>v==null?"—":N(v)+S.days,"n":v=>N(v)};
const AW={good:'<svg class="ar" viewBox="0 0 20 20" aria-hidden="true"><path class="g" d="M10 2 18 11h-5v7H7v-7H2z"/></svg>',ok:'<svg class="ar" viewBox="0 0 20 20" aria-hidden="true"><path class="m" d="M2 8h16v4H2z"/></svg>',weak:'<svg class="ar" viewBox="0 0 20 20" aria-hidden="true"><path class="b" d="M10 18 2 9h5V2h6v7h5z"/></svg>',na:""};
const VD=v=>v==="na"||!v?"—":`<span class="vd v-${v}">${AW[v]}${S[v]}</span>`;
const TR=v=>!v?"":v==="up"?`<span class="vd v-good">${AW.good}${S.up}</span>`:v==="down"?`<span class="vd v-weak">${AW.weak}${S.down}</span>`:S[v];
let tool="fin", worker=null, ready=null, lastFile=null, lastName="", mapping={}, loaded=false;
const OPT={sector:"general",safe:20,infl:14.3};
try{Object.assign(OPT,JSON.parse(localStorage.getItem("trio_tool_opt")||"{}"));}catch(e){}

function gate(){
  const A=window.TrioAcct, signed=!!(A&&A.token());
  $("gate").classList.toggle("hide",signed); $("app").classList.toggle("hide",!signed);
  if(signed){ boot(); proWire(); proLoad(); }
}
function boot(){
  if(ready) return ready;
  worker=new Worker("/tools/worker.js?v=__V__");
  ready=new Promise((res,rej)=>{
    worker.onmessage=e=>{const m=e.data; if(m.type==="ready"){const sel=$("oSec"); sel.innerHTML=m.sectors.map(x=>`<option value="${x.key}">${ESC(x.name)}</option>`).join(""); sel.value=OPT.sector; if(sel.selectedIndex<0) sel.value=OPT.sector="general"; status(S.ready);res();} else if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id];}};
    worker.onerror=()=>{status(S.failed,true);rej(S.failed);ready=null;};
  });
  status(S.loading); worker.postMessage({type:"init",lang:LANG});
  $("oSafe").value=OPT.safe; $("oInf").value=OPT.infl;
  ["oSec","oSafe","oInf"].forEach(i=>$(i).onchange=()=>{const a=parseFloat($("oSafe").value),b=parseFloat($("oInf").value); OPT.sector=$("oSec").value; if(a>0) OPT.safe=a; if(b>=0) OPT.infl=b; try{localStorage.setItem("trio_tool_opt",JSON.stringify(OPT));}catch(e){} if(loaded) analyse();});
  return ready;
}
const pend={}; let seq=0;
function run(cmd,payload){return new Promise((res,rej)=>{const id=++seq; pend[id]=m=>m.type==="result"?res(m.data):rej(m.text); worker.postMessage(Object.assign({type:cmd,id},payload));});}
function status(t,err){const s=$("status"); s.textContent=t; s.classList.toggle("err",!!err);}

document.querySelectorAll(".tabs button").forEach(b=>b.onclick=()=>{tool=b.dataset.t; document.querySelectorAll(".tabs button").forEach(x=>x.classList.toggle("on",x===b));
  $("hint-fin").classList.toggle("hide",tool!=="fin"); $("hint-sales").classList.toggle("hide",tool!=="sales"); $("out").innerHTML=""; mapping={}; lastFile=null; loaded=false; if(ready) status(S.ready);});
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
  lastFile=new Uint8Array(await f.arrayBuffer()); lastName=f.name; mapping={}; loaded=false; analyse();
}
async function analyse(){
  try{ await boot(); status(S.running); const y=loaded?window.scrollY:null, t0=performance.now();
    const r=await run(tool,{bytes:loaded?null:lastFile,name:lastName,mapping,lang:LANG,sector:OPT.sector,safe:OPT.safe/100,infl:OPT.infl/100});
    loaded=true; status(S.done.replace("{s}",((performance.now()-t0)/1000).toFixed(1)));
    tool==="fin"?renderFin(r):renderSales(r); if(y!=null) window.scrollTo(0,y); else $("out").scrollIntoView({behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth",block:"start"});
  }catch(e){loaded=false; $("out").innerHTML=""; status(S.failed+e,true);}
}
/* ---------- the verdict, shared by both tools ---------- */
const pts=(a,v,none)=>a.length?`<ul class="pt">${a.map(x=>`<li>${AW[v]}<span>${ESC(x)}</span></li>`).join("")}</ul>`:`<p class="muted">${none}</p>`;
function top(r){const o=r.overall, v=o.verdict;
  let h=`<section class="ov ${v}">${AW[v]||"<span></span>"}<div><h2>${ESC(o.head)}</h2><p>${o.score==null?"":`<span class="sc">${o.score}</span> ${S.out_of} · `}${S["conf_"+o.confidence]}${o.confidence_why.length?`: ${o.confidence_why.map(ESC).join(LANG==="ar"?"، ":", ")}`:""}</p><p>${ESC(r.reference)}</p>${o.capped?`<p>${S.cap_note}</p>`:""}${o.limit?`<p>${ESC(o.limit)}</p>`:""}</div></section>`;
  if(r.pillars) h+=`<div class="pl">${r.pillars.filter(p=>p.score!=null).map(p=>`<div class="${p.verdict}"><span>${ESC(p.name)}</span><i><u style="width:${Math.max(p.score,2)}%"></u></i><span class="vd v-${p.verdict}">${AW[p.verdict]}${p.score}</span></div>`).join("")}</div>`;
  if(r.flags.length) h+=`<h3 class="s">${S.flags}</h3>`+pts(r.flags.map(f=>f.text),"weak");
  h+=`<div class="two"><div><h3 class="s">${S.strengths}</h3>${pts(r.strengths,"good",S.no_str)}</div><div><h3 class="s">${S.weaknesses}</h3>${pts(r.weaknesses,"weak",S.no_weak)}</div></div>`;
  if(r.actions.length) h+=`<h3 class="s">${S.actions}</h3><p class="muted">${S.actions_d}</p><ol class="ac">${r.actions.map(a=>`<li>${ESC(a.text)}</li>`).join("")}</ol>`;
  return h;}
function waterfall(b){let run=0; const seg=b.map(x=>{if(x.total){run=x.value;return [Math.min(0,x.value),Math.max(0,x.value)];} const a=run; run+=x.value; return [Math.min(a,run),Math.max(a,run)];});
  let lo=Math.min(...seg.map(x=>x[0])), hi=Math.max(...seg.map(x=>x[1])); const mid=seg.slice(1,-1).concat([[b[0].value,b[0].value],[b[b.length-1].value,b[b.length-1].value]]), l2=Math.min(...mid.map(x=>x[0])), h2=Math.max(...mid.map(x=>x[1]));
  if(lo>=0&&l2>0&&(h2-l2)<h2*0.5) lo=Math.max(0,l2-(h2-l2)*0.6); const k=100/((hi-lo)||1);
  return `<div class="wf">${b.map((x,i)=>{const s=Math.max(seg[i][0],lo),e=seg[i][1]; return `<div><span>${x.total?`<b>${ESC(x.label)}</b>`:ESC(x.label)}</span><s><u style="left:${((s-lo)*k).toFixed(2)}%;width:${((e-s)*k).toFixed(2)}%;background:${x.total?"#04203f":x.value>=0?"#0f8a5f":"#c62828"}"></u></s><span class="n">${x.total?`<b>${N(x.value)}</b>`:(x.value>0?"+":"")+N(x.value)}</span></div>`;}).join("")}</div>`;}
const how=()=>`<details class="how"><summary>${S.how}</summary><ul>${S.how_l.map(x=>`<li>${x}</li>`).join("")}</ul></details>`;

/* ---------- financial ---------- */
function renderFin(r){
  const ps=r.periods, last=ps[ps.length-1], t=r.totals[last], R={}; r.ratios.forEach(x=>R[x.key]=x);
  const n=ps.length-1, g=R.revenue_growth.values[n], ng=R.net_income_growth.values[n];
  let h=top(r);
  h+=`<div class="kp"><div><span>${S.net_sales}</span><b>${N(t.revenue_net)}</b><span>${g==null?"":S.growth+P(g)}</span></div>
  <div><span>${S.net_profit}</span><b>${N(t.net_income)}</b><span>${S.margin}${P(R.net_margin.values[n])}</span></div>
  <div><span>${S.current_ratio}</span><b>${N(R.current_ratio.values[n],2)}</b><span>${VD(R.current_ratio.verdict)}</span></div>
  <div><span>${S.roe}</span><b>${P(R.roe.values[n])}</b><span>${VD(R.roe.verdict)}</span></div></div>`;
  const bad=r.checks.filter(c=>!c.ok);
  if(bad.length) h+=`<div class="warn"><b>${S.data_warn}</b><br>${bad.map(c=>`${ESC(c.period)}: ${ESC(c.check)} — ${S.calc} ${N(c.ours)} ${S.vs} ${N(c.given)}، ${S.diff} ${N(c.diff)}`).join("<br>")}<br><small>${S.warn_hint}</small></div>`;
  if(r.notes.length) h+=`<div class="warn">${r.notes.map(ESC).join("<br>")}</div>`;
  if(r.bridge) h+=`<h3 class="s">${S.bridge_f}</h3>`+waterfall(r.bridge);
  h+=`<h3 class="s">${S.ratios}</h3>`;
  [...new Set(r.ratios.map(x=>x.group))].forEach(gr=>{const rows=r.ratios.filter(x=>x.group===gr&&x.values.some(v=>v!=null)); if(!rows.length) return;
    h+=`<div class="tw"><table class="r rt"><thead><tr><th>${ESC(gr)}</th>${ps.map(p=>`<th>${ESC(p)}</th>`).join("")}<th>${S.verdict}</th><th>${S.trend}</th><th>${S.basis}</th></tr></thead><tbody>`+
    rows.map(x=>`<tr><td><b>${ESC(x.name)}</b><small class="why">${ESC(x.formula)}</small></td>${x.values.map((v,i)=>`<td class="n" data-l="${ESC(ps[i])}">${U[x.unit](v)}</td>`).join("")}<td data-l="${S.verdict}">${VD(x.verdict)}</td><td data-l="${S.trend}">${TR(x.trend)||"—"}</td><td class="w"><small class="why">${ESC(x.ref)}${x.why?"<br>"+ESC(x.why):""}</small></td></tr>`).join("")+`</tbody></table></div>`;});
  const be=r.breakeven;
  if(be.breakeven_sales!=null) h+=`<h3 class="s">${S.be} (${ESC(be.period)})</h3><div class="kp"><div><span>${S.be_sales}</span><b>${N(be.breakeven_sales)}</b><span>${S.monthly_}${N(be.breakeven_monthly)}</span></div>
  <div><span>${S.mos}</span><b>${P(be.margin_of_safety)}</b><span>${S.mos_hint}</span></div><div><span>${S.cmr}</span><b>${P(be.contribution_margin_ratio)}</b><span></span></div>
  <div><span>${S.ol}</span><b>${N(be.operating_leverage,2)}</b><span>${S.ol_hint}</span></div></div>
  <p class="muted">${S.be_note}</p>`;
  h+=how()+up(S.adv_fin,S.adv_fin_d);
  ["is","bs"].forEach(st=>{const rows=r.statements[st]; if(!rows.length) return;
    h+=`<h3 class="s">${st==="is"?S.is_:S.bs_} ${S.as_read}</h3><div class="tw"><table class="r"><thead><tr><th>${S.item}</th>${ps.map(p=>`<th>${ESC(p)}</th>`).join("")}</tr></thead><tbody>${rows.map(x=>`<tr><td>${ESC(x.label)}</td>${x.values.map(v=>`<td class="n">${N(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;});
  const opts=r.line_options, seen={}, rows=r.mapping.filter(m=>!m.total&&!seen[m.source]&&(seen[m.source]=1)), weak=rows.filter(m=>!m.line||m.conf<0.8);
  h+=`<h3 class="s">${S.mapping}</h3><p class="muted">${weak.length?S.map_weak.replace("{n}",weak.length):S.map_ok}</p>
  <div class="tw"><table class="r"><thead><tr><th>${S.acc_in_file}</th><th>${S.line}</th><th>${S.conf}</th></tr></thead><tbody>`+
  weak.concat(rows.filter(m=>m.line&&m.conf>=0.8)).map((m,i)=>`<tr class="${i>=weak.length?"mrow-ok hide":""}"><td>${ESC(m.source)}</td><td><select class="mp" data-src="${ESC(m.source)}"><option value="">${S.unmapped}</option>${opts.map(o=>`<option value="${o.key}" ${o.key===m.line?"selected":""}>${ESC(o.label)}</option>`).join("")}</select></td><td>${m.line?Math.round(m.conf*100)+S.pct:"—"}</td></tr>`).join("")+
  `</tbody></table></div><div class="row noprint"><button class="btn line" id="showAll" type="button" style="color:#04203f;border-color:#9fb6cc">${S.show_all}</button><button class="btn brand" id="remap" type="button">${S.remap}</button></div>`;
  h+=printBtn(); $("out").innerHTML=h;
  $("showAll").onclick=()=>document.querySelectorAll(".mrow-ok").forEach(x=>x.classList.toggle("hide"));
  $("remap").onclick=()=>{document.querySelectorAll("select.mp[data-src]").forEach(s=>{const orig=r.mapping.find(m=>m.source===s.dataset.src); if(s.value&&(!orig||orig.line!==s.value)) mapping[s.dataset.src]=s.value;}); analyse();};
  wirePrint();
}

/* ---------- sales ---------- */
function bars(items,fmt){const mx=Math.max(...items.map(x=>Math.abs(x.value||0)),1);
  return `<div class="bars">${items.map(x=>`<div class="bar" title="${ESC(x.label)}: ${fmt(x.value)}"><span class="t">${ESC(x.label)}</span><span class="k" style="width:${(Math.abs(x.value||0)/mx*100).toFixed(1)}%"></span><span class="v">${fmt(x.value)}</span></div>`).join("")}</div>`;}
function lineChart(pts){ // pts: [{label,value,partial}]
  const W=Math.max(320,Math.min(760,$("out").clientWidth||760)),H=240,L=64,R=16,T=14,B=34, xs=pts.map((_,i)=>L+(W-L-R)*(pts.length>1?i/(pts.length-1):0.5));
  const vals=pts.map(p=>p.value||0), mx=Math.max(...vals,1), y=v=>T+(H-T-B)*(1-v/mx);
  const ticks=[0,mx/2,mx].map(v=>`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="#e3e9f0"/><text x="${L-6}" y="${y(v)+4}" font-size="11" text-anchor="end" fill="#56677d">${N(v)}</text>`).join("");
  const step=Math.max(1,Math.ceil(pts.length/(W<500?4:8)));
  const xl=pts.map((p,i)=>i%step?"":`<text x="${xs[i]}" y="${H-12}" font-size="11" text-anchor="middle" fill="#56677d">${ESC(p.label)}</text>`).join("");
  const path=pts.map((p,i)=>(i?"L":"M")+xs[i].toFixed(1)+","+y(p.value||0).toFixed(1)).join("");
  const dots=pts.map((p,i)=>`<circle cx="${xs[i]}" cy="${y(p.value||0)}" r="4" fill="${p.partial?"#fff":"#257de0"}" stroke="#257de0" stroke-width="2"/>`).join("");
  const hits=pts.map((p,i)=>`<rect data-i="${i}" x="${xs[i]-(W-L-R)/Math.max(pts.length,1)/2}" y="${T}" width="${(W-L-R)/Math.max(pts.length,1)}" height="${H-T-B}" fill="transparent"/>`).join("");
  return `<div class="chart" data-pts='${ESC(JSON.stringify(pts))}'><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${S.chart_label}">${ticks}${xl}<path d="${path}" fill="none" stroke="#257de0" stroke-width="2"/>${dots}<line class="cx" y1="${T}" y2="${H-B}" stroke="#9aa5b1" stroke-dasharray="3 3" visibility="hidden"/>${hits}</svg><div class="tip"></div></div>`;}
function wireCharts(){document.querySelectorAll(".chart").forEach(c=>{const pts=JSON.parse(c.dataset.pts), tip=c.querySelector(".tip"), svg=c.querySelector("svg"), cx=c.querySelector(".cx");
  c.querySelectorAll("rect[data-i]").forEach(r=>{r.onmouseenter=()=>{const i=+r.dataset.i,p=pts[i], x=+r.getAttribute("x")+ +r.getAttribute("width")/2;
    cx.setAttribute("x1",x);cx.setAttribute("x2",x);cx.setAttribute("visibility","visible");
    const k=svg.getBoundingClientRect().width/svg.viewBox.baseVal.width; tip.style.left=(x*k)+"px"; tip.style.top="30px"; tip.style.display="block";
    tip.textContent=`${p.label}: ${N(p.value)}${p.partial?S.partial:""}`;};
    r.onmouseleave=()=>{tip.style.display="none";cx.setAttribute("visibility","hidden");};});});}
function renderSales(r){
  const s=r.summary;
  let h=top(r);
  h+=`<div class="kp"><div><span>${S.total_sales}</span><b>${N(s.revenue)}</b><span>${ESC(s.first)} → ${ESC(s.last)}</span></div>
  <div><span>${S.invoices}</span><b>${N(s.invoices)}</b><span>${S.aov}${N(s.aov)}</span></div>
  <div><span>${S.daily}</span><b>${N(s.daily_revenue)}</b><span>${N(s.items_per_invoice,1)}${S.per_inv}</span></div>
  <div><span>${S.customers}</span><b>${s.customers==null?"—":N(s.customers)}</b><span>${s.walk_in_share==null?"":S.walkin+P(s.walk_in_share)}</span></div>
  ${s.gross_margin==null?"":`<div><span>${S.gm}</span><b>${P(s.gross_margin)}</b><span>${S.gm_hint}</span></div>`}</div>`;
  h+=`<p class="muted">${S.cols}${Object.entries(r.roles).map(([k,v])=>`${ESC(v)} ← ${S.roles[k]||k}`).join(LANG==="ar"?"، ":", ")} · ${N(r.rows_out)}${S.valid}${N(r.rows_in)}</p>`;
  if(r.log.length) h+=`<details><summary class="muted">${S.clean_steps} (${r.log.length})</summary><table class="r">${r.log.map(x=>`<tr><td>${ESC(x.step)}</td><td class="n">${N(x.rows)}</td></tr>`).join("")}</table></details>`;
  if(r.verdicts.length) h+=`<h3 class="s">${S.verdicts}</h3><div class="tw"><table class="r rt"><thead><tr><th>${S.item}</th><th></th><th>${S.verdict}</th><th>${S.basis}</th></tr></thead><tbody>${r.verdicts.map(x=>`<tr><td><b>${ESC(x.name)}</b></td><td class="n">${ESC(x.value)}</td><td>${VD(x.verdict)}</td><td class="w"><small class="why">${ESC(x.ref)}${x.why?"<br>"+ESC(x.why):""}</small></td></tr>`).join("")}</tbody></table></div>`;
  if(r.bridge) h+=`<h3 class="s">${S.bridge_s}</h3><p class="muted">${ESC(r.bridge_label)}</p>`+waterfall(r.bridge);
  if(r.movers_up&&(r.movers_up.length||r.movers_down.length)) h+=`<div class="two">${[["movers_up","good"],["movers_down","weak"]].map(([k,v])=>r[k].length?`<div><h3 class="s">${S[k]}</h3><ul class="pt">${r[k].map(x=>`<li>${AW[v]}<span>${ESC(x.label)}: <bdi dir="ltr">${x.value>0?"+":""}${N(x.value)}</bdi>${x.pct==null?"":` (<bdi dir="ltr">${P(x.pct)}</bdi>)`}</span></li>`).join("")}</ul></div>`:"").join("")}</div>`;
  h+=`<h3 class="s">${S.monthly}</h3>`+lineChart(r.monthly.map(m=>({label:m.month,value:m.revenue,partial:m.partial})));
  if(r.monthly.some(m=>m.partial)) h+=`<p class="muted">${S.partial_note}</p>`;
  h+=`<div class="tw"><table class="r"><thead><tr><th>${S.month}</th><th>${S.sales}</th><th>${S.inv}</th><th>${S.aov}</th><th>${S.mom}</th><th>${S.yoy}</th></tr></thead><tbody>${r.monthly.slice(-12).map(m=>`<tr><td class="nw">${ESC(m.month)}</td><td class="n">${N(m.revenue)}</td><td class="n">${N(m.invoices)}</td><td class="n">${N(m.aov)}</td><td class="n">${P(m.mom)}</td><td class="n">${P(m.yoy)}</td></tr>`).join("")}</tbody></table></div>`;
  h+=`<h3 class="s">${S.by_day}</h3>`+bars(r.weekday,v=>N(v));
  if(r.hour.length) h+=`<h3 class="s">${S.by_hour}</h3>`+bars(r.hour,v=>P(v,0));
  [["top_item",S.top_item],["top_category",S.top_category],["top_branch",S.top_branch]].forEach(([k,t])=>{if(r[k]&&r[k].length) h+=`<h3 class="s">${t}</h3>`+bars(r[k].map(x=>({label:x.label,value:x.revenue})),v=>N(v));});
  if(r.abc){h+=`<h3 class="s">${S.abc}</h3><div class="kp">${r.abc_counts.map(c=>`<div><span>${S.cls}${c.cls}</span><b>${N(c.items)}${S.items_}</b><span>${P(c.share)}${S.of_sales}</span></div>`).join("")}</div>
    <table class="r rt"><thead><tr><th>${S.roles.item}</th><th>${S.sales}</th><th>${S.share}</th><th>ABC</th><th>XYZ</th><th>${S.tip}</th></tr></thead><tbody>${r.abc.map(x=>`<tr><td><b>${ESC(x.item)}</b></td><td class="n" data-l="${S.sales}">${N(x.revenue)}</td><td class="n" data-l="${S.share}">${P(x.share)}</td><td data-l="ABC">${x.abc}</td><td data-l="XYZ">${x.xyz||""}</td><td class="w"><small>${ESC(x.tip||"")}</small></td></tr>`).join("")}</tbody></table>`;}
  h+=how()+up(S.adv_data,S.adv_data_d);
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

WORKER = r"""/* Trio analysis worker: reads and analyses the file off the page's main thread, on the visitor's device. */
importScripts("/tools/engine.js?v=__V__");
const E = self.TrioEngine; let chain = Promise.resolve();
onmessage = e => { const m = e.data;
  if (m.type === "init") return postMessage({ type: "ready", sectors: E.sectors(m.lang) });
  chain = chain.then(async () => { try { postMessage({ type: "result", id: m.id, data: await E.analyze(m.type, m.bytes, m.name, m) }); }
    catch (err) { postMessage({ type: "error", id: m.id, text: String(err && err.message || err) }); } }); };
"""


PAGE = {
    "ar": dict(title="أداة التحليل المالي وتحليل المبيعات أونلاين | Trio",
               desc="ارفع ميزان المراجعة أو القوائم المالية أو ملف المبيعات واحصل على تحليل فوري: حكم عام مبرَّر، والنسب المالية مقارنة بنشاطك، نقطة التعادل، المبيعات الشهرية، أعلى الأصناف وتصنيف ABC — والتحليل يتم على جهازك.",
               h1="أداة التحليل أونلاين", lead="ارفع ملفك واحصل على تحليل فوري — <b>التحليل يتم على جهازك، والملف لا يُرفع لأي سيرفر.</b>",
               gate="سجّل دخولك لاستخدام الأداة", free="الأداة مجانية خلال فترة الإطلاق لأصحاب الحسابات.", signin="تسجيل الدخول", signup="إنشاء حساب مجاني",
               t_fin="التحليل المالي", t_sales="تحليل المبيعات",
               h_fin="ارفع <b>ميزان المراجعة</b> (اسم الحساب + مدين ودائن، أو رصيد) أو <b>القوائم المالية</b> (البنود في صفوف والسنوات في أعمدة). وجود سنتين في الملف نفسه يعطي تحليلًا أدق (الاتجاه والمتوسطات).",
               h_sales="ارفع ملف المبيعات من أي برنامج: تاريخ + قيمة (أو كمية وسعر)، ويفضل رقم الفاتورة والصنف والعميل. الأعمدة تُعرف تلقائيًا بالعربي أو الإنجليزي.",
               sample="جرّب بملف نموذجي", s_fin="قوائم مالية نموذجية.xlsx", s_sales="مبيعات نموذجية.xlsx", drop="اسحب الملف هنا أو اضغط للاختيار", drop2="Excel (xlsx) أو CSV — حتى 40 ميجابايت",
               app="Trio — أداة التحليل"),
    "en": dict(title="Online financial and sales analysis tool | Trio",
               desc="Upload a trial balance, financial statements or a sales file and get an instant analysis: a reasoned overall verdict, ratios compared with your line of business, break-even, monthly sales, top items and ABC — all computed on your device.",
               h1="Online analysis tool", lead="Upload your file and get an instant analysis — <b>it runs on your device; the file is never uploaded to a server.</b>",
               gate="Sign in to use the tool", free="The tool is free for account holders during the launch period.", signin="Sign in", signup="Create a free account",
               t_fin="Financial analysis", t_sales="Sales analysis",
               h_fin="Upload a <b>trial balance</b> (account name + debit and credit, or a balance) or <b>financial statements</b> (lines in rows, years in columns). Two years in one file give a better analysis (trends and averages). Arabic or English account names.",
               h_sales="Upload a sales export from any program: date + amount (or quantity and price); invoice number, item and customer help. Columns are recognised automatically in English or Arabic.",
               sample="Try a sample file", s_fin="sample-statements.xlsx", s_sales="sample-sales.xlsx", drop="Drop the file here or click to choose", drop2="Excel (xlsx) or CSV — up to 40 MB",
               app="Trio — analysis tool"),
    "fr": dict(title="Outil d’analyse financière et des ventes en ligne | Trio",
               desc="Téléversez une balance, des états financiers ou un fichier de ventes et obtenez une analyse immédiate : avis global argumenté, ratios comparés à votre activité, point mort, ventes mensuelles, meilleurs articles et ABC — calculés sur votre appareil.",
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
<div class="opts"><label>{STR[lg]['activity']}<select id="oSec"></select></label><label>{STR[lg]['safe']}<input id="oSafe" type="number" min="1" max="80" step="0.1" inputmode="decimal"></label><label>{STR[lg]['infl']}<input id="oInf" type="number" min="0" max="200" step="0.1" inputmode="decimal"></label></div>
<p class="muted" style="margin:0 0 6px">{STR[lg]['opt_note']}</p>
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
    (ROOT / "tools" / "worker.js").write_text(WORKER.replace("__V__", BUNDLE_V), encoding="utf-8")
    print("ok")
