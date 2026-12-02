"""The sync engine: runs in the background while the program runs (the pattern of pos.qr_orders / core.mobile: a daemon
thread started by core.apps when the shop's web server starts), every few minutes:

  1. orders: new / changed orders since the store's cursor (the cursor moves only after the orders are saved — offline,
     nothing is lost: the orders stay on the platform and the next run picks them up; an order already imported is never
     imported twice — one row per store + platform id)
  2. outbox: statuses Trio still owes the platform (shipped + tracking number, cancelled, …) — kept until the platform answers
  3. stock: Trio is the source of truth — what each linked variant may sell (stock − reserved − margin; 0 when not shown
     online); only the numbers that changed are sent
  4. prices of the items shown online (their online price, else the sale price), only when changed
  5. shipping companies: the tracking status of shipped orders → the order pipeline (delivered / returned)

Every problem is written to the sync log in plain Arabic; an offline run stops quietly and the next one resumes.
"""
import threading
import time

from django.db import transaction
from django.utils import timezone

from . import catalog
from . import orders as O
from .carriers import carrier_api
from .models import Carrier, Listing, OnlineOrder, Store
from .net import ApiError
from .platforms import connector

INTERVAL = 180  # seconds between two runs
REFRESH_EVERY = 6 * 3600  # re-read the platform's products (new products, quantities changed there)
_state = {"started": False, "running": False, "last": 0.0}
_lock = threading.Lock()


def module_on(s=None):
    from core.models import CompanySettings
    from core.modules import enabled

    s = s or CompanySettings.get()
    return "online_store" in enabled(s) and gate(s)


def shipping_on(s=None):
    from core.models import CompanySettings
    from core.modules import enabled

    s = s or CompanySettings.get()
    return "shipping" in enabled(s) and gate(s)


def gate(s=None):
    """A clothes / shoes business (its activity), retail."""
    from core.activities import APPAREL, current
    from core.models import CompanySettings

    s = s or CompanySettings.get()
    if s.business != "retail":
        return False
    try:
        return (current(s) or {}).get("key") in APPAREL
    except Exception:  # noqa: BLE001
        return False


def _status(store, ok, msg=""):
    store.last_sync = timezone.now()
    if ok:
        store.last_ok, store.status, store.status_msg = store.last_sync, "ok", msg[:300]
    else:
        store.status, store.status_msg = "error", msg[:300]
    store.save(update_fields=["last_sync", "last_ok", "status", "status_msg", "cursor", "location"])


def pull_orders(store, conn):
    got, cur = conn.orders(store.cursor or {})
    new = 0
    for o in got:
        order, created = O.ingest(store, o)
        new += created
    if hasattr(conn, "refresh"):  # EasyOrders cannot list changes: re-read a few open orders (a cancellation there)
        open_ids = list(OnlineOrder.objects.filter(store=store, status__in=("new", "preparing")).order_by("imported_at").values_list("ext_id", flat=True))
        turn = int((store.cursor or {}).get("turn") or 0)
        pick = (open_ids[turn:] + open_ids[:turn])[:5] if open_ids else []
        for o in conn.refresh(pick):
            O.ingest(store, o)
        cur["turn"] = (turn + 5) % max(1, len(open_ids)) if open_ids else 0
    store.cursor = cur  # only now: the orders above are saved
    store.save(update_fields=["cursor"])
    return new


def push_outbox(store, conn):
    sent = 0
    for order in OnlineOrder.objects.filter(store=store).exclude(outbox=[]).order_by("id")[:50]:
        box = list(order.outbox or [])
        while box:
            job = box[0]
            try:
                note = conn.push_status(order, job.get("s"), job)
            except ApiError as e:
                if e.retry:
                    order.outbox = box
                    order.save(update_fields=["outbox"])
                    raise
                O.log("error", "status", f"لم تقبل المنصة حالة «{job.get('s')}» للطلب {order.number}: {e.message}", store=store, order=order)
                note = None
            if note:
                O.log("warn", "status", f"الطلب {order.number}: {note}", store=store, order=order)
            box.pop(0)
            sent += 1
        order.outbox = box
        order.save(update_fields=["outbox"])
    return sent


def push_stock(store, conn, force=False):
    links = list(Listing.objects.filter(store=store, item__isnull=False).select_related("item"))
    av = catalog.available([lst.item for lst in links], store)
    rows = [(lst, av.get(lst.item_id, 0)) for lst in links if force or lst.pushed_qty != av.get(lst.item_id, 0)]
    if not rows:
        return 0
    bad = conn.set_stock(rows)
    for lst, q in rows:
        if lst.pk in bad:
            if bad[lst.pk]:  # None = not sent this run (the platform's limit): next run
                O.log("error", "stock", f"«{lst.title}»: {bad[lst.pk]}", store=store)
            continue
        lst.pushed_qty = lst.qty = q
        lst.save(update_fields=["pushed_qty", "qty"])
    return len(rows) - len(bad)


def push_prices(store, conn, force=False):
    links = list(Listing.objects.filter(store=store, item__isnull=False).select_related("item"))
    fl = catalog.flags_for(lst.item_id for lst in links)
    rows = []
    for lst in links:
        f = fl.get(lst.item_id)
        if not (f and f.online):
            continue
        p = catalog.online_price(lst.item, f)
        if p is None or p <= 0:
            continue
        if force or lst.pushed_price != p and lst.price != p:
            rows.append((lst, p))
        elif lst.pushed_price != p:  # already that price on the platform
            lst.pushed_price = p
            lst.save(update_fields=["pushed_price"])
    if not rows:
        return 0
    bad = conn.set_price(rows)
    for lst, p in rows:
        if lst.pk in bad and bad[lst.pk] is None:
            continue
        if lst.pk in bad:
            O.log("warn", "price", f"«{lst.title}»: {bad[lst.pk]}", store=store)
            lst.pushed_price = p  # not again every run; changes when the price changes
        else:
            lst.pushed_price = lst.price = p
        lst.save(update_fields=["pushed_price", "price"])
    return len(rows) - len(bad)


def run_store(store, force=False):
    """One run for one store → a short summary. Never raises."""
    if not store.active:
        return "متوقف"
    done = []
    try:
        conn = connector(store)
        if force or not (store.cursor or {}).get("refreshed") or time.time() - float((store.cursor or {}).get("refreshed") or 0) > REFRESH_EVERY:
            r = catalog.refresh(store, conn)
            store.cursor = dict(store.cursor or {}, refreshed=time.time())
            store.save(update_fields=["cursor"])
            if r["linked"]:
                O.log("ok", "import", f"رُبط {r['linked']} منتج تلقائيًا بالـ SKU / الباركود", store=store)
        if store.pull_orders:
            n = pull_orders(store, conn)
            if n:
                done.append(f"{n} طلب جديد")
        n = push_outbox(store, conn)
        if n:
            done.append(f"{n} تحديث حالة")
        if store.push_stock:
            n = push_stock(store, conn)
            if n:
                done.append(f"رصيد {n} صنف")
        if store.push_price:
            n = push_prices(store, conn)
            if n:
                done.append(f"سعر {n} صنف")
        msg = "، ".join(done) or "لا جديد"
        if done:
            O.log("ok", "sync", f"مزامنة {store.name}: {msg}", store=store)
        _status(store, True, msg)
        return msg
    except ApiError as e:
        O.log("warn" if e.retry else "error", "sync", f"{store.name}: {e.message}", store=store)
        _status(store, False, e.message)
        return e.message
    except Exception as e:  # noqa: BLE001 — a bug never stops the loop; it is shown in the log
        O.log("error", "sync", f"{store.name}: خطأ غير متوقع ({type(e).__name__}: {e})"[:400], store=store)
        _status(store, False, f"خطأ غير متوقع ({type(e).__name__})")
        return "خطأ"


TRACK_STATES = {"delivered": "deliver", "returned": "return"}


def track_carrier(c, limit=40):
    """Shipped orders of one company → its latest status; delivered / returned move the order."""
    if c.kind == "own" or not c.active:
        return 0
    todo = list(OnlineOrder.objects.filter(carrier=c, status="shipped").exclude(awb="").order_by("track_at", "id")[:limit])
    if not todo:
        return 0
    api = carrier_api(c)
    try:
        res = api.track(todo)
    except ApiError as e:
        O.log("warn" if e.retry else "error", "track", f"{c.name}: {e.message}", carrier=c)
        c.status, c.status_msg = "error", e.message[:300]
        c.save(update_fields=["status", "status_msg"])
        return 0
    moved = 0
    for o in todo:
        st, txt = res.get(o.awb, (None, ""))
        o.track, o.track_at = (txt or "")[:200], timezone.now()
        o.save(update_fields=["track", "track_at"])
        try:
            if st == "delivered":
                O.deliver(o, note=f"حسب {c.name}")
                moved += 1
            elif st == "returned":
                O.return_order(o, reason=f"حسب {c.name}")
                moved += 1
            elif st in ("cancelled", "exception"):
                fresh = OnlineOrder.objects.get(pk=o.pk)
                fresh.flags = O._add_flag(fresh.flags, f"{c.name}: {txt}")
                fresh.save(update_fields=["flags"])
        except Exception as e:  # noqa: BLE001
            O.log("error", "track", f"الطلب {o.number}: {e}", carrier=c, order=o)
    c.status, c.status_msg, c.last_ok = "ok", "", timezone.now()
    c.save(update_fields=["status", "status_msg", "last_ok"])
    return moved


def run_all(force=False):
    if not _lock.acquire(blocking=False):
        return "تعمل الآن"
    try:
        out = []
        if module_on():
            for st in Store.objects.filter(active=True):
                out.append(f"{st.name}: {run_store(st, force=force)}")
        if shipping_on():
            for c in Carrier.objects.filter(active=True).exclude(kind="own"):
                n = track_carrier(c)
                if n:
                    out.append(f"{c.name}: {n} طلب تغيرت حالته")
        _state["last"] = time.time()
        return " — ".join(out) or "لا توجد متاجر مفعّلة"
    finally:
        _lock.release()


def _loop():
    from django.db import close_old_connections

    time.sleep(30)
    while True:
        try:
            close_old_connections()
            from core.models import CompanySettings

            s = CompanySettings.get()
            if not s.suspended and (Store.objects.filter(active=True).exists() or Carrier.objects.filter(active=True).exclude(kind="own").exists()):
                run_all()
        except Exception:  # noqa: BLE001 — the next round
            pass
        finally:
            close_old_connections()
        time.sleep(INTERVAL)


def start():
    if _state["started"]:
        return
    _state["started"] = True
    threading.Thread(target=_loop, name="trio-online-sync", daemon=True).start()


def kick():
    """«زامن الآن» from a page: a run in the background (the page does not wait for the internet)."""
    threading.Thread(target=lambda: (run_all(force=False), __import__("django.db", fromlist=["x"]).connection.close()), daemon=True).start()


@transaction.atomic
def disconnect(store):
    """Stops the store and forgets its keys; its orders and history stay."""
    store.active, store.secret, store.status, store.status_msg = False, "", "off", "فُصل الربط"
    store.save(update_fields=["active", "secret", "status", "status_msg"])
    O.log("warn", "connect", f"فُصل ربط {store.name} وحُذفت بيانات الدخول من الجهاز", store=store)
