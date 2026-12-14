"""1.29 «الفحص الذاتي»: once a day (and after each update) the program checks itself at the client, fixes what is safe to fix,
and reports the rest to Trio — so a broken copy or a fault of a version is seen before the client calls.

  files      the program's files against the fingerprints of the installed version (core/release_files.json, written by
             tools/make_update.py). A missing / changed file is put back from that version's package (online), every file
             checked against its fingerprint before it is written.
  database   SQLite quick_check, and the migrations: one not applied is applied (a copy of the database is taken first).
  ledger     every posted entry balanced (debit = credit). Never changed by the program: reported.
  stock      each item's quantity per store against its posted movements, and the item's total against its stores. Reported.
  backup     the last automatic copy younger than 3 days — an old one: a copy is taken now.
  disk       at least 1 GB free where the data lives.
  errors     new errors in data/errors.log since the last check (their kind and place only).

What leaves the shop: the machine code, the version, the business kind and, per check, its code, a count and a short technical
text — never names, amounts, items or customers. The owner sees the full result on «الفحص الذاتي» (/ui/selfcheck/).
Offline (no Trio address): the owner sees a short code to send Trio on WhatsApp.
"""
import datetime as dt
import hashlib
import io
import json
import re
import shutil
import zipfile
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.utils import timezone

ROOT = Path(settings.BASE_DIR)
MANIFEST = ROOT / "core" / "release_files.json"
STATE = ROOT / "data" / "selfcheck.json"
KEEP_TOP = {"data", "backups", "python", "client", ".venv", "staticfiles", ".acc-flash", "window"}
SEV = {"ok": 0, "fixed": 1, "warn": 2, "error": 3}


def _now():
    return timezone.now().isoformat()


def state():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save(st):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=0), encoding="utf-8")
    tmp.replace(STATE)


def R(code, status, msg, n=0, local="", fixed=""):
    """One check's result. `msg` may leave the shop (technical, no client data); `local` is for the owner's eyes only."""
    return dict(c=code, s=status, m=str(msg)[:200], n=int(n), local=str(local)[:2000], fixed=str(fixed)[:300])


# ---------------------------------------------------------------- files
def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def manifest():
    try:
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        return m if isinstance(m, dict) and isinstance(m.get("files"), dict) else None
    except (OSError, ValueError):
        return None


def bad_files(m):
    out = []
    for rel, want in m["files"].items():
        p = ROOT / rel
        if rel.split("/")[0] in KEEP_TOP or ".." in rel.split("/"):
            continue
        if not p.is_file():
            out.append((rel, "missing"))
        elif _sha(p) != want:
            out.append((rel, "changed"))
    return out


def _package(version, fetch=None):
    """The zip of `version` as Trio published it (next to the command channel), or None."""
    from . import feed

    url = feed.feed_url()
    if not url or "/" not in url:
        return None
    zurl = url.rsplit("/", 1)[0] + f"/updates/trio-{version}.zip"
    try:
        data = fetch(zurl) if fetch else feed._get(zurl, limit=300 << 20, timeout=120)
    except Exception:  # noqa: BLE001 — offline
        return None
    return data or None


def restore_files(m, bad, fetch=None):
    """Put back the bad files from the version's package; each one only if it matches its fingerprint. → (fixed, left)"""
    data = _package(m.get("v", ""), fetch)
    if not data:
        return [], bad
    fixed, left = [], []
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        names = set(z.namelist())
    except zipfile.BadZipFile:
        return [], bad
    for rel, why in bad:
        if rel not in names:
            left.append((rel, why))
            continue
        raw = z.read(rel)
        if hashlib.sha256(raw).hexdigest() != m["files"][rel]:
            left.append((rel, why))
            continue
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():  # the changed file is kept aside, never lost
            aside = ROOT / "data" / "selfcheck-aside" / timezone.localdate().isoformat() / rel
            aside.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, aside)
        tmp = p.with_name(p.name + ".trio-new")
        tmp.write_bytes(raw)
        tmp.replace(p)
        fixed.append((rel, why))
    return fixed, left


def check_files(fix=True, fetch=None):
    m = manifest()
    if m is None:
        return R("files", "ok", "no fingerprints (a developer copy)")
    from .version import VERSION

    if m.get("v") != VERSION:
        return R("files", "warn", f"fingerprints of {m.get('v')} on {VERSION}")
    bad = bad_files(m)
    if not bad:
        return R("files", "ok", f"{len(m['files'])} files")
    fixed, left = restore_files(m, bad, fetch) if fix else ([], bad)
    loc = "\n".join(f"{'✔ أُعيد' if (r, w) in fixed else '✖'} {r} ({'مفقود' if w == 'missing' else 'معدَّل'})" for r, w in bad)
    if not left:
        return R("files", "fixed", f"{len(fixed)} files put back", len(fixed), loc, "أُعيدت الملفات من نسخة الإصدار — تعمل بعد إعادة تشغيل البرنامج")
    names = ", ".join(sorted({r for r, _ in left})[:5])
    return R("files", "error", f"{len(left)} files bad: {names}", len(left), loc, f"{len(fixed)} أُعيدت" if fixed else "")


# ---------------------------------------------------------------- database
def check_db(fix=True):
    from django.db import connection

    out = []
    if connection.vendor == "sqlite":
        with connection.cursor() as c:
            c.execute("PRAGMA quick_check")
            rows = [r[0] for r in c.fetchall()]
        if rows != ["ok"]:
            out.append(R("db", "error", "sqlite quick_check: " + "; ".join(rows[:3]), len(rows), "\n".join(rows[:50])))
    from django.db.migrations.executor import MigrationExecutor

    ex = MigrationExecutor(connection)
    plan = ex.migration_plan(ex.loader.graph.leaf_nodes())
    if plan:
        names = [f"{m.app_label}.{m.name}" for m, _ in plan]
        if fix:
            try:
                from django.core.management import call_command

                _backup()

                call_command("migrate", interactive=False, verbosity=0)
                out.append(R("migrations", "fixed", f"{len(names)} applied: {', '.join(names[:4])}", len(names), "\n".join(names),
                             "طُبّقت تحديثات قاعدة البيانات الناقصة (بعد نسخة احتياطية)"))
            except Exception as e:  # noqa: BLE001
                out.append(R("migrations", "error", f"{len(names)} not applied ({type(e).__name__}: {str(e)[:80]})", len(names), "\n".join(names)))
        else:
            out.append(R("migrations", "error", f"{len(names)} not applied", len(names), "\n".join(names)))
    return out or [R("db", "ok", "database ok")]


# ---------------------------------------------------------------- ledger / stock
def check_ledger():
    from django.db.models import Sum

    from ledger.models import JournalLine

    rows = (JournalLine.objects.filter(entry__state__in=["posted", "reversed"]).values("entry_id", "entry__number")
            .annotate(d=Sum("debit"), c=Sum("credit")))
    bad = [(r["entry__number"] or r["entry_id"], (r["d"] or 0) - (r["c"] or 0)) for r in rows if abs((r["d"] or 0) - (r["c"] or 0)) > Decimal("0.01")]
    if not bad:
        return R("ledger", "ok", "balanced")
    return R("ledger", "error", f"{len(bad)} posted entries unbalanced", len(bad), "\n".join(f"قيد {n}: الفرق {d}" for n, d in bad[:100]))


def stock_expected():
    """(item, store) → quantity from the posted movements."""
    from collections import defaultdict

    from django.db.models import Sum

    from inventory.models import StockMoveLine
    from inventory.services import INCOMING, OUTGOING

    exp = defaultdict(Decimal)
    rows = (StockMoveLine.objects.filter(move__state="posted").values("item_id", "move__kind", "move__warehouse_id", "move__to_warehouse_id")
            .annotate(q=Sum("qty")))
    for r in rows:
        k, q = r["move__kind"], r["q"] or Decimal(0)
        if k in INCOMING:
            exp[(r["item_id"], r["move__warehouse_id"])] += q
        elif k in OUTGOING:
            exp[(r["item_id"], r["move__warehouse_id"])] -= q
        elif k == "transfer":
            exp[(r["item_id"], r["move__warehouse_id"])] -= q
            if r["move__to_warehouse_id"]:
                exp[(r["item_id"], r["move__to_warehouse_id"])] += q
    return exp


def check_stock():
    from collections import defaultdict

    from inventory.models import Item, StockQuant

    exp = stock_expected()
    have = {(q.item_id, q.warehouse_id): q.qty for q in StockQuant.objects.all()}
    bad = [(k, have.get(k, Decimal(0)), v) for k, v in exp.items() if abs(have.get(k, Decimal(0)) - v) > Decimal("0.001")]
    bad += [(k, v, Decimal(0)) for k, v in have.items() if k not in exp and abs(v) > Decimal("0.001")]
    tot = defaultdict(Decimal)
    for (i, _), v in have.items():
        tot[i] += v
    bad_tot = [(it.pk, it.qty_on_hand, tot.get(it.pk, Decimal(0))) for it in Item.objects.filter(item_type="stock").only("pk", "qty_on_hand")
               if abs((it.qty_on_hand or 0) - tot.get(it.pk, Decimal(0))) > Decimal("0.001")]
    if not bad and not bad_tot:
        return R("stock", "ok", "stock matches its movements")
    names = dict(Item.objects.filter(pk__in={k[0] for k, _, _ in bad} | {i for i, _, _ in bad_tot}).values_list("pk", "name"))
    loc = [f"{names.get(k[0], k[0])} (مخزن {k[1]}): الرصيد {h} — الحركات {e}" for k, h, e in bad[:100]]
    loc += [f"{names.get(i, i)}: الإجمالي {h} — مجموع المخازن {t}" for i, h, t in bad_tot[:100]]
    return R("stock", "error", f"{len(bad)} store balances and {len(bad_tot)} item totals differ from movements", len(bad) + len(bad_tot), "\n".join(loc))


# ---------------------------------------------------------------- backup / disk / errors
def _backup():
    from core.management.commands.backup_now import run_backup

    return run_backup(force=True)


def check_backup(fix=True):
    from .models import CompanySettings

    last = CompanySettings.get().last_backup
    if last and timezone.now() - last < dt.timedelta(days=3):
        return R("backup", "ok", "recent backup")
    if fix:
        try:
            _backup()
            return R("backup", "fixed", "no backup for 3 days — taken now", 1, "", "أُخذت نسخة احتياطية الآن")
        except Exception as e:  # noqa: BLE001
            return R("backup", "error", f"no backup for 3 days and backup failed ({type(e).__name__})", 1)
    return R("backup", "warn", "no backup for 3 days", 1)


def check_disk():
    try:
        free = shutil.disk_usage(ROOT / "data").free
    except OSError:
        return R("disk", "ok", "unknown")
    if free < 1 << 30:
        return R("disk", "warn", f"{free // (1 << 20)} MB free", 1, f"المساحة الفاضية على الجهاز {free // (1 << 20)} ميجا فقط")
    return R("disk", "ok", f"{free // (1 << 30)} GB free")


ERR_LINE = re.compile(r"^(\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d)")


def check_errors(since):
    """Errors written to data/errors.log after `since`: their kind and where (file:line of the program), grouped."""
    log = ROOT / "data" / "errors.log"
    if not log.exists():
        return R("errors", "ok", "no errors")
    try:
        text = log.read_text(encoding="utf-8", errors="replace")[-400_000:]
    except OSError:
        return R("errors", "ok", "unreadable")
    blocks, cur = [], None
    for line in text.splitlines():
        m = ERR_LINE.match(line)
        if m and not re.search(r"\b(ERROR|CRITICAL)\b", line[:80]):
            cur = None  # a warning: not a fault
            continue
        if m:
            cur = [m.group(1), line]
            blocks.append(cur)
        elif cur is not None:
            cur.append(line)
    since = since or ""
    new = [b for b in blocks if b[0].replace(" ", "T") > since.replace(" ", "T")[:19]]
    if not new:
        return R("errors", "ok", "no new errors")
    kinds = {}
    for b in new:
        where = ""
        for ln in b[1:]:
            mm = re.search(r'File ".*?[\\/]((?:config|core|ledger|treasury|inventory|pos|gaming|ui|reports|accruals)[\\/][^"]+)", line (\d+)', ln)
            if mm:
                where = f"{re.sub(r'[\\/]+', '/', mm.group(1))}:{mm.group(2)}"
        last = next((ln for ln in reversed(b) if re.match(r"^[A-Za-z_.]+(Error|Exception|Warning)\b", ln.strip())), "")
        kind = last.split(":")[0].strip()[:60] or "error"
        kinds[(kind, where)] = kinds.get((kind, where), 0) + 1
    top = sorted(kinds.items(), key=lambda kv: -kv[1])
    msg = "; ".join(f"{k} @ {w or '?'} ×{n}" for (k, w), n in top[:4])
    loc = "\n\n".join("\n".join(b[1:12]) for b in new[-5:])
    return R("errors", "warn", msg, len(new), loc)


# ---------------------------------------------------------------- run / report
def due(st=None):
    from .version import VERSION

    st = st if st is not None else state()
    last = st.get("at", "")
    return st.get("v") != VERSION or not last or last[:10] < timezone.localdate().isoformat()


def run(fix=True, fetch=None):
    from .version import VERSION

    st = state()
    since = st.get("at", "")
    results = []
    for fn in (lambda: [check_files(fix, fetch)], lambda: check_db(fix), lambda: [check_ledger()], lambda: [check_stock()],
               lambda: [check_backup(fix)], lambda: [check_disk()], lambda: [check_errors(since)]):
        try:
            results += fn()
        except Exception as e:  # noqa: BLE001 — a check that breaks is itself a finding
            results.append(R("selfcheck", "error", f"{type(e).__name__}: {str(e)[:120]}", 1))
    worst = max((SEV[r["s"]] for r in results), default=0)
    st.update(at=_now(), v=VERSION, results=results, worst=worst, seen=False if worst >= 2 else st.get("seen", True))
    if worst >= 1 or st.get("bad_sent"):
        st["pending"] = True  # to Trio with the next report (a clean one too, after a bad one: it clears Trio's list)
    _save(st)
    return st


def report_body(st=None):
    from . import license as LIC
    from .models import CompanySettings

    st = st or state()
    s = CompanySettings.get()
    items = [dict(c=r["c"], s=r["s"], m=r["m"], n=r["n"]) for r in st.get("results", []) if r["s"] != "ok"]
    return dict(m=LIC.machine_code(), v=st.get("v", ""), b=s.business or "", at=st.get("at", ""), items=items)


def send(st=None, post=None):
    """The result to Trio (Worker /health). Kept «pending» until it gets there."""
    import urllib.request

    st = st or state()
    if not st.get("pending"):
        return "لا جديد"
    from .pay import api_url

    base = api_url(refresh=False)
    if not base:
        return "لا يوجد عنوان Trio (أوفلاين)"
    rb = report_body(st)
    body = json.dumps(rb).encode()
    try:
        if post:
            post(base + "/health", body)
        else:
            req = urllib.request.Request(base + "/health", data=body, headers={"Content-Type": "application/json", "User-Agent": "Trio"})
            with urllib.request.urlopen(req, timeout=20) as r:
                r.read(200)
    except Exception as e:  # noqa: BLE001
        return f"لم يصل ({type(e).__name__})"
    st["pending"] = False
    st["bad_sent"] = bool(rb["items"])
    st["sent"] = _now()
    _save(st)
    return "أُرسل لـ Trio ✔"


def offline_code(st=None):
    """A short code the owner sends Trio on WhatsApp when there is no internet: version + each failed check and its count."""
    st = st or state()
    bad = [f"{r['c']}{r['n'] or ''}{'F' if r['s'] == 'fixed' else ''}" for r in st.get("results", []) if r["s"] != "ok"]
    from . import license as LIC

    return f"TH-{st.get('v', '')}-{LIC.machine_code()[-6:]}-" + ".".join(bad) if bad else ""


def tick(fix=True):
    """From the launcher's hourly job: run when due, then try to send what is pending."""
    out = []
    if due():
        st = run(fix=fix)
        out.append("الفحص الذاتي: " + ("سليم" if st["worst"] == 0 else ("أُصلح تلقائيًا" if st["worst"] == 1 else "يحتاج مراجعة")))
    out.append(send())
    return " — ".join(out)
