"""Shared header, footer, fonts and icons of the Trio site (Dec 2026 redesign), used by every page generator.
chrome() moves an older page onto the new header and footer."""
import html
import re
from urllib.parse import quote

E = html.escape
WA = "201228827915"
SAME = ["https://www.instagram.com/trio.erp/", "https://www.facebook.com/profile.php?id=61596978482933"]
LABELS = {"ar": dict(menu="القائمة", signin="تسجيل الدخول", me="حسابي"), "en": dict(menu="Menu", signin="Sign in", me="My account"),
          "fr": dict(menu="Menu", signin="Se connecter", me="Mon compte")}


def wa(text):
    return f"https://wa.me/{WA}?text=" + quote(text)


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
    "ar": dict(nav=["Trio Business", "Trio ERP", "Trio Plan", "الخدمات المالية", "أداة التحليل", "توقعات الكرة"], start="ابدأ مجانًا",
               fcols=[("المنتجات", [("Trio Business", "/business/"), ("Trio ERP", "/erp/"), ("Trio Plan", "/plan/"), ("أداة التحليل", "/tools/")]),
                      ("الخدمات", [("الخدمات المالية", "/services/"), ("تحليل البيانات", "/services/"), ("توقعات الكرة", "/football/")]),
                      ("الشركة", [("المدونة", "/blog/"), ("انضم كمندوب", "/account/"), ("حسابي", "/account/")]),
                      ("الدعم", [("01228827915", "WA"), ("01121460640", "https://wa.me/201121460640"), ("trioerp.corp@gmail.com", "mailto:trioerp.corp@gmail.com"), ("الشروط", "/terms/"), ("الخصوصية", "/privacy/")])],
               legal="© 2026 Trio. جميع الحقوق محفوظة."),
    "en": dict(nav=["Trio Business", "Trio ERP", "Trio Plan", "Financial services", "Analysis tool", "Football"], start="Get started",
               fcols=[("Products", [("Trio Business", "/business/"), ("Trio ERP", "/erp/"), ("Trio Plan", "/plan/"), ("Analysis tool", "/tools/")]),
                      ("Services", [("Financial services", "/services/"), ("Data analysis", "/services/"), ("Football forecasts", "/football/")]),
                      ("Company", [("Blog", "/blog/"), ("Become a rep", "/account/"), ("My account", "/account/")]),
                      ("Support", [("+20 122 882 7915", "WA"), ("+20 112 146 0640", "https://wa.me/201121460640"), ("trioerp.corp@gmail.com", "mailto:trioerp.corp@gmail.com"), ("Terms", "/terms/"), ("Privacy", "/privacy/")])],
               legal="© 2026 Trio. All rights reserved."),
    "fr": dict(nav=["Trio Business", "Trio ERP", "Trio Plan", "Services financiers", "Outil d’analyse", "Football"], start="Essai gratuit",
               fcols=[("Produits", [("Trio Business", "/business/"), ("Trio ERP", "/erp/"), ("Trio Plan", "/plan/"), ("Outil d’analyse", "/tools/")]),
                      ("Services", [("Services financiers", "/services/"), ("Analyse de données", "/services/"), ("Pronostics football", "/football/")]),
                      ("Entreprise", [("Blog", "/blog/"), ("Devenir commercial", "/account/"), ("Mon compte", "/account/")]),
                      ("Assistance", [("+20 122 882 7915", "WA"), ("+20 112 146 0640", "https://wa.me/201121460640"), ("trioerp.corp@gmail.com", "mailto:trioerp.corp@gmail.com"), ("Conditions", "/terms/"), ("Confidentialité", "/privacy/")])],
               legal="© 2026 Trio. Tous droits réservés."),
}
ARONLY = ("/blog/",)  # pages that exist in Arabic only

def nav(lg, x, on, path, account=False):
    x = x or LABELS[lg]
    pre = "" if lg == "ar" else "/" + lg
    u = UI[lg]
    keys = ["business", "erp", "plan", "services", "tools", "football"]
    hrefs = [f"{pre}/business/", f"{pre}/erp/", f"{pre}/plan/", f"{pre}/services/", f"{pre}/tools/", f"{pre}/football/"]
    links = "".join(f'<a href="{h}"{" class=on" if k == on else ""}>{E(t)}</a>' for h, k, t in zip(hrefs, keys, u["nav"]))
    if account:  # the account page switches language with ?lang= and rewrites links marked data-p itself
        links = "".join(f'<a href="{h}" data-p="{h[len(pre):]}"{" class=on" if k == on else ""}>{E(t)}</a>' for h, k, t in zip(hrefs, keys, u["nav"]))
        lng = "".join(f'<a href="/account/?lang={l}"{" class=on" if l == lg else ""} hreflang="{l}">{n}</a>' for l, n in (("ar", "ع"), ("en", "EN"), ("fr", "FR")))
    else:
        lng = "".join(f'<a href="{"" if l == "ar" else "/" + l}{path}"{" class=on" if l == lg else ""} hreflang="{l}">{n}</a>' for l, n in (("ar", "ع"), ("en", "EN"), ("fr", "FR")))
    q = "" if lg == "ar" else f"lang={lg}"
    return (f'<header class="tnav"><div class="tin"><a class="tlogo" href="{pre}/"><img src="/img/i-160bdf9b.webp" alt="Trio" width="34" height="34">Trio</a>'
            f'<nav class="tlinks" aria-label="Trio">{links}</nav><div class="tact"><span class="lng">{lng}</span>'
            f'<a id="acctLink" class="tsign" data-me="{E(x["me"])}" href="/account/{"?" + q if q else ""}">{E(x["signin"])}</a>'
            f'<a class="tb dark tstart" href="/account/?new=1{"&" + q if q else ""}">{E(u["start"])}</a>'
            f'<button class="tburger" type="button" aria-label="{E(x["menu"])}" aria-expanded="false" onclick="var h=this.closest(\'.tnav\');h.classList.toggle(\'open\');this.setAttribute(\'aria-expanded\',h.classList.contains(\'open\'))">{ico("menu", "ti s")}</button></div></div></header>')


def foot(x, lg=None):
    x = x or {"dir": "rtl" if lg == "ar" else "ltr"}
    lg = lg or {"rtl": "ar"}.get(x["dir"]) or ("fr" if x.get("signin") == "Se connecter" else "en")
    u, pre = UI[lg], ("" if lg == "ar" else "/" + lg)
    def href(h):
        if h == "WA":
            return wa("Trio")
        if h.startswith(("tel:", "mailto:", "https:")) or h in ARONLY or h == "/account/":
            return h + (f"?lang={lg}" if h == "/account/" and lg != "ar" else "")
        return pre + h
    def link(n, h):
        ltr = ' dir="ltr"' if h.startswith(("mailto:", "https://wa", "tel:")) or h == "WA" else ""
        return f'<a href="{href(h)}"{ltr}>{E(n)}</a>'
    cols = "".join(f'<div><h5>{E(t)}</h5>{"".join(link(n, h) for n, h in l)}</div>' for t, l in u["fcols"])
    return (f'<footer class="tfoot"><div class="tin"><a class="tlogo" href="{pre}/"><img src="/img/i-160bdf9b.webp" alt="" width="34" height="34">Trio</a><div class="tfc">{cols}</div>'
            f'<p class="tlegal"><span>{E(u["legal"])}</span><span><a href="{SAME[0]}" rel="noopener me">Instagram</a> · <a href="{SAME[1]}" rel="noopener me">Facebook</a></span></p></div></footer></body></html>\n')


FONTLINK = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f}&display=swap"><link rel="stylesheet" href="/assets/trio.css?v=3"><link rel="stylesheet" href="/assets/trio-legacy.css?v=1">')


def chrome(page, lg, path, on=None):
    """Put an older page on the new fonts, header and footer. The old <header> (with a .hero inside) becomes the
    new header plus a dark title band; the old <footer> becomes the new footer."""
    page = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com/css2\?[^"]*">', "", page)
    page = page.replace("</head>", FONTLINK.format(f=FONTS[lg]) + ("" if "/assets/acct.js" in page else '<script src="/assets/acct.js?v=2" defer></script>')
                        + ("" if "/assets/lang.js" in page else '<script src="/assets/lang.js?v=3" defer></script>') + "</head>", 1)
    m = re.search(r"<header>.*?</header>", page, flags=re.S)
    if m:
        hero = re.search(r'<div class="hero"([^>]*)>(.*)</div>\s*</div>\s*</header>$', m.group(0), flags=re.S)
        band = f'<section class="thero"{hero.group(1)}><div class="tin">{hero.group(2)}</div></section>' if hero else ""
        page = page[:m.start()] + nav(lg, None, on, path) + band + page[m.end():]
    page = re.sub(r"<footer[^>]*>.*?</footer>", lambda _: foot(None, lg)[: -len("</body></html>\n")], page, count=1, flags=re.S)
    return page


def refresh(page, lg, path, on=None, account=False):
    """Swap an already converted hand-made page's header and footer for the current ones."""
    page = re.sub(r'<header class="tnav">.*?</header>', lambda _: nav(lg, None, on, path, account=account), page, count=1, flags=re.S)
    return re.sub(r'<footer class="tfoot">.*?</footer>', lambda _: foot(None, lg)[: -len("</body></html>\n")], page, count=1, flags=re.S)


STATIC = [(lg, f"{pg}/", pg.split("/")[0] if pg == "business" else None) for lg in ("ar", "en", "fr") for pg in ("business", "privacy", "terms", "refund")]

if __name__ == "__main__":  # python tools/trio_ui.py — refresh the hand-made pages after a header or footer change
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent / "site"
    for lg, path, on in STATIC:
        f = root / ("" if lg == "ar" else lg) / path / "index.html"
        f.write_text(refresh(f.read_text(encoding="utf-8"), lg, "/" + path, on), encoding="utf-8")
    f = root / "account" / "index.html"
    f.write_text(refresh(f.read_text(encoding="utf-8"), "ar", "/account/", None, account=True), encoding="utf-8")
    print("ok")
