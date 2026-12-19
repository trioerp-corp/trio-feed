"""Articles (site/blog/<slug>/) that answer what owners search for before buying a sales program — each one ends at Trio.
Run: python tools/make_blog.py   (then tools/make_seo_pages.py keeps the sitemap; this script adds the articles to it)."""
import datetime as dt
import html
import json
import re
from pathlib import Path

from make_seo_pages import CSS, ROOT, SITE
from trio_ui import chrome

ARTICLES = [
    dict(slug="choose-pos-software", date="2026-12-16", title="كيف تختار برنامج كاشير لمنشأتك؟ 8 أسئلة قبل أن تدفع",
         desc="دليل عملي لاختيار برنامج الكاشير والمخازن المناسب: العمل دون إنترنت، وعدد الأجهزة، والحسابات، والصلاحيات، والدعم، وتكلفة التجديد.",
         body=[("لماذا يهم الاختيار؟", ["برنامج الكاشير ليس شاشة بيع فقط؛ هو المكان الذي تُسجَّل فيه كل فلوس منشأتك وبضاعتها. الاختيار الخاطئ يعني فروقًا في الدرج لا تعرف مصدرها، ومخزنًا لا يطابق الواقع، وتغيير البرنامج بعد سنة بكل ما فيه من بيانات."]),
               ("1. هل يعمل إذا انقطع الإنترنت؟", ["انقطاع الإنترنت يحدث، والبيع لا ينتظر. اسأل: هل يستمر البيع والطباعة دون اتصال؟ وماذا يحدث للبيانات عند عودته؟ البرنامج الجيد يزامن تلقائيًا دون أن يضيع شيء."]),
               ("2. كم جهاز كاشير تحتاج؟", ["إن كان لديك أكثر من كاشير، اسأل كيف تتصل الأجهزة ببعضها: على الشبكة الداخلية أم عبر الإنترنت؟ وهل إضافة جهاز جديد تحتاج فنيًا؟"]),
               ("3. هل خلف كل بيع حساب صحيح؟", ["كثير من البرامج تسجل المبيعات فقط. الأفضل أن يُقيَّد كل بيع وشراء ومصروف تلقائيًا في الخزينة والمخزن وحسابات العملاء والموردين، فتعرف ربحك الحقيقي دون محاسب يجمع الأوراق آخر الشهر."]),
               ("4. هل يناسب نشاطك تحديدًا؟", ["المطعم يحتاج ترابيزات ووصفات تخصم الخامات، ومتجر الملابس يحتاج مقاسات وألوانًا، والصيدلية تحتاج وحدات بيع وتواريخ صلاحية، ومتجر الموبايلات يحتاج تسجيل IMEI. اطلب أن ترى شاشة نشاطك أنت، لا شاشة عامة."]),
               ("5. ما الصلاحيات المتاحة؟", ["حد أقصى لخصم الكاشير، وموافقة المالك على المرتجعات والخصومات الكبيرة، وتقرير لكل وردية يوضح الفرق في الدرج. هذه التفاصيل هي ما يحمي فلوسك."]),
               ("6. هل يمكن نقل بياناتك الحالية؟", ["إن كنت تعمل على برنامج آخر أو على Excel، اسأل عن استيراد الأصناف والأرصدة والعملاء. إعادة إدخال آلاف الأصناف يدويًا تأخذ أسابيع."]),
               ("7. ما تكلفة التجديد والدعم؟", ["لا تنظر إلى سعر الشراء وحده. اسأل عن التجديد السنوي، وما يشمله من تحديثات ودعم، وهل الدعم بالعربية وسريع."]),
               ("8. جرّب قبل أن تقرر", ["أفضل طريقة للحكم هي التجربة: بِع فاتورة، واعمل مرتجعًا، واقفل وردية. يمكنك تجربة Trio في المتصفح دون تثبيت من صفحة التجربة."])]),
    dict(slug="offline-vs-cloud-pos", date="2026-12-16", title="برنامج كاشير أوفلاين أم سحابي؟ الفرق ومتى تختار كلًا منهما",
         desc="مقارنة واضحة بين برامج الكاشير التي تعمل على جهازك والبرامج السحابية: الاعتماد على الإنترنت، والسرعة، والنسخ الاحتياطي، والتكلفة، وإدارة أكثر من فرع.",
         body=[("ما الفرق؟", ["البرنامج الأوفلاين يعمل على جهاز داخل منشأتك وقاعدة بياناته عندك. البرنامج السحابي يعمل على خوادم الشركة وتفتحه من المتصفح، فيحتاج إنترنت دائمًا."]),
               ("متى يناسبك الأوفلاين؟", ["إن كان الإنترنت عندك غير مستقر، أو تريد أن تبقى بياناتك على جهازك، أو لديك فرع واحد. ميزته أن البيع لا يتوقف أبدًا بسبب الشبكة، وأن السرعة لا تتأثر بالاتصال."]),
               ("متى يناسبك السحابي؟", ["إن كانت لديك فروع كثيرة وتريد متابعتها كلها من هاتفك، وكان الإنترنت عندك مستقرًا. عيبه أن انقطاع الإنترنت قد يوقف البيع في بعض البرامج."]),
               ("الحل الوسط", ["بعض البرامج تجمع الاثنين: تعمل على الشبكة الداخلية دون إنترنت، وتزامن مع السحابة عند توفره للتقارير على الهاتف والنسخ الاحتياطي والفروع. هذا ما يفعله Trio: باقة أوفلاين تعمل دون إنترنت تمامًا، وباقة أونلاين تضيف المتابعة من الهاتف والفروع والمتجر الإلكتروني."]),
               ("النسخ الاحتياطي", ["في الأوفلاين تأكد أن البرنامج يأخذ نسخة احتياطية تلقائيًا، ويفضَّل نسخة خارج الجهاز. ضياع جهاز واحد دون نسخة يعني ضياع سنوات من الحسابات."])]),
    dict(slug="cashier-shift-closing", date="2026-12-16", title="كيف تقفل وردية الكاشير وتعرف سبب العجز في الدرج؟",
         desc="خطوات قفل وردية الكاشير بطريقة صحيحة: العد، ومقارنة المتوقع بالفعلي، وأسباب العجز والزيادة الشائعة، وكيف يمنع البرنامج أغلبها.",
         body=[("ما هي الوردية؟", ["الوردية هي فترة عمل كاشير واحد على درج واحد: تبدأ بمبلغ افتتاحي (الفكة) وتنتهي بعدّ الدرج. الفرق بين ما يجب أن يكون في الدرج وما فيه فعلًا هو العجز أو الزيادة."]),
               ("خطوات القفل", ["1) أوقف البيع على الجهاز. 2) عُدّ النقدية حسب الفئات. 3) أدخل العدد في البرنامج. 4) قارن بالمتوقع: الافتتاحي + المبيعات النقدية + المقبوضات − المرتجعات النقدية − المصروفات من الدرج. 5) اطبع تقرير الوردية ووقّع عليه."]),
               ("أسباب العجز الشائعة", ["مرتجع نقدي لم يُسجَّل، أو مصروف دُفع من الدرج دون تسجيل، أو خصم أُعطي بعد طباعة الفاتورة، أو بيع بالبطاقة سُجّل نقدًا، أو خطأ في الفكة."]),
               ("كيف يمنعها البرنامج؟", ["تسجيل كل مصروف من الدرج على حساب مصروفات محدد، واشتراط موافقة المالك على المرتجع والخصم فوق الحد، ومنع تعديل الفاتورة بعد إصدارها، وتقرير وردية يوضح كل حركة. في Trio تظهر كل هذه الحركات في تقرير الوردية، ويصل ملخصها للمالك."])]),
    dict(slug="microsoft-rms-alternative", date="2026-12-16", title="بديل Microsoft Dynamics RMS: كيف تنتقل بعد توقف دعمه؟",
         desc="انتهى دعم Microsoft Dynamics RMS. ما المخاطر إذا استمررت عليه، وكيف تنقل الأصناف والباركود والأرصدة والعملاء إلى برنامج حديث دون إعادة إدخال.",
         body=[("ماذا حدث لـ RMS؟", ["أوقفت مايكروسوفت تطوير Dynamics RMS وانتهى دعمه الرسمي، فلا تحديثات ولا إصلاحات أمنية. ما زال يعمل عند كثيرين، لكنه يعتمد على إصدارات قديمة من ويندوز وSQL Server."]),
               ("مخاطر الاستمرار", ["توقفه بعد تحديث ويندوز، وصعوبة إيجاد فني له، وعدم دعمه للعربية جيدًا، وغياب الربط مع المتاجر الإلكترونية وشركات الشحن ومنصات التوصيل، وعدم وجود متابعة من الهاتف."]),
               ("ماذا تنقل؟", ["الأصناف بأقسامها وفئاتها، والباركود والأسماء البديلة، وأسعار البيع والتكلفة، وحد الطلب، والكميات الحالية كرصيد أول المدة، والعملاء بأرصدتهم وحدود ائتمانهم، والموردين."]),
               ("كيف يتم النقل إلى Trio؟", ["على جهاز RMS تشغّل أداة تصدير صغيرة تقرأ قاعدة البيانات دون أي تعديل فيها، وتضع ملفًا واحدًا على سطح المكتب. ترفعه في Trio فتظهر معاينة بكل ما سيُنقل وأي أخطاء، ثم تحفظ كل شيء دفعة واحدة. لا تُنقل فواتير البيع القديمة، ويبقى RMS كما هو للرجوع إليه."])]),
]


def page(a):
    url = f"{SITE}/blog/{a['slug']}/"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"], "datePublished": a["date"],
          "dateModified": a["date"], "inLanguage": "ar", "mainEntityOfPage": url, "image": f"{SITE}/promo.jpg",
          "author": {"@type": "Organization", "name": "Trio", "url": f"{SITE}/"}, "publisher": {"@id": f"{SITE}/#org", "@type": "Organization", "name": "Trio", "logo": {"@type": "ImageObject", "url": f"{SITE}/logo.png"}}}
    e = html.escape
    secs = "".join(f"<h2>{e(h)}</h2>" + "".join(f"<p>{e(p)}</p>" for p in ps) for h, ps in a["body"])
    more = "".join(f'<a href="/blog/{o["slug"]}/">{e(o["title"])}</a>' for o in ARTICLES if o is not a)
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><script>if(location.hostname==="trioerp.pages.dev")location.replace("{SITE}"+location.pathname)</script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(a['title'])} | برنامج تريو Trio Business</title>
<meta name="description" content="{e(a['desc'])}"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:title" content="{e(a['title'])}">
<meta property="og:description" content="{e(a['desc'])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/promo.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@700;800&family=IBM+Plex+Sans+Arabic:wght@400;700&display=swap">
<style>{CSS} article p{{margin:0 0 12px}} article h2{{font-size:23px;margin:30px 0 10px}} .meta{{color:#c9d7e7;font-size:15px}}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>
<header><div class="in"><nav><a class="logo" href="/"><img src="/img/i-160bdf9b.webp" alt="Trio" width="38" height="38">Trio</a><a class="btn gold" href="/business/#order">اطلب الآن</a></nav>
<div class="hero" style="padding-bottom:34px"><p class="meta"><a href="/blog/">مقالات Trio</a> · {a['date']}</p><h1>{e(a['title'])}</h1><p>{e(a['desc'])}</p></div></div></header>
<main class="in"><article>{secs}</article>
<div class="cta"><h2>جرّب Trio بنفسك</h2><p>برنامج كاشير ومخازن وحسابات يعمل دون إنترنت — جرّبه في المتصفح الآن.</p><a class="btn gold" href="/demo/">جرّب الآن</a><a class="btn line" href="/business/#plans">الباقات</a></div>
<h2>مقالات أخرى</h2><div class="more">{more}</div></main><footer class="in">© Trio — <a href="/">الرئيسية</a> · <a href="/blog/">المقالات</a></footer></body></html>
"""


def index():
    e = html.escape
    cards = "".join(f'<a class="card" href="/blog/{a["slug"]}/" style="text-decoration:none"><h3>{e(a["title"])}</h3><p>{e(a["desc"])}</p></a>' for a in ARTICLES)
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>مقالات Trio — دليل اختيار وإدارة برامج الكاشير والمخازن | برنامج تريو</title><meta name="description" content="مقالات عملية لأصحاب المنشآت: اختيار برنامج الكاشير، وقفل الورديات، والانتقال من الأنظمة القديمة.">
<link rel="canonical" href="{SITE}/blog/"><style>{CSS}</style></head><body>
<header><div class="in"><nav><a class="logo" href="/"><img src="/img/i-160bdf9b.webp" alt="Trio" width="38" height="38">Trio</a><a class="btn gold" href="/business/#order">اطلب الآن</a></nav>
<div class="hero"><h1>مقالات Trio</h1><p>دليل عملي لإدارة منشأتك وبرنامجها.</p></div></div></header><main class="in"><div class="grid" style="margin-top:30px">{cards}</div></main>
<footer class="in">© Trio — <a href="/">الرئيسية</a></footer></body></html>
"""


if __name__ == "__main__":
    for a in ARTICLES:
        d = ROOT / "blog" / a["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(chrome(page(a), "ar", "/blog/" + a["slug"] + "/"), encoding="utf-8")
    (ROOT / "blog" / "index.html").write_text(chrome(index(), "ar", "/blog/"), encoding="utf-8")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    sm = re.sub(r"\s*<url><loc>[^<]*/blog/[^<]*</loc>.*?</url>", "", sm, flags=re.S)
    add = f"<url><loc>{SITE}/blog/</loc><lastmod>{dt.date.today()}</lastmod><priority>0.6</priority></url>\n" + "".join(
        f"<url><loc>{SITE}/blog/{a['slug']}/</loc><lastmod>{a['date']}</lastmod><priority>0.7</priority></url>\n" for a in ARTICLES)
    (ROOT / "sitemap.xml").write_text(sm.replace("</urlset>", add + "</urlset>"), encoding="utf-8")
    print(len(ARTICLES), "articles")
