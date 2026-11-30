"""1.26.2 — the program's words follow the business (formal Arabic).

The source says «المنشأة» (and «المالك»); an Arabic page shows the business's own noun instead: «المتجر»، «الصيدلية»،
«المطعم»، «المقهى»، «المخبز»، «الصالة»، «العيادة»، «المركز». In a clinic the till role «الكاشير» reads «موظف الاستقبال».
English / French keep the neutral «business» / «établissement» (core/locale/strings.json)."""
import re

A = "ء-ي"
NB, NA = f"(?<![{A}])", f"(?![{A}])"
# key → (definite, indefinite, with «ك», feminine)
NOUNS = {
    "store": ("المتجر", "متجر", "متجرك", False), "pharmacy": ("الصيدلية", "صيدلية", "صيدليتك", True),
    "restaurant": ("المطعم", "مطعم", "مطعمك", False), "cafe": ("المقهى", "مقهى", "مقهاك", False),
    "bakery": ("المخبز", "مخبز", "مخبزك", False), "hall": ("الصالة", "صالة", "صالتك", True),
    "clinic": ("العيادة", "عيادة", "عيادتك", True), "center": ("المركز", "مركز", "مركزك", False),
}
FOOD = {"cafe": "cafe", "juice": "cafe", "bakery": "bakery"}


def noun_key(s):
    """Which noun fits this business; None = not set up yet (the neutral «المنشأة» stays)."""
    from .activities import current

    if not getattr(s, "setup_done", True):
        return None
    try:
        key = (current(s) or {}).get("key") or ""
    except Exception:  # noqa: BLE001
        key = ""
    if s.business == "clinic":
        return "center" if key == "physio" else "clinic"
    if s.business == "gaming":
        return "hall"
    if s.business == "cafe":
        return FOOD.get(key, "restaurant")
    if key == "pharmacy":
        return "pharmacy"
    return "store"


def _rules(k, clinic):
    d, ind, poss, fem = NOUNS[k]
    bare = d[2:]  # «العيادة» → «عيادة» after «لل»
    r = [("لمنشأتك", "ل" + poss), ("بمنشأتك", "ب" + poss), ("ومنشأتك", "و" + poss), ("منشأتك", poss),
         ("وللمنشأة", "ولل" + bare), ("للمنشأة", "لل" + bare), ("بالمنشأة", "ب" + d), ("والمنشأة", "و" + d), ("فالمنشأة", "ف" + d),
         ("المنشأة", d), ("لمنشأة", "ل" + ind), ("منشأة", ind)]
    out = [(re.compile(NB + a + NA), b) for a, b in r]
    if not fem:  # the source agrees with the feminine «المنشأة»
        for a, b in [(f"هذه {d}", f"هذا {d}"), (f"{d} نفسها", f"{d} نفسه"), (f"{d} متصلة", f"{d} متصل"), (f"{d} غير مسجّلة", f"{d} غير مسجّل"),
                     (f"كانت {poss}", f"كان {poss}"), (f"{poss} وحدها", f"{poss} وحده"), (f"{d} وهاتفها", f"{d} وهاتفه"), (f"تدفعه {d}", f"يدفعه {d}")]:
            out.append((re.compile(re.escape(a) + NA), b))
    if clinic:
        for a, b in [("الكاشيرات", "موظفو الاستقبال"), ("كاشيرات", "موظفو استقبال"), ("للكاشير", "لموظف الاستقبال"),
                     ("والكاشير", "وموظف الاستقبال"), ("بالكاشير", "بموظف الاستقبال"), ("الكاشير", "موظف الاستقبال"), ("كاشير", "موظف استقبال")]:
            out.append((re.compile(NB + a + NA), b))
    return out


_CACHE = {}
# what the person typed stays as typed: input values, text areas, scripts' data blocks are not reworded
_KEEP = re.compile(r'(value="[^"]*"|<textarea\b.*?</textarea>|<script type="application/json".*?</script>)', re.S | re.I)


def localize_ar(html, s):
    k = noun_key(s)
    if not k:
        return html
    clinic = s.business == "clinic"
    rules = _CACHE.get((k, clinic))
    if rules is None:
        rules = _CACHE[(k, clinic)] = _rules(k, clinic)
    parts = _KEEP.split(html)
    for i in range(0, len(parts), 2):
        t = parts[i]
        if "منشأ" not in t and not (clinic and "كاشير" in t):
            continue
        for rx, b in rules:
            t = rx.sub(b, t)
        parts[i] = t
    return "".join(parts)
