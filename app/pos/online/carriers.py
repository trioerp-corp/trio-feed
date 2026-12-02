"""Shipping companies in Egypt (1.27). What each OFFICIAL source documents (read 12/2026), and what Trio does with it:

Bosta — docs.bosta.co: «Authorization: <API key>» (Settings → API Integration), base https://app.bosta.co/api/v2.
  create: POST /deliveries?apiVersion=1 (type 10 = deliver, specs.packageType / packageDetails, cod, dropOffAddress
  {cityId, districtName, firstLine}, receiver, businessReference) → trackingNumber · label: POST /deliveries/mass-awb
  {trackingNumbers, requestedAwbType A6, lang ar} → a base64 PDF · cities: GET /cities?countryId=<Egypt> · status: the
  documented state codes (45 delivered, 46 returned to business, 48 terminated, 49 canceled, 47 exception …) read with
  GET /deliveries/business/<trackingNumber> (the path of Bosta's own SDKs — the API reference page is not readable
  without a browser). Bosta's cash cycle / payouts are NOT in the public docs: the owner records each transfer in Trio.
Mylerz — no public API documentation (an integration account and its documents come from Mylerz). Trio uses the calls of
  Mylerz's own published WooCommerce plugin: POST /token (password grant) → bearer token, POST /api/Orders/AddOrders →
  BarCode, POST /api/packages/GetAWB → base64 PDF, POST /api/packages/GetPackageListStatus. Field names must be confirmed
  with Mylerz's integration team for each account; COD remittance has no API (recorded in Trio).
Aramex — the official «Shipping Services API Manual» and «Shipments Tracking API Manual»: JSON at
  https://ws.aramex.net/ShippingAPI.V2/Shipping/Service_1_0.svc/json/CreateShipments and /PrintLabel, tracking at
  …/Tracking/Service_1_0.svc/json/TrackShipments; ClientInfo (UserName, Password, Version, AccountNumber, AccountPin,
  AccountEntity, AccountCountryCode, Source). COD = Services «CODS» + CashOnDeliveryAmount. No remittance API.
«own» — the business's own delivery person: no API; the owner moves the order by hand.

Each carrier gives: test() → text, create(order) → dict(awb, ref, label), label(order) → PDF bytes, track(orders) →
{awb: (state, text)} with state in transit / delivered / returned / cancelled / exception.
"""
import base64
import datetime as dt
import time
from decimal import Decimal

from django.utils import timezone

from . import crypto
from .net import ApiError, base, request

EGYPT = "60e4482c7cb7d4bc4849c4d5"  # Bosta's id of Egypt (docs: Format Bosta Address)
_TOKENS = {}


def _split_name(n):
    parts = str(n or "").split()
    return (parts[0] if parts else "عميل"), (" ".join(parts[1:]) or "-")


def _items(order):
    return ", ".join(f"{ln.title} × {ln.qty.normalize():f}" for ln in order.lines.all())[:250] or "ملابس"


def _cod(order):
    return order.total if order.pay == "cod" else Decimal(0)


def _pdf(data):
    if isinstance(data, (bytes, bytearray)):
        b = bytes(data)
        if b.startswith(b"%PDF"):
            return b
        try:
            b = base64.b64decode(b)
        except ValueError:
            pass
        return b
    if isinstance(data, list):
        return bytes(data)
    if isinstance(data, str):
        return base64.b64decode(data.split(",", 1)[-1] if data.startswith("data:") else data)
    raise ApiError("لم تُرسل شركة الشحن ملف البوليصة")


class Carrier:
    kind = ""
    fields = ()
    sender_fields = (("name", "اسم الراسل / المتجر"), ("phone", "هاتف الراسل"), ("city", "مدينة الاستلام"), ("address", "عنوان الاستلام"))

    def __init__(self, carrier):
        self.c = carrier
        self.creds = crypto.unseal(carrier.secret) if carrier.secret else {}
        self.sender = carrier.sender or {}

    def label(self, order):
        raise ApiError("لا توجد بوليصة إلكترونية لهذه الطريقة")

    def track(self, orders):
        return {}


class Own(Carrier):
    kind = "own"
    sender_fields = ()

    def test(self):
        return "مندوب التوصيل الخاص (بدون ربط)"

    def create(self, order):
        return dict(awb="", ref="", label=None)


class Bosta(Carrier):
    kind = "bosta"
    fields = (("key", "مفتاح API من إعدادات بوسطة (API Integration)", True),)
    DONE = {45: "delivered", 46: "returned", 60: "returned", 48: "cancelled", 49: "cancelled", 47: "exception", 100: "exception",
            101: "exception", 102: "exception", 103: "exception", 105: "exception"}

    def url(self, path):
        return base(self.c.api_url, "https://app.bosta.co") + "/api/v2" + path

    def call(self, method, path, body=None, raw=False):
        return request(method, self.url(path), headers={"Authorization": self.creds.get("key", "")}, json_body=body, raw=raw)[2]

    def _cities(self):
        d = self.call("GET", f"/cities?countryId={EGYPT}")
        d = (d or {}).get("data", d)
        return d.get("list", d) if isinstance(d, dict) else (d or [])

    def test(self):
        n = len(self._cities())
        return f"بوسطة — {n} مدينة متاحة"

    def _city_id(self, city):
        from inventory.names import norm

        want = norm(city or "")
        for c in self._cities():
            names = [c.get("name"), c.get("nameAr"), c.get("code"), (c.get("name") or "").replace(" ", "")]
            if want and any(n and norm(n) == want for n in names):
                return c.get("_id")
        raise ApiError(f"المحافظة «{city}» غير موجودة في قائمة بوسطة — اكتبها كما تكتبها بوسطة (مثال: القاهرة / Cairo)")

    def create(self, order):
        first, last = _split_name(order.customer)
        body = dict(type=10, specs=dict(packageType="Small", packageDetails=dict(itemsCount=int(sum(ln.qty for ln in order.lines.all()) or 1),
                                                                                description=_items(order))),
                    notes=order.note[:200], cod=float(_cod(order)), businessReference=order.number, allowToOpenPackage=False,
                    dropOffAddress=dict(cityId=self._city_id(order.city), districtName=order.district or order.city, firstLine=order.address[:200]),
                    receiver=dict(firstName=first, lastName=last, phone=order.phone))
        d = self.call("POST", "/deliveries?apiVersion=1", body)
        data = (d or {}).get("data") or {}
        if not data.get("trackingNumber"):
            raise ApiError("رفضت بوسطة الشحنة: " + str((d or {}).get("message") or "بدون سبب"))
        return dict(awb=str(data["trackingNumber"]), ref=str(data.get("_id") or ""), label=None)

    def label(self, order):
        d = self.call("POST", "/deliveries/mass-awb", dict(trackingNumbers=order.awb, requestedAwbType="A6", lang="ar"))
        return _pdf((d or {}).get("data") if isinstance(d, dict) else d)

    def track(self, orders):
        out = {}
        for o in orders:
            d = self.call("GET", f"/deliveries/business/{o.awb}")
            st = ((d or {}).get("data") or {}).get("state") or {}
            code = int(st.get("code") or 0) if isinstance(st, dict) else int(st or 0)
            out[o.awb] = (self.DONE.get(code, "transit"), (st.get("value") if isinstance(st, dict) else "") or str(code))
        return out


class Mylerz(Carrier):
    kind = "mylerz"
    fields = (("user", "اسم المستخدم في مايلرز", False), ("password", "كلمة السر", True), ("warehouse", "اسم المخزن عند مايلرز (اختياري)", False))

    def root(self):
        return base(self.c.api_url, "https://integration.mylerz.net")

    def token(self, fresh=False):
        k = (self.root(), self.creds.get("user"))
        t = _TOKENS.get(k)
        if t and not fresh and t[1] > time.time():
            return t[0]
        d = request("POST", self.root() + "/token", form=dict(grant_type="password", username=self.creds.get("user", ""),
                                                            password=self.creds.get("password", "")))[2] or {}
        if not d.get("access_token"):
            raise ApiError("رفضت مايلرز اسم المستخدم أو كلمة السر")
        _TOKENS[k] = (d["access_token"], time.time() + max(60, int(d.get("expires_in") or 3600) - 60))
        return d["access_token"]

    def call(self, path, body):
        d = request("POST", self.root() + path, headers={"Authorization": "Bearer " + self.token()}, json_body=body)[2] or {}
        if d.get("IsErrorState"):
            raise ApiError("رفضت مايلرز الطلب: " + str(d.get("ErrorDescription") or ""))
        return d.get("Value")

    def test(self):
        self.token(fresh=True)
        return "مايلرز — تم تسجيل الدخول"

    def create(self, order):
        now = timezone.now()
        pkg = dict(WarehouseName=self.creds.get("warehouse") or "", PickupDueDate=now.isoformat(), Package_Serial=1, Reference=order.number,
                   Description=_items(order), Total_Weight=1, Service_Type="DTD", Service="ND", ServiceDate=now.isoformat(),
                   Service_Category="Delivery", Payment_Type="COD" if order.pay == "cod" else "PP", COD_Value=float(_cod(order)),
                   Customer_Name=order.customer, Mobile_No=order.phone, Street=order.address, Country="Egypt", City=order.city,
                   Neighborhood=order.district or order.city, Pieces=[dict(PieceNo=1, Weight=1, ItemCategory="ملابس", Special_Notes=order.note[:100])])
        v = self.call("/api/Orders/AddOrders", [pkg]) or {}
        pk = (v.get("Packages") or [{}])[0] if isinstance(v, dict) else {}
        if not pk.get("BarCode"):
            raise ApiError("لم ترسل مايلرز رقم الشحنة")
        return dict(awb=str(pk["BarCode"]), ref="", label=None)

    def label(self, order):
        return _pdf(self.call("/api/packages/GetAWB", dict(Barcode=order.awb, ReferenceNumber="")))

    def track(self, orders):
        out = {}
        rows = self.call("/api/packages/GetPackageListStatus", [o.awb for o in orders]) or []
        for r in rows:
            txt = str(r.get("Status") or r.get("PackageStatus") or "")
            low = txt.lower()
            st = ("delivered" if low.startswith("delivered") else "returned" if "return" in low else "cancelled" if "cancel" in low
                  else "exception" if "lost" in low or "damag" in low else "transit")
            out[str(r.get("BarCode"))] = (st, txt)
        return out


def _wcf_date(d=None):
    return f"/Date({int((d or timezone.now()).timestamp() * 1000)}+0200)/"


class Aramex(Carrier):
    kind = "aramex"
    fields = (("user", "UserName (بريد حساب أرامكس)", False), ("password", "Password", True), ("account", "AccountNumber", False),
              ("pin", "AccountPin", True), ("entity", "AccountEntity (مثال: CAI)", False), ("country", "AccountCountryCode (EG)", False))
    DELIVERED = {"SH005", "SH006", "SH007"}
    RETURNED = {"SH069", "SH070", "SH237"}

    def root(self):
        return base(self.c.api_url, "https://ws.aramex.net")

    def client(self):
        c = self.creds
        return dict(UserName=c.get("user", ""), Password=c.get("password", ""), Version="v1.0", AccountNumber=c.get("account", ""),
                    AccountPin=c.get("pin", ""), AccountEntity=c.get("entity", "CAI"), AccountCountryCode=c.get("country") or "EG", Source=24)

    def call(self, svc, method, body):
        d = request("POST", f"{self.root()}/ShippingAPI.V2/{svc}/Service_1_0.svc/json/{method}", json_body=dict(ClientInfo=self.client(), **body))[2] or {}
        if d.get("HasErrors"):
            msgs = [n.get("Message") for n in d.get("Notifications") or []]
            for s in d.get("Shipments") or []:
                msgs += [n.get("Message") for n in s.get("Notifications") or []]
            raise ApiError("رفضت أرامكس الطلب: " + "؛ ".join(m for m in msgs if m)[:250])
        return d

    def test(self):
        self.call("Tracking", "TrackShipments", dict(Shipments=["0"], GetLastTrackingUpdateOnly=True, Transaction=dict(Reference1="trio-test")))
        return "أرامكس — بيانات الحساب مقبولة"

    def _party(self, name, phone, city, line, company=""):
        return dict(Reference1="", AccountNumber="", PartyAddress=dict(Line1=line[:100] or city, City=city, CountryCode="EG"),
                    Contact=dict(PersonName=name or "-", CompanyName=company or name or "-", PhoneNumber1=phone, CellPhone=phone, EmailAddress=""))

    def create(self, order):
        sd = self.sender
        cod = _cod(order)
        shipper = self._party(sd.get("name", ""), sd.get("phone", ""), sd.get("city", ""), sd.get("address", ""), sd.get("name", ""))
        shipper["AccountNumber"] = self.creds.get("account", "")
        ship = dict(Reference1=order.number, Shipper=shipper, Consignee=self._party(order.customer, order.phone, order.city, order.address),
                    ShippingDateTime=_wcf_date(), DueDate=_wcf_date(timezone.now() + dt.timedelta(days=3)), Comments=order.note[:100],
                    Details=dict(ActualWeight=dict(Unit="KG", Value=1), NumberOfPieces=1, ProductGroup="DOM", ProductType="OND", PaymentType="P",
                                 Services="CODS" if cod else "", DescriptionOfGoods=_items(order)[:100], GoodsOriginCountry="EG",
                                 CashOnDeliveryAmount=dict(CurrencyCode="EGP", Value=float(cod)) if cod else None))
        d = self.call("Shipping", "CreateShipments", dict(LabelInfo=dict(ReportID=9201, ReportType="URL"), Shipments=[ship],
                                                         Transaction=dict(Reference1=order.number)))
        s = (d.get("Shipments") or [{}])[0]
        if not s.get("ID"):
            raise ApiError("لم ترسل أرامكس رقم البوليصة")
        return dict(awb=str(s["ID"]), ref="", label=((s.get("ShipmentLabel") or {}).get("LabelURL") or None))

    def label(self, order):
        d = self.call("Shipping", "PrintLabel", dict(ShipmentNumber=order.awb, ProductGroup="DOM", OriginEntity=self.creds.get("entity", "CAI"),
                                                    LabelInfo=dict(ReportID=9201, ReportType="RPT")))
        lab = d.get("ShipmentLabel") or {}
        if lab.get("LabelFileContents"):
            return _pdf(lab["LabelFileContents"])
        if lab.get("LabelURL"):
            return request("GET", lab["LabelURL"], raw=True)[2]
        raise ApiError("لم ترسل أرامكس ملف البوليصة")

    def track(self, orders):
        d = self.call("Tracking", "TrackShipments", dict(Shipments=[o.awb for o in orders], GetLastTrackingUpdateOnly=True,
                                                        Transaction=dict(Reference1="trio")))
        out = {}
        for r in d.get("TrackingResults") or []:
            ups = r.get("Value") or []
            if not ups:
                continue
            u = ups[-1]
            code, txt = str(u.get("UpdateCode") or ""), str(u.get("UpdateDescription") or "")
            low = txt.lower()
            st = ("delivered" if code in self.DELIVERED or low.startswith("delivered") or low.startswith("collected by consignee")
                  else "returned" if code in self.RETURNED or "returned to shipper" in low else "transit")
            out[str(r.get("Key"))] = (st, txt or code)
        return out


CARRIERS = {"bosta": Bosta, "mylerz": Mylerz, "aramex": Aramex, "own": Own}


def carrier_api(c):
    return CARRIERS[c.kind](c)
