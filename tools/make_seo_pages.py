"""Landing pages per activity for search engines (site/<slug>/index.html) and the sitemap.

Each page answers one search («برنامج كاشير للمطاعم», «برنامج صيدليات»…) with what Trio really does for that activity, a short FAQ
(FAQPage structured data) and the way to order or try. Run after editing PAGES:  python tools/make_seo_pages.py
"""
import datetime as dt
import html
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from trio_ui import chrome  # noqa: E402

SITE = "https://triocorp.net"
ROOT = Path(__file__).resolve().parent.parent / "site"
WA = "201228827915"

COMMON = [
    ("يعمل دون إنترنت", "البيع والطباعة لا يتوقفان إذا انقطع الإنترنت، وتُزامَن البيانات تلقائيًا عند عودته."),
    ("أكثر من جهاز كاشير", "أضف أجهزة كاشير على الشبكة الداخلية بكود من ست أرقام، بلا إعدادات معقدة."),
    ("حسابات كاملة خلف كل عملية", "كل بيع وشراء ومصروف يُقيَّد تلقائيًا: خزينة، ومخزن، وعملاء، وموردون، وأرباح."),
    ("صلاحيات وموافقات", "حد أقصى لخصم الكاشير، وموافقة المالك على المرتجع والخصم الأكبر، وتقرير لكل وردية."),
]

PAGES = [
    dict(slug="restaurant-pos", kw="برنامج كاشير للمطاعم", title="برنامج كاشير للمطاعم — ترابيزات ومطبخ وتوصيل | برنامج تريو Trio Business",
         h1="برنامج كاشير ومخازن للمطاعم",
         intro="Trio برنامج مبيعات ومخازن وحسابات مُعَدّ للمطاعم: حساب لكل ترابيزة، وطلبات التيك أواي والتوصيل، وخصم خامات كل وجبة من المخزن تلقائيًا.",
         feats=[("الترابيزات والحسابات", "افتح حسابًا لكل ترابيزة، وأضف عليه، وقسّمه بين أكثر من فاتورة، واقفله عند الدفع."),
                ("الوصفات وخصم الخامات", "عرّف مكونات كل وجبة مرة واحدة، فيُخصم من المخزن ما استُهلك فعلًا مع كل بيع، وتعرف تكلفة الوجبة وربحها."),
                ("منصات التوصيل", "سجّل طلبات منصات التوصيل المنتشرة في بلدك وحساب كل منصة على حدة."),
                ("منيو إلكتروني بكود QR", "منيو يتحدّث تلقائيًا من البرنامج بأسعاره وأصنافه، يفتحه العميل من هاتفه.")],
         faq=[("هل يعمل البرنامج إذا انقطع الإنترنت؟", "نعم. البيع والطباعة يعملان على الشبكة الداخلية للمطعم، وتُزامَن البيانات عند عودة الإنترنت."),
              ("هل يمكن تقسيم حساب الترابيزة؟", "نعم، يمكن تقسيم الحساب على أكثر من فاتورة ودفع كل جزء على حدة."),
              ("هل يحسب تكلفة الوجبة؟", "نعم، من وصفة كل وجبة وأسعار شراء خاماتها، ويخصم الخامات من المخزن مع كل بيع.")]),
    dict(slug="cafe-pos", kw="برنامج كاشير للكافيهات", title="برنامج كاشير للكافيهات والمقاهي | برنامج تريو Trio Business",
         h1="برنامج كاشير ومخازن للكافيهات والمقاهي",
         intro="من الطلب إلى الحساب في ثوانٍ: Trio يدير مبيعات الكافيه ومخزن الخامات والوصفات ونقاط ولاء العملاء، ويعمل دون إنترنت.",
         feats=[("وصفات المشروبات", "كل مشروب بمكوناته، فيُخصم البن والحليب والسكر من المخزن مع كل كوب، وتعرف تكلفته الحقيقية."),
                ("عروض بالساعات", "عروض لأيام وساعات محددة مثل «الساعة السعيدة»، وكوبونات خصم تعمل دون إنترنت."),
                ("نقاط ولاء العملاء", "يجمع العميل نقاطًا برقم هاتفه ويستبدلها بخصم في زيارة لاحقة."),
                ("الترابيزات والتيك أواي", "حساب لكل ترابيزة أو طلب خارجي، مع طباعة إيصال واضح للعميل.")],
         faq=[("هل يناسب كافيه صغيرًا بجهاز واحد؟", "نعم، يعمل على جهاز واحد، ويمكن إضافة أجهزة كاشير لاحقًا بكود بسيط."),
              ("هل يدعم نقاط الولاء؟", "نعم، برقم هاتف العميل، مع تحديد قيمة النقطة وحد الاستبدال."),
              ("هل يمكن عمل عرض في ساعات معينة؟", "نعم، يُحدَّد العرض بالأيام والساعات، ويطبقه الكاشير تلقائيًا.")]),
    dict(slug="pharmacy-software", kw="برنامج صيدليات", title="برنامج صيدليات — مبيعات ومخازن وصلاحية الأدوية | برنامج تريو Trio Business",
         h1="برنامج إدارة الصيدليات",
         intro="Trio لإدارة الصيدلية: البيع بالباركود أو بالاسم، والبيع بالعلبة أو بالشريط، ومتابعة تواريخ الصلاحية، واقتراح كميات الشراء.",
         feats=[("وحدات البيع", "بِع بالعلبة أو بالشريط أو بالقطعة، ويُحسب المخزن بالوحدة الصغرى تلقائيًا."),
                ("تواريخ الصلاحية والهالك", "سجّل تاريخ الصلاحية، وأخرج الهالك ومنتهي الصلاحية من المخزن بقيد محاسبي صحيح."),
                ("حد الطلب واقتراح الشراء", "تنبيه عند وصول الصنف لحد الطلب، وقائمة شراء مقترحة لكل مورد حسب سرعة البيع."),
                ("البيع الآجل والتقسيط", "حسابات العملاء الآجلة وحدود المديونية، والتقسيط على دفعات.")],
         faq=[("هل يمكن البيع بالشريط؟", "نعم، تُعرَّف وحدات الصنف (علبة، شريط…) وسعر كل وحدة، ويُحسب المخزن تلقائيًا."),
              ("هل يتابع تواريخ الصلاحية؟", "نعم، يُسجَّل تاريخ الصلاحية، ويُخرَج منتهي الصلاحية كهالك بقيد محاسبي."),
              ("هل يمكن نقل الأصناف من برنامج آخر؟", "نعم، بالاستيراد من Excel، ومن Microsoft RMS مباشرة.")]),
    dict(slug="clothing-store-software", kw="برنامج متاجر الملابس", title="برنامج محلات الملابس — مقاسات وألوان ومتجر أونلاين | برنامج تريو Trio Business", sdesc="برنامج تريو لمحلات الملابس: مقاسات وألوان وباركود لكل مقاس، واستبدال واسترجاع، وربط المتجر الأونلاين وشركات الشحن.",
         h1="برنامج مبيعات ومخازن لمتاجر الملابس",
         intro="Trio لمتاجر الملابس: كل موديل بمقاساته وألوانه، والاستبدال والاسترجاع، وربط متجرك الأونلاين وشركات الشحن في برنامج واحد.",
         feats=[("المقاسات والألوان", "جدول مقاسات وألوان لكل موديل، برصيد وباركود مستقل لكل مقاس ولون."),
                ("المتجر الأونلاين", "ربط Shopify وWooCommerce وEasyOrders: الطلبات تدخل البرنامج، والمخزن واحد للمتجر والأونلاين."),
                ("شركات الشحن", "إرسال الشحنات إلى Bosta وMylerz وAramex ومتابعتها وتحصيلها من داخل البرنامج."),
                ("الاستبدال والاسترجاع", "استبدال بمقاس آخر أو استرجاع من الفاتورة الأصلية، مع سياسة تُطبع على الإيصال.")],
         faq=[("هل يمكن عرض قطع أونلاين غير المعروضة في المتجر؟", "نعم، يحدد المالك لكل صنف أو مقاس: يظهر في نقطة البيع، أو يُعرض أونلاين، أو الاثنان."),
              ("هل يدعم الباركود لكل مقاس؟", "نعم، لكل مقاس ولون باركود ورصيد خاص به."),
              ("ما الباقة التي فيها الربط الأونلاين؟", "ربط المتجر الأونلاين وشركات الشحن ضمن باقة الأونلاين.")]),
    dict(slug="mobile-shop-software", kw="برنامج الموبايلات والإلكترونيات", title="برنامج محلات الموبايلات والإلكترونيات — IMEI وتقسيط | برنامج تريو Trio Business", sdesc="برنامج تريو لمحلات الموبايلات: تسجيل IMEI والسيريال وطباعته على الإيصال، والتقسيط، وعروض «موبايل + جراب + شاحن».",
         h1="برنامج مبيعات ومخازن للموبايلات والإلكترونيات",
         intro="Trio لمتاجر الموبايلات والأجهزة: تسجيل IMEI أو السيريال لكل جهاز وطباعته على الإيصال، والتقسيط، والعروض المجمّعة.",
         feats=[("IMEI والسيريال", "لا يُباع جهاز دون تسجيل الـ IMEI أو السيريال، ويُطبع على الإيصال، ويُكشف المكرر."),
                ("التقسيط", "بيع بالتقسيط على دفعات بمواعيد، ومتابعة المستحق لكل عميل."),
                ("التجميعات", "عرض بسعر واحد مثل «موبايل + جراب + شاحن» يخصم كل مكون من المخزن."),
                ("الموديل والماركة والضمان", "حقول للموديل والماركة والضمان، والبحث بها من شاشة الكاشير.")],
         faq=[("هل يمنع بيع جهاز دون IMEI؟", "نعم، في أنشطة الأجهزة يطلب الكاشير الـ IMEI أو السيريال لكل جهاز قبل إتمام البيع."),
              ("هل يدعم التقسيط؟", "نعم، تُقسَّم الفاتورة على دفعات بمواعيدها، وتظهر المستحقات في حساب العميل."),
              ("هل يمكن عمل عرض لأكثر من منتج بسعر واحد؟", "نعم، بالتجميعات: صنف واحد بسعر واحد يخصم مكوناته من المخزن.")]),
    dict(slug="supermarket-pos", kw="برنامج سوبر ماركت", title="برنامج سوبر ماركت ومحلات البقالة — باركود وميزان | برنامج تريو Trio Business", sdesc="برنامج تريو للسوبر ماركت ومحلات البقالة: بيع بالباركود، وملصقات الميزان، وعروض وكوبونات، وأكثر من كاشير يعمل دون إنترنت.",
         h1="برنامج كاشير ومخازن للسوبر ماركت",
         intro="Trio للسوبر ماركت والبقالة: بيع سريع بالباركود، وقراءة ملصقات الميزان، وعروض وكوبونات، وأكثر من كاشير يعمل دون إنترنت.",
         feats=[("الباركود والميزان", "طباعة ملصقات الباركود، وقراءة باركود الميزان بالوزن أو بالسعر."),
                ("العروض والكوبونات", "اشترِ 2 وخذ الثالث هدية، وعروض بالساعات أو لفرع معين، وكوبونات خصم على الفاتورة."),
                ("اقتراح الشراء", "قائمة شراء لكل مورد حسب حد الطلب وسرعة البيع، تُرسل له على واتساب."),
                ("الانتقال من Microsoft RMS", "أداة تنقل الأصناف والباركود والأرصدة والعملاء والموردين من RMS دفعة واحدة.")],
         faq=[("هل يقرأ باركود الميزان؟", "نعم، يقرأ الملصقات التي تبدأ برقم تحدده، بالوزن أو بالسعر."),
              ("أعمل على Microsoft RMS، هل يمكن نقل بياناتي؟", "نعم، أداة تصدير من RMS ثم استيراد في Trio مع معاينة قبل الحفظ."),
              ("هل يمكن تشغيل أكثر من كاشير؟", "نعم، أجهزة الكاشير تتصل بالجهاز الرئيسي على الشبكة الداخلية وتعمل دون إنترنت.")]),
    dict(slug="clinic-software", kw="برنامج عيادات", title="برنامج عيادات — حجز مواعيد وكشوفات وحسابات | برنامج تريو Trio Business",
         h1="برنامج إدارة العيادات والمراكز الطبية",
         intro="Trio للعيادات: حجز المواعيد أونلاين، وشاشة موظف الاستقبال، وفواتير الكشف والإعادة، وحسابات العيادة كاملة.",
         feats=[("حجز المواعيد أونلاين", "صفحة حجز يفتحها المريض من هاتفه، وتظهر الحجوزات لموظف الاستقبال مباشرة."),
                ("موظف الاستقبال", "تسجيل الحضور وتحصيل الكشف والإعادة وطباعة الإيصال من شاشة واحدة."),
                ("الحسابات والمصروفات", "إيرادات الكشوفات ومصروفات العيادة وأرباحها في تقارير واضحة."),
                ("مخزن المستلزمات", "متابعة المستلزمات الطبية ورصيدها وحد الطلب.")],
         faq=[("هل يمكن للمريض الحجز من الإنترنت؟", "نعم، بصفحة حجز خاصة بالعيادة ضمن باقة الأونلاين."),
              ("هل يناسب مركزًا بأكثر من طبيب؟", "نعم، تُسجَّل الكشوفات والحجوزات لكل طبيب."),
              ("هل يعمل دون إنترنت؟", "نعم، العمل اليومي في العيادة يعمل دون إنترنت، والحجز الأونلاين يحتاج اتصالًا.")]),
    dict(slug="gaming-center-software", kw="برنامج صالات البلايستيشن", title="برنامج صالات البلايستيشن والألعاب — حساب بالوقت | برنامج تريو Trio Business",
         h1="برنامج إدارة صالات البلايستيشن والألعاب",
         intro="Trio لصالات الألعاب: حساب كل جهاز بالوقت، وطلبات البوفيه على الحساب نفسه، وتقرير لكل وردية.",
         feats=[("الحساب بالوقت", "تشغيل الجهاز وإيقافه وحساب الوقت والسعر تلقائيًا، فردي أو زوجي."),
                ("البوفيه على نفس الحساب", "أضف المشروبات والأكل على حساب الجهاز، ويُخصم من المخزن."),
                ("حجز الأجهزة", "حجز جهاز لموعد محدد ومتابعة الأجهزة المتاحة."),
                ("تقرير الوردية", "إيراد الأجهزة والبوفيه لكل وردية، والفرق في الدرج إن وُجد.")],
         faq=[("هل يحسب السعر حسب نوع الجهاز؟", "نعم، لكل جهاز أو نوع سعر للساعة."),
              ("هل يمكن إضافة طلبات البوفيه؟", "نعم، على حساب الجهاز نفسه، وتُخصم من المخزن."),
              ("هل يعمل دون إنترنت؟", "نعم.")]),
]

CSS = """:root{--ink:#0a1f3c;--muted:#56677d;--line:#dce5ef;--brand:#17698f;--gold:#3cc2b5;--band:#04203f;--bg:#f4f7fb}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.85 var(--tf),"Segoe UI",Tahoma,system-ui,sans-serif;direction:rtl}
.in{max-width:1000px;margin:0 auto;padding:0 18px}a{color:inherit}
header{background:var(--band);color:#f2f6fb}header nav{display:flex;align-items:center;justify-content:space-between;padding:14px 0}
header nav a.logo{display:flex;align-items:center;gap:10px;font:800 22px var(--tf),sans-serif;text-decoration:none}header nav img{width:38px;height:38px}
.hero{padding:42px 0 54px}.hero h1{font:800 clamp(28px,4.4vw,44px)/1.35 var(--tf),sans-serif;margin:0 0 14px}.hero p{color:#c9d7e7;max-width:720px;margin:0 0 24px}
.btn{display:inline-block;border-radius:14px;padding:13px 24px;font-weight:700;text-decoration:none;margin:4px 0 4px 10px}
.gold{background:var(--gold);color:#04213f}.line{box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.4);color:#fff}.brand{background:var(--brand);color:#fff}
h2{font:700 28px/1.4 var(--tf),sans-serif;margin:46px 0 18px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
.card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:20px}.card h3{margin:0 0 6px;font-size:19px}.card p{margin:0;color:var(--muted)}
details{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin-bottom:10px}summary{font-weight:700;cursor:pointer}
.cta{background:var(--band);color:#f2f6fb;border-radius:22px;padding:30px;margin:50px 0;text-align:center}.cta h2{margin-top:0}
.more{display:flex;flex-wrap:wrap;gap:8px}.more a{background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 14px;text-decoration:none;font-size:15px}
footer{color:var(--muted);font-size:14px;padding:24px 0 40px;text-align:center}"""


def esc(s):
    return html.escape(s, quote=True)


def page(p):
    url = f"{SITE}/{p['slug']}/"
    feats = COMMON[:0] + p["feats"] + COMMON
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "SoftwareApplication", "name": f"Trio — {p['kw']}", "applicationCategory": "BusinessApplication",
         "operatingSystem": "Windows 10, Windows 11", "url": url, "inLanguage": "ar", "publisher": {"@id": f"{SITE}/#org"},
         "description": p["intro"]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Trio", "item": f"{SITE}/"},
                                                         {"@type": "ListItem", "position": 2, "name": p["h1"], "item": url}]}]}
    others = "".join(f'<a href="/{o["slug"]}/">{esc(o["h1"])}</a>' for o in PAGES if o is not p)
    wa = f"https://wa.me/{WA}?text=" + html.escape(f"أريد الاستفسار عن Trio ({p['kw']})")
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><script>if(location.hostname==="trioerp.pages.dev")location.replace("{SITE}"+location.pathname+location.search+location.hash)</script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(p['title'])}</title><meta name="description" content="{esc(p.get('sdesc') or p['intro'][:158])}">
<link rel="canonical" href="{url}"><meta name="robots" content="index,follow">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(p['title'])}"><meta property="og:description" content="{esc(p.get('sdesc') or p['intro'][:200])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/promo.jpg"><meta property="og:locale" content="ar_EG"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@700;800&family=IBM+Plex+Sans+Arabic:wght@400;700&display=swap">
<style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>
<header><div class="in"><nav><a class="logo" href="/"><img src="/logo.png" alt="Trio" width="38" height="38">Trio</a><a class="btn gold" href="/business/#order">اطلب الآن</a></nav>
<div class="hero"><h1>{esc(p['h1'])}</h1><p>{esc(p['intro'])}</p>
<a class="btn gold" href="/demo/">جرّب البرنامج الآن</a><a class="btn line" href="/business/#plans">الباقات والأسعار</a></div></div></header>
<main class="in"><h2>ماذا يقدّم Trio لـ{esc(p['h1'].split(' لل', 1)[-1] if ' لل' in p['h1'] else 'منشأتك')}؟</h2>
<div class="grid">{"".join(f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t, d in feats)}</div>
<h2>أسئلة شائعة</h2>{"".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in p["faq"])}
<div class="cta"><h2>ابدأ مع Trio</h2><p>جرّب البرنامج في المتصفح، أو اطلب نسختك ويتواصل معك فريق Trio.</p>
<a class="btn gold" href="/business/#order">اطلب نسختك</a><a class="btn line" href="{wa}" rel="noopener">تواصل على واتساب</a></div>
<h2>Trio لأنشطة أخرى</h2><div class="more">{others}</div></main>
<footer class="in">© Trio — <a href="/terms/">الشروط والأحكام</a> · <a href="/privacy/">سياسة الخصوصية</a></footer></body></html>
"""


def sitemap(today):
    s = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    head, _, rest = s.partition("<url>")
    urls = "<url>" + rest
    import re

    urls = re.sub(r"\s*<url><loc>[^<]*/(" + "|".join(p["slug"] for p in PAGES) + r")/</loc>.*?</url>", "", urls, flags=re.S)
    add = "".join(f'\n<url><loc>{SITE}/{p["slug"]}/</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>' for p in PAGES)
    urls = re.sub(r"(<loc>https://triocorp\.net/(?:en/|fr/)?</loc><lastmod>)[^<]*", r"\g<1>" + today, urls)
    urls = urls.replace("</urlset>", add.lstrip("\n") + "\n</urlset>") if add.strip() else urls
    (ROOT / "sitemap.xml").write_text(head + urls, encoding="utf-8")


if __name__ == "__main__":
    for p in PAGES:
        d = ROOT / p["slug"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(chrome(page(p), "ar", "/" + p["slug"] + "/"), encoding="utf-8")
    sitemap(dt.date.today().isoformat())
    print(len(PAGES), "pages")
