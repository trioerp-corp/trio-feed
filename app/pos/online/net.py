"""A small JSON client over the standard library (no extra package on the shop's computer). Every failure becomes ApiError
with a plain Arabic reason; `retry` says the next run should simply try again (no internet, the server busy / limiting)."""
import http.client
import json
import socket
import time
import urllib.error
import urllib.parse
import urllib.request

TIMEOUT = 25


class ApiError(Exception):
    def __init__(self, message, status=0, retry=False, body=None):
        super().__init__(message)
        self.message, self.status, self.retry, self.body = message, status, retry, body


def _opener(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if host in ("127.0.0.1", "localhost", "::1"):  # the local test store: never through a proxy
        return urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener()


def _detail(body):
    if isinstance(body, dict):
        for k in ("message", "Message", "error", "errors", "ErrorDescription", "detail"):
            v = body.get(k)
            if v:
                return (json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v)[:200]
    if isinstance(body, str):
        return body[:200]
    return ""


def request(method, url, *, headers=None, json_body=None, form=None, timeout=TIMEOUT, raw=False, tries=2):
    """→ (status, headers, data). data is the parsed JSON (or bytes with raw=True)."""
    try:
        u = urllib.parse.urlsplit(url)
        ok = u.scheme in ("http", "https") and u.hostname and not any(c.isspace() for c in u.netloc) and (u.port or 1) <= 65535
    except ValueError:
        ok = False
    if not ok:
        raise ApiError("عنوان المتجر أو الخادم غير صحيح — اكتبه مثل https://example.com", retry=False)
    h = {"Accept": "application/json", "User-Agent": "Trio/1.27"}
    h.update(headers or {})
    data = None
    if json_body is not None:
        data = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
        h["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode("utf-8")
        h["Content-Type"] = "application/x-www-form-urlencoded"
    last = None
    for attempt in range(max(1, tries)):
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        try:
            with _opener(url).open(req, timeout=timeout) as r:
                body = r.read()
                hd = {k.lower(): v for k, v in r.headers.items()}
                if raw:
                    return r.status, hd, body
                return r.status, hd, (json.loads(body.decode("utf-8")) if body.strip() else None)
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "replace")
            try:
                body = json.loads(txt)
            except ValueError:
                body = txt
            if e.code == 429 and attempt + 1 < tries:
                wait = e.headers.get("Retry-After") if e.headers else None
                time.sleep(min(float(wait) if wait and str(wait).replace(".", "").isdigit() else 2.0, 5.0))
                continue
            raise _http_error(e.code, body)
        except http.client.InvalidURL:  # a typo in the address (a space, a wrong port) — never a 500 page
            raise ApiError("عنوان المتجر أو الخادم غير صحيح — اكتبه مثل https://example.com", retry=False)
        except (urllib.error.URLError, socket.timeout, ConnectionError, TimeoutError, http.client.HTTPException, OSError) as e:
            last = e
            if attempt + 1 < tries:
                time.sleep(1)
                continue
        except ValueError:
            raise ApiError("الخادم أرسل ردًا غير مفهوم", retry=True)
    raise ApiError("لا يوجد اتصال بالإنترنت أو الخادم لا يرد — ستُعاد المحاولة تلقائيًا ولن يضيع شيء", retry=True) from last


def _http_error(code, body):
    d = _detail(body)
    tail = f" ({d})" if d else ""
    if code in (401, 403):
        return ApiError("بيانات الدخول مرفوضة أو لا تملك الصلاحية المطلوبة — راجع المفتاح وصلاحياته" + tail, code, body=body)
    if code == 404:
        return ApiError("العنوان أو العنصر غير موجود" + tail, code, body=body)
    if code == 429:
        return ApiError("المنصة طلبت التمهل (تجاوز عدد الطلبات المسموح في الدقيقة) — تكمل المزامنة في الدورة التالية", code, retry=True, body=body)
    if code >= 500:
        return ApiError("خادم المنصة به عطل مؤقت — ستُعاد المحاولة تلقائيًا" + tail, code, retry=True, body=body)
    return ApiError("رفضت المنصة الطلب" + tail, code, body=body)


def base(url, default=""):
    """«127.0.0.1:8001» / «https://x.com/» → «http(s)://…» without a trailing slash."""
    u = str(url or "").strip() or default
    if u and not u.lower().startswith(("http://", "https://")):
        u = ("http://" if u.split(":")[0] in ("127.0.0.1", "localhost") else "https://") + u
    return u.rstrip("/")
