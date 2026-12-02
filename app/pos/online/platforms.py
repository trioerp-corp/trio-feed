"""The three store platforms, each from its OFFICIAL API (read 12/2026):

Shopify — Admin GraphQL API (the REST Admin API is legacy), version 2026-10, a custom app's Admin API access token in
  «X-Shopify-Access-Token»; POST https://{shop}.myshopify.com/admin/api/2026-10/graphql.json. Cost-based rate limit: a
  «THROTTLED» error is waited out and retried. Scopes: read_products, write_products, read_inventory, write_inventory,
  read_orders, write_orders, read_locations, write_merchant_managed_fulfillment_orders.
  stock: inventorySetQuantities (name «available», changeFromQuantity null = Trio is the source of truth, @idempotent key)
  price: productVariantsBulkUpdate · orders: orders(sortKey UPDATED_AT, query "updated_at:>=…") · shipped: fulfillmentCreate
  with trackingInfo on the order's open fulfillment orders · cancelled: orderCancel (restock, no automatic refund).
WooCommerce — REST API v3 (/wp-json/wc/v3), consumer key / secret: HTTP Basic over HTTPS, OAuth 1.0a one-legged
  (HMAC-SHA256, query string) over plain HTTP. Pages of 100 (X-WP-TotalPages). stock / price: /products/batch and
  /products/<id>/variations/batch · orders: modified_after + dates_are_gmt · shipped: status «completed» + a customer note
  with the tracking number (WooCommerce has no tracking field of its own) · cancelled: status «cancelled».
EasyOrders — public API https://api.easy-orders.net/api/v1/external-apps, «Api-Key» header, 40 requests a minute (429).
  products: GET /products?join=… · stock: PATCH /products/sku/<sku>/quantity and
  /products/variants/<product taager code>/<variant taager code>/quantity · price: PATCH /products/<id> (products
  without variants only — the docs do not say how variants sent in an update are matched, so Trio never risks them) ·
  orders: the API has NO «list orders» endpoint; new orders arrive by webhook only (to a public address, which a shop
  computer does not have). Trio reads them with the documented GET /orders/short/<number> («the order number shown in
  the dashboard»), number after number from the last one it has · status: PATCH /orders/<id>/status · tracking: POST
  /order-notes (a public note).

Every connector gives the same shapes: variants() → dicts(product_id, variant_id, inventory_id, sku, barcode, title,
product_title, size, color, price, qty); orders(cursor) → (orders, cursor) with order dicts(ext_id, number, state
open / cancelled / skip, ext_status, pay cod / prepaid, customer, phone, city, district, address, note, placed_at, shipping,
discount, total, lines[dict(variant_id, sku, title, qty, price, total)]).
"""
import base64
import datetime as dt
import hashlib
import hmac
import time
import urllib.parse
import uuid
from decimal import Decimal, InvalidOperation

from django.utils import timezone
from django.utils.dateparse import parse_datetime

from . import crypto
from .net import ApiError, base, request

SIZE_WORDS = ("size", "المقاس", "مقاس", "taille", "الحجم")
COLOR_WORDS = ("color", "colour", "اللون", "لون", "couleur")
OPEN_AGE_DAYS = 3  # a new connection brings the still-open orders of the last 3 days, then everything new


def dec(v, default=Decimal(0)):
    try:
        d = Decimal(str(v if v is not None else "").strip() or "x")
        return d if d.is_finite() else default
    except (InvalidOperation, ValueError):
        return default


def when(v):
    d = parse_datetime(str(v)) if v else None
    if d is None and v:
        try:
            d = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        except ValueError:
            d = None
    if d and timezone.is_naive(d):
        d = timezone.make_aware(d, dt.timezone.utc)
    return d


def opt_kind(name):
    n = str(name or "").strip().lower()
    if any(w in n for w in SIZE_WORDS):
        return "size"
    if any(w in n for w in COLOR_WORDS):
        return "color"
    return ""


class Connector:
    key = ""
    name = ""
    fields = ()  # (field, label, secret?) typed by the owner
    can = dict(price_variants=True, list_orders=True, status=("preparing", "shipped", "delivered", "cancelled", "returned"))

    def __init__(self, store):
        self.store = store
        self.creds = crypto.unseal(store.secret)

    def first_cursor(self):
        return dict(since=(timezone.now() - dt.timedelta(days=OPEN_AGE_DAYS)).isoformat())


# ------------------------------------------------------------------------------------------------ Shopify
SHOPIFY_VERSION = "2026-10"

Q_SHOP = "query TrioShop { shop { name currencyCode } locations(first: 10) { nodes { id name isActive } } }"
Q_VARIANTS = """query TrioVariants($after: String) { productVariants(first: 100, after: $after) {
 nodes { id sku barcode price title inventoryQuantity selectedOptions { name value } inventoryItem { id } product { id title } }
 pageInfo { hasNextPage endCursor } } }"""
M_STOCK = """mutation TrioStock($input: InventorySetQuantitiesInput!, $idempotencyKey: String!) {
 inventorySetQuantities(input: $input) @idempotent(key: $idempotencyKey) { inventoryAdjustmentGroup { reason } userErrors { code field message } } }"""
M_PRICE = """mutation TrioPrice($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
 productVariantsBulkUpdate(productId: $productId, variants: $variants) { productVariants { id price } userErrors { field message } } }"""
Q_ORDERS = """query TrioOrders($after: String, $query: String) { orders(first: 50, after: $after, sortKey: UPDATED_AT, query: $query) {
 nodes { id name createdAt updatedAt cancelledAt displayFinancialStatus displayFulfillmentStatus paymentGatewayNames note phone email
  totalPriceSet { shopMoney { amount currencyCode } } totalShippingPriceSet { shopMoney { amount } } totalDiscountsSet { shopMoney { amount } }
  shippingAddress { name address1 address2 city province phone } customer { firstName lastName phone }
  lineItems(first: 100) { nodes { id title quantity sku variant { id } originalUnitPriceSet { shopMoney { amount } } discountedTotalSet { shopMoney { amount } } } } }
 pageInfo { hasNextPage endCursor } } }"""
Q_ORDER = Q_ORDERS.replace("TrioOrders", "TrioOrder")
Q_FO = "query TrioFO($id: ID!) { order(id: $id) { id fulfillmentOrders(first: 10) { nodes { id status } } } }"
M_FULFIL = """mutation TrioFulfil($fulfillment: FulfillmentInput!) { fulfillmentCreate(fulfillment: $fulfillment) {
 fulfillment { id status trackingInfo(first: 10) { company number url } } userErrors { field message } } }"""
M_CANCEL = """mutation TrioCancel($orderId: ID!, $notifyCustomer: Boolean, $refundMethod: OrderCancelRefundMethodInput, $restock: Boolean!, $reason: OrderCancelReason!, $staffNote: String) {
 orderCancel(orderId: $orderId, notifyCustomer: $notifyCustomer, refundMethod: $refundMethod, restock: $restock, reason: $reason, staffNote: $staffNote) {
  job { id done } orderCancelUserErrors { field message code } } }"""


class Shopify(Connector):
    key, name = "shopify", "Shopify"
    fields = (("token", "مفتاح Admin API للتطبيق الخاص (يبدأ بـ shpat_)", True),)

    def url(self):
        if self.store.api_url:
            return base(self.store.api_url) + f"/admin/api/{SHOPIFY_VERSION}/graphql.json"
        shop = str(self.store.address or "").strip().lower()
        if shop.startswith(("http://127.0.0.1", "http://localhost")):  # the local test store
            return base(shop) + f"/admin/api/{SHOPIFY_VERSION}/graphql.json"
        shop = shop.replace("https://", "").replace("http://", "").split("/")[0]
        if shop and "." not in shop:
            shop += ".myshopify.com"
        if not shop:
            raise ApiError("اكتب عنوان متجرك على Shopify (مثال: mystore.myshopify.com)")
        return f"https://{shop}/admin/api/{SHOPIFY_VERSION}/graphql.json"

    def gql(self, query, variables=None, root=None):
        for attempt in range(4):
            _, _, data = request("POST", self.url(), headers={"X-Shopify-Access-Token": self.creds.get("token", "")},
                                 json_body=dict(query=query, variables=variables or {}))
            errs = (data or {}).get("errors") or []
            if errs:
                if any(((e or {}).get("extensions") or {}).get("code") == "THROTTLED" for e in errs) and attempt < 3:
                    time.sleep(1.5 * (attempt + 1))  # the cost bucket refills by itself
                    continue
                raise ApiError("رفضت Shopify الطلب: " + "؛ ".join(str((e or {}).get("message", e)) for e in errs)[:250])
            out = (data or {}).get("data") or {}
            if root:
                node = out.get(root) or {}
                ue = node.get("userErrors") or node.get("orderCancelUserErrors") or []
                if ue:
                    raise ApiError("رفضت Shopify التعديل: " + "؛ ".join(str(u.get("message")) for u in ue)[:250])
                return node
            return out
        raise ApiError("Shopify طلبت التمهل — تكمل المزامنة في الدورة التالية", 429, retry=True)

    def test(self):
        d = self.gql(Q_SHOP)
        locs = [n for n in ((d.get("locations") or {}).get("nodes") or []) if n.get("isActive", True)]
        if not self.store.location and locs:
            self.store.location = locs[0]["id"]
        if not locs:
            raise ApiError("لا يوجد موقع مخزون (Location) مفعّل في متجر Shopify")
        return (d.get("shop") or {}).get("name") or "Shopify"

    def variants(self):
        after = None
        while True:
            d = self.gql(Q_VARIANTS, dict(after=after))["productVariants"]
            for n in d.get("nodes") or []:
                opts = {opt_kind(o.get("name")): o.get("value") for o in n.get("selectedOptions") or [] if opt_kind(o.get("name"))}
                yield dict(product_id=n["product"]["id"], variant_id=n["id"], inventory_id=(n.get("inventoryItem") or {}).get("id", ""),
                           sku=n.get("sku") or "", barcode=n.get("barcode") or "", product_title=n["product"].get("title", ""),
                           title=" / ".join(x for x in (n["product"].get("title", ""), n.get("title") if n.get("title") != "Default Title" else "") if x),
                           size=opts.get("size", ""), color=opts.get("color", ""), price=dec(n.get("price"), None), qty=n.get("inventoryQuantity"))
            pi = d.get("pageInfo") or {}
            if not pi.get("hasNextPage"):
                return
            after = pi.get("endCursor")

    def set_stock(self, rows):
        """rows: [(listing, qty)] → the listings that failed {pk: reason}."""
        bad = {}
        if not self.store.location:
            self.test()
            self.store.save(update_fields=["location"])
        rows = [(lst, q) for lst, q in rows if lst.inventory_id or not bad.setdefault(lst.pk, "المتغير بلا InventoryItem على Shopify")]
        for i in range(0, len(rows), 100):
            part = rows[i:i + 100]
            self.gql(M_STOCK, dict(input=dict(name="available", reason="correction", referenceDocumentUri=f"trio://stock/{int(time.time())}",
                                              quantities=[dict(inventoryItemId=lst.inventory_id, locationId=self.store.location, quantity=int(q),
                                                               changeFromQuantity=None) for lst, q in part]),
                                   idempotencyKey=str(uuid.uuid4())), root="inventorySetQuantities")
        return bad

    def set_price(self, rows):
        bad, by = {}, {}
        for lst, p in rows:
            by.setdefault(lst.product_id, []).append((lst, p))
        for pid, part in by.items():
            try:
                self.gql(M_PRICE, dict(productId=pid, variants=[dict(id=lst.variant_id, price=f"{p:.2f}") for lst, p in part]),
                         root="productVariantsBulkUpdate")
            except ApiError as e:
                if e.retry:
                    raise
                for lst, _ in part:
                    bad[lst.pk] = e.message
        return bad

    @staticmethod
    def _money(x):
        return dec(((x or {}).get("shopMoney") or {}).get("amount"))

    def _order(self, n):
        fin = (n.get("displayFinancialStatus") or "").upper()
        gws = " ".join(n.get("paymentGatewayNames") or []).lower()
        cod = "cash on delivery" in gws or "cod" in gws.split() or "manual" in gws
        pay = "prepaid" if fin in ("PAID", "PARTIALLY_PAID", "AUTHORIZED", "PARTIALLY_REFUNDED") and not cod else "cod"
        if fin in ("PAID",) and cod:
            pay = "prepaid"
        state = "cancelled" if n.get("cancelledAt") else ("skip" if fin in ("VOIDED", "EXPIRED", "REFUNDED") else "open")
        if state == "open" and (n.get("displayFulfillmentStatus") or "").upper() == "FULFILLED":
            state = "done"  # fulfilled on the platform before Trio saw it: history, not a new order
        a = n.get("shippingAddress") or {}
        c = n.get("customer") or {}
        lines = []
        for li in ((n.get("lineItems") or {}).get("nodes") or []):
            q = dec(li.get("quantity"))
            tot = self._money(li.get("discountedTotalSet")) or self._money(li.get("originalUnitPriceSet")) * q
            lines.append(dict(variant_id=(li.get("variant") or {}).get("id", ""), sku=li.get("sku") or "", title=li.get("title") or "",
                              qty=q, price=self._money(li.get("originalUnitPriceSet")), total=tot))
        total = self._money(n.get("totalPriceSet"))
        ship = self._money(n.get("totalShippingPriceSet"))
        goods = sum((x["total"] for x in lines), Decimal(0))
        return dict(ext_id=n["id"], number=n.get("name") or n["id"].rsplit("/", 1)[-1], state=state, ext_status=f"{fin} / {n.get('displayFulfillmentStatus') or ''}",
                    pay=pay, customer=a.get("name") or " ".join(x for x in (c.get("firstName"), c.get("lastName")) if x),
                    phone=a.get("phone") or c.get("phone") or n.get("phone") or "", city=a.get("province") or a.get("city") or "",
                    district=a.get("city") or "", address=" ".join(x for x in (a.get("address1"), a.get("address2")) if x),
                    note=n.get("note") or "", placed_at=when(n.get("createdAt")) or timezone.now(), shipping=ship,
                    discount=max(Decimal(0), goods + ship - total), total=total, lines=lines, updated=n.get("updatedAt"))

    def orders(self, cursor):
        since = (cursor or {}).get("since") or self.first_cursor()["since"]
        since = when(since).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        after, out, newest = None, [], since
        q = f"updated_at:>='{since}'"
        for _ in range(20):
            d = self.gql(Q_ORDERS, dict(after=after, query=q))["orders"]
            for n in d.get("nodes") or []:
                o = self._order(n)
                out.append(o)
                if o["updated"] and o["updated"] > newest:
                    newest = o["updated"]
            pi = d.get("pageInfo") or {}
            if not pi.get("hasNextPage"):
                break
            after = pi.get("endCursor")
        return out, dict(cursor or {}, since=newest)

    def push_status(self, order, status, info=None):
        info = info or {}
        if status == "shipped":
            fos = ((self.gql(Q_FO, dict(id=order.ext_id)).get("order") or {}).get("fulfillmentOrders") or {}).get("nodes") or []
            open_fo = [f["id"] for f in fos if (f.get("status") or "").upper() in ("OPEN", "IN_PROGRESS", "SCHEDULED")]
            if not open_fo:
                return "لا توجد بنود مفتوحة للشحن على Shopify (شُحن الطلب من المنصة)"
            ti = {k: v for k, v in dict(company=info.get("company"), number=info.get("awb"), url=info.get("url")).items() if v}
            self.gql(M_FULFIL, dict(fulfillment=dict(lineItemsByFulfillmentOrder=[dict(fulfillmentOrderId=f) for f in open_fo],
                                                     trackingInfo=ti, notifyCustomer=True)), root="fulfillmentCreate")
        elif status == "cancelled":
            self.gql(M_CANCEL, dict(orderId=order.ext_id, notifyCustomer=False, restock=True, reason="CUSTOMER",
                                    refundMethod=dict(originalPaymentMethodsRefund=False), staffNote="أُلغي من Trio"), root="orderCancel")
        return ""  # Shopify has no «preparing» / «delivered» / «returned» status of its own: nothing to send


# ------------------------------------------------------------------------------------------------ WooCommerce
def _pct(s):
    return urllib.parse.quote(str(s), safe="~")


def oauth1(method, url, params, key, secret):
    """WooCommerce over plain HTTP: OAuth 1.0a one-legged, HMAC-SHA256, the parameters in the query string."""
    p = dict(params)
    p.update(oauth_consumer_key=key, oauth_timestamp=str(int(time.time())), oauth_nonce=uuid.uuid4().hex, oauth_signature_method="HMAC-SHA256")
    norm = "&".join(f"{_pct(k)}={_pct(v)}" for k, v in sorted((str(k), str(v)) for k, v in p.items()))
    base_str = "&".join((method.upper(), _pct(url), _pct(norm)))
    sig = base64.b64encode(hmac.new(f"{secret}&".encode(), base_str.encode(), hashlib.sha256).digest()).decode()
    p["oauth_signature"] = sig
    return p


class Woo(Connector):
    key, name = "woo", "WooCommerce"
    fields = (("ck", "Consumer key (يبدأ بـ ck_)", False), ("cs", "Consumer secret (يبدأ بـ cs_)", True))

    def root(self):
        b = base(self.store.api_url or self.store.address)
        if not b:
            raise ApiError("اكتب عنوان موقعك (مثال: https://mystore.com)")
        return b + "/wp-json/wc/v3"

    def call(self, method, path, params=None, body=None):
        url = self.root() + path
        params = {k: v for k, v in (params or {}).items() if v is not None}
        headers = {}
        if url.lower().startswith("https://"):
            headers["Authorization"] = "Basic " + base64.b64encode(f"{self.creds.get('ck', '')}:{self.creds.get('cs', '')}".encode()).decode()
        else:
            params = oauth1(method, url, params, self.creds.get("ck", ""), self.creds.get("cs", ""))
        full = url + ("?" + urllib.parse.urlencode(params) if params else "")
        return request(method, full, headers=headers, json_body=body)

    def pages(self, path, params):
        page = 1
        while True:
            _, hd, data = self.call("GET", path, dict(params, per_page=100, page=page))
            for x in data or []:
                yield x
            total = int(hd.get("x-wp-totalpages") or 1)
            if page >= total or not data:
                return
            page += 1

    def test(self):
        _, hd, _ = self.call("GET", "/products", dict(per_page=1))
        return f"WooCommerce — {hd.get('x-wp-total', '0')} منتج"

    def _opts(self, attrs):
        out = {}
        for a in attrs or []:
            k = opt_kind(a.get("name"))
            if k:
                out[k] = a.get("option") or ", ".join(a.get("options") or [])
        return out

    def variants(self):
        for p in self.pages("/products", dict(status="any")):
            if p.get("type") == "variable":
                for v in self.pages(f"/products/{p['id']}/variations", {}):
                    o = self._opts(v.get("attributes"))
                    yield dict(product_id=str(p["id"]), variant_id=f"{p['id']}:{v['id']}", inventory_id="", sku=v.get("sku") or "", barcode=v.get("global_unique_id") or "",
                               product_title=p.get("name", ""), title=" / ".join(x for x in (p.get("name"), o.get("size"), o.get("color")) if x),
                               size=o.get("size", ""), color=o.get("color", ""), price=dec(v.get("regular_price") or v.get("price"), None), qty=v.get("stock_quantity"))
            elif p.get("type") in ("simple", None, ""):
                yield dict(product_id=str(p["id"]), variant_id=str(p["id"]), inventory_id="", sku=p.get("sku") or "", barcode=p.get("global_unique_id") or "",
                           product_title=p.get("name", ""), title=p.get("name", ""), size="", color="", price=dec(p.get("regular_price") or p.get("price"), None),
                           qty=p.get("stock_quantity"))

    def _batch(self, rows, make):
        bad, simple, var = {}, [], {}
        for lst, val in rows:
            if ":" in lst.variant_id:
                pid, vid = lst.variant_id.split(":", 1)
                var.setdefault(pid, []).append((lst, vid, val))
            else:
                simple.append((lst, lst.variant_id, val))
        groups = [("/products/batch", simple)] + [(f"/products/{pid}/variations/batch", part) for pid, part in var.items()]
        for path, part in groups:
            for i in range(0, len(part), 100):
                chunk = part[i:i + 100]
                _, _, d = self.call("POST", path, body=dict(update=[dict(id=int(vid) if str(vid).isdigit() else vid, **make(val)) for _, vid, val in chunk]))
                for lst, vid, _ in chunk:
                    got = next((x for x in (d or {}).get("update") or [] if str(x.get("id")) == str(vid)), None)
                    if got and got.get("error"):
                        bad[lst.pk] = str((got["error"] or {}).get("message", got["error"]))[:200]
        return bad

    def set_stock(self, rows):
        return self._batch(rows, lambda q: dict(manage_stock=True, stock_quantity=int(q)))

    def set_price(self, rows):
        return self._batch(rows, lambda p: dict(regular_price=f"{p:.2f}"))

    def _order(self, o):
        st = o.get("status") or ""
        state = {"processing": "open", "on-hold": "skip", "completed": "done", "cancelled": "cancelled", "refunded": "cancelled",
                 "failed": "skip", "pending": "skip", "trash": "cancelled", "checkout-draft": "skip"}.get(st, "skip")
        pay = "cod" if o.get("payment_method") == "cod" or not o.get("date_paid_gmt") else "prepaid"
        s = o.get("shipping") or {}
        b = o.get("billing") or {}
        lines = [dict(variant_id=f"{li['product_id']}:{li['variation_id']}" if li.get("variation_id") else str(li.get("product_id")),
                      sku=li.get("sku") or "", title=li.get("name") or "", qty=dec(li.get("quantity")), price=dec(li.get("price")),
                      total=dec(li.get("total")) + dec(li.get("total_tax"))) for li in o.get("line_items") or []]
        total, ship = dec(o.get("total")), dec(o.get("shipping_total")) + dec(o.get("shipping_tax"))
        goods = sum((x["total"] for x in lines), Decimal(0))
        name = " ".join(x for x in (s.get("first_name") or b.get("first_name"), s.get("last_name") or b.get("last_name")) if x)
        return dict(ext_id=str(o["id"]), number=str(o.get("number") or o["id"]), state=state, ext_status=st, pay=pay, customer=name,
                    phone=s.get("phone") or b.get("phone") or "", city=s.get("state") or b.get("state") or "", district=s.get("city") or b.get("city") or "",
                    address=" ".join(x for x in (s.get("address_1") or b.get("address_1"), s.get("address_2") or b.get("address_2")) if x),
                    note=o.get("customer_note") or "", placed_at=when(o.get("date_created_gmt") and o["date_created_gmt"] + "Z") or timezone.now(),
                    shipping=ship, discount=max(Decimal(0), goods + ship - total), total=total, lines=lines,
                    updated=o.get("date_modified_gmt"))

    def orders(self, cursor):
        since = (cursor or {}).get("since") or self.first_cursor()["since"]
        since_gmt = when(since).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        out, newest = [], since_gmt
        for o in self.pages("/orders", dict(modified_after=since_gmt, dates_are_gmt="true", orderby="modified", order="asc")):
            x = self._order(o)
            out.append(x)
            if x["updated"] and x["updated"] > newest:
                newest = x["updated"]
        return out, dict(cursor or {}, since=newest + ("" if newest.endswith("Z") or "+" in newest else "Z"))

    def push_status(self, order, status, info=None):
        info = info or {}
        oid = order.ext_id
        if status == "shipped":
            self.call("PUT", f"/orders/{oid}", body=dict(status="completed"))
            if info.get("awb"):
                self.call("POST", f"/orders/{oid}/notes", body=dict(note=f"تم شحن طلبك مع {info.get('company', '')} — رقم التتبع: {info['awb']}",
                                                                   customer_note=True))
        elif status == "cancelled":
            self.call("PUT", f"/orders/{oid}", body=dict(status="cancelled"))
        elif status == "returned":
            self.call("POST", f"/orders/{oid}/notes", body=dict(note="الطلب مرتجع (سُجّل في Trio)", customer_note=False))
        return ""


# ------------------------------------------------------------------------------------------------ EasyOrders
EO_HOST = "https://api.easy-orders.net"
EO_OPEN = ("pending", "confirmed", "paid", "processing", "waiting_for_pickup")
EO_DEAD = ("canceled", "refunded", "request_refund", "refund_in_progress")
EO_WAIT = ("pending_payment", "paid_failed")
EO_LOOKAHEAD = 3  # numbers tried past a missing one (a deleted order leaves a hole)
EO_CALLS = 12  # order reads per run
EO_BUDGET = 30  # calls per run in all (the platform allows 40 a minute; a run is every few minutes)


class EasyOrders(Connector):
    key, name = "easyorders", "EasyOrders"
    fields = (("key", "مفتاح الواجهة البرمجية (Api-Key)", True),)
    can = dict(price_variants=False, list_orders=False, status=("preparing", "shipped", "delivered", "cancelled", "returned"))

    def root(self):
        return base(self.store.api_url, EO_HOST) + "/api/v1/external-apps"

    def __init__(self, store):
        super().__init__(store)
        self.left = EO_BUDGET

    def call(self, method, path, params=None, body=None):
        if self.left <= 0:
            raise ApiError("بلغت المزامنة حد EasyOrders في الدقيقة — تكمل في الدورة التالية", 429, retry=True)
        self.left -= 1
        url = self.root() + path + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
        return request(method, url, headers={"Api-Key": self.creds.get("key", "")}, json_body=body, tries=1)[2]

    def first_cursor(self):
        return dict(short=int((self.creds.get("start") or 0)), watch=[])

    def test(self):
        self.call("GET", "/products", dict(limit=1))
        return "EasyOrders"

    @staticmethod
    def _list(d):
        if isinstance(d, list):
            return d, False
        if isinstance(d, dict):
            rows = d.get("data") if isinstance(d.get("data"), list) else d.get("products") or d.get("items") or []
            more = bool(d.get("pageCount") and d.get("page") and int(d["page"]) < int(d["pageCount"]))
            return rows, more
        return [], False

    def variants(self):
        page = 1
        while page < 200:
            rows, more = self._list(self.call("GET", "/products", dict(join="Variations.Props,Variants.VariationProps", limit=50, page=page)))
            for p in rows:
                vs = p.get("variants") or []
                if not vs:
                    yield dict(product_id=str(p.get("id")), variant_id=str(p.get("id")), inventory_id=p.get("taager_code") or "", sku=p.get("sku") or "",
                               barcode="", product_title=p.get("name", ""), title=p.get("name", ""), size="", color="",
                               price=dec(p.get("sale_price") or p.get("price"), None) if dec(p.get("sale_price")) else dec(p.get("price"), None), qty=p.get("quantity"))
                for v in vs:
                    o = {}
                    for vp in v.get("variation_props") or []:
                        k = opt_kind(vp.get("variation"))
                        if k:
                            o[k] = vp.get("variation_prop") or ""
                    code = v.get("taager_code") or ""
                    yield dict(product_id=str(p.get("id")), variant_id=str(v.get("id")), inventory_id=f"{p.get('taager_code') or ''}|{code}",
                               sku=code, barcode="", product_title=p.get("name", ""), title=" / ".join(x for x in (p.get("name"), o.get("size"), o.get("color")) if x),
                               size=o.get("size", ""), color=o.get("color", ""), price=dec(v.get("price"), None), qty=v.get("quantity"))
            if not more and len(rows) < 50:
                return
            page += 1

    def set_stock(self, rows):
        bad = {}
        for lst, q in rows:
            if self.left <= 2:  # the rest next run (None = not sent yet, not an error)
                bad[lst.pk] = None
                continue
            if lst.variant_id == lst.product_id:
                if not lst.sku:
                    bad[lst.pk] = "المنتج بلا SKU على EasyOrders — أضفه ليتحدث رصيده"
                    continue
                path = f"/products/sku/{urllib.parse.quote(lst.sku, safe='')}/quantity"
            else:
                ptc, _, vtc = (lst.inventory_id or "").partition("|")
                if not (ptc and vtc):
                    bad[lst.pk] = "المقاس / اللون بلا كود (taager code) على EasyOrders — أضفه ليتحدث رصيده"
                    continue
                path = f"/products/variants/{urllib.parse.quote(ptc, safe='')}/{urllib.parse.quote(vtc, safe='')}/quantity"
            try:
                self.call("PATCH", path, body=dict(quantity=max(0, int(q))))
            except ApiError as e:
                if e.retry:  # the minute's limit / offline: this one and the rest next run
                    self.left = 0
                    bad[lst.pk] = None
                    continue
                bad[lst.pk] = e.message
        return bad

    def set_price(self, rows):
        bad = {}
        for lst, p in rows:
            if self.left <= 2:
                bad[lst.pk] = None
                continue
            if lst.variant_id != lst.product_id:
                bad[lst.pk] = "تحديث سعر المقاسات والألوان غير موثّق في واجهة EasyOrders — عدّله من لوحة EasyOrders"
                continue
            try:
                self.call("PATCH", f"/products/{lst.product_id}", body=dict(price=float(p)))
            except ApiError as e:
                if e.retry:
                    self.left = 0
                    bad[lst.pk] = None
                    continue
                bad[lst.pk] = e.message
        return bad

    def _order(self, o, short=None):
        st = (o.get("status") or "").lower()
        state = "open" if st in EO_OPEN else ("cancelled" if st in EO_DEAD else ("wait" if st in EO_WAIT else "done"))
        pay = "cod" if (o.get("payment_method") or "cod").lower() == "cod" else "prepaid"
        lines = []
        for ci in o.get("cart_items") or []:
            v, p = ci.get("variant") or {}, ci.get("product") or {}
            props = " / ".join(str(x.get("variation_prop")) for x in v.get("variation_props") or [] if x.get("variation_prop"))
            q, price = dec(ci.get("quantity")), dec(ci.get("price"))
            lines.append(dict(variant_id=str(v.get("id") or ci.get("variant_id") or p.get("id") or ci.get("product_id") or ""),
                              sku=v.get("taager_code") or p.get("sku") or "", title=" / ".join(x for x in (p.get("name"), props) if x),
                              qty=q, price=price, total=q * price))
        total, ship = dec(o.get("total_cost")), dec(o.get("shipping_cost"))
        goods = sum((x["total"] for x in lines), Decimal(0))
        return dict(ext_id=str(o.get("id")), number=str(o.get("short_id") or short or o.get("id")), state=state, ext_status=st, pay=pay,
                    customer=o.get("full_name") or "", phone=o.get("phone") or "", city=o.get("government") or "", district="",
                    address=o.get("address") or "", note=o.get("notes") or "", placed_at=when(o.get("created_at")) or timezone.now(),
                    shipping=ship, discount=max(Decimal(0), goods + ship - total), total=total, lines=lines, store_id=o.get("store_id"))

    def orders(self, cursor):
        cur = dict(self.first_cursor(), **(cursor or {}))
        out, calls = [], 0
        # orders waiting for their online payment, and the open ones already imported (a cancellation on the platform)
        watch = list(cur.get("watch") or [])[:6]
        keep = []
        for oid in watch:
            calls += 1
            try:
                o = self._order(self.call("GET", f"/orders/{oid}"))
            except ApiError as e:
                if e.retry:
                    raise
                continue
            if o["state"] == "wait":
                keep.append(oid)
            out.append(o)
        last, miss, n = int(cur.get("short") or 0), 0, int(cur.get("short") or 0)
        while calls < EO_CALLS and miss <= EO_LOOKAHEAD and self.left > 4:
            n += 1
            calls += 1
            try:
                o = self._order(self.call("GET", f"/orders/short/{n}"), short=n)
            except ApiError as e:
                if e.status == 404:
                    miss += 1
                    continue
                raise
            miss, last = 0, n
            if o["state"] == "wait":
                keep.append(o["ext_id"])
            out.append(o)
        cur.update(short=last, watch=list(dict.fromkeys(keep + [w for w in (cursor or {}).get("watch") or [] if w not in watch]))[:50])
        return out, cur

    def refresh(self, ext_ids):
        """Re-read a few open orders (a cancellation made on the platform): EasyOrders cannot list changes."""
        out = []
        for oid in ext_ids[:5]:
            try:
                out.append(self._order(self.call("GET", f"/orders/{oid}")))
            except ApiError as e:
                if e.retry:
                    raise
        return out

    def push_status(self, order, status, info=None):
        info = info or {}
        st = {"preparing": "processing", "shipped": "in_delivery", "delivered": "delivered", "cancelled": "canceled",
              "returned": "returning_from_delivery"}.get(status)
        if not st:
            return ""
        self.call("PATCH", f"/orders/{order.ext_id}/status", body=dict(status=st))
        if status == "shipped" and info.get("awb"):
            self.call("POST", "/order-notes", body=dict(order_id=order.ext_id, store_id=(order.raw or {}).get("store_id"),
                                                       note=f"تم شحن طلبك مع {info.get('company', '')} — رقم التتبع: {info['awb']}", type="public"))
        return ""


CONNECTORS = {"shopify": Shopify, "woo": Woo, "easyorders": EasyOrders}


def connector(store):
    return CONNECTORS[store.platform](store)
