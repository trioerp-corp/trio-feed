"""The thank-you page (site/thanks/, en/thanks/, fr/thanks/): after the order is sent on WhatsApp, and back from a card payment.
Also hooks the home pages to it. Run: python tools/make_thanks.py"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from make_seo_pages import CSS, ROOT  # noqa: E402
from trio_ui import chrome  # noqa: E402

DL = "https://github.com/trioerp-corp/trio-feed/releases/latest/download/Trio-Setup.exe"
WA = "201228827915"
T = {
    "ar": dict(dir="rtl", home="/business/", t="شكرًا لطلبك — Trio", h="شكرًا لطلبك 🎉",
               p="أُرسل طلبك عبر واتساب. سيتواصل معك فريق Trio لتأكيد التفاصيل وموعد التثبيت.",
               again="لم يُفتح واتساب؟ أرسل الطلب مرة أخرى", next="ماذا يحدث بعد ذلك؟",
               steps=["نراجع طلبك ونتواصل معك لتأكيد الباقة وعدد الأجهزة.", "نثبّت البرنامج على أجهزتك ونجهّزه على نشاطك، مع تدريب على الاستخدام.",
                      "تبدأ البيع، ونبقى معك للدعم والتحديثات."],
               wait="حتى نتواصل معك", demo="جرّب البرنامج الآن", back="العودة إلى الموقع", follow="تابعنا",
               paid="✔ تم الدفع — شكرًا لاختيارك Trio", pend="⏳ جارٍ تأكيد الدفع…",
               fail="❌ لم يكتمل الدفع — لم يُخصم منك شيء. حاول مرة أخرى أو أرسل الطلب عبر واتساب.",
               oid="رقم طلبك", psteps=["نزّل البرنامج على كمبيوتر المنشأة وشغّله.", "في أول شاشة اختر «اشتريت البرنامج عبر الإنترنت؟» واكتب رقم الطلب."],
               dl="⬇ نزّل البرنامج", ask="راسلنا على واتساب", paidmsg="دفعت عبر الإنترنت — رقم الطلب "),
    "en": dict(dir="ltr", home="/en/business/", t="Thank you for your order — Trio", h="Thank you for your order 🎉",
               p="Your order was sent on WhatsApp. The Trio team will contact you to confirm the details and the installation time.",
               again="WhatsApp didn't open? Send the order again", next="What happens next?",
               steps=["We review your order and contact you to confirm the plan and the number of computers.",
                      "We install the program on your computers, set it up for your business and train you.",
                      "You start selling — we stay with you for support and updates."],
               wait="Until we contact you", demo="Try the program now", back="Back to the site", follow="Follow us",
               paid="✔ Payment received — thank you for choosing Trio", pend="⏳ Confirming the payment…",
               fail="❌ The payment did not complete — nothing was charged. Try again or send the order on WhatsApp.",
               oid="Your order number", psteps=["Download the program on the business computer and run it.",
                                                "On the first screen choose «Bought online?» and type the order number."],
               dl="⬇ Download the program", ask="Message us on WhatsApp", paidmsg="I paid online — order "),
    "fr": dict(dir="ltr", home="/fr/business/", t="Merci pour votre commande — Trio", h="Merci pour votre commande 🎉",
               p="Votre commande a été envoyée sur WhatsApp. L'équipe Trio vous contactera pour confirmer les détails et la date d'installation.",
               again="WhatsApp ne s'est pas ouvert ? Renvoyez la commande", next="Et ensuite ?",
               steps=["Nous étudions votre commande et vous contactons pour confirmer la formule et le nombre d'ordinateurs.",
                      "Nous installons le programme, le configurons pour votre activité et vous formons.",
                      "Vous commencez à vendre — nous restons à vos côtés pour le support et les mises à jour."],
               wait="En attendant notre appel", demo="Essayez le programme", back="Retour au site", follow="Suivez-nous",
               paid="✔ Paiement reçu — merci d’avoir choisi Trio", pend="⏳ Confirmation du paiement…",
               fail="❌ Le paiement n'a pas abouti — rien n'a été débité. Réessayez ou envoyez la commande sur WhatsApp.",
               oid="Votre numéro de commande", psteps=["Téléchargez le programme sur l'ordinateur de l'établissement et lancez-le.",
                                                       "Au premier écran choisissez « Acheté en ligne ? » et saisissez le numéro de commande."],
               dl="⬇ Télécharger le programme", ask="Écrivez-nous sur WhatsApp", paidmsg="J'ai payé en ligne — commande "),
}

JS = """(function(){var q=new URLSearchParams(location.search),id=q.get("order"),st=q.get("st"),$=function(i){return document.getElementById(i)};
try{var w=sessionStorage.getItem("trio_wa");if(w&&/^https:\\/\\/wa\\.me\\//.test(w))$("again").href=w}catch(e){}
if(!id||!/^ACC-[A-Z0-9]{6}$/.test(id))return;
var h=document.querySelector("#top h1"),p=document.querySelector("#top p");$("waBox").hidden=true;
if(st==="failed"){h.textContent=@FAIL@;p.textContent="";return}
$("again").hidden=true;h.textContent=st==="paid"?@PAID@:@PEND@;p.textContent="";
var b=$("paidBox");b.hidden=false;b.innerHTML=@OID@+" <b class=id>"+id+"</b>"+@PSTEPS@+"<a class='btn gold' href='@DL@'>"+@DLT@+"</a><a class='btn brand' target=_blank rel=noopener href='https://wa.me/@WA@?text="+encodeURIComponent(@PAIDMSG@+id)+"'>"+@ASK@+"</a>";})();"""


def page(lg, x):
    e, pre = html.escape, "" if lg == "ar" else "/" + lg
    css = CSS if lg == "ar" else CSS.replace("direction:rtl", "direction:ltr").replace("margin:4px 0 4px 10px", "margin:4px 10px 4px 0")
    j = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731
    js = (JS.replace("@FAIL@", j(x["fail"])).replace("@PAID@", j(x["paid"])).replace("@PEND@", j(x["pend"])).replace("@OID@", j("<p>" + e(x["oid"]) + ":"))
          .replace("@PSTEPS@", j("</p><ol>" + "".join(f"<li>{e(s)}</li>" for s in x["psteps"]) + "</ol>")).replace("@DLT@", j(e(x["dl"])))
          .replace("@ASK@", j(e(x["ask"]))).replace("@PAIDMSG@", j(x["paidmsg"])).replace("@DL@", DL).replace("@WA@", WA))
    steps = "".join(f"<li>{e(s)}</li>" for s in x["steps"])
    return f"""<!doctype html><html lang="{lg}" dir="{x['dir']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>{e(x['t'])}</title><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@700;800&family=IBM+Plex+Sans+Arabic:wght@400;700&display=swap">
<style>{css} ol{{padding-inline-start:22px}} ol li{{margin-bottom:8px}} .id{{font-size:22px;letter-spacing:1px;direction:ltr;display:inline-block}}</style></head><body>
<header><div class="in"><nav><a class="logo" href="{x['home']}"><img src="/img/i-160bdf9b.webp" alt="Trio" width="38" height="38">Trio</a></nav>
<div class="hero" id="top"><h1>{e(x['h'])}</h1><p>{e(x['p'])}</p><a class="btn line" id="again" href="https://wa.me/{WA}" target="_blank" rel="noopener">{e(x['again'])}</a></div></div></header>
<main class="in"><div id="paidBox" hidden class="card" style="margin-top:26px"></div>
<section id="waBox"><h2>{e(x['next'])}</h2><ol class="card">{steps}</ol></section>
<h2>{e(x['wait'])}</h2><a class="btn gold" href="/demo/">{e(x['demo'])}</a><a class="btn brand" href="{x['home']}">{e(x['back'])}</a>
<p style="margin-top:22px">{e(x['follow'])}: <a href="https://www.instagram.com/trio.erp/" rel="noopener">Instagram</a> · <a href="https://www.facebook.com/profile.php?id=61596978482933" rel="noopener">Facebook</a></p></main>
<footer class="in">© Trio</footer><script>{js}</script></body></html>
"""


def hook(lg):
    pre = "" if lg == "ar" else "/" + lg
    hp = ROOT / ((pre.strip("/") + "/") if pre else "") / "business" / "index.html"  # the product page (the root is the company)
    s = hp.read_text(encoding="utf-8")
    if "trio_wa" in s:
        return
    a = '  // back from Paymob: ?order=ACC-XXXXXX&st=paid\n  (function () {\n    const q = new URLSearchParams(location.search), id = q.get("order");\n    if (!id || !/^ACC-[A-Z0-9]{6}$/.test(id)) return;\n'
    assert a in s, lg
    h = (f'  // the thank-you page after sending the order (WhatsApp opens in its own tab or app)\n'
         f'  $("wa").addEventListener("click", () => {{ try {{ sessionStorage.setItem("trio_wa", $("wa").href); }} catch (e) {{}} setTimeout(() => {{ location.href = "{pre}/thanks/?via=wa"; }}, 600); }});\n')
    s = s.replace(a, h + a + f'    location.replace("{pre}/thanks/" + location.search); return;\n', 1)
    hp.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    for lg, x in T.items():
        d = ROOT / (lg + "/thanks" if lg != "ar" else "thanks")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(chrome(page(lg, x), lg, "/thanks/"), encoding="utf-8")
        hook(lg)
    print("ok")
