/* Trio analysis engine: runs entirely on the visitor's device. No library, no upload.
   Reads Excel/CSV, understands the accounts or the sales columns, and judges every figure on stated grounds:
   the visitor's own line of business, the trend, inflation and the safe return, and hard red flags. */
(function (root) {
"use strict";
const D = {"lines":{"cash":["bs","ca","d","النقدية وما في حكمها","Cash & equivalents","Trésorerie"],"st_investments":["bs","ca","d","استثمارات قصيرة الأجل","Short-term investments","Placements à court terme"],"receivables":["bs","ca","d","العملاء وأوراق القبض","Receivables","Clients et effets à recevoir"],"inventory":["bs","ca","d","المخزون","Inventory","Stocks"],"other_ca":["bs","ca","d","أصول متداولة أخرى","Other current assets","Autres actifs courants"],"ppe_net":["bs","nca","d","الأصول الثابتة (بالصافي)","Property, plant & equipment (net)","Immobilisations corporelles (nettes)"],"intangibles":["bs","nca","d","أصول غير ملموسة","Intangible assets","Immobilisations incorporelles"],"lt_investments":["bs","nca","d","استثمارات طويلة الأجل","Long-term investments","Placements à long terme"],"other_nca":["bs","nca","d","أصول غير متداولة أخرى","Other non-current assets","Autres actifs non courants"],"payables":["bs","cl","c","الموردون وأوراق الدفع","Payables","Fournisseurs et effets à payer"],"short_debt":["bs","cl","c","قروض وتسهيلات قصيرة الأجل","Short-term debt","Dettes financières à court terme"],"tax_payable":["bs","cl","c","ضرائب مستحقة","Taxes payable","Impôts à payer"],"other_cl":["bs","cl","c","التزامات متداولة أخرى","Other current liabilities","Autres passifs courants"],"long_debt":["bs","ncl","c","قروض طويلة الأجل","Long-term debt","Dettes financières à long terme"],"other_ncl":["bs","ncl","c","التزامات غير متداولة أخرى","Other non-current liabilities","Autres passifs non courants"],"paid_capital":["bs","eq","c","رأس المال المدفوع","Paid-in capital","Capital versé"],"reserves":["bs","eq","c","الاحتياطيات","Reserves","Réserves"],"retained_earnings":["bs","eq","c","الأرباح المرحلة","Retained earnings","Report à nouveau"],"current_profit":["bs","eq","c","صافي ربح العام","Profit for the year","Résultat de l’exercice"],"revenue":["is","rev","c","المبيعات / الإيرادات","Revenue","Chiffre d’affaires"],"sales_returns":["is","rev","d","مردودات ومسموحات المبيعات","Sales returns & allowances","Retours et rabais sur ventes"],"cogs":["is","cogs","d","تكلفة المبيعات","Cost of sales","Coût des ventes"],"selling_exp":["is","opex","d","مصروفات بيعية وتسويقية","Selling & marketing expenses","Frais commerciaux"],"admin_exp":["is","opex","d","مصروفات إدارية وعمومية","General & administrative expenses","Frais généraux et administratifs"],"depreciation":["is","opex","d","الإهلاك والاستهلاك","Depreciation & amortisation","Amortissements"],"other_opex":["is","opex","d","مصروفات تشغيل أخرى","Other operating expenses","Autres charges d’exploitation"],"other_income":["is","oth","c","إيرادات أخرى","Other income","Autres produits"],"interest_income":["is","fin","c","فوائد دائنة","Interest income","Produits financiers"],"interest_expense":["is","fin","d","فوائد ومصروفات تمويلية","Interest & finance costs","Charges financières"],"tax":["is","tax","d","ضرائب الدخل","Income tax","Impôt sur le résultat"]},"rules":[["opening_inventory",["بضاعه اول المده","مخزون اول المده","اول المده","opening inventory","opening stock","beginning inventory"]],["inventory",["بضاعه اخر المده","مخزون اخر المده","اخر المده","closing inventory","closing stock","ending inventory"]],["purchase_returns",["مرتجع مشتريات","مرتجعات المشتريات","مرتجعات مشتريات","مردودات المشتريات","مردودات مشتريات","مسموحات المشتريات","خصم مكتسب","purchase returns","discount received"]],["purchases",["المشتريات","مشتريات","purchases"]],["ppe_net",["مجمع الاهلاك","مجمع اهلاك","مخصص الاهلاك","مخصص اهلاك","مجمع استهلاك","accumulated depreciation","accumulated amortisation","accumulated amortization"]],["receivables",["مخصص ديون مشكوك","مخصص الديون المشكوك","مخصص خساير ايتمان","allowance for doubtful","provision for doubtful","expected credit loss"]],["sales_returns",["مرتجع مبيعات","مرتجعات المبيعات","مرتجعات مبيعات","مردودات المبيعات","مردودات مبيعات","مسموحات المبيعات","خصم مسموح به","sales returns","sales allowances","discount allowed"]],["cogs",["نقل للداخل","مصاريف نقل المشتريات","carriage inwards","freight in","تكلفه المبيعات","تكلفه البضاعه المباعه","تكلفه الايرادات","تكلفه النشاط","تكاليف النشاط","cost of sales","cost of goods sold","cost of revenue","cogs"]],["interest_expense",["مصاريف بنكيه","فوايد بنكيه","مصاريف تمويليه","فوايد مدينه","فوايد قروض","فوايد بنكيه مدينه","مصروفات تمويليه","مصاريف تمويليه","تكاليف تمويل","مصروفات بنكيه","عمولات بنكيه","interest expense","finance cost","finance costs","bank charges"]],["interest_income",["فوايد داينه","عوايد ودايع","ايراد فوايد","interest income","finance income"]],["tax",["ضريبه الدخل","ضرايب الدخل","ضريبه الارباح","ضرايب الارباح","مصروف الضريبه","income tax expense","income tax","tax expense"]],["tax_payable",["مخصص ضرايب","مخصص الضرايب","مخصص ضريبه","ضريبه الدخل المستحقه","ضرايب الدخل المستحقه","ضرايب مستحقه","ضريبه مستحقه","مصلحه الضرايب","ضريبه القيمه المضافه","ضرايب خصم واضافه","تامينات اجتماعيه مستحقه","taxes payable","tax payable","vat payable"]],["depreciation",["مصروف الاهلاك","مصروفات الاهلاك","مصروف اهلاك","اهلاك الاصول","اهلاكات","الاهلاك","اهلاك","استهلاك الاصول","depreciation","amortisation","amortization"]],["long_debt",["طويله الاجل","قروض طويله","قرض طويل","قروض لاجل","قروض بنكيه طويله","سندات","long term loan","long term loan","long term debt","bonds payable","non current borrowings"]],["short_debt",["قصيره الاجل","قروض قصيره","قرض قصير","تسهيلات ايتمانيه","بنوك سحب علي المكشوف","سحب علي المكشوف","بنوك داينه","الجزء المتداول من القروض","اقساط قروض مستحقه","short term loan","overdraft","current portion of","current borrowings","short term debt"]],["long_debt",["قروض","قرض","loans","loan","borrowings"]],["st_investments",["استثمارات قصيره","اذون خزانه","ودايع لاجل","استثمارات متداوله","short term investment","treasury bills","time deposits","marketable securities"]],["lt_investments",["استثمارات طويله","استثمارات في شركات","استثمارات عقاريه","long term investment","investment in associates","investment property"]],["intangibles",["اصول غير ملموسه","الشهره","شهره المحل","برمجيات","علامات تجاريه","intangible","goodwill","software"]],["ppe_net",["اصول ثابته","الاصول الثابته","ممتلكات ومعدات","عقارات والات","اراضي","مباني","الات ومعدات","سيارات","وسايل نقل","اثاث","اجهزه كمبيوتر","مشروعات تحت التنفيذ","property plant","fixed assets","equipment","machinery","vehicles","furniture","land","buildings","construction in progress","right of use"]],["receivables",["عملاء","العملاء","مدينون","المدينون","اوراق قبض","شيكات تحت التحصيل","ذمم مدينه","accounts receivable","trade receivables","receivables","debtors","notes receivable"]],["inventory",["مخزون","المخزون","بضاعه","مخازن","خامات","انتاج تحت التشغيل","inventory","inventories","stock","raw materials","work in progress","finished goods"]],["payables",["موردين","الموردين","موردون","داينون","الداينون","اوراق دفع","ذمم داينه","accounts payable","trade payables","payables","creditors","notes payable","suppliers"]],["other_cl",["داينو","دايني","داينون اخرون","مصروفات مستحقه","ايرادات مقدمه","دفعات مقدمه من العملاء","مقدمات من العملاء","مخصصات","مستحقات","توزيعات مستحقه","داينو توزيعات","accrued","accruals","deferred revenue","customer advances","unearned","provisions","dividends payable"]],["other_ca",["خطابات ضمان","غطاء خطابات ضمان","اعتمادات مستنديه","غطاء اعتمادات","letters of credit","مصروفات مقدمه","دفعات مقدمه للموردين","سلف","عهد","تامينات لدي الغير","ارصده مدينه اخري","ايرادات مستحقه","prepaid","prepayments","advances to suppliers","deposits","other receivables","other debit balances","accrued income"]],["other_ncl",["التزامات ضريبيه موجله","مكافاه نهايه الخدمه","deferred tax liabilit","end of service","lease liabilit"]],["paid_capital",["راس المال","راس مال","جاري الشركاء","جاري الشريك","share capital","paid in capital","paid in capital","capital"]],["reserves",["احتياطي","الاحتياطيات","علاوه اصدار","reserve","share premium"]],["retained_earnings",["ارباح مرحله","الارباح المرحله","ارباح محتجزه","خساير مرحله","retained earnings","accumulated losses","accumulated deficit"]],["cash",["نقديه","النقديه","نقدي","الخزينه","خزينه","الصندوق","صندوق","البنك","بنوك","بنك","حسابات جاريه","cash","bank","petty cash"]],["selling_exp",["مصاريف بيع","مصاريف البيع","مصاريف بيعيه","مصاريف تسويق","مصاريف التوزيع","مصروفات بيع","مصروفات البيع","مصروفات بيعيه","مصروفات تسويق","مصروفات التوزيع","دعايه واعلان","اعلانات","عمولات مبيعات","نقل للخارج","selling","distribution","marketing","advertising","sales commission"]],["admin_exp",["مصاريف اداريه","مصاريف عموميه","مصاريف اداريه وعموميه","مصروفات اداريه","مصروفات عموميه","مصروفات اداريه وعموميه","مرتبات","اجور","رواتب","ايجار","كهرباء","مياه","تليفون","انترنت","اتعاب","ادوات مكتبيه","صيانه","تامين","administrative","general and admin","salaries","wages","rent","utilities","professional fees","insurance","maintenance"]],["other_income",["ايرادات","ايرادات اخري","ايرادات متنوعه","ارباح بيع اصول","ارباح راسماليه","other income","miscellaneous income","gain on sale"]],["other_opex",["هالك","عجز المخزون","عجز","مصروفات تاسيس","مصاريف تاسيس","مصروفات ما قبل التشغيل","preliminary expenses","مصاريف اخري","مصاريف متنوعه","مصروفات اخري","مصروفات متنوعه","خساير بيع اصول","خساير راسماليه","ديون معدومه","other expenses","miscellaneous expense","loss on sale","bad debts","impairment"]],["revenue",["صافي المبيعات","المبيعات","مبيعات","الايرادات","ايرادات النشاط","ايرادات المبيعات","ايراد الخدمات","ايرادات الخدمات","revenue","revenues","sales","turnover","service income"]],["purchase_returns",["retours sur achats","rrr obtenus"]],["purchases",["achats"]],["opening_inventory",["stock initial"]],["inventory",["stocks","stock final"]],["cogs",["cout des ventes","cout d'achat","achats consommes","cout de revient"]],["sales_returns",["retours sur ventes","rabais accordes"]],["interest_expense",["charges financieres","charges d'interets","frais bancaires"]],["interest_income",["produits financiers"]],["tax",["impot sur le resultat","impot sur les benefices","impot sur les societes"]],["tax_payable",["impots a payer","tva a payer","dettes fiscales"]],["depreciation",["dotations aux amortissements","amortissements"]],["ppe_net",["amortissements cumules","immobilisations corporelles","immobilisations","materiel","batiments","terrains"]],["intangibles",["immobilisations incorporelles","fonds commercial"]],["long_debt",["emprunts","dettes a long terme","emprunts a long terme"]],["short_debt",["emprunts a court terme","decouvert bancaire","dettes a court terme","concours bancaires"]],["receivables",["clients","creances clients","effets a recevoir"]],["payables",["fournisseurs","dettes fournisseurs","effets a payer"]],["other_ca",["charges constatees d'avance","autres creances","autres actifs courants"]],["other_cl",["autres dettes","charges a payer","produits constates d'avance","autres passifs courants"]],["other_ncl",["autres passifs non courants","provisions pour retraites"]],["paid_capital",["capital social","capital verse"]],["reserves",["reserve legale","primes d'emission"]],["retained_earnings",["report a nouveau","resultats reportes"]],["cash",["tresorerie","banques","banque","caisse","disponibilites"]],["selling_exp",["frais commerciaux","frais de vente","publicite"]],["admin_exp",["frais generaux","frais administratifs","salaires","loyers","loyer","charges de personnel"]],["other_income",["autres produits"]],["other_opex",["autres charges"]],["revenue",["chiffre d'affaires","ventes","ventes nettes","prestations de services"]],["st_investments",["placements a court terme"]],["lt_investments",["immobilisations financieres","placements a long terme"]],["other_nca",["autres actifs non courants"]]],"totals":{"total_ca":["اجمالي الاصول المتداوله","مجموع الاصول المتداوله","total current assets","total actif courant"],"total_nca":["اجمالي الاصول غير المتداوله","مجموع الاصول غير المتداوله","اجمالي الاصول الثابته","total non current assets","total actif non courant"],"total_assets":["اجمالي الاصول","مجموع الاصول","اجمالي الموجودات","total assets","total actif","total de l'actif"],"total_cl":["اجمالي الالتزامات المتداوله","اجمالي الخصوم المتداوله","مجموع الخصوم المتداوله","total current liabilities","total passif courant"],"total_liab":["اجمالي الالتزامات","اجمالي الخصوم","مجموع الخصوم","total liabilities","total des dettes"],"total_equity":["اجمالي حقوق الملكيه","مجموع حقوق الملكيه","اجمالي حقوق المساهمين","total equity","total shareholders equity","total capitaux propres"],"total_le":["اجمالي الالتزامات وحقوق الملكيه","اجمالي الخصوم وحقوق الملكيه","total liabilities and equity","total passif et capitaux propres","total du passif"],"revenue_net":["صافي المبيعات","صافي الايرادات","صافي ايرادات النشاط","net sales","net revenue","net revenues","ventes nettes","chiffre d'affaires net"],"gross_profit":["مجمل الربح","مجمل الخساره","gross profit","marge brute"],"operating_profit":["الربح التشغيلي","ربح التشغيل","ارباح التشغيل","operating profit","operating income","resultat d'exploitation"],"ebt":["الربح قبل الضرايب","الارباح قبل الضرايب","صافي الربح قبل الضريبه","profit before tax","income before tax","resultat avant impot"],"net_income":["صافي الربح","صافي الارباح","صافي الخساره","net income","net profit","profit for the year","net loss","resultat net","benefice net","perte nette"]},"totalWords":["اجمالي","مجموع","الاجمالي","total","subtotal","total","sous total"],"sections":{"is":["قايمه الدخل","قايمه الارباح والخساير","حساب الارباح والخساير","الارباح والخساير","income statement","profit and loss","statement of profit","statement of income","compte de resultat"],"bs":["الميزانيه","قايمه المركز المالي","المركز المالي","balance sheet","financial position","bilan"],"eq":["حقوق الملكيه","حقوق المساهمين","حقوق الشركاء","equity","capitaux propres"],"liab":["الالتزامات","الخصوم","liabilities","passif","dettes"],"assets":["الاصول","الموجودات","assets","actif"]},"types":{"asset":["اصول","اصل","asset","assets","موجودات"],"liability":["خصوم","التزامات","التزام","liability","liabilities"],"equity":["حقوق ملكيه","حقوق الملكيه","equity","راس المال"],"revenue":["ايرادات","ايراد","revenue","income","مبيعات"],"expense":["مصروفات","مصروف","expense","expenses","تكاليف","تكلفه"]},"roles":{"date":["التاريخ","تاريخ","تاريخ الفاتوره","الوقت","date","datetime","time","timestamp","order date","invoice date","date facture","date"],"invoice":["رقم الفاتوره","الفاتوره","فاتوره","رقم الايصال","رقم الطلب","invoice","invoice no","order id","order","receipt","bill","transaction id","n facture","facture","numero facture","commande"],"customer":["كود العميل","العميل","عميل","اسم العميل","رقم العميل","customer","customer id","client","member","client","code client","nom client"],"item":["الصنف","صنف","اسم الصنف","المنتج","منتج","كود الصنف","item","product","sku","item name","product name","description","article","produit","designation","libelle"],"category":["المجموعه","مجموعه","الفيه","القسم","التصنيف","category","group","department","class","categorie","famille","rayon"],"qty":["الكميه","كميه","العدد","qty","quantity","units","quantite","qte"],"price":["السعر","سعر الوحده","سعر","price","unit price","prix unitaire","prix"],"amount":["الاجمالي","اجمالي","القيمه","المبلغ","صافي","الصافي","total","amount","line total","sales","revenue","net","value","montant","montant total","total ht","total ttc"],"cost":["التكلفه","تكلفه","cost","unit cost","cogs","cout","cout unitaire","prix de revient"],"branch":["الفرع","فرع","المخزن","branch","store","location","shop","outlet","magasin","agence","point de vente","succursale"]},"names":{"current_ratio":["نسبة التداول","Current ratio","Ratio de liquidité générale"],"quick_ratio":["نسبة السيولة السريعة","Quick ratio","Ratio de liquidité réduite"],"cash_ratio":["نسبة النقدية","Cash ratio","Ratio de trésorerie"],"nwc":["رأس المال العامل","Working capital","Fonds de roulement"],"gross_margin":["هامش مجمل الربح","Gross margin","Marge brute"],"operating_margin":["هامش الربح التشغيلي","Operating margin","Marge d’exploitation"],"ebitda_margin":["هامش EBITDA","EBITDA margin","Marge d’EBITDA"],"net_margin":["هامش صافي الربح","Net margin","Marge nette"],"roa":["العائد على الأصول","Return on assets","Rentabilité des actifs"],"roe":["العائد على حقوق الملكية","Return on equity","Rentabilité des capitaux propres"],"roce":["العائد على رأس المال المستثمر","Return on capital employed","Rentabilité des capitaux employés"],"debt_to_equity":["القروض إلى حقوق الملكية","Debt to equity","Dette / capitaux propres"],"debt_ratio":["نسبة الالتزامات إلى الأصول","Liabilities to assets","Passif / actif"],"interest_coverage":["تغطية الفوائد","Interest coverage","Couverture des intérêts"],"net_debt_to_ebitda":["صافي الدين إلى EBITDA","Net debt to EBITDA","Dette nette / EBITDA"],"asset_turnover":["معدل دوران الأصول","Asset turnover","Rotation des actifs"],"dso":["متوسط فترة التحصيل","Days sales outstanding","Délai d’encaissement clients"],"dio":["متوسط فترة بقاء المخزون","Days inventory","Rotation des stocks (jours)"],"dpo":["متوسط فترة السداد للموردين","Days payables","Délai de paiement fournisseurs"],"ccc":["دورة التحويل النقدي","Cash conversion cycle","Cycle de conversion de trésorerie"],"revenue_growth":["نمو المبيعات","Sales growth","Croissance des ventes"],"net_income_growth":["نمو صافي الربح","Net profit growth","Croissance du résultat net"]},"units":{"current_ratio":"x","quick_ratio":"x","cash_ratio":"x","nwc":"n","gross_margin":"%","operating_margin":"%","ebitda_margin":"%","net_margin":"%","roa":"%","roe":"%","roce":"%","debt_to_equity":"x","debt_ratio":"%","interest_coverage":"x","net_debt_to_ebitda":"x","asset_turnover":"x","dso":"d","dio":"d","dpo":"d","ccc":"d","revenue_growth":"%","net_income_growth":"%"},"groups":{"current_ratio":"liq","quick_ratio":"liq","cash_ratio":"liq","nwc":"liq","gross_margin":"prof","operating_margin":"prof","ebitda_margin":"prof","net_margin":"prof","roa":"prof","roe":"prof","roce":"prof","debt_to_equity":"lev","debt_ratio":"lev","interest_coverage":"lev","net_debt_to_ebitda":"lev","asset_turnover":"eff","dso":"eff","dio":"eff","dpo":"eff","ccc":"eff","revenue_growth":"growth","net_income_growth":"growth"},"formulas":{"current_ratio":["الأصول المتداولة ÷ الالتزامات المتداولة","Current assets ÷ current liabilities","Actif courant ÷ passif courant"],"quick_ratio":["(الأصول المتداولة − المخزون) ÷ الالتزامات المتداولة","(Current assets − inventory) ÷ current liabilities","(Actif courant − stocks) ÷ passif courant"],"cash_ratio":["(النقدية + الاستثمارات قصيرة الأجل) ÷ الالتزامات المتداولة","(Cash + short-term investments) ÷ current liabilities","(Trésorerie + placements CT) ÷ passif courant"],"nwc":["الأصول المتداولة − الالتزامات المتداولة","Current assets − current liabilities","Actif courant − passif courant"],"gross_margin":["مجمل الربح ÷ صافي المبيعات","Gross profit ÷ net sales","Marge brute ÷ ventes nettes"],"operating_margin":["الربح التشغيلي ÷ صافي المبيعات","Operating profit ÷ net sales","Résultat d’exploitation ÷ ventes nettes"],"ebitda_margin":["الربح قبل الفوائد والضرائب والإهلاك ÷ صافي المبيعات","EBITDA ÷ net sales","EBITDA ÷ ventes nettes"],"net_margin":["صافي الربح ÷ صافي المبيعات","Net profit ÷ net sales","Résultat net ÷ ventes nettes"],"roa":["صافي الربح ÷ متوسط الأصول","Net profit ÷ average assets","Résultat net ÷ actif moyen"],"roe":["صافي الربح ÷ متوسط حقوق الملكية","Net profit ÷ average equity","Résultat net ÷ capitaux propres moyens"],"roce":["الربح قبل الفوائد والضرائب ÷ (الأصول − الالتزامات المتداولة)","EBIT ÷ (assets − current liabilities)","EBIT ÷ (actif − passif courant)"],"debt_to_equity":["(قروض قصيرة + طويلة) ÷ حقوق الملكية","(Short + long-term debt) ÷ equity","(Dettes CT + LT) ÷ capitaux propres"],"debt_ratio":["إجمالي الالتزامات ÷ إجمالي الأصول","Total liabilities ÷ total assets","Total passif ÷ total actif"],"interest_coverage":["الربح قبل الفوائد والضرائب ÷ مصروف الفوائد","EBIT ÷ interest expense","EBIT ÷ charges d’intérêts"],"net_debt_to_ebitda":["(القروض − النقدية) ÷ EBITDA","(Debt − cash) ÷ EBITDA","(Dettes − trésorerie) ÷ EBITDA"],"asset_turnover":["صافي المبيعات ÷ متوسط الأصول","Net sales ÷ average assets","Ventes nettes ÷ actif moyen"],"dso":["متوسط العملاء ÷ صافي المبيعات × 365","Average receivables ÷ net sales × 365","Créances moyennes ÷ ventes nettes × 365"],"dio":["متوسط المخزون ÷ تكلفة المبيعات × 365","Average inventory ÷ cost of sales × 365","Stock moyen ÷ coût des ventes × 365"],"dpo":["متوسط الموردين ÷ تكلفة المبيعات × 365","Average payables ÷ cost of sales × 365","Dettes fournisseurs moyennes ÷ coût des ventes × 365"],"ccc":["فترة التحصيل + فترة المخزون − فترة السداد","DSO + DIO − DPO","DSO + DIO − DPO"],"revenue_growth":["التغير في صافي المبيعات عن الفترة السابقة","Change in net sales on the previous period","Variation des ventes nettes sur la période précédente"],"net_income_growth":["التغير في صافي الربح عن الفترة السابقة","Change in net profit on the previous period","Variation du résultat net sur la période précédente"]},"tips":{"AX":["أهم الأصناف وطلبها ثابت: لا تسمح بنفاده أبدًا، اطلبه بانتظام وبكميات محسوبة.","Top item with steady demand: never let it run out; reorder regularly in calculated quantities.","Article clé à demande stable : ne jamais être en rupture ; commandes régulières et calculées."],"AY":["مهم وطلبه متذبذب: مخزون أمان أعلى ومتابعة أسبوعية.","Important with fluctuating demand: higher safety stock and weekly follow-up.","Important à demande fluctuante : stock de sécurité plus élevé et suivi hebdomadaire."],"AZ":["مهم لكن طلبه غير منتظم: اطلبه حسب الطلب الفعلي وتابع المواسم.","Important but irregular: order on actual demand and watch the seasons.","Important mais irrégulier : commander selon la demande réelle et suivre les saisons."],"BX":["متوسط الأهمية وثابت: إعادة طلب تلقائية بحد أدنى.","Medium importance, steady: automatic reorder with a minimum level.","Importance moyenne, stable : réapprovisionnement automatique avec un seuil."],"BY":["متوسط ومتذبذب: مراجعة شهرية للكميات.","Medium, fluctuating: review quantities monthly.","Moyen, fluctuant : revoir les quantités chaque mois."],"BZ":["متوسط وغير منتظم: كميات صغيرة وتجنب التكديس.","Medium, irregular: small quantities, avoid overstocking.","Moyen, irrégulier : petites quantités, éviter le surstock."],"CX":["ضعيف المساهمة وثابت: كميات صغيرة ومنتظمة.","Small contribution, steady: small regular quantities.","Faible contribution, stable : petites quantités régulières."],"CY":["ضعيف ومتذبذب: راجع جدواه.","Small and fluctuating: review whether it is worth keeping.","Faible et fluctuant : en revoir l’intérêt."],"CZ":["ضعيف وغير منتظم: مرشح للإلغاء أو البيع عند الطلب فقط.","Small and irregular: candidate to drop or sell on order only.","Faible et irrégulier : à supprimer ou vendre sur commande."]},"cols":{"name":["اسم الحساب","الحساب","البيان","البند","الوصف","account name","account","name","description","item","line","compte","intitule","libelle","poste","designation"],"code":["كود الحساب","رقم الحساب","الكود","كود","code","account code","account no","no","n compte","numero"],"type":["نوع الحساب","النوع","طبيعه الحساب","التصنيف","type","account type","category","class","type de compte"],"debit":["مدين","debit","dr","debiteur"],"credit":["داين","credit","cr","crediteur"],"bal":["الرصيد","رصيد","balance","net","solde"],"closing":["اخر","ختامي","نهايه","closing","ending","end","final","cloture"],"opening":["اول","افتتاحي","opening","beginning","start","ouverture","initial"],"period":["الفتره","السنه","العام","period","year","fy","exercice","annee"],"notes":["ايضاح","note","notes"]}};
/* ---------- text and numbers ---------- */
let LG = 0, LANG = "ar"; // index in [ar, en, fr]
const t = (a, e, f) => (LG === 0 ? a : LG === 1 ? e : f);
const AR = "٠١٢٣٤٥٦٧٨٩", FA = "۰۱۲۳۴۵۶۷۸۹";
const digits = s => /[٠-٩۰-۹]/.test(s) ? s.replace(/[٠-٩۰-۹]/g, c => { const i = AR.indexOf(c); return i >= 0 ? i : FA.indexOf(c); }) : s;
const nCache = new Map();
function norm(s) {
  if (s == null) return "";
  s = String(s);
  let r = nCache.get(s);
  if (r !== undefined) return r;
  r = digits(s.normalize("NFKD")).toLowerCase().replace(/[\u0300-\u036f\u064B-\u065F\u0670\u0640]/g, "").replace(/[’‘`]/g, "'").replace(/œ/g, "oe")
    .replace(/[إأآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/ؤ/g, "و").replace(/ئ/g, "ي").replace(/[\s_\-/\\.,،:;()[\]]+/g, " ").trim();
  if (nCache.size < 5000) nCache.set(s, r);
  return r;
}
function num(v) {
  if (v == null) return NaN;
  if (typeof v === "number") return v;
  if (v instanceof Date || typeof v === "boolean") return NaN;
  let s = v.trim();
  if (/^-?\d+(\.\d+)?$/.test(s)) return +s;
  s = digits(s).replace(/٫/g, ".").replace(/٬/g, ",").replace(/[\u00a0\u202f\u200e\u200f]/g, " ").replace(/−/g, "-").trim();
  if (s === "" || s === "-" || s === "—" || !/\d/.test(s)) return NaN;
  if (/\d\s*[/:]\s*\d/.test(s) || /\d{1,4}-\d{1,2}-\d{1,4}/.test(s)) return NaN;
  const neg = (s.startsWith("(") && s.endsWith(")")) || s.endsWith("-");
  if (neg) s = s.replace(/^\(|\)$/g, "").replace(/-$/, "");
  s = s.replace(/(\d)[eE]([+-]?\d)/, "$1\u0001$2").replace(/[^\d.,\-\u0001]/g, "").replace("\u0001", "e").replace(/^\.+|[.,]+$/g, "");
  const c = s.split(",").length - 1, p = s.split(".").length - 1;
  if (c && p) s = s.lastIndexOf(".") > s.lastIndexOf(",") ? s.replace(/,/g, "") : s.replace(/\./g, "").replace(",", ".");
  else if (c === 1 && s.split(",")[1].length !== 3) s = s.replace(",", ".");
  else if (p > 1) s = s.replace(/\./g, "");
  else s = s.replace(/,/g, "");
  const x = s === "" ? NaN : Number(s);
  return neg ? -Math.abs(x) : x;
}
const ok = x => typeof x === "number" && isFinite(x);
const div = (a, b) => (ok(a) && ok(b) && b !== 0 ? a / b : NaN);
const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : NaN;
const med = a => { if (!a.length) return NaN; const b = [...a].sort((x, y) => x - y), m = b.length >> 1; return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2; };
const clamp = (x, a = 0, b = 100) => Math.max(a, Math.min(b, x));
const LRM = "\u200e";
const fN = (x, d = 0) => !ok(x) ? "—" : LRM + x.toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: d }) + LRM;
const fP = (x, d = 1) => !ok(x) ? "—" : LRM + (x * 100).toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: d }) + (LG === 0 ? "٪" : "%") + LRM;
const arN = (n, one, few, many) => { const k = Math.abs(Math.round(n)) % 100; return k >= 3 && k <= 10 ? few : k >= 11 ? many : one; };
const fX = x => fN(x, 2) + t(" مرة", "x", " fois"), fD = x => LG === 0 && Math.round(x) === 2 ? "يومان" : fN(x) + t(" " + arN(x, "يوم", "أيام", "يومًا"), " days", " jours"), fI = x => fN(x) + " " + arN(x, "صنف", "أصناف", "صنفًا"), fM = x => fN(x) + " " + arN(x, "شهر", "أشهر", "شهرًا");
const fU = { "%": fP, "x": fX, "d": fD, "n": x => fN(x) };
/* ---------- reading files ---------- */
class UserError extends Error {}
function inflateRaw(src) { // small fallback for browsers without DecompressionStream("deflate-raw")
  const LB = [3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258], LE = [0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
  const DB = [1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577], DE = [0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
  let out = new Uint8Array(src.length * 6 + 1024), o = 0, p = 0, bit = 0, buf = 0;
  const need = n => { if (o + n > out.length) { const b = new Uint8Array(Math.max(out.length * 2, o + n)); b.set(out); out = b; } };
  const bits = n => { while (bit < n) { buf |= src[p++] << bit; bit += 8; } const v = buf & ((1 << n) - 1); buf >>>= n; bit -= n; return v; };
  const tree = len => { const cnt = new Uint16Array(16), sym = new Uint16Array(len.length), off = new Uint16Array(16); for (const l of len) cnt[l]++; cnt[0] = 0; for (let i = 1; i < 16; i++) off[i] = off[i - 1] + cnt[i - 1]; len.forEach((l, i) => { if (l) sym[off[l]++] = i; }); return { cnt, sym }; };
  const dec = h => { let code = 0, first = 0, idx = 0; for (let l = 1; l < 16; l++) { code |= bits(1); const c = h.cnt[l]; if (code - c < first) return h.sym[idx + code - first]; idx += c; first = (first + c) << 1; code <<= 1; } throw new Error("zip"); };
  let last;
  do {
    last = bits(1); const type = bits(2);
    if (type === 0) { bit = 0; buf = 0; const n = src[p] | (src[p + 1] << 8); p += 4; need(n); out.set(src.subarray(p, p + n), o); o += n; p += n; continue; }
    let lt, dt;
    if (type === 1) { const l = []; for (let i = 0; i < 288; i++) l.push(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8); lt = tree(l); dt = tree(new Array(30).fill(5)); }
    else {
      const hl = bits(5) + 257, hd = bits(5) + 1, hc = bits(4) + 4, cl = new Array(19).fill(0), ord = [16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
      for (let i = 0; i < hc; i++) cl[ord[i]] = bits(3);
      const ct = tree(cl), l = [];
      while (l.length < hl + hd) { const s = dec(ct); if (s < 16) l.push(s); else { const v = s === 16 ? l[l.length - 1] : 0; let r = s === 16 ? 3 + bits(2) : s === 17 ? 3 + bits(3) : 11 + bits(7); while (r--) l.push(v); } }
      lt = tree(l.slice(0, hl)); dt = tree(l.slice(hl));
    }
    for (;;) { let s = dec(lt); if (s < 256) { need(1); out[o++] = s; } else if (s === 256) break; else { s -= 257; const len = LB[s] + bits(LE[s]), ds = dec(dt), dist = DB[ds] + bits(DE[ds]); need(len); for (let i = 0; i < len; i++, o++) out[o] = out[o - dist]; } }
  } while (!last);
  return out.subarray(0, o);
}
async function inflate(u8) {
  if (typeof DecompressionStream !== "undefined") {
    try { return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).arrayBuffer()); } catch (e) { /* fall through */ }
  }
  return inflateRaw(u8);
}
async function unzip(u8) {
  const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
  let e = u8.length - 22;
  while (e >= 0 && dv.getUint32(e, true) !== 0x06054b50) e--;
  if (e < 0) throw new UserError(t("الملف ليس ملف Excel سليمًا", "This is not a valid Excel file", "Ce fichier Excel n’est pas valide"));
  const files = {}; let p = dv.getUint32(e + 16, true);
  for (let i = dv.getUint16(e + 10, true); i > 0; i--) {
    const cs = dv.getUint32(p + 20, true), nl = dv.getUint16(p + 28, true), xl = dv.getUint16(p + 30, true), cl = dv.getUint16(p + 32, true), at = dv.getUint32(p + 42, true), m = dv.getUint16(p + 10, true);
    files[new TextDecoder().decode(u8.subarray(p + 46, p + 46 + nl)).replace(/\\/g, "/").replace(/^\//, "")] = { m, cs, at };
    p += 46 + nl + xl + cl;
  }
  return { names: Object.keys(files), async text(n) {
    const f = files[n]; if (!f) return null;
    const s = f.at + 30 + dv.getUint16(f.at + 26, true) + dv.getUint16(f.at + 28, true), raw = u8.subarray(s, s + f.cs);
    return new TextDecoder().decode(f.m === 0 ? raw : await inflate(raw));
  } };
}
const ENT = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'" };
const unx = s => s.indexOf("&") < 0 ? s : s.replace(/&(#x?[\da-fA-F]+|\w+);/g, (m, k) => k[0] === "#" ? String.fromCodePoint(k[1] === "x" ? parseInt(k.slice(2), 16) : +k.slice(1)) : ENT[k] || m);
const attr = (s, k) => { const m = new RegExp("(?:^|\\s)(?:\\w+:)?" + k + '="([^"]*)"').exec(s); return m ? unx(m[1]) : null; };
const bare = x => /<\w+:(worksheet|sst|styleSheet|workbook)\b/.test(x.slice(0, 2000)) ? x.replace(/<(\/?)\w+:/g, "<$1") : x;
const serial = (n, b1904) => new Date(Math.round((n + (b1904 ? 1462 : 0) - 25569) * 86400000));
async function readXlsx(u8) {
  const z = await unzip(u8), wbx = bare((await z.text("xl/workbook.xml")) || ""), rel = (await z.text("xl/_rels/workbook.xml.rels")) || "", b1904 = /date1904="(1|true)"/.test(wbx);
  const rels = {}; for (const m of rel.matchAll(/<Relationship\b([^>]*)>/g)) rels[attr(m[1], "Id")] = attr(m[1], "Target");
  const sst = []; const sx = await z.text("xl/sharedStrings.xml");
  if (sx) for (const m of bare(sx).matchAll(/<si\b[^>]*?(?:\/>|>([\s\S]*?)<\/si>)/g)) { let s = ""; const b = (m[1] || "").replace(/<rPh[\s\S]*?<\/rPh>/g, ""); for (const q of b.matchAll(/<t\b[^>]*?(?:\/>|>([\s\S]*?)<\/t>)/g)) s += q[1] || ""; sst.push(unx(s)); }
  const isDate = []; const st = await z.text("xl/styles.xml");
  if (st) { const y = bare(st), cust = {}; for (const m of y.matchAll(/<numFmt\b([^>]*)>/g)) cust[attr(m[1], "numFmtId")] = attr(m[1], "formatCode") || "";
    const xf = /<cellXfs[\s\S]*?<\/cellXfs>/.exec(y); if (xf) for (const m of xf[0].matchAll(/<xf\b([^>]*)>/g)) { const id = +attr(m[1], "numFmtId"), c = cust[id]; isDate.push(c !== undefined ? /[ymdhs]/i.test(c.replace(/"[^"]*"|\[[^\]]*\]|\\./g, "").replace(/general/i, "")) : (id >= 14 && id <= 22) || (id >= 45 && id <= 47)); } }
  const sheets = [];
  for (const m of wbx.matchAll(/<sheet\b([^>]*)>/g)) {
    if (attr(m[1], "state") && attr(m[1], "state") !== "visible") continue;
    const target = rels[attr(m[1], "id")]; if (!target) continue;
    const x = await z.text(target.startsWith("/") ? target.slice(1) : "xl/" + target.replace(/^\.\//, "")); if (!x) continue;
    const xml = bare(x), rows = []; const rx = /<row\b([^>]*?)(?:\/>|>([\s\S]*?)<\/row>)/g; let r;
    while ((r = rx.exec(xml))) {
      const row = [], cx = /<c\b([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g; let c, i = -1;
      while ((c = cx.exec(r[2] || ""))) {
        const a = c[1], ref = /\br="([A-Z]+)\d+"/.exec(a);
        if (ref) { i = 0; for (const h of ref[1]) i = i * 26 + h.charCodeAt(0) - 64; i--; } else i++;
        if (!c[2]) continue;
        const ty = (/\bt="(\w+)"/.exec(a) || [])[1], v = (/<v\b[^>]*>([\s\S]*?)<\/v>/.exec(c[2]) || [])[1];
        let val = null;
        if (ty === "inlineStr") { val = ""; for (const q of c[2].matchAll(/<t\b[^>]*>([\s\S]*?)<\/t>/g)) val += unx(q[1]); }
        else if (v === undefined || ty === "e") val = null;
        else if (ty === "s") val = sst[+v]; else if (ty === "str") val = unx(v); else if (ty === "b") val = v === "1" ? "TRUE" : "FALSE"; else if (ty === "d") val = new Date(v);
        else { val = +v; const s = /\bs="(\d+)"/.exec(a); if (s && isDate[+s[1]] && val > 0 && val < 2958466) val = serial(val, b1904); }
        if (typeof val === "string" && val.trim() === "") val = null;
        while (row.length < i) row.push(null);
        row[i] = val;
      }
      rows.push(row);
    }
    sheets.push({ name: attr(m[1], "name"), rows });
  }
  return sheets;
}
function readCsv(u8) {
  let s;
  if (u8[0] === 0xff && u8[1] === 0xfe) s = new TextDecoder("utf-16le").decode(u8);
  else { try { s = new TextDecoder("utf-8", { fatal: true }).decode(u8); } catch (e) { s = new TextDecoder("windows-1256").decode(u8); } }
  s = s.replace(/^\ufeff/, "");
  const head = s.slice(0, 5000).split(/\r?\n/).filter(Boolean).slice(0, 10); let sep = ",", best = 0;
  for (const d of [",", ";", "\t", "|"]) { const n = head.map(l => l.split(d).length - 1), m = Math.min(...n) * 10 + mean(n); if (m > best) { best = m; sep = d; } }
  const rows = []; let row = [], i = 0; const n = s.length;
  while (i < n) {
    let v;
    if (s[i] === '"') { let j = i + 1; v = ""; for (;;) { const k = s.indexOf('"', j); if (k < 0) { v += s.slice(j); i = n; break; } v += s.slice(j, k); if (s[k + 1] === '"') { v += '"'; j = k + 2; } else { i = k + 1; break; } } while (i < n && s[i] !== sep && s[i] !== "\n" && s[i] !== "\r") i++; }
    else { let j = i; for (; j < n; j++) { const c = s[j]; if (c === sep || c === "\n" || c === "\r") break; } v = s.slice(i, j); i = j; }
    row.push(v.trim() === "" ? null : v);
    if (i >= n) break;
    if (s[i] === sep) { i++; if (i >= n) row.push(null); continue; }
    if (s[i] === "\r") i++; if (s[i] === "\n") i++;
    rows.push(row); row = [];
  }
  if (row.length) rows.push(row);
  return [{ name: "", rows }];
}
async function readBook(u8, name) {
  if (u8[0] === 0x50 && u8[1] === 0x4b) return readXlsx(u8);
  if (u8[0] === 0xd0 && u8[1] === 0xcf) throw new UserError(t("هذا ملف Excel بالصيغة القديمة (xls) أو محمي بكلمة مرور. افتحه في Excel واحفظه بصيغة xlsx دون كلمة مرور ثم أعد المحاولة.", "This is an old-format (xls) or password-protected workbook. Open it in Excel, save it as xlsx without a password and try again.", "Classeur à l’ancien format (xls) ou protégé. Ouvrez-le dans Excel, enregistrez-le en xlsx sans mot de passe et réessayez."));
  return readCsv(u8);
}
/* A sheet becomes a table: the header row is searched for in the first rows, so titles above the table do no harm. */
const yearIn = v => { if (v instanceof Date) return v.getUTCFullYear(); const s = digits(String(v)), m = s.match(/(?:^|\D)((?:19|20)\d{2})(?!\d)/g); return m ? +m[m.length - 1].replace(/\D/g, "") : null; };
const isYearCell = v => v != null && !(typeof v === "number" && !Number.isInteger(v)) && String(v).length < 40 && yearIn(v) != null && !(typeof v === "number" && (v < 1990 || v > 2100));
function table(sheet, words) {
  const rows = sheet.rows; let best = -1, bs = 0;
  for (let i = 0; i < Math.min(rows.length, 20); i++) {
    const r = rows[i]; let s = 0, n = 0;
    r.forEach(c => { if (c == null) return; n++; const k = norm(c); if (isYearCell(c) && !(c instanceof Date)) s += 2; else if (c instanceof Date) s += 0.5; if (typeof c === "string" && k.length < 40 && words.some(w => k === w)) s += 3; else if (typeof c === "string" && k.length < 40 && words.some(w => w.length > 3 && (k.startsWith(w + " ") || k.endsWith(" " + w)))) s += 1.5; });
    if (n < 2) s = 0;
    if (s > bs) { bs = s; best = i; }
  }
  if (best < 0) { best = rows.findIndex(r => r.some(c => c != null)); if (best < 0) return null; }
  let body = rows.slice(best + 1).filter(r => r.some(c => c != null));
  const w = Math.max(rows[best].length, ...body.slice(0, 2000).map(r => r.length)), names = [], idx = [], raw = [];
  for (let j = 0; j < w; j++) {
    if (!body.some(r => r[j] != null)) continue;
    const h = rows[best][j]; let nm = h == null ? "" : h instanceof Date ? (h.getUTCMonth() === 11 && h.getUTCDate() === 31 ? String(h.getUTCFullYear()) : h.toISOString().slice(0, 10)) : String(h).replace(/\s+/g, " ").trim();
    if (!nm) nm = t("عمود ", "Column ", "Colonne ") + (j + 1); let k = nm, q = 2; while (names.includes(k)) k = nm + " (" + q++ + ")";
    names.push(k); idx.push(j); raw.push(h);
  }
  return { sheet: sheet.name, cols: names, raw, rows: body.map(r => idx.map(j => r[j] === undefined ? null : r[j])), score: bs };
}
/* ---------- understanding accounts ---------- */
const has = (x, k) => (k.length <= 4 || (!k.includes(" ") && /^[\x00-\x7f]+$/.test(k)) ? (" " + x + " ").includes(" " + k + " ") : x.includes(k));
const W = a => new Set(a);
const LOAN = W(["قرض", "قروض", "القرض", "القروض", "loan", "loans", "borrowing", "borrowings", "emprunt", "emprunts"]), INTR = W(["فوائد", "فايده", "فوايد", "interest", "عمولات", "interets"]), SHORT = W(["قصير", "قصيره", "short", "تسهيلات", "مكشوف", "court"]), INCOME = W(["ايراد", "ايرادات", "income", "revenue", "revenues", "produits"]);
const ACCR = ["مستحق", "payable", "accrued", "accrual"], PREP = ["مقدم", "prepaid", "prepayment"], EXPL = W(["admin_exp", "selling_exp", "other_opex", "interest_expense", "cogs", "depreciation"]);
function matchLine(name) {
  const x = norm(name); if (!x) return [null, "", 0];
  let line = null, kw = "", L = 0;
  for (const [l, ks] of D.rules) for (const k of ks) if (k.length > L && has(x, k)) { line = l; kw = k; L = k.length; }
  if (!line) return [null, "", 0];
  const ws = x.split(" "), any = s => ws.some(q => s.has(q)), st = a => ws.some(q => a.some(p => q.startsWith(p)));
  if (["cash", "admin_exp", "other_ca", "other_cl"].includes(line) && any(LOAN) && any(INTR)) line = "interest_expense";
  else if (["cash", "admin_exp", "other_ca", "other_cl", "long_debt"].includes(line) && any(LOAN) && !any(INTR)) line = any(SHORT) ? "short_debt" : "long_debt";
  else if (EXPL.has(line) && st(ACCR)) line = "other_cl";
  else if (EXPL.has(line) && st(PREP)) line = "other_ca";
  else if (["admin_exp", "selling_exp", "other_opex"].includes(line) && any(INCOME)) line = "other_income";
  else if (["revenue", "other_income"].includes(line) && st(ACCR)) line = "other_ca";
  return [line, kw, L >= 9 ? 0.95 : L >= 6 ? 0.85 : 0.7];
}
const isTotal = n => { const x = norm(n); return D.totalWords.some(w => has(x, w)); };
function matchTotal(n) {
  const x = norm(n);
  if (!D.totalWords.some(w => has(x, w)) && !["صافي", "مجمل", "net ", "gross ", "profit", "الربح", "ربح", "resultat", "marge brute", "ventes nettes", "benefice", "chiffre d'affaires net"].some(w => x.startsWith(w))) return null;
  let b = null, L = 0; for (const [k, ks] of Object.entries(D.totals)) for (const w of ks) if (x.includes(w) && w.length > L) { b = k; L = w.length; } return b;
}
function matchSection(n) { const x = norm(n); for (const s of ["is", "bs", "eq", "liab", "assets"]) for (const k of D.sections[s]) if (x === k || x.startsWith(k + " ") || (x.endsWith(" " + k) && x.length < k.length + 12)) return s; return null; }
function typeFallback(ty, name, code) {
  const x = norm(ty); let k = null; for (const [q, ws] of Object.entries(D.types)) if (ws.some(w => has(x, w))) { k = q; break; }
  if (!k && code) k = { 1: "asset", 2: "liability", 3: "equity", 4: "revenue", 5: "expense" }[String(code).trim()[0]];
  const n = norm(name), a = ws => ws.some(w => n.includes(w));
  return k === "asset" ? [a(["ثابت", "طويل", "non current", "fixed"]) ? "other_nca" : "other_ca", 0.4] : k === "liability" ? [a(["طويل", "non current", "long"]) ? "other_ncl" : "other_cl", 0.4] : k === "equity" ? ["reserves", 0.4]
    : k === "revenue" ? [a(["اخرى", "متنوع", "other"]) ? "other_income" : "revenue", 0.4] : k === "expense" ? ["other_opex", 0.4] : [null, 0];
}
const KEYS = Object.keys(D.lines), PER = ["purchases", "purchase_returns", "opening_inventory"];
function totals(v) {
  const g = k => v[k] || 0, G = {}; for (const k of KEYS) G[D.lines[k][1]] = (G[D.lines[k][1]] || 0) + g(k);
  const o = { total_ca: G.ca, total_nca: G.nca, total_assets: G.ca + G.nca, total_cl: G.cl, total_ncl: G.ncl, total_liab: G.cl + G.ncl, total_equity: G.eq };
  o.total_le = o.total_liab + o.total_equity; o.debt = g("short_debt") + g("long_debt"); o.net_debt = o.debt - g("cash") - g("st_investments"); o.nwc = o.total_ca - o.total_cl;
  o.revenue_net = g("revenue") - g("sales_returns"); o.gross_profit = o.revenue_net - g("cogs"); o.opex = g("selling_exp") + g("admin_exp") + g("depreciation") + g("other_opex");
  o.operating_profit = o.gross_profit - o.opex; o.ebitda = o.operating_profit + g("depreciation"); o.ebit = o.operating_profit + g("other_income"); o.ebt = o.ebit + g("interest_income") - g("interest_expense");
  o.net_income = o.ebt - g("tax"); o.balance_diff = o.total_assets - o.total_le; return o;
}
function findCol(cols, words, ex = []) { for (const w of words) for (const c of cols) { if (ex.includes(c)) continue; const n = norm(c); if (n === w || (w.length > 2 && (n.startsWith(w + " ") || n.endsWith(" " + w) || (" " + n + " ").includes(" " + w + " ")))) return c; } return null; }
const toks = c => { const a = norm(c).split(" "); return new Set([...a, ...a.filter(w => w.startsWith("ال") && w.length > 3).map(w => w.slice(2))]); };
const side = (c, ws) => { const s = toks(c); return ws.some(w => s.has(w)); };
const isTB = tb => { const C = D.cols, d = tb.cols.some(c => side(c, C.debit)) && tb.cols.some(c => side(c, C.credit)); return d || (!!findCol(tb.cols, C.bal) && !!(findCol(tb.cols, C.period) || findCol(tb.cols, [...C.code, ...C.type]))); };
const pKey = p => { const y = yearIn(p), n = norm(p); return [y || 0, y ? 0 : /سابق|previous|prior|precedent|last/.test(n) ? 0 : 1, String(p)]; };
const pCmp = (a, b) => { const x = pKey(a), y = pKey(b); return x[0] - y[0] || x[1] - y[1] || (x[2] < y[2] ? -1 : x[2] > y[2] ? 1 : 0); };
function periodic(v, notes, p) {
  if (v.purchases || v.opening_inventory) { const ex = v.cogs || 0; v.cogs = ex + (v.opening_inventory || 0) + (v.purchases || 0) - (v.purchase_returns || 0) - (v.inventory || 0);
    notes.push(t(`${p}: تكلفة المبيعات بالجرد الدوري = أول المدة + المشتريات − المردودات − آخر المدة = ${fN(v.cogs)}`, `${p}: cost of sales by periodic inventory = opening + purchases − returns − closing = ${fN(v.cogs)}`, `${p} : coût des ventes par inventaire intermittent = stock initial + achats − retours − stock final = ${fN(v.cogs)}`)); }
  PER.forEach(k => delete v[k]);
}
const unNote = (n, names, p) => t(`${p ? p + ": " : ""}${n} حساب لم يُتعرَّف عليه — راجع جدول الربط: ${names}`, `${p ? p + ": " : ""}${n} account(s) not recognised — check the mapping table: ${names}`, `${p ? p + " : " : ""}${n} compte(s) non reconnu(s) — voir la table de correspondance : ${names}`);
function fromTB(parts, mapping) {
  const C = D.cols, periods = Object.keys(parts).sort(pCmp), maps = [], values = {}, notes = [];
  for (const p of periods) {
    const tb = parts[p], cols = tb.cols, ix = c => cols.indexOf(c), nameC = findCol(cols, C.name) || cols.find((c, j) => tb.rows.some(r => typeof r[j] === "string" && isNaN(num(r[j])))) || cols[0];
    const codeC = findCol(cols, C.code, [nameC]), typeC = findCol(cols, C.type, [nameC, codeC]), pick = cs => { if (!cs.length) return null; const cl = cs.find(c => C.closing.some(w => norm(c).includes(w))); if (cl) return cl; const r = cs.filter(c => !C.opening.some(w => norm(c).includes(w))); return (r.length ? r : cs).slice(-1)[0]; };
    const dc = pick(cols.filter(c => side(c, C.debit))), cc = pick(cols.filter(c => side(c, C.credit))), bc = dc && cc ? null : findCol(cols, C.bal, [nameC, codeC, typeC]);
    if (!(dc && cc) && !bc) throw new UserError(t("ميزان المراجعة يحتاج عمودي مدين ودائن أو عمود رصيد", "A trial balance needs debit and credit columns, or a balance column", "Une balance a besoin de colonnes débit et crédit, ou d’une colonne solde"));
    const v = {}, un = [];
    for (const r of tb.rows) {
      const nm = r[ix(nameC)]; if (nm == null) continue; const name = String(nm).trim(); let d, c;
      if (dc && cc) { d = num(r[ix(dc)]) || 0; c = num(r[ix(cc)]) || 0; } else { const b = num(r[ix(bc)]); if (isNaN(b)) continue; d = b >= 0 ? b : 0; c = b < 0 ? -b : 0; }
      if (!d && !c) continue;
      if (isTotal(name)) { maps.push({ source: name, line: null, conf: 0, total: true }); continue; }
      let [line, , conf] = mapping[name] ? [mapping[name], "", 1] : matchLine(name);
      if (!line) [line, conf] = typeFallback(typeC ? r[ix(typeC)] : "", name, codeC && r[ix(codeC)] != null ? r[ix(codeC)] : "");
      maps.push({ source: name, line, conf, total: false });
      if (!line) { un.push(name); continue; }
      const a = (D.lines[line] ? D.lines[line][2] : "d") === "d" ? d - c : c - d; v[line] = (v[line] || 0) + a;
    }
    periodic(v, notes, p); if (un.length) notes.push(unNote(un.length, un.slice(0, 8).join(t("، ", ", ", ", ")), p));
    if (!v.current_profit) v.current_profit = totals(v).net_income;
    values[p] = v;
  }
  return { periods, values, mapping: maps, source: "tb", given: {}, notes };
}
function fromStatements(tbs, mapping) {
  let periods = null; const rowsAll = [];
  for (const tb of tbs) {
    const C = D.cols; let nc = findCol(tb.cols, C.name), nj = nc ? tb.cols.indexOf(nc) : -1;
    if (nj < 0) { let b = -1; tb.cols.forEach((c, j) => { const k = tb.rows.filter(r => typeof r[j] === "string" && isNaN(num(r[j]))).length; if (k > b) { b = k; nj = j; } }); }
    const numC = tb.cols.map((c, j) => j).filter(j => j !== nj && tb.rows.filter(r => !isNaN(num(r[j]))).length / tb.rows.length > 0.3 && !findCol([tb.cols[j]], [...C.code, ...C.notes]) && !/%|٪/.test(tb.cols[j]));
    const yr = numC.filter(j => isYearCell(tb.raw[j])), use = yr.length ? yr : numC; if (!use.length) continue;
    const ps = use.map(j => { const h = tb.raw[j], y = yearIn(h); return y && String(tb.cols[j]).length <= 22 && /^\D*\d{4}\D*$|31[/\-.]12|12[/\-.]31/.test(digits(tb.cols[j])) ? String(y) : tb.cols[j]; });
    if (!periods) periods = [...ps]; else ps.forEach(p => { if (!periods.includes(p)) periods.push(p); });
    if (tbs.length > 1 && tb.sheet) rowsAll.push({ name: tb.sheet, amts: {}, any: false });
    for (const r of tb.rows) { const amts = {}; let any = false; use.forEach((j, k) => { const x = num(r[j]); if (!isNaN(x)) { amts[ps[k]] = x; any = true; } }); rowsAll.push({ name: r[nj] == null ? "" : String(r[nj]).trim(), amts, any }); }
  }
  if (!periods) throw new UserError(t("لم أجد أعمدة أرقام للفترات", "No numeric period columns found", "Aucune colonne numérique de période trouvée"));
  let sec = null, sub = null; const maps = [], values = {}, given = {}, notes = [], un = []; periods.forEach(p => { values[p] = {}; given[p] = {}; });
  for (const { name, amts, any } of rowsAll) {
    if (!any) { const s = matchSection(name); if (s === "is" || s === "bs") { sec = s; sub = null; } else if (s) { sec = "bs"; sub = s; } continue; }
    if (!name) continue;
    let tk = matchTotal(name); if (tk === "net_income" && sub === "eq") tk = null;
    if (tk || isTotal(name)) { if (tk) for (const p in amts) if (!(tk in given[p])) given[p][tk] = amts[p]; maps.push({ source: name, line: null, conf: 0, total: true }); continue; }
    let line, conf; const n = norm(name);
    if (mapping[name]) { line = mapping[name]; conf = 1; }
    else {
      [line, , conf] = matchLine(name);
      if (sub === "eq" && (!line || line === "other_income" || ["صافي", "ارباح العام", "ربح العام", "net", "profit", "resultat"].some(w => n.startsWith(w)))) if (["ربح", "ارباح", "خساره", "profit", "income", "loss", "resultat"].some(w => n.includes(w)) && !["retained_earnings", "reserves", "paid_capital"].includes(line)) { line = "current_profit"; conf = 0.9; }
      if (line && D.lines[line] && D.lines[line][0] === "is" && sec === "bs" && sub) { line = { assets: "other_ca", liab: "other_cl", eq: "reserves" }[sub]; conf = 0.4; }
      if (!line && sub) { line = { assets: "other_ca", liab: "other_cl", eq: "reserves" }[sub]; conf = 0.3; }
    }
    maps.push({ source: name, line: line || null, conf, total: false });
    if (!line) { un.push(name); continue; }
    for (const p in amts) { let a = amts[p]; const L = D.lines[line];
      if (PER.includes(line) || (L[0] === "is" && L[2] === "d")) a = Math.abs(a); else if (line === "revenue" && a < 0) a = -a;
      else if ((line === "ppe_net" || line === "receivables") && ["مجمع", "مخصص", "accumulated", "allowance", "provision", "cumules"].some(w => n.includes(w))) a = -Math.abs(a);
      values[p][line] = (values[p][line] || 0) + a; }
  }
  for (const p of periods) { const v = values[p]; periodic(v, notes, p); if (!v.revenue && given[p].revenue_net) v.revenue = Math.abs(given[p].revenue_net) + (v.sales_returns || 0);
    const T = totals(v); if (!v.current_profit && T.net_income && Math.abs(T.balance_diff - T.net_income) < Math.max(1, Math.abs(T.total_assets) * 1e-6)) { v.current_profit = T.net_income;
      notes.push(t(`${p}: صافي ربح العام أُضيف إلى حقوق الملكية لأن الميزانية لم تذكره منفصلًا`, `${p}: profit for the year added to equity (not shown separately in the balance sheet)`, `${p} : résultat de l’exercice ajouté aux capitaux propres (absent du bilan)`)); } }
  if (un.length) notes.push(unNote(un.length, un.slice(0, 8).join(t("، ", ", ", ", "))));
  return { periods: periods.sort(pCmp), values, mapping: maps, source: "statements", given, notes };
}
function loadFin(sheets, mapping) {
  const C = D.cols, words = [...C.name, ...C.debit, ...C.credit, ...C.bal, ...C.period, ...C.code, ...C.type]; let tbs = sheets.map(s => table(s, words)).filter(x => x && x.rows.length);
  const score = tb => { let k = 0; tb.rows.slice(0, 400).forEach(r => { const s = r.find(c => typeof c === "string" && isNaN(num(c))); if (s && r.some(c => !isNaN(num(c))) && (matchLine(s)[0] || isTotal(s))) k++; }); return k; };
  tbs = tbs.map(tb => ({ tb, k: score(tb) })).filter(x => x.k >= 2 || tbs.length === 1).map(x => x.tb);
  if (!tbs.length) throw new UserError(t("لم أتعرّف على حسابات في الملف. تأكد من وجود عمود لاسم الحساب وعمود للأرصدة.", "No accounts were recognised in the file. It needs an account-name column and an amounts column.", "Aucun compte reconnu dans le fichier. Il faut une colonne d’intitulés et une colonne de montants."));
  const TB = tbs.filter(isTB);
  if (TB.length) {
    const parts = {};
    for (const tb of TB) { const pc = findCol(tb.cols, C.period);
      if (pc) { const j = tb.cols.indexOf(pc); tb.rows.forEach(r => { if (r[j] == null) return; const k = r[j] instanceof Date ? String(r[j].getUTCFullYear()) : String(r[j]).trim(); (parts[k] = parts[k] || { cols: tb.cols.filter(c => c !== pc), rows: [] }).rows.push(r.filter((_, q) => q !== j)); }); }
      else if (TB.length > 1 && tb.sheet) parts[tb.sheet] = tb; else { parts[t("الفترة", "Period", "Période")] = tb; break; } }
    return fromTB(parts, mapping);
  }
  return fromStatements(tbs, mapping);
}
/* ---------- sectors: medians of companies listed on the Egyptian Exchange, last 12 months, gathered in 2026 ----------
   [gross, net, operating margins %, days of stock (null: no Egyptian figure found), credit habit, companies]
   net is capped at operating profit after tax, so investment income does not raise the bar. Egyptian averages of collection and
   payment days are not published by activity, so those are judged by plain credit terms, never by foreign averages. */
const EG_N = 25, SEC = {
  general: [["كل الأنشطة (متوسط عام)", "All activities (overall average)", "Toutes activités (moyenne générale)"], 33.0, 8.4, 15.1, null, "n", [[], []]],
  retail: [["تجارة تجزئة عامة", "General retail", "Commerce de détail général"], 33.0, 7.6, 9.8, 51, "c", [["راية القابضة", "مصر للأسواق الحرة", "جورميه"], ["Raya Holding", "Egypt Free Shops", "Gourmet"]]],
  grocery: [["سوبر ماركت وبقالة", "Supermarket and grocery", "Supermarché et épicerie"], 33.0, 7.5, 9.7, 42, "c", [["جورميه"], ["Gourmet"]]],
  special: [["متجر متخصص (ملابس، أدوات، إلكترونيات)", "Specialised shop (clothes, tools, electronics)", "Magasin spécialisé (vêtements, outillage, électronique)"], 27.6, 13.7, 19.5, 83, "c", [["راية القابضة", "مصر للأسواق الحرة"], ["Raya Holding", "Egypt Free Shops"]]],
  wholesale: [["تجارة جملة وتوزيع", "Wholesale and distribution", "Commerce de gros et distribution"], 15.3, 2.7, 7.5, 51, "n", [["ابن سينا فارما", "جي بي كورب", "راية القابضة"], ["Ibnsina Pharma", "GB Corp", "Raya Holding"]]],
  foodwhole: [["جملة مواد غذائية", "Food wholesale", "Gros alimentaire"], 7.9, 1.4, 3.9, 46, "n", [["ابن سينا فارما"], ["Ibnsina Pharma"]]],
  restaurant: [["مطاعم ومقاهٍ", "Restaurants and cafés", "Restaurants et cafés"], 33.0, 8.4, 15.1, null, "c", [[], []]],
  foodmfg: [["تصنيع أغذية", "Food manufacturing", "Industrie alimentaire"], 22.8, 10.3, 13.3, 56, "n", [["إيديتا", "عبور لاند", "جهينة", "القاهرة للدواجن"], ["Edita", "Obour Land", "Juhayna", "Cairo Poultry"]]],
  farming: [["زراعة وإنتاج زراعي", "Farming and agriculture", "Agriculture"], 15.4, 8.8, 11.3, null, "n", [["القاهرة للدواجن"], ["Cairo Poultry"]]],
  apparel: [["ملابس ومنسوجات (تصنيع)", "Apparel and textiles (making)", "Habillement et textile (fabrication)"], 18.3, 8.9, 11.5, null, "n", [["النساجون الشرقيون", "دايس", "العربية لحليج الأقطان"], ["Oriental Weavers", "Dice", "Arab Cotton Ginning"]]],
  construct: [["مقاولات وهندسة", "Contracting and engineering", "Construction et ingénierie"], 12.0, 4.8, 7.3, null, "l", [["أوراسكوم كونستراكشون", "السويدي إليكتريك"], ["Orascom Construction", "Elsewedy Electric"]]],
  buildmat: [["صناعة مواد البناء (أسمنت)", "Building materials (cement making)", "Matériaux de construction (ciment)"], 46.6, 32.2, 41.6, null, "n", [["العربية للأسمنت", "مصر بني سويف للأسمنت"], ["Arabian Cement", "Misr Beni Suef Cement"]]],
  machinery: [["صناعات هندسية وكهربائية", "Engineering and electrical industries", "Industries mécaniques et électriques"], 15.0, 5.8, 9.3, null, "l", [["السويدي إليكتريك"], ["Elsewedy Electric"]]],
  health: [["مستشفيات ورعاية صحية", "Hospitals and health care", "Hôpitaux et santé"], 37.0, 7.9, 16.4, null, "l", [["مستشفيات كليوباترا"], ["Cleopatra Hospitals"]]],
  pharma: [["صناعة الأدوية", "Pharmaceutical manufacturing", "Industrie pharmaceutique"], 41.6, 6.7, 18.4, null, "n", [["راميدا", "مينا فارم"], ["Rameda", "Minapharm"]]],
  services: [["خدمات للشركات والأفراد", "Business and consumer services", "Services aux entreprises et particuliers"], 42.7, 8.0, null, null, "l", [["راية لخدمات مراكز الاتصالات"], ["Raya Customer Experience"]]],
  software: [["برمجيات ومدفوعات رقمية", "Software and digital payments", "Logiciels et paiements numériques"], 60.2, 29.1, 37.6, null, "n", [["فوري", "إي فاينانس"], ["Fawry", "e-finance"]]],
  education: [["تعليم وتدريب", "Education and training", "Éducation et formation"], 69.2, 26.1, 45.6, null, "c", [["تعليم"], ["Taaleem"]]],
  transport: [["نقل بري", "Road transport", "Transport routier"], 35.9, 15.9, 20.5, null, "n", [["إيجيترانس 2024"], ["Egytrans 2024"]]],
};
const TERMS = { c: [15, 45, 45, 90], n: [60, 120, 90, 150], l: [90, 180, 120, 210] }; // collection days safe/acceptable, cash cycle safe/acceptable: cash trade, normal credit, long credit
function sector(k) { const s = SEC[k] || SEC.general, q = TERMS[s[5]], p = x => x == null ? NaN : x / 100, who = s[6][LG === 0 ? 0 : 1], sep = t("، ", ", ", ", ");
  return { key: SEC[k] ? k : "general", name: s[0][LG], gross_margin: p(s[1]), net_margin: p(s[2]), operating_margin: p(s[3]), stock: s[4], cash: s[5] === "c", terms: q, own: who.length > 0, count: who.length || EG_N,
    dioT: s[4] == null ? [90, 180] : [Math.round(s[4] * 1.2), Math.round(s[4] * 1.9)],
    who: who.length ? t(`مرجع المقارنة: ${who.join(sep)}`, `Compared with: ${who.join(sep)}`, `Référence : ${who.join(sep)}`) : k !== "general" && SEC[k] ? t("لم نجد شركة مصرية مدرجة في هذا النشاط بأرقام منشورة، فالمقارنة بالمتوسط العام للشركات المصرية.", "No listed Egyptian company with published figures was found in this business, so the overall Egyptian average is used.", "Aucune société égyptienne cotée trouvée dans cette activité : moyenne égyptienne générale utilisée.") : t(`مرجع المقارنة: ${EG_N} شركة مصرية مدرجة`, `Compared with ${EG_N} listed Egyptian companies`, `Référence : ${EG_N} sociétés égyptiennes cotées`) }; }
const sectors = lang => { LG = { ar: 0, en: 1, fr: 2 }[lang] || 0; return Object.keys(SEC).map(k => ({ key: k, name: SEC[k][0][LG] })); };
/* ---------- ratios ---------- */
const RK = Object.keys(D.names);
D.names.cash_days = ["أيام التشغيل التي تغطيها النقدية", "Days of costs covered by cash", "Jours de charges couverts par la trésorerie"]; D.units.cash_days = "d"; D.groups.cash_days = "liq";
D.formulas.cash_days = ["(النقدية + الاستثمارات قصيرة الأجل) ÷ متوسط المصروفات النقدية اليومية", "(Cash + short-term investments) ÷ average daily cash costs", "(Trésorerie + placements CT) ÷ charges décaissées par jour"];
RK.splice(3, 0, "cash_days");
const GN = { liq: ["السيولة", "Liquidity", "Liquidité"], prof: ["الربحية", "Profitability", "Rentabilité"], lev: ["المديونية والملاءة", "Debt and solvency", "Endettement et solvabilité"], eff: ["كفاءة التشغيل", "Operating efficiency", "Efficacité opérationnelle"], growth: ["النمو الحقيقي", "Real growth", "Croissance réelle"] };
const DOWN = new Set(["debt_to_equity", "debt_ratio", "net_debt_to_ebitda", "dso", "dio", "ccc"]);
function ratios(fd) {
  const R = {}; RK.forEach(k => { R[k] = []; });
  fd.periods.forEach((p, i) => {
    const v = k => fd.values[p][k] || 0, T = totals(fd.values[p]), q = i ? fd.periods[i - 1] : null, Q = q ? totals(fd.values[q]) : null;
    const bal = k => { const c = k in T ? T[k] : v(k); return Q ? (c + (k in Q ? Q[k] : fd.values[q][k] || 0)) / 2 : c; }, rev = T.revenue_net, cogs = v("cogs"), eq = bal("total_equity"), liquid = v("cash") + v("st_investments"), costs = cogs + v("selling_exp") + v("admin_exp") + v("other_opex") + v("interest_expense") + v("tax");
    const s = (k, x) => R[k].push(x);
    s("current_ratio", div(T.total_ca, T.total_cl)); s("quick_ratio", div(T.total_ca - v("inventory"), T.total_cl)); s("cash_ratio", div(liquid, T.total_cl)); s("cash_days", T.total_assets && costs > 0 ? liquid / costs * 365 : NaN); s("nwc", T.total_assets ? T.nwc : NaN);
    s("gross_margin", div(T.gross_profit, rev)); s("operating_margin", div(T.operating_profit, rev)); s("ebitda_margin", div(T.ebitda, rev)); s("net_margin", div(T.net_income, rev)); s("roa", div(T.net_income, bal("total_assets"))); s("roe", eq > 0 ? T.net_income / eq : NaN); s("roce", T.total_assets > T.total_cl ? T.ebit / (T.total_assets - T.total_cl) : NaN);
    s("debt_to_equity", T.total_equity > 0 ? T.debt / T.total_equity : NaN); s("debt_ratio", div(T.total_liab, T.total_assets)); s("interest_coverage", v("interest_expense") > 0 ? T.ebit / v("interest_expense") : T.ebit > 0 ? Infinity : NaN); s("net_debt_to_ebitda", T.ebitda > 0 && T.total_assets ? T.net_debt / T.ebitda : NaN);
    s("asset_turnover", div(rev, bal("total_assets"))); const a = div(bal("receivables"), rev) * 365, b = div(bal("inventory"), cogs) * 365, c = div(bal("payables"), cogs) * 365; s("dso", a); s("dio", b); s("dpo", c); s("ccc", a + b - c);
    s("revenue_growth", Q ? div(rev - Q.revenue_net, Math.abs(Q.revenue_net)) : NaN); s("net_income_growth", Q ? div(T.net_income - Q.net_income, Math.abs(Q.net_income)) : NaN);
  });
  return R;
}
/* a value on a 0–100 scale: 65 and above is good, 40 to 65 fair, below 40 weak */
const scale = (v, okP, good) => { const s = (v - okP) / (good - okP); return clamp(s >= 1 ? 65 + 35 * Math.min(1, (s - 1) / 1.5) : s >= 0 ? 40 + 25 * s : 40 + 40 * s); };
const verdict = s0 => { const s = Math.round(s0); return !ok(s0) ? "na" : s >= 65 ? "good" : s >= 40 ? "ok" : "weak"; };
function judge(k, i, R, fd, S, opt) {
  const v = R[k][i], prev = i ? R[k][i - 1] : NaN, T = totals(fd.values[fd.periods[i]]), low = S.cash, sec = S.key !== "general";
  if (v === Infinity) return { s: 100, ref: t("لا توجد فوائد مدينة", "no interest cost", "aucune charge d’intérêts"), why: t("لا توجد مصروفات تمويلية يلزم تغطيتها.", "There is no finance cost to cover.", "Aucune charge financière à couvrir.") };
  if (!ok(v)) return { s: NaN, ref: "", why: "" };
  const u = fU[D.units[k]], vs = x => t(`${sec && S.count === 1 ? "شركة مصرية مدرجة في النشاط" : "القيمة الوسطى للشركات المصرية" + (sec && S.own ? " في النشاط" : "")} ${u(x)}`, `Egyptian ${sec && S.own ? "sector" : "company"} median ${u(x)}`, `médiane égyptienne${sec && S.own ? " du secteur" : ""} ${u(x)}`);
  const rule = (g, o, up = true) => t(`الحد الآمن ${up ? "لا يقل عن" : "لا يزيد على"} ${u(g)}، وحد القبول ${u(o)}`, `safe ${up ? "≥" : "≤"} ${u(g)}, acceptable limit ${u(o)}`, `seuil sûr ${up ? "≥" : "≤"} ${u(g)}, limite acceptable ${u(o)}`);
  let s, ref, why = "";
  const up = (g, o, r) => { s = scale(v, o, g); ref = r || rule(g, o); }, down = (g, o, r) => { s = scale(-v, -o, -g); ref = r || rule(g, o, false); };
  switch (k) {
    case "current_ratio": low ? up(1.1, 0.8) : up(1.5, 1.0); if (low) why = t("نشاطك يبيع نقدًا ويدور مخزونه بسرعة، فالحد المطلوب أقل من الأنشطة الأخرى.", "Your business sells for cash and turns stock quickly, so it needs less cover than others.", "Votre activité vend au comptant et tourne vite : la couverture requise est moindre."); break;
    case "quick_ratio": low ? up(0.5, 0.25) : S.stock > 80 ? up(0.85, 0.5) : up(1.0, 0.7); break;
    case "cash_ratio": low ? up(0.25, 0.1) : up(0.4, 0.15); break;
    case "cash_days": up(45, 15); break;
    case "nwc": s = v >= 0 ? 75 : low && R.current_ratio[i] >= 0.8 ? 50 : 20; ref = t("يجب أن يكون موجبًا", "should be positive", "doit être positif"); if (v < 0) why = low ? t("سالب، وهو مألوف في التجارة النقدية ما دام البيع مستمرًا.", "Negative, which is common in cash retail while sales keep flowing.", "Négatif, courant dans le commerce au comptant.") : t("الالتزامات قصيرة الأجل تموّل أصولًا طويلة الأجل.", "Short-term liabilities are funding long-term assets.", "Des dettes à court terme financent des actifs à long terme."); break;
    case "gross_margin": up(S[k] * 0.95, S[k] * 0.6, vs(S[k])); break;
    case "ebitda_margin": return { s: NaN, ref: t("للاسترشاد: لا يوجد متوسط مصري منشور لمقارنته", "for information: no published Egyptian average", "à titre indicatif : pas de moyenne égyptienne publiée"), why: "" };
    case "operating_margin": if (!ok(S[k])) return { s: NaN, ref: t("لا يوجد متوسط مصري منشور لهذا النشاط", "no published Egyptian average for this business", "pas de moyenne égyptienne publiée pour cette activité"), why: "" }; up(S[k] * 0.9, S[k] * 0.4, vs(S[k])); break;
    case "net_margin": up(S[k] * 0.9, S[k] * 0.3, vs(S[k])); break;
    case "roa": up(0.08, 0.03); break;
    case "roe": case "roce": up(opt.safe, opt.safe * 0.5, t(`العائد الآمن البديل ${fP(opt.safe)}`, `safe alternative return ${fP(opt.safe)}`, `rendement sûr alternatif ${fP(opt.safe)}`)); why = v >= opt.safe ? t("أعلى من العائد الذي كان المال سيحققه دون مخاطرة.", "Above what the money would earn without risk.", "Au-dessus de ce que l’argent rapporterait sans risque.") : t("أقل من العائد الذي كان المال سيحققه دون مخاطرة، فالمخاطرة لا تُعوَّض.", "Below what the money would earn without risk: the risk is not being paid for.", "En dessous d’un placement sans risque : le risque n’est pas rémunéré."); break;
    case "debt_to_equity": down(0.5, 1.5); break;
    case "debt_ratio": down(0.5, 0.7); break;
    case "interest_coverage": up(5, 2); if (v < 1) { s = Math.min(s, 5); why = t("الربح التشغيلي لا يكفي لسداد الفوائد.", "Operating profit does not cover the interest.", "Le résultat d’exploitation ne couvre pas les intérêts."); } break;
    case "net_debt_to_ebitda": down(1.5, 3); if (v < 0) { s = 100; why = t("النقدية أكبر من القروض.", "Cash exceeds borrowings.", "La trésorerie dépasse les emprunts."); } break;
    case "dso": down(S.terms[0], S.terms[1]); why = S.cash ? t("نشاط يبيع نقدًا في الأساس، فالآجل فيه استثناء.", "Mostly a cash business, so credit should be the exception.", "Activité surtout au comptant : le crédit doit rester l’exception.") : ""; break;
    case "dio": down(S.dioT[0], S.dioT[1], S.stock != null ? vs(S.stock) : undefined); break;
    case "ccc": down(S.terms[2], S.terms[3]); break;
    case "dpo": { const r = v / 60, tight = R.current_ratio[i] < 1; s = r > 2 ? (tight ? 25 : 50) : r < 0.5 ? 50 : 75; ref = t(`المهلة التجارية المعتادة من ${fN(30)} إلى ${fD(120)}`, `usual trade terms ${fN(30)}–${fN(120)} days`, `délais usuels ${fN(30)}–${fN(120)} jours`); why = r > 2 ? (tight ? t("تأخر واضح عن المعتاد مع سيولة ضعيفة: ضغط على الموردين قد يوقف التوريد.", "Far later than usual while liquidity is weak: suppliers may stop deliveries.", "Bien plus tard que d’habitude avec une liquidité faible : risque de rupture d’approvisionnement.") : t("أطول من المعتاد: تأكد من أنه باتفاق مع الموردين لا تأخرًا.", "Longer than usual: make sure it is agreed with suppliers, not a delay.", "Plus long que d’habitude : vérifiez que c’est convenu avec les fournisseurs.")) : r < 0.5 ? t("تسدد أسرع من المعتاد: يمكن التفاوض على مهلة أطول.", "You pay faster than usual: longer terms can be negotiated.", "Vous payez plus vite que d’habitude : un délai plus long est négociable.") : t("قريب من المعتاد في النشاط.", "Close to what is usual in this business.", "Proche de l’usage du secteur."); return { s, ref, why }; }
    case "asset_turnover": { const c = div(v - prev, prev); if (!ok(c)) return { s: NaN, ref: t("يُحكم على الاتجاه، ويلزم عامان", "judged by trend; two years needed", "jugé sur la tendance ; deux ans requis"), why: "" }; return { s: c >= 0.03 ? 72 : c > -0.1 ? 52 : 25, ref: t("الحكم على الاتجاه بين العامين", "judged by the change between years", "jugé sur l’évolution annuelle"), why: "" }; }
    case "revenue_growth": case "net_income_growth": { const r = (1 + v) / (1 + opt.infl) - 1; s = scale(r, -0.03, 0.03); ref = t(`التضخم ${fP(opt.infl)}`, `inflation ${fP(opt.infl)}`, `inflation ${fP(opt.infl)}`); why = r >= 0.005 ? t(`نمو حقيقي بعد التضخم ${fP(r)}.`, `Real growth after inflation ${fP(r)}.`, `Croissance réelle après inflation ${fP(r)}.`) : t(`بعد التضخم هو تراجع حقيقي ${fP(-r)}.`, `After inflation this is a real decline of ${fP(-r)}.`, `Après inflation, recul réel de ${fP(-r)}.`);
      if (k === "net_income_growth" && T.net_income < 0) { s = Math.min(s, 20); why = t("النشاط ما زال يحقق خسارة.", "The business is still making a loss.", "L’activité reste en perte."); } return { s, ref, why }; }
  }
  // the trend moves the score a little: slipping can cost a grade, improving never earns one that the level itself has not reached
  if (ok(prev) && prev !== 0 && k !== "nwc") { const c = (v - prev) / Math.abs(prev), b = DOWN.has(k) ? -c : c; if (Math.abs(b) >= 0.05) { s = b > 0 ? Math.min(s + Math.min(b * 40, 6), s >= 65 ? 100 : s >= 40 ? 64 : 39) : clamp(s + Math.max(b * 40, -10)); if (b <= -0.1) why += (why ? " " : "") + t(`تراجع واضح عن العام السابق (${u(prev)}).`, `Clearly worse than the year before (${u(prev)}).`, `Nettement moins bon que l’an dernier (${u(prev)}).`); } }
  if (["gross_margin", "operating_margin", "ebitda_margin", "net_margin", "roa", "roe", "roce"].includes(k) && v < 0) { s = Math.min(s, 10); why = t("القيمة سالبة: النشاط يخسر في هذا المستوى.", "Negative: the business loses money at this level.", "Négatif : l’activité perd de l’argent à ce niveau."); }
  return { s, ref, why };
}
const TW = { current_ratio: 25, quick_ratio: 20, cash_ratio: 10, cash_days: 30, nwc: 15, gross_margin: 15, operating_margin: 30, net_margin: 20, roe: 20, roce: 15, debt_to_equity: 20, debt_ratio: 20, interest_coverage: 35, net_debt_to_ebitda: 25, dso: 30, dio: 25, dpo: 10, ccc: 25, asset_turnover: 10, revenue_growth: 55, net_income_growth: 45 };
const PW = { prof: 30, liq: 25, lev: 25, eff: 12, growth: 8 };
const wavg = a => { let s = 0, w = 0; a.forEach(([x, k]) => { if (ok(x) && k) { s += x * k; w += k; } }); return w ? s / w : NaN; };
const word = v => ({ good: t("قوي", "Strong", "Solide"), ok: t("مقبول", "Fair", "Correct"), weak: t("ضعيف", "Weak", "Faible"), na: "—" }[v]);
function breakeven(fd, p) {
  const v = k => fd.values[p][k] || 0, T = totals(fd.values[p]), sales = T.revenue_net, sh = { cogs: 1, selling_exp: 0.5, admin_exp: 0, depreciation: 0, other_opex: 0, interest_expense: 0 }; let a = 0, f = 0;
  for (const k in sh) { a += v(k) * sh[k]; f += v(k) * (1 - sh[k]); } f -= v("other_income") + v("interest_income"); const cm = sales - a, r = div(cm, sales), be = r > 0 ? f / r : NaN, pbt = cm - f;
  return { period: p, sales, variable_costs: a, fixed_costs: f, contribution_margin_ratio: r, breakeven_sales: be, breakeven_monthly: be / 12, margin_of_safety: div(sales - be, sales), profit_before_tax: pbt, operating_leverage: pbt > 0 ? cm / pbt : NaN };
}
function analyzeFin(sheets, mapping, opt) {
  const fd = loadFin(sheets, mapping), ps = fd.periods, n = ps.length - 1, last = ps[n], prev = n ? ps[n - 1] : null, S = sector(opt.sector), T = totals(fd.values[last]), Q = prev ? totals(fd.values[prev]) : null, R = ratios(fd), v = k => fd.values[last][k] || 0, w = k => (prev && fd.values[prev][k]) || 0;
  if (!ps.some(p => totals(fd.values[p]).revenue_net) && !ps.some(p => totals(fd.values[p]).total_assets)) throw new UserError(t("لم أجد مبيعات ولا أصولًا في الملف؛ راجع أسماء الحسابات.", "No sales and no assets were found in the file; check the account names.", "Ni ventes ni actifs trouvés ; vérifiez les intitulés."));
  const checks = []; ps.forEach(p => { const x = totals(fd.values[p]); if (x.total_assets || x.total_le) checks.push({ period: p, check: t("توازن الميزانية (الأصول = الالتزامات + حقوق الملكية)", "Balance sheet balances (assets = liabilities + equity)", "Équilibre du bilan (actif = passif + capitaux propres)"), ours: x.total_assets, given: x.total_le, diff: x.balance_diff, ok: Math.abs(x.balance_diff) <= Math.max(1, Math.abs(x.total_assets) * 0.001) });
    const TN = { total_ca: ["إجمالي الأصول المتداولة", "total current assets", "total actif courant"], total_nca: ["إجمالي الأصول غير المتداولة", "total non-current assets", "total actif non courant"], total_assets: ["إجمالي الأصول", "total assets", "total actif"], total_cl: ["إجمالي الالتزامات المتداولة", "total current liabilities", "total passif courant"], total_liab: ["إجمالي الالتزامات", "total liabilities", "total des dettes"], total_equity: ["إجمالي حقوق الملكية", "total equity", "capitaux propres"], total_le: ["إجمالي الالتزامات وحقوق الملكية", "total liabilities and equity", "total passif"], revenue_net: ["صافي المبيعات", "net sales", "ventes nettes"], gross_profit: ["مجمل الربح", "gross profit", "marge brute"], operating_profit: ["الربح التشغيلي", "operating profit", "résultat d’exploitation"], ebt: ["الربح قبل الضرائب", "profit before tax", "résultat avant impôt"], net_income: ["صافي الربح", "net profit", "résultat net"] };
    for (const [k, g] of Object.entries(fd.given[p] || {})) if (k in x) { const tol = Math.max(1, Math.abs(g) * 0.005); checks.push({ period: p, check: t("مطابقة ", "Matches the file’s ", "Concordance avec ") + (TN[k] ? TN[k][LG] : k), ours: x[k], given: g, diff: x[k] - g, ok: Math.abs(x[k] - g) <= tol || (Math.abs(x[k] + g) <= tol && ["net_income", "ebt", "operating_profit"].includes(k)) }); } });
  const J = {}; RK.forEach(k => { J[k] = judge(k, n, R, fd, S, opt); });
  const noBS = !T.total_assets, noIS = !T.revenue_net;
  // hard facts that no average may hide
  const flags = [], flag = (cap, sev, text) => flags.push({ cap, sev, text });
  if (!noBS && T.total_equity < 0) flag(25, 3, t("حقوق الملكية سالبة: الخسائر المتراكمة التهمت رأس المال بالكامل.", "Equity is negative: accumulated losses have consumed the whole capital.", "Capitaux propres négatifs : les pertes cumulées ont absorbé tout le capital."));
  if (!noIS && T.net_income < 0) { const two = Q && Q.net_income < 0; flag(two ? 35 : 45, 3, two ? t(`خسارة صافية لعامين متتاليين (${fN(T.net_income)} في ${last}).`, `Net loss two years running (${fN(T.net_income)} in ${last}).`, `Perte nette deux années de suite (${fN(T.net_income)} en ${last}).`) : t(`خسارة صافية ${fN(T.net_income)} في ${last}.`, `Net loss of ${fN(T.net_income)} in ${last}.`, `Perte nette de ${fN(T.net_income)} en ${last}.`)); }
  if (!noIS && T.ebitda < 0) flag(30, 3, t("النشاط الأساسي نفسه يستهلك نقدية قبل الفوائد والضرائب.", "The core business itself burns cash before interest and tax.", "L’activité elle-même consomme de la trésorerie avant intérêts et impôts."));
  if (v("interest_expense") > 0 && T.ebit < v("interest_expense")) flag(35, 3, t("الربح التشغيلي أقل من فوائد القروض.", "Operating profit is lower than the interest on loans.", "Le résultat d’exploitation est inférieur aux intérêts."));
  if (!noBS && ok(R.cash_days[n]) && R.cash_days[n] < 7 && R.current_ratio[n] < 1) flag(40, 3, t(`النقدية تكفي ${fD(R.cash_days[n])} فقط من المصروفات، والالتزامات القريبة أكبر من الأصول المتداولة.`, `Cash covers only ${fD(R.cash_days[n])} of costs and short-term liabilities exceed current assets.`, `La trésorerie ne couvre que ${fD(R.cash_days[n])} de charges et les dettes courantes dépassent l’actif courant.`));
  if (!noBS && T.total_ncl + T.total_equity < T.total_nca * 0.98) flag(100, 2, t(`أصول طويلة الأجل بقيمة ${fN(T.total_nca - T.total_ncl - T.total_equity)} ممولة بالتزامات قصيرة الأجل.`, `${fN(T.total_nca - T.total_ncl - T.total_equity)} of long-term assets is funded by short-term liabilities.`, `${fN(T.total_nca - T.total_ncl - T.total_equity)} d’actifs à long terme sont financés à court terme.`));
  if (Q) {
    const g = (a, b) => div(a - b, Math.abs(b)), rg = g(T.revenue_net, Q.revenue_net), ar = g(v("receivables"), w("receivables")), iv = g(v("inventory"), w("inventory")), cg = g(v("cogs"), w("cogs")), ox = g(T.opex, Q.opex), dm = R.gross_margin[n] - R.gross_margin[n - 1];
    if (ar > rg + 0.15) flag(100, 2, t(`أرصدة العملاء زادت ${fP(ar)} بينما تغيرت المبيعات ${fP(rg)}: جزء من المبيعات لم يتحول إلى نقدية.`, `Receivables grew ${fP(ar)} while sales moved ${fP(rg)}: part of the sales has not turned into cash.`, `Les créances ont évolué de ${fP(ar)} contre ${fP(rg)} pour les ventes : une partie n’est pas encaissée.`));
    if (iv > cg + 0.15) flag(100, 2, t(`المخزون زاد ${fP(iv)} بينما تغيرت تكلفة المبيعات ${fP(cg)}: احتمال تكدس أو بضاعة راكدة.`, `Inventory grew ${fP(iv)} while cost of sales moved ${fP(cg)}: possible overstock or slow items.`, `Le stock a évolué de ${fP(iv)} contre ${fP(cg)} pour le coût des ventes : surstock possible.`));
    if (dm < -0.02) flag(100, 2, t(`هامش مجمل الربح انخفض من ${fP(R.gross_margin[n - 1])} إلى ${fP(R.gross_margin[n])}: التكلفة ترتفع أسرع من أسعار البيع.`, `Gross margin fell from ${fP(R.gross_margin[n - 1])} to ${fP(R.gross_margin[n])}: costs are rising faster than prices.`, `La marge brute est passée de ${fP(R.gross_margin[n - 1])} à ${fP(R.gross_margin[n])} : les coûts montent plus vite que les prix.`));
    if (ox > rg + 0.05 && ox > 0) flag(100, 1, t(`المصروفات التشغيلية زادت ${fP(ox)} بينما تغيرت المبيعات ${fP(rg)}.`, `Operating expenses grew ${fP(ox)}, faster than sales at ${fP(rg)}.`, `Les charges d’exploitation ont augmenté de ${fP(ox)}, plus vite que les ventes (${fP(rg)}).`));
  }
  const be = breakeven(fd, last);
  if (!noIS && ok(be.margin_of_safety) && be.margin_of_safety >= 0 && be.margin_of_safety < 0.1) flag(100, 2, t(`هامش الأمان ${fP(be.margin_of_safety)} فقط: انخفاض المبيعات بهذه النسبة يمحو الربح.`, `Safety margin is only ${fP(be.margin_of_safety)}: a fall in sales of that size wipes out the profit.`, `Marge de sécurité de ${fP(be.margin_of_safety)} seulement : une telle baisse des ventes efface le bénéfice.`));
  const pillars = Object.keys(PW).map(g => { const s = wavg(RK.filter(k => D.groups[k] === g).map(k => [J[k].s, TW[k] || 0])); return { key: g, name: GN[g][LG], score: ok(s) ? Math.round(s) : null, verdict: verdict(s) }; });
  let score = wavg(pillars.map(p => [p.score, PW[p.key]])); const cap = Math.min(100, ...flags.map(f => f.cap)), capped = score > cap; score = Math.min(score, cap); let limit = "";
  const low = pillars.filter(p => p.score != null && p.score < 50).sort((a, b) => a.score - b.score)[0]; // strong means no weak side
  if (low && score >= 65) { score = 64; limit = t(`المتوسط يبلغ حد «قوي»، لكن الحكم لا يُمنح ما دام أحد الجوانب ضعيفًا أو قريبًا من ذلك: ${low.name} (${low.score}).`, `The average reaches “strong”, but that verdict is withheld while one side is weak or close to it: ${low.name} (${low.score}).`, `La moyenne atteint « solide », mais cet avis est refusé tant qu’un volet reste faible : ${low.name} (${low.score}).`); }
  // how far the verdict can be trusted
  const acc = fd.mapping.filter(m => !m.total), sure = acc.length ? acc.filter(m => m.line && m.conf >= 0.7).length / acc.length : 0; let conf = 100; const cw = [];
  if (checks.some(c => !c.ok)) { conf -= 35; cw.push(t("أرقام الملف لا تتطابق مع مجاميعه", "the file’s figures do not agree with its totals", "les montants ne concordent pas avec les totaux")); }
  if (sure < 0.9) { conf -= sure < 0.7 ? 35 : 15; cw.push(t(`${fP(1 - sure, 0)} من الحسابات ربطها يحتاج مراجعة`, `${fP(1 - sure, 0)} of the accounts need a mapping check`, `${fP(1 - sure, 0)} des comptes sont à vérifier`)); }
  if (ps.length < 2) { conf -= 20; cw.push(t("فترة واحدة فقط، فلا اتجاه ولا متوسطات", "only one period, so no trend or averages", "une seule période : ni tendance ni moyennes")); }
  if (noBS || noIS) { conf -= 30; cw.push(noBS ? t("لا توجد ميزانية في الملف", "the file has no balance sheet", "pas de bilan dans le fichier") : t("لا توجد قائمة دخل في الملف", "the file has no income statement", "pas de compte de résultat")); }
  if (S.key !== "general" && S.count === 1) { conf -= 5; cw.push(t("المرجع المصري في نشاطك شركة واحدة", "the Egyptian reference for this business is one company", "la référence égyptienne repose sur une seule société")); }
  if (S.key === "general") { conf -= 10; cw.push(t("لم تختر نشاطك، فالمقارنة بمتوسط عام", "no line of business chosen, so the comparison uses an overall average", "activité non choisie : comparaison à une moyenne générale")); }
  // actions, each with the money it is worth
  const acts = [], act = (amt, text) => acts.push({ amount: amt, text });
  if (!noIS && !noBS) {
    const day = T.revenue_net / 365, cday = v("cogs") / 365, tD = S.terms[0], tI = S.dioT[0], clo = v("receivables") / day, cli = v("inventory") / cday;
    if (ok(clo) && clo > tD) { const a = (clo - tD) * day; act(a, t(`خفّض فترة التحصيل (على أرصدة آخر العام) من ${fD(clo)} إلى ${fD(tD)}: يحرر نحو ${fN(a)} نقدية. ابدأ بأقدم الأرصدة وبخصم للسداد المبكر.`, `Cut collection from ${fD(clo)} to ${fD(tD)}: frees about ${fN(a)} in cash. Start with the oldest balances and an early-payment discount.`, `Ramenez l’encaissement de ${fD(clo)} à ${fD(tD)} : libère environ ${fN(a)}. Commencez par les créances les plus anciennes.`)); }
    if (ok(cli) && cli > tI) { const a = (cli - tI) * cday; act(a, t(`خفّض بقاء المخزون (على رصيد آخر العام) من ${fD(cli)} إلى ${fD(tI)}: يحرر نحو ${fN(a)} نقدية. صفِّ الراكد وقلل كمية الطلب الواحد.`, `Cut stock from ${fD(cli)} to ${fD(tI)}: frees about ${fN(a)} in cash. Clear slow items and order less at a time.`, `Ramenez le stock de ${fD(cli)} à ${fD(tI)} : libère environ ${fN(a)}. Écoulez les invendus et commandez moins à la fois.`)); }
    const need = (low => (low ? 1.1 : 1.5))(S.cash) * T.total_cl - T.total_ca; if (need > 0) act(need, t(`السيولة تحتاج نحو ${fN(need)} إضافية للوصول إلى الحد الآمن: من ربح محتجز، أو تحويل قرض قصير الأجل إلى طويل، لا من مزيد من الدين القصير.`, `Liquidity needs about ${fN(need)} more to reach the safe level: from retained profit or turning short-term debt into long-term, not more short-term debt.`, `Il manque environ ${fN(need)} pour une liquidité sûre : bénéfices conservés ou dette courte rendue longue, pas plus de dette courte.`));
  }
  if (!noIS) {
    const gap = S.gross_margin * 0.95 - R.gross_margin[n]; if (gap > 0.005) { const step = Math.min(gap, 0.02), a = step * T.revenue_net; act(a, t(`رفع هامش مجمل الربح ${fP(step)} فقط (تسعير أو شراء أفضل) يضيف نحو ${fN(a)} إلى الربح سنويًا.`, `Lifting gross margin by just ${fP(step)} (pricing or better buying) adds about ${fN(a)} to profit a year.`, `Gagner ${fP(step)} de marge brute (prix ou achats) ajoute environ ${fN(a)} au résultat annuel.`)); }
    if (Q) { const x = div(T.opex, T.revenue_net) - div(Q.opex, Q.revenue_net); if (x > 0.005) { const a = x * T.revenue_net; act(a, t(`المصروفات التشغيلية أخذت نسبة أكبر من المبيعات عن العام السابق؛ العودة إلى نسبة ذلك العام توفر نحو ${fN(a)}.`, `Operating expenses took a larger share of sales than last year; returning to that share saves about ${fN(a)}.`, `Les charges pèsent plus que l’an dernier ; revenir à ce poids économise environ ${fN(a)}.`)); } }
    if (be.margin_of_safety < 0) act(-be.margin_of_safety * T.revenue_net, t(`المبيعات أقل من نقطة التعادل بنحو ${fN(be.breakeven_sales - be.sales)}: زِد المبيعات بهذا القدر أو خفّض المصروفات الثابتة.`, `Sales are about ${fN(be.breakeven_sales - be.sales)} below break-even: grow by that much or cut fixed costs.`, `Les ventes sont environ ${fN(be.breakeven_sales - be.sales)} sous le point mort : augmentez-les ou réduisez les charges fixes.`));
  }
  for (let i = acts.length - 1; i >= 0; i--) if (acts[i].amount < T.revenue_net * 0.003) acts.splice(i, 1); // not worth a line
  acts.sort((a, b) => b.amount - a.amount);
  const nm = k => D.names[k][LG], sent = k => { const j = J[k], x = R[k][n]; return `${nm(k)} ${x === Infinity ? "" : fU[D.units[k]](x)} — ${j.ref}${j.why ? ". " + j.why : ""}`; };
  const rank = RK.filter(k => TW[k] && ok(J[k].s) && R[k][n] !== undefined), str = rank.filter(k => J[k].s >= 65).sort((a, b) => J[b].s * TW[b] - J[a].s * TW[a]).slice(0, 4).map(sent), weak = rank.filter(k => J[k].s < 40).sort((a, b) => (40 - J[b].s) * TW[b] - (40 - J[a].s) * TW[a]).slice(0, 4).map(sent);
  let bridge = null;
  if (Q && T.revenue_net && Q.revenue_net) { const g0 = Q.gross_profit / Q.revenue_net, g1 = T.gross_profit / T.revenue_net, o = x => x.v("other_income") + x.v("interest_income") - x.v("interest_expense"); bridge = [
    { label: t("صافي ربح ", "Net profit ", "Résultat net ") + prev, value: Q.net_income, total: true }, { label: t("حجم المبيعات", "Sales volume", "Volume des ventes"), value: (T.revenue_net - Q.revenue_net) * g0 }, { label: t("هامش مجمل الربح", "Gross margin", "Marge brute"), value: (g1 - g0) * T.revenue_net }, { label: t("المصروفات التشغيلية", "Operating expenses", "Charges d’exploitation"), value: Q.opex - T.opex },
    { label: t("إيرادات أخرى وفوائد", "Other income and interest", "Autres produits et intérêts"), value: o({ v }) - o({ v: w }) }, { label: t("الضرائب", "Tax", "Impôt"), value: w("tax") - v("tax") }, { label: t("صافي ربح ", "Net profit ", "Résultat net ") + last, value: T.net_income, total: true }]; }
  const V = verdict(score), head = { good: t("الوضع المالي قوي", "Financial position is strong", "Situation financière solide"), ok: t("الوضع المالي مقبول ويحتاج متابعة", "Financial position is fair and needs watching", "Situation financière correcte, à surveiller"), weak: t("الوضع المالي ضعيف ويحتاج تدخلًا", "Financial position is weak and needs action", "Situation financière faible, à redresser") }[V] || "";
  const stm = {}; for (const st of ["is", "bs"]) stm[st] = KEYS.filter(k => D.lines[k][0] === st && ps.some(p => fd.values[p][k])).map(k => ({ key: k, label: D.lines[k][3 + LG], values: ps.map(p => fd.values[p][k] || 0) }));
  const TK = ["revenue_net", "gross_profit", "operating_profit", "ebitda", "ebt", "net_income", "total_ca", "total_assets", "total_cl", "total_liab", "total_equity", "debt", "nwc"], tot = {}; ps.forEach(p => { const x = totals(fd.values[p]); tot[p] = {}; TK.forEach(k => { tot[p][k] = x[k]; }); });
  return { periods: ps, source: fd.source, totals: tot, sector: S.key, reference: S.who, overall: { score: Math.round(score), verdict: V, head, capped, limit, confidence: conf >= 80 ? "high" : conf >= 55 ? "mid" : "low", confidence_why: cw }, pillars, flags: flags.sort((a, b) => b.sev - a.sev).map(f => ({ sev: f.sev, text: f.text })), strengths: str, weaknesses: weak, actions: acts.slice(0, 5), bridge,
    ratios: RK.map(k => { const a = R[k][n], b = n ? R[k][n - 1] : NaN; let tr = ""; if (ok(a) && ok(b)) { const d = a - b; tr = Math.abs(d) < 1e-9 || (b && Math.abs(d / b) < 0.02) ? "same" : k === "dpo" ? (d > 0 ? "longer" : "shorter") : (d > 0) !== DOWN.has(k) ? "up" : "down"; } return { key: k, group: GN[D.groups[k]][LG], name: nm(k), unit: D.units[k], formula: D.formulas[k][LG], verdict: verdict(J[k].s), score: ok(J[k].s) ? Math.round(J[k].s) : null, ref: J[k].ref, why: J[k].why, trend: tr, values: R[k].map(x => x === Infinity ? "inf" : ok(x) ? x : null) }; }),
    breakeven: be, checks, notes: fd.notes, statements: stm, mapping: fd.mapping.map(m => ({ ...m, label: m.line && D.lines[m.line] ? D.lines[m.line][3 + LG] : "" })), line_options: KEYS.map(k => ({ key: k, label: D.lines[k][3 + LG], statement: D.lines[k][0] })) };
}
/* ---------- sales ---------- */
const DAY = 86400000, utc = (y, m, d, h = 0, mi = 0, s = 0) => { if (y < 100) y += y < 70 ? 2000 : 1900; if (m < 1 || m > 12 || d < 1 || d > 31) return NaN; const x = Date.UTC(y, m - 1, d, h, mi, s); return new Date(x).getUTCDate() === d ? x : NaN; };
const TIME = "(?:[ T]+(\\d{1,2}):(\\d{2})(?::(\\d{2})(?:\\.\\d+)?)?\\s*(am|pm|ص|م)?)?", RI = new RegExp("^(\\d{4})[-/.](\\d{1,2})[-/.](\\d{1,2})" + TIME, "i"), RS = new RegExp("^(\\d{1,2})[-/.](\\d{1,2})[-/.](\\d{2,4})" + TIME, "i");
const hour = (h, ap) => { h = +h || 0; if (!ap) return h; const pm = /pm|م/i.test(ap); return pm ? (h < 12 ? h + 12 : h) : h === 12 ? 0 : h; };
function parseDate(v, mdy) {
  if (v == null) return NaN; if (v instanceof Date) return v.getTime(); if (typeof v === "number") return v >= 20000 && v <= 80000 ? serial(v).getTime() : NaN;
  const s = digits(v.trim()); let m = RI.exec(s); if (m) return utc(+m[1], +m[2], +m[3], hour(m[4], m[7]), +m[5] || 0, +m[6] || 0);
  m = RS.exec(s); if (m) { const a = +m[1], b = +m[2], h = hour(m[4], m[7]), x = mdy ? utc(+m[3], a, b, h, +m[5] || 0, +m[6] || 0) : utc(+m[3], b, a, h, +m[5] || 0, +m[6] || 0); return isNaN(x) ? (mdy ? utc(+m[3], b, a, h, +m[5] || 0) : utc(+m[3], a, b, h, +m[5] || 0)) : x; }
  if (/^\d{5}(\.\d+)?$/.test(s)) return parseDate(+s); if (/[a-z]{3}/i.test(s) && /\d/.test(s)) { const x = new Date(s.replace(/(\d)(st|nd|rd|th)/gi, "$1")); return isNaN(x) ? NaN : Date.UTC(x.getFullYear(), x.getMonth(), x.getDate(), x.getHours(), x.getMinutes()); } return NaN;
}
function colType(rows, j) { let n = 0, d = 0, k = 0, x = 0; for (let i = 0; i < rows.length && k < 1500; i++) { const v = rows[i][j]; if (v == null) continue; k++; if (v instanceof Date) d++; else if (!isNaN(num(v))) n++; else if (/\d/.test(v) && !isNaN(parseDate(v))) x++; } return !k ? "empty" : d / k > 0.5 ? "date" : n / k > 0.85 ? "number" : (d + x) / k > 0.85 ? "date" : "text"; }
function detectRoles(tb) {
  const ty = tb.cols.map((_, j) => colType(tb.rows, j)), roles = {}, used = new Set(), N = tb.cols.map(norm);
  for (const [role, words] of Object.entries(D.roles)) { let b = -1, s = 0; N.forEach((n, j) => { if (used.has(j)) return; for (const w of words) { let c = n === w ? 3 : n.startsWith(w) || n.endsWith(w) ? 2 : w.length > 3 && n.includes(w) ? 1 : 0; if (["qty", "price", "amount", "cost"].includes(role) && ty[j] !== "number") c = 0; if (role === "date" && ty[j] !== "date" && !(ty[j] === "number" && c && tb.rows.slice(0, 200).every(r => r[j] == null || (num(r[j]) >= 20000 && num(r[j]) <= 80000)))) c = 0; if (c > s) { b = j; s = c; } } }); if (b >= 0) { roles[role] = b; used.add(b); } }
  if (!("date" in roles)) { const j = ty.findIndex((x, q) => x === "date" && !used.has(q)); if (j >= 0) roles.date = j; } return roles;
}
function prepSales(sheets) {
  const words = Object.values(D.roles).flat(); let best = null, bs = 0;
  for (const s of sheets) { const tb = table(s, words); if (!tb || !tb.rows.length) continue; const r = detectRoles(tb), k = ("date" in r ? 3 : 0) + ("amount" in r || ("qty" in r && "price" in r) ? 3 : 0) + Object.keys(r).length * 0.1 + Math.log10(tb.rows.length) * 0.3; if (k > bs) { bs = k; best = { tb, r }; } }
  if (!best || !("date" in best.r) || !("amount" in best.r || ("qty" in best.r && "price" in best.r))) throw new UserError(t("لم أجد عمود تاريخ وعمود قيمة (أو كمية وسعر) في الملف", "No date column and amount (or quantity and price) column found in the file", "Aucune colonne date et montant (ou quantité et prix) trouvée dans le fichier"));
  const { tb, r } = best, log = [], L = (n, a, e, f) => { if (n) log.push({ step: t(a, e, f), rows: n }); }, col = k => tb.cols[r[k]], rows = tb.rows, n = rows.length; let sp = 0;
  const txt = k => { if (!(k in r)) return null; const j = r[k]; return rows.map(x => { const v = x[j]; if (v == null) return null; if (typeof v === "number") return String(v); if (v instanceof Date) return v.toISOString().slice(0, 10); const c = v.replace(/\s+/g, " ").trim(); if (c !== v) sp++; return c || null; }); };
  const C = {}; ["invoice", "customer", "item", "category", "branch"].forEach(k => { const x = txt(k); if (x) C[k] = x; }); L(sp, "تنظيف المسافات الزائدة", "Extra spaces cleaned", "Espaces superflus nettoyés");
  const dj = r.date; let a12 = false, b12 = false, tx = 0; for (const x of rows) { const v = x[dj]; if (typeof v !== "string") continue; tx++; const m = /^\s*(\d{1,2})[/\-.](\d{1,2})[/\-.]\d{2,4}/.exec(digits(v)); if (m) { if (+m[1] > 12) a12 = true; if (+m[2] > 12) b12 = true; } }
  const mdy = b12 && !a12; if (mdy) L(tx, `التواريخ في «${col("date")}» بصيغة شهر/يوم/سنة، وقُرئت على هذا الأساس`, `Dates in «${col("date")}» are month/day/year and were read that way`, `Dates de « ${col("date")} » lues en mois/jour/année`);
  if (a12 && b12) L(tx, `تحذير: «${col("date")}» يخلط يوم/شهر وشهر/يوم؛ راجع المصدر`, `Warning: «${col("date")}» mixes day/month and month/day; check the source`, `Attention : « ${col("date")} » mélange jour/mois et mois/jour`);
  C.date = new Float64Array(n); let bad = 0; rows.forEach((x, i) => { C.date[i] = parseDate(x[dj], mdy); if (isNaN(C.date[i]) && x[dj] != null) bad++; }); L(tx, `توحيد صيغ التاريخ في «${col("date")}»`, `Date formats unified in «${col("date")}»`, `Formats de date unifiés dans « ${col("date")} »`); L(bad, `تواريخ غير مفهومة في «${col("date")}» (استُبعدت)`, `Unreadable dates in «${col("date")}» (excluded)`, `Dates illisibles dans « ${col("date")} » (exclues)`);
  for (const k of ["qty", "price", "amount", "cost"]) if (k in r) { const j = r[k], a = new Float64Array(n); let b = 0, c = 0; rows.forEach((x, i) => { a[i] = num(x[j]); if (typeof x[j] === "string") { if (isNaN(a[i])) b++; else if (!/^-?\d+(\.\d+)?$/.test(x[j].trim())) c++; } }); C[k] = a; L(b, `قيم غير رقمية في «${col(k)}» (اعتُبرت فارغة)`, `Non-numeric values in «${col(k)}» (treated as blank)`, `Valeurs non numériques dans « ${col(k)} » (vides)`); L(c, `تحويل أرقام مكتوبة نصًا في «${col(k)}»`, `Numbers stored as text converted in «${col(k)}»`, `Nombres saisis en texte convertis dans « ${col(k)} »`); }
  if (!C.amount) { C.amount = C.qty.map((q, i) => q * C.price[i]); L(n, "حساب القيمة = الكمية × السعر (لا يوجد عمود قيمة)", "Amount = quantity × price (no amount column)", "Montant = quantité × prix"); }
  if (C.qty && C.price) { let a = 0, b = 0, c = 0; for (let i = 0; i < n; i++) { if (isNaN(C.amount[i]) && ok(C.qty[i]) && ok(C.price[i])) { C.amount[i] = C.qty[i] * C.price[i]; a++; } if (isNaN(C.qty[i]) && ok(C.amount[i]) && C.price[i] > 0) { C.qty[i] = Math.round(C.amount[i] / C.price[i] * 1000) / 1000; b++; } if (isNaN(C.price[i]) && ok(C.amount[i]) && C.qty[i] > 0) { C.price[i] = C.amount[i] / C.qty[i]; c++; } }
    L(a, "استكمال القيمة الناقصة من الكمية × السعر", "Missing amounts filled from quantity × price", "Montants manquants complétés"); L(b, "استكمال الكمية الناقصة من القيمة ÷ السعر", "Missing quantities filled from amount ÷ price", "Quantités manquantes complétées"); L(c, "استكمال السعر الناقص من القيمة ÷ الكمية", "Missing prices filled from amount ÷ quantity", "Prix manquants complétés"); }
  const hasQty = !!C.qty; if (!C.qty) C.qty = new Float64Array(n).fill(1);
  const keys = Object.keys(C), seen = new Set(); let dup = 0, na = 0; const keep = [];
  for (let i = 0; i < n; i++) { const k = keys.map(q => C[q][i]).join("\u0001"), d = seen.has(k); if (d) dup++; else seen.add(k); if (d && C.invoice) continue; if (isNaN(C.date[i])) continue; if (isNaN(C.amount[i])) { na++; continue; } keep.push(i); }
  if (C.invoice) L(dup, "حذف صفوف مكررة بالكامل (نفس الفاتورة ونفس كل القيم)", "Exact duplicate lines removed (same invoice, same values)", "Lignes en double supprimées"); else L(dup, "تنبيه: صفوف متطابقة لم تُحذف لأن الملف بلا رقم فاتورة", "Note: identical lines kept because the file has no invoice numbers", "Note : lignes identiques conservées (pas de numéro de facture)");
  L(na, "صفوف بلا قيمة ولا يمكن حسابها (استُبعدت)", "Lines without an amount (excluded)", "Lignes sans montant (exclues)");
  if (!keep.length) throw new UserError(t("لا توجد صفوف صالحة للتحليل في الملف", "No usable lines in the file", "Aucune ligne exploitable dans le fichier")); const o = {}; for (const k of keys) { const a = C[k], f = a instanceof Float64Array ? new Float64Array(keep.length) : new Array(keep.length); keep.forEach((i, q) => { f[q] = a[i]; }); o[k] = f; }
  const rn = {}; for (const k in r) rn[k] = tb.cols[r[k]]; return { x: o, n: keep.length, rows_in: n, log, roles: rn, hasQty, dup, bad, na };
}
const group = (keys, vals) => { const m = new Map(); keys.forEach((k, i) => { if (k != null) m.set(k, (m.get(k) || 0) + vals[i]); }); return m; };
const mIdx = d => { const x = new Date(d); return x.getUTCFullYear() * 12 + x.getUTCMonth(); }, mLab = m => Math.floor(m / 12) + "-" + String(m % 12 + 1).padStart(2, "0");
function mannKendall(a) { const n = a.length; let s = 0; const sl = []; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { s += Math.sign(a[j] - a[i]); sl.push((a[j] - a[i]) / (j - i)); } const z = (s - Math.sign(s)) / Math.sqrt(n * (n - 1) * (2 * n + 5) / 18); return { z, slope: med(sl) }; }
function analyzeSales(sheets, opt) {
  const P = prepSales(sheets), x = P.x, n = P.n, am = x.amount, dt = x.date, S = sector(opt.sector), sum = a => a.reduce((p, q) => p + q, 0); let lo = Infinity, hi = -Infinity; for (const d of dt) { if (d < lo) lo = d; if (d > hi) hi = d; }
  const inv = x.invoice || am.map((_, i) => i), rev = sum(am), day = d => Math.floor(d / DAY), days = day(hi) - day(lo) + 1, iso = d => new Date(d).toISOString().slice(0, 10), perInv = group(Array.from(inv), am), M = Array.from(dt, mIdx);
  const s = { revenue: rev, lines: n, invoices: perInv.size, units: sum(x.qty.map(q => q || 0)), first: iso(lo), last: iso(hi), days, aov: rev / perInv.size, items_per_invoice: n / perInv.size, daily_revenue: rev / days, returns_value: -sum(am.map(a => (a < 0 ? a : 0))) };
  if (x.customer) { const g = group(x.customer, am); s.customers = g.size; s.walk_in_share = rev ? 1 - sum([...g.values()]) / rev : null; }
  let costOf = null; if (x.cost) { const a = [], b = []; for (let i = 0; i < n; i++) if (x.qty[i] > 1 && am[i] > 0 && ok(x.cost[i])) { a.push(x.cost[i] / (am[i] / x.qty[i])); b.push(x.cost[i] / am[i]); } const q = y => Math.abs(Math.log(Math.max(med(y), 1e-9)) - Math.log(0.7)); s.cost_basis = !a.length || q(a) < q(b) ? "unit" : "line"; costOf = i => (ok(x.cost[i]) ? x.cost[i] * (s.cost_basis === "unit" ? x.qty[i] || 0 : 1) : 0); let c = 0; for (let i = 0; i < n; i++) c += costOf(i); s.gross_margin = rev ? (rev - c) / rev : null; }
  /* months */
  const m0 = mIdx(lo), m1 = mIdx(hi), K = m1 - m0 + 1, mr = new Float64Array(K), mi = Array.from({ length: K }, () => new Set()); for (let i = 0; i < n; i++) { mr[M[i] - m0] += am[i]; mi[M[i] - m0].add(inv[i]); }
  const pf = new Date(lo).getUTCDate() > 1, dl = new Date(hi), pl = dl.getUTCDate() < new Date(Date.UTC(dl.getUTCFullYear(), dl.getUTCMonth() + 1, 0)).getUTCDate(), part = i => (i === 0 && pf) || (i === K - 1 && pl);
  const monthly = [...mr].map((v, i) => ({ month: mLab(m0 + i), revenue: v, invoices: mi[i].size, aov: mi[i].size ? v / mi[i].size : null, mom: i && mr[i - 1] > 0 ? v / mr[i - 1] - 1 : null, yoy: i >= 12 && mr[i - 12] > 0 ? v / mr[i - 12] - 1 : null, partial: part(i) }));
  const WD = [["الاثنين", "Monday", "Lundi"], ["الثلاثاء", "Tuesday", "Mardi"], ["الأربعاء", "Wednesday", "Mercredi"], ["الخميس", "Thursday", "Jeudi"], ["الجمعة", "Friday", "Vendredi"], ["السبت", "Saturday", "Samedi"], ["الأحد", "Sunday", "Dimanche"]], dm = new Map(); for (let i = 0; i < n; i++) { const d = day(dt[i]); dm.set(d, (dm.get(d) || 0) + am[i]); } const wd = WD.map(() => []); dm.forEach((v, d) => wd[(d + 3) % 7].push(v));
  const weekday = WD.map((w, i) => ({ label: w[LG], value: mean(wd[i]) })).filter(w => ok(w.value)); const hrs = new Map(); let tm = 0; for (let i = 0; i < n; i++) { const h = new Date(dt[i]).getUTCHours(); if (h) tm++; if (!hrs.has(h)) hrs.set(h, new Set()); hrs.get(h).add(inv[i]); }
  const hl = [...hrs].sort((a, b) => a[0] - b[0]).map(([h, q]) => [h, q.size]), hs = sum(hl.map(h => h[1])), hourA = tm / n > 0.5 ? hl.map(([h, q]) => ({ label: h + ":00", value: q / hs })) : [];
  const out = { summary: s, roles: P.roles, log: P.log, rows_in: P.rows_in, rows_out: n, monthly, weekday, hour: hourA, sector: S.key, reference: S.who };
  for (const k of ["item", "category", "branch"]) { const g = x[k] ? group(x[k], am) : new Map(), T = sum([...g.values()]); out["top_" + k] = [...g].sort((a, b) => b[1] - a[1]).slice(0, 10).map(([l, v]) => ({ label: l, revenue: v, share: v / T })); }
  /* items: ABC / XYZ */
  let items = null;
  if (x.item) { items = new Map(); for (let i = 0; i < n; i++) { const k = x.item[i]; if (k == null) continue; let o = items.get(k); if (!o) items.set(k, o = { rev: 0, cost: 0, m: new Float64Array(K), r: new Float64Array(K), last: 0 }); o.rev += am[i]; o.m[M[i] - m0] += x.qty[i] || 0; o.r[M[i] - m0] += am[i]; if (dt[i] > o.last) o.last = dt[i]; if (costOf) o.cost += costOf(i); }
    const T = sum([...items.values()].map(o => o.rev)), L = [...items].sort((a, b) => b[1].rev - a[1].rev); let cum = 0; const abc = L.map(([k, o]) => { const sh = o.rev / T, c = cum < 0.8 ? "A" : cum < 0.95 ? "B" : "C"; cum += sh; const f = o.m.findIndex(q => q > 0), a = [...o.m].slice(Math.max(f, 0)), mu = mean(a), cv = a.length >= 3 && mu > 0 ? Math.sqrt(mean(a.map(q => (q - mu) ** 2))) / mu : NaN, z = !ok(cv) ? "?" : cv < 0.5 ? "X" : cv < 1 ? "Y" : "Z"; o.abc = c; return { item: k, revenue: o.rev, share: sh, abc: c, xyz: z, tip: D.tips[c + z] ? D.tips[c + z][LG] : "" }; });
    out.abc_counts = ["A", "B", "C"].map(c => ({ cls: c, items: abc.filter(q => q.abc === c).length, share: sum(abc.filter(q => q.abc === c).map(q => q.share)) })); out.abc = abc.slice(0, 30); }
  /* ---- verdicts ---- */
  const V = [], add = (key, w, name, value, sc, ref, why) => V.push({ key, w, name, value, score: ok(sc) ? Math.round(sc) : null, verdict: verdict(sc), ref, why }), full = []; for (let i = 0; i < K; i++) if (!part(i)) full.push(i); const acts = [], act = (a, x) => acts.push({ amount: a, text: x }), sumI = (a, ix) => ix.reduce((p, i) => p + a[i], 0);
  // the same months of last year: seasons cancel out
  const cur = full.filter(i => i >= 12 && full.includes(i - 12)).slice(-12), old = cur.map(i => i - 12); let growth = NaN, cmp = null;
  if (cur.length >= 3) { const a = sumI(mr, cur), b = sumI(mr, old); growth = div(a - b, b); const r = (1 + growth) / (1 + opt.infl) - 1; cmp = { cur, old, label: t(`مبيعات ${fM(cur.length)} كاملة مقابل الأشهر نفسها قبل عام`, `last ${cur.length} full months against the same months a year earlier`, `${cur.length} derniers mois complets contre les mêmes un an avant`) };
    add("growth", 30, t("النمو الحقيقي", "Real growth", "Croissance réelle"), fP(growth), scale(r, -0.03, 0.04), t(`التضخم ${fP(opt.infl)}`, `inflation ${fP(opt.infl)}`, `inflation ${fP(opt.infl)}`), `${cmp.label}${t("؛ ", "; ", " ; ")}${r >= 0 ? t(`بعد التضخم نمو ${fP(r)}.`, `after inflation, growth of ${fP(r)}.`, `après inflation, croissance de ${fP(r)}.`) : t(`بعد التضخم تراجع ${fP(-r)}.`, `after inflation, a decline of ${fP(-r)}.`, `après inflation, recul de ${fP(-r)}.`)}`); }
  const l3 = full.slice(-3); if (l3.length === 3 && ok(growth) && l3.every(i => i >= 12 && full.includes(i - 12)) && cur.length >= 6) { const g3 = div(sumI(mr, l3), sumI(mr, l3.map(i => i - 12))) - 1, d = g3 - growth; add("momentum", 15, t("الاتجاه الأخير", "Recent direction", "Tendance récente"), fP(g3), clamp(57 + d * 200 + (g3 - opt.infl) * 60), t(`نمو السنة ${fP(growth)}`, `full-year growth ${fP(growth)}`, `croissance annuelle ${fP(growth)}`), d > 0.02 ? t("آخر ثلاثة أشهر أسرع من متوسط السنة: النمو يتسارع.", "The last three months grew faster than the year: growth is speeding up.", "Les trois derniers mois croissent plus vite que l’année.") : d < -0.02 ? t("آخر ثلاثة أشهر أبطأ من متوسط السنة: النمو يتباطأ.", "The last three months grew slower than the year: growth is slowing.", "Les trois derniers mois croissent moins vite que l’année.") : t("على وتيرة السنة نفسها.", "At the same pace as the year.", "Au même rythme que l’année.")); }
  else if (full.length >= 5) { const mk = mannKendall(full.map(i => mr[i])), sl = mk.slope / med(full.map(i => mr[i])), sig = Math.abs(mk.z) >= 1.645; add("momentum", 25, t("الاتجاه الشهري", "Monthly direction", "Tendance mensuelle"), fP(sl) + t(" شهريًا", " a month", " par mois"), sig ? (sl > 0 ? 80 : 20) : 52, t(`${fM(full.length)} كاملة`, `${full.length} full months`, `${full.length} mois complets`), sig ? t("اتجاه ثابت إحصائيًا وليس تذبذبًا عابرًا (اختبار مان-كندال).", "A statistically steady direction, not a passing swing (Mann–Kendall test).", "Tendance statistiquement établie (test de Mann-Kendall).") : t("لا يوجد اتجاه مؤكد: التغير ضمن التذبذب المعتاد.", "No confirmed direction: the change is within the usual swings.", "Pas de tendance confirmée : variation habituelle.")); }
  if (costOf && ok(s.gross_margin)) add("margin", 25, t("هامش مجمل الربح", "Gross margin", "Marge brute"), fP(s.gross_margin), s.gross_margin < 0 ? 5 : scale(s.gross_margin, S.gross_margin * 0.6, S.gross_margin * 0.95), t(`${S.key !== "general" && S.count === 1 ? "شركة مصرية مدرجة في النشاط" : "القيمة الوسطى للشركات المصرية" + (S.key !== "general" && S.own ? " في النشاط" : "")} ${fP(S.gross_margin)}`, `Egyptian ${S.key !== "general" && S.own ? "sector" : "company"} median ${fP(S.gross_margin)}`, `médiane égyptienne ${fP(S.gross_margin)}`), "");
  if (items && items.size >= 5) { const A = [...items.values()].map(o => o.rev).sort((a, b) => b - a), T = sum(A), t5 = sum(A.slice(0, 5)) / T, base = 5 / items.size, na = out.abc_counts[0].items; add("items", 10, t("الاعتماد على أصناف قليلة", "Dependence on few items", "Dépendance à peu d’articles"), fP(t5), scale(-t5, -Math.max(0.6, base * 1.6), -Math.max(0.35, base * 1.25)), t("نصيب أعلى خمسة أصناف", "share of the top five items", "part des cinq premiers articles"), t(`${fI(na)} من أصل ${fN(items.size)} تصنع 80٪ من المبيعات.`, `${fN(na)} of ${fN(items.size)} items make 80% of sales.`, `${fN(na)} articles sur ${fN(items.size)} font 80 % des ventes.`)); }
  if (x.customer && s.customers >= 5) { const c = [...group(x.customer, am)].sort((a, b) => b[1] - a[1]), t1 = c[0][1] / rev, t5 = sum(c.slice(0, 5).map(q => q[1])) / rev; add("customers", 10, t("الاعتماد على عميل واحد", "Dependence on one customer", "Dépendance à un client"), fP(t1), scale(-t1, -0.25, -0.1), t("نصيب أكبر عميل من المبيعات", "largest customer’s share of sales", "part du premier client"), t(`أكبر خمسة عملاء ${fP(t5)} من المبيعات.`, `The top five customers make ${fP(t5)} of sales.`, `Les cinq premiers clients font ${fP(t5)} des ventes.`)); }
  if (full.length >= 6) { let a = full.map(i => mr[i]); const mu = mean(a), mk = mannKendall(a); a = a.map((q, i) => q - mk.slope * (i - (a.length - 1) / 2)); const cv = Math.sqrt(mean(a.map(q => (q - mu) ** 2))) / mu; add("stability", 10, t("استقرار المبيعات", "Sales stability", "Stabilité des ventes"), fP(cv), scale(-cv, -0.4, -0.18), t("متوسط التذبذب الشهري بعد استبعاد الاتجاه", "average monthly swing with the trend removed", "variation mensuelle moyenne hors tendance"), cv > 0.4 ? t("التذبذب كبير: احتفظ بنقدية تكفي الأشهر الضعيفة.", "Large swings: keep cash for the weak months.", "Fortes variations : gardez de la trésorerie pour les mois creux.") : ""); }
  if (s.returns_value > 0) { const r = s.returns_value / (rev + s.returns_value); add("returns", 5, t("المرتجعات", "Returns", "Retours"), fP(r), scale(-r, -0.06, -0.02), t("من إجمالي المبيعات", "of total sales", "du total des ventes"), ""); }
  if (cmp && x.invoice) { const cnt = ix => new Set(ix.flatMap(i => [...mi[i]])).size, a1 = sumI(mr, cmp.cur) / cnt(cmp.cur), a0 = sumI(mr, cmp.old) / cnt(cmp.old), g = a1 / a0 - 1, r = (1 + g) / (1 + opt.infl) - 1, ig = cnt(cmp.cur) / cnt(cmp.old) - 1; add("basket", 10, t("متوسط الفاتورة", "Average invoice", "Facture moyenne"), fP(g), scale(r, -0.08, 0), t(`من ${fN(a0)} إلى ${fN(a1)}`, `from ${fN(a0)} to ${fN(a1)}`, `de ${fN(a0)} à ${fN(a1)}`), t(`عدد الفواتير تغيّر ${fP(ig)}.`, `The number of invoices changed ${fP(ig)}.`, `Le nombre de factures a varié de ${fP(ig)}.`)); }
  /* what moved the sales: price, volume, items added and dropped */
  if (cmp && items && P.hasQty) { let pr = 0, vo = 0, nw = 0, dr = 0; const mv = []; items.forEach((o, k) => { const q1 = sumI(o.m, cmp.cur), q0 = sumI(o.m, cmp.old), r1 = sumI(o.r, cmp.cur), r0 = sumI(o.r, cmp.old); if (q1 > 0 && q0 > 0) { const p1 = r1 / q1, p0 = r0 / q0; pr += q1 * (p1 - p0); vo += (q1 - q0) * p0; } else if (r1) nw += r1; else dr -= r0; if (r1 || r0) mv.push({ label: k, value: r1 - r0, pct: r0 > 0 ? r1 / r0 - 1 : null, r0 }); });
    mv.sort((a, b) => b.value - a.value); const T0 = sumI(mr, cmp.old), T1 = sumI(mr, cmp.cur); out.bridge = [{ label: t("مبيعات الفترة السابقة", "Previous period sales", "Ventes de la période précédente"), value: T0, total: true }, { label: t("تغير الأسعار", "Price change", "Effet prix"), value: pr }, { label: t("تغير الكميات", "Quantity change", "Effet volume"), value: vo }, { label: t("أصناف جديدة", "New items", "Nouveaux articles"), value: nw }, { label: t("أصناف توقفت", "Items dropped", "Articles arrêtés"), value: dr }];
    const oth = T1 - T0 - pr - vo - nw - dr; if (Math.abs(oth) > Math.abs(T0) * 0.002) out.bridge.push({ label: t("سطور بلا صنف", "Lines with no item", "Lignes sans article"), value: oth }); out.bridge.push({ label: t("مبيعات الفترة الحالية", "Current period sales", "Ventes de la période actuelle"), value: T1, total: true }); out.bridge_label = cmp.label; out.movers_up = mv.filter(q => q.value > 0).slice(0, 5); out.movers_down = mv.filter(q => q.value < 0).slice(-5).reverse();
    const vg = vo / T0; add("volume", 20, t("حجم البيع الفعلي", "Actual volume sold", "Volume réellement vendu"), fP(vg), scale(vg, -0.05, 0.02), t("أثر الكميات وحدها دون الأسعار", "effect of quantities alone, without prices", "effet des quantités seules, hors prix"), pr > 0 && vg < 0 ? t("الزيادة جاءت من رفع الأسعار بينما الكميات تنخفض.", "The rise came from prices while quantities fell.", "La hausse vient des prix alors que les quantités baissent.") : "");
    const fall = out.movers_down.filter(q => q.pct != null && q.pct < -0.1); if (fall.length) act(-sum(fall.map(q => q.value)), t(`راجع الأصناف الأكثر تراجعًا (${fall.slice(0, 3).map(q => q.label).join("، ")}): خسرت ${fN(-sum(fall.map(q => q.value)))} من المبيعات مقارنة بالفترة السابقة.`, `Look at the items that fell most (${fall.slice(0, 3).map(q => q.label).join(", ")}): they lost ${fN(-sum(fall.map(q => q.value)))} of sales against the previous period.`, `Examinez les articles en plus forte baisse (${fall.slice(0, 3).map(q => q.label).join(", ")}) : ${fN(-sum(fall.map(q => q.value)))} de ventes perdues.`)); }
  if (items && days >= 120) { const st = [...items].filter(([, o]) => hi - o.last > 60 * DAY && o.abc !== "C").sort((a, b) => b[1].rev - a[1].rev); if (st.length) { const v = sum(st.map(q => q[1].rev)) / (days / 30.4); act(v * 12, t(`أصناف مهمة لم تُبع منذ أكثر من 60 يومًا، وعددها ${fN(st.length)} (${st.slice(0, 3).map(q => q[0]).join("، ")}): هل نفدت أم أُوقفت؟ كانت مبيعاتها نحو ${fN(v)} شهريًا.`, `${fN(st.length)} important item(s) not sold for over 60 days (${st.slice(0, 3).map(q => q[0]).join(", ")}): out of stock or dropped? They sold about ${fN(v)} a month.`, `${fN(st.length)} article(s) important(s) sans vente depuis plus de 60 jours (${st.slice(0, 3).map(q => q[0]).join(", ")}) : rupture ou arrêt ? Environ ${fN(v)} par mois.`)); } }
  if (costOf && items) { const ls = [...items].filter(([, o]) => o.cost > o.rev && o.rev > 0).sort((a, b) => (b[1].cost - b[1].rev) - (a[1].cost - a[1].rev)); if (ls.length) { const v = sum(ls.map(q => q[1].cost - q[1].rev)); act(v, t(`أصناف تُباع بأقل من تكلفتها، وعددها ${fN(ls.length)} (${ls.slice(0, 3).map(q => q[0]).join("، ")}): خسارة ${fN(v)}. راجع السعر أو التكلفة المسجلة.`, `${fN(ls.length)} item(s) sell below cost (${ls.slice(0, 3).map(q => q[0]).join(", ")}): ${fN(v)} lost. Check the price or the recorded cost.`, `${fN(ls.length)} article(s) vendu(s) sous le coût (${ls.slice(0, 3).map(q => q[0]).join(", ")}) : ${fN(v)} perdus.`)); } const gap = S.gross_margin * 0.95 - s.gross_margin; if (gap > 0.01) { const v = Math.min(gap, 0.02) * rev / days * 365; act(v, t(`رفع هامش الربح ${fP(Math.min(gap, 0.02))} على الأصناف سريعة البيع يضيف نحو ${fN(v)} سنويًا.`, `Lifting margin by ${fP(Math.min(gap, 0.02))} on fast sellers adds about ${fN(v)} a year.`, `Gagner ${fP(Math.min(gap, 0.02))} de marge sur les articles rapides ajoute environ ${fN(v)} par an.`)); } }
  if (weekday.length === 7) { const w = [...weekday].sort((a, b) => a.value - b.value), a = w[0], b = med(weekday.map(q => q.value)); if (a.value < b * 0.8) act((b - a.value) * 52, t(`يوم ${a.label} أضعف الأيام (${fN(a.value)} مقابل ${fN(b)} في اليوم المعتاد): جرّب عرضًا فيه أو قلل وردية العمل.`, `${a.label} is the weakest day (${fN(a.value)} against ${fN(b)} on a usual day): try an offer or a smaller shift.`, `${a.label} est le jour le plus faible (${fN(a.value)} contre ${fN(b)}) : essayez une offre ou réduisez l’équipe.`)); }
  acts.sort((a, b) => b.amount - a.amount);
  let score = wavg(V.map(q => [q.score, q.w])); const flags = []; if (costOf && s.gross_margin < 0) { score = Math.min(score, 25); flags.push({ sev: 3, text: t("المبيعات أقل من تكلفتها في المجموع.", "Sales are below their cost overall.", "Les ventes sont globalement sous leur coût.") }); }
  if (ok(growth) && growth < -0.1) { score = Math.min(score, 38); flags.push({ sev: 3, text: t(`المبيعات انخفضت ${fP(-growth)} عن الفترة نفسها من العام السابق.`, `Sales fell ${fP(-growth)} against the same period last year.`, `Les ventes ont baissé de ${fP(-growth)} sur un an.`) }); }
  let conf = 100; const cw = []; if (full.length < 12) { conf -= full.length < 5 ? 45 : 25; cw.push(t(`${fM(full.length)} كاملة فقط؛ عامان يعطيان مقارنة موسمية عادلة`, `only ${fN(full.length)} full months; two years allow a fair seasonal comparison`, `seulement ${fN(full.length)} mois complets ; deux ans permettent une comparaison saisonnière`)); } else if (!cmp || cmp.cur.length < 12) { conf -= 10; cw.push(t("أقل من عامين كاملين", "less than two full years", "moins de deux années complètes")); }
  const lost = (P.rows_in - n) / P.rows_in; if (lost > 0.03) { conf -= lost > 0.15 ? 35 : 15; cw.push(t(`استُبعد ${fP(lost)} من السطور`, `${fP(lost)} of the lines were excluded`, `${fP(lost)} des lignes exclues`)); } if (!x.item) { conf -= 10; cw.push(t("لا يوجد عمود للصنف", "no item column", "pas de colonne article")); } if (!costOf) { conf -= 5; cw.push(t("لا يوجد عمود للتكلفة، فالربح غير محسوب", "no cost column, so profit is not judged", "pas de colonne coût : la marge n’est pas jugée")); }
  if (score != null && V.length < 3) conf -= 20; const Vd = verdict(score), pick = f => V.filter(f).map(q => `${q.name} ${q.value} — ${q.ref}${q.why ? ". " + q.why : ""}`);
  out.verdicts = V; out.flags = flags; out.actions = acts.slice(0, 5); out.strengths = pick(q => q.verdict === "good").slice(0, 4); out.weaknesses = pick(q => q.verdict === "weak").slice(0, 4);
  out.overall = { score: ok(score) ? Math.round(score) : null, verdict: Vd, confidence: conf >= 80 ? "high" : conf >= 55 ? "mid" : "low", confidence_why: cw, head: { good: t("أداء المبيعات قوي", "Sales performance is strong", "Performance commerciale solide"), ok: t("أداء المبيعات مقبول وفيه ما يُحسَّن", "Sales performance is fair, with room to improve", "Performance commerciale correcte, à améliorer"), weak: t("أداء المبيعات ضعيف ويحتاج تدخلًا", "Sales performance is weak and needs action", "Performance commerciale faible, à redresser"), na: t("البيانات لا تكفي لحكم عام", "Not enough data for an overall verdict", "Données insuffisantes pour un avis global") }[Vd] };
  return out;
}
/* ---------- entry ---------- */
const DEF = { safe: 0.20, infl: 0.143, sector: "general" };
let book = null; // the last file read, so changing the activity or a mapping does not read it again
async function analyze(kind, bytes, name, o = {}) {
  LANG = o.lang || "ar"; LG = { ar: 0, en: 1, fr: 2 }[LANG] || 0; const opt = { sector: o.sector || DEF.sector, safe: ok(o.safe) ? o.safe : DEF.safe, infl: ok(o.infl) ? o.infl : DEF.infl };
  if (Array.isArray(bytes)) { book = []; const yr = n => (String(n).match(/(19|20)\d{2}/) || [String(n).replace(/\.\w+$/, "")])[0]; for (const f of bytes) for (const sh of (await readBook(f.bytes, f.name)).slice(0, bytes.length > 1 ? 1 : 99)) book.push(bytes.length > 1 ? { name: yr(f.name), rows: sh.rows } : sh); } // one trial balance per year
  else if (bytes) book = await readBook(bytes, name); if (!book) throw new UserError("no file");
  return kind === "fin" ? analyzeFin(book, o.mapping || {}, opt) : analyzeSales(book, opt);
}
root.TrioEngine = { analyze, sectors, DEF, UserError, _t: { num, norm, parseDate, matchLine, inflateRaw, scale, readBook } };
if (typeof module !== "undefined") module.exports = root.TrioEngine;
})(typeof self !== "undefined" ? self : globalThis);
