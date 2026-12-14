"""1.28 moving a shop from Microsoft Dynamics RMS (no longer supported by Microsoft) to Trio in one step.

On the RMS computer the owner runs «Trio-RMS-Export.bat» (downloaded from this page): it finds the RMS database (Windows sign-in,
read only) and writes its tables as CSV files in «Trio-RMS.zip» on the desktop. Here he uploads the zip: items (category from the
RMS department / category, barcode from the item code or its aliases, price, cost, reorder point, quantity on hand as the opening
stock), customers (with their account balance and credit limit) and suppliers go through the same checks as the Excel import,
with a preview, and are saved all or nothing.
"""
import csv
import datetime as dt
import io
import json
import re
import secrets
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from . import imports as IM

TABLES = ("item", "department", "category", "supplier", "customer", "alias")
TOOL = Path(__file__).with_name("rms_tool.ps1.txt")
WORK = Path(settings.BASE_DIR) / "data" / "rms-import"
MAX_TOTAL = 100 * 1024 * 1024
TOOL_TEXT = {
    "ar": ("لم يُعثر على قاعدة بيانات RMS على هذا الجهاز.`nشغّل الأداة على جهاز RMS الرئيسي (الذي عليه SQL Server) بمستخدم ويندوز يفتح RMS.",
           "تم التصدير ✔`n`n", "`n`nارفع هذا الملف في Trio من صفحة «الاستيراد من RMS»:`n"),
    "en": ("No RMS database was found on this computer.`nRun the tool on the main RMS computer (the one with SQL Server) as a Windows user who opens RMS.",
           "Export done ✔`n`n", "`n`nUpload this file in Trio, page «Import from RMS»:`n"),
    "fr": ("Aucune base de données RMS n'a été trouvée sur cet ordinateur.`nLancez l'outil sur l'ordinateur RMS principal (celui qui a SQL Server) avec un utilisateur Windows qui ouvre RMS.",
           "Exportation terminée ✔`n`n", "`n`nTéléversez ce fichier dans Trio, page « Importation depuis RMS » :`n"),
}


def _can(request):
    u = request.user
    # 1.28.1: the move posts opening stock and opening balances — the item / partner rights alone are not enough
    if not (u.is_superuser or all(u.has_perm(p) for p in ("inventory.add_item", "ledger.add_partner", "inventory.add_stockmove",
                                                          "ledger.add_journalentry"))):
        raise PermissionDenied


def _dec(v):
    s = str(v if v is not None else "").strip().replace("٫", ".").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    if not s:
        return None
    try:
        d = Decimal(s.replace(",", "") if s.count(".") == 1 else s.replace(",", "."))
    except InvalidOperation:
        return None
    return d if d.is_finite() else None


def _csv(raw):
    for enc in ("utf-8-sig", "utf-16", "cp1256"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValidationError("ملف غير مقروء — استخدم ملف أداة التصدير كما هو")
    rd = csv.DictReader(io.StringIO(txt))
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in rd]


def read_tables(files):
    """{table: [row dict with lower-case keys]} from the uploaded zip or CSV files."""
    out = {}

    budget = [MAX_TOTAL]

    def stem_of(name):
        return re.sub(r"\.csv$", "", Path(name).name.lower())

    def take(name, raw):
        if stem_of(name) in TABLES:
            out[stem_of(name)] = _csv(raw)

    for f in files:
        if getattr(f, "size", 0) and f.size > MAX_TOTAL:
            raise ValidationError("الملف أكبر من المسموح (100 ميجا)")
        data = f.read(MAX_TOTAL + 1)
        if len(data) > MAX_TOTAL:
            raise ValidationError("الملف أكبر من المسموح (100 ميجا)")
        if f.name.lower().endswith(".zip"):
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    infos = z.infolist()
                    if len(infos) > 50:
                        raise ValidationError("الملف المضغوط فيه ملفات كثيرة — ارفع ملف أداة التصدير كما هو")
                    for i in infos:  # 1.28.1: only the wanted tables, within one total size — never a «zip bomb»
                        if not i.filename.lower().endswith(".csv") or stem_of(i.filename) not in TABLES:
                            continue
                        budget[0] -= i.file_size
                        if budget[0] < 0:
                            raise ValidationError("بيانات RMS أكبر من المسموح (100 ميجا) — تواصل مع الدعم")
                        with z.open(i) as fh:
                            raw = fh.read(i.file_size + 1)
                        if len(raw) > i.file_size:
                            raise ValidationError("ملف مضغوط تالف — شغّل أداة التصدير مرة أخرى")
                        take(i.filename, raw)
            except zipfile.BadZipFile:
                raise ValidationError("ملف مضغوط تالف — شغّل أداة التصدير مرة أخرى")
        elif f.name.lower().endswith(".csv"):
            take(f.name, data)
    if "item" not in out:
        raise ValidationError("لم أجد جدول الأصناف (Item.csv) — ارفع الملف Trio-RMS.zip الذي تصنعه أداة التصدير")
    return out


def _unique(name, key, seen):
    n = re.sub(r"\s+", " ", name).strip()[:140]
    if n.lower() in seen:
        n = f"{n} ({key})"[:150]
    seen.add(n.lower())
    return n


def convert(t):
    """RMS tables → the Excel import's rows: (items, customers, suppliers, notes)."""
    names = lambda tab, f="name": {r.get("id"): r.get(f, "") for r in t.get(tab, [])}  # noqa: E731
    dept, cat = names("department"), names("category")
    aliases = {}
    for a in t.get("alias", []):
        aliases.setdefault(a.get("itemid"), []).append(a.get("alias", ""))
    items, notes, seen, neg, skipped = [], [], set(), 0, 0
    for n, r in enumerate(t["item"], 2):
        qty = _dec(r.get("quantity")) or Decimal(0)
        if r.get("inactive") in ("1", "True", "true") and qty <= 0:
            skipped += 1
            continue
        nm = r.get("description") or r.get("extendeddescription") or ""
        look = r.get("itemlookupcode", "").strip()
        if not nm.strip():
            nm = look
        if not nm.strip():
            skipped += 1
            continue
        codes = [look] + aliases.get(r.get("id"), [])
        bc = next((c for c in codes if re.fullmatch(r"\d{8,14}", c or "")), "")
        if qty < 0:
            neg += 1
        cost = _dec(r.get("cost"))
        items.append(dict(rown=n, code=look if 0 < len(look) <= 20 else "", name=_unique(nm, look or n, seen),
                          category=(cat.get(r.get("categoryid")) or dept.get(r.get("departmentid")) or "أخرى").strip()[:80] or "أخرى",
                          unit=(r.get("unitofmeasure") or "").strip()[:20], barcode=bc, cost=cost if cost is not None else Decimal(0),
                          price=_dec(r.get("price")), reorder=max(_dec(r.get("reorderpoint")) or Decimal(0), Decimal(0)),
                          qty=qty if qty > 0 else None))
    if neg:
        notes.append(f"{neg} صنف رصيده بالسالب في RMS — يبدأ في Trio بصفر، صحّحه بالجرد")
    if skipped:
        notes.append(f"{skipped} صنف موقوف وبلا رصيد أو بلا اسم — لم يُنقل")
    custs, seen = [], set()
    for n, r in enumerate(t.get("customer", []), 2):
        nm = r.get("company") or " ".join(x for x in (r.get("firstname"), r.get("lastname")) if x)
        if not nm.strip():
            nm = r.get("accountnumber", "")
        if not nm.strip():
            continue
        lim = _dec(r.get("creditlimit"))
        custs.append(dict(rown=n, name=_unique(nm, r.get("accountnumber") or n, seen), phone=(r.get("phonenumber") or "")[:40],
                          limit=lim if lim and lim > 0 else None, balance=_dec(r.get("accountbalance")) or None))
    sups, seen = [], set()
    for n, r in enumerate(t.get("supplier", []), 2):
        nm = r.get("suppliername") or r.get("code") or ""
        if nm.strip():
            sups.append(dict(rown=n, name=_unique(nm, r.get("code") or n, seen), phone=(r.get("phonenumber") or "")[:40], limit=None, balance=None))
    return items, custs, sups, notes


def _run(rows, commit, date):
    items, custs, sups = rows
    out = []
    for label, fn, rs in (("الأصناف", IM.run_items, items), ("الموردين", IM.run_suppliers, sups), ("العملاء", IM.run_customers, custs)):
        if not rs:
            continue
        errs, summary = fn([dict(r) for r in rs], commit, dict(date=date, warehouse=""))
        out.append((label, errs, summary))
    return out


def _dump(rows):
    def enc(v):
        return str(v) if isinstance(v, Decimal) else v
    return json.dumps([[{k: enc(v) for k, v in r.items()} for r in rs] for rs in rows], ensure_ascii=False)


def _load(txt):
    num = {"cost", "price", "reorder", "qty", "limit", "balance"}
    return [[{k: (Decimal(v) if k in num and v is not None else v) for k, v in r.items()} for r in rs] for rs in json.loads(txt)]


@login_required
def tool(request):
    _can(request)
    body = TOOL.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\n", "\r\n")
    from core.i18n_mw import lang_of

    lg = lang_of(request)
    if lg != "ar" and lg in TOOL_TEXT:  # the tool's messages in the program's language
        for ar, other in zip(TOOL_TEXT["ar"], TOOL_TEXT[lg]):
            body = body.replace(ar, other)
        body = body.replace("'RtlReading,RightAlign'", "0")
    resp = HttpResponse(body.encode("utf-8"), content_type="application/octet-stream")
    resp["Content-Disposition"] = 'attachment; filename="Trio-RMS-Export.bat"'
    return resp


@login_required
def page(request):
    _can(request)
    ctx = dict(date=timezone.localdate().isoformat())
    if request.method == "POST" and request.FILES.getlist("files"):
        try:
            items, custs, sups, notes = convert(read_tables(request.FILES.getlist("files")))
        except ValidationError as e:
            messages.error(request, e.messages[0])
            return redirect("import_rms")
        date = dt.date.fromisoformat(request.POST.get("date") or ctx["date"])
        res = _run((items, custs, sups), False, date)
        WORK.mkdir(parents=True, exist_ok=True)
        prev = (request.session.get("rms_import") or {}).get("tok", "")
        if re.fullmatch(r"[0-9a-f]{16}", prev):  # this user's own earlier preview only (1.28.1)
            (WORK / f"{prev}.json").unlink(missing_ok=True)
        import time as _time

        for old in WORK.glob("*.json"):  # previews left for more than a day
            if _time.time() - old.stat().st_mtime > 86400:
                old.unlink(missing_ok=True)
        tok = secrets.token_hex(8)
        (WORK / f"{tok}.json").write_text(_dump((items, custs, sups)), encoding="utf-8")
        request.session["rms_import"] = dict(tok=tok, date=date.isoformat())
        bad = sum(len(e) for _, e, _ in res)
        ctx.update(preview=True, res=res, notes=notes, bad=bad, counts=dict(items=len(items), custs=len(custs), sups=len(sups)),
                   sample=items[:15])
        return render(request, "ui/import_rms.html", ctx)
    if request.method == "POST" and request.POST.get("confirm"):
        st = request.session.pop("rms_import", None)
        f = WORK / f"{(st or {}).get('tok', 'x')}.json"
        if not st or not re.fullmatch(r"[0-9a-f]{16}", st.get("tok", "")) or not f.exists():
            messages.error(request, "انتهت الجلسة — ارفع الملف مرة أخرى")
            return redirect("import_rms")
        rows = _load(f.read_text(encoding="utf-8"))
        try:
            with transaction.atomic():
                res = _run(rows, True, dt.date.fromisoformat(st["date"]))
                for label, errs, _ in res:
                    if errs:
                        raise ValidationError(f"{label} — سطر {errs[0][0]}: {errs[0][1]}")
        except ValidationError as e:
            messages.error(request, "لم يُحفظ شيء — " + e.messages[0])
            return redirect("import_rms")
        finally:
            f.unlink(missing_ok=True)
        messages.success(request, "تم نقل البيانات من RMS ✔ — " + " | ".join(f"{label}: {s}" for label, _, s in res))
        return redirect("shop_items")
    return render(request, "ui/import_rms.html", ctx)
