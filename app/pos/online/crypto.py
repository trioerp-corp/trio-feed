"""The owner's API keys, encrypted at rest (AES-256-GCM). The key is a random file next to the database
(«.trio-online.key»), never inside it: a copy of the database alone (a backup sent somewhere, a support copy) does not
reveal the store / shipping keys. A database moved to another computer without that file asks the owner to type the keys
again — it never fails silently."""
import base64
import json
import os
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError

PREFIX = "v1:"
AAD = b"trio-online/v1"


def key_path():
    db = settings.DATABASES["default"]
    name = str(db.get("NAME", ""))
    if str(db.get("ENGINE", "")).endswith("sqlite3"):
        if name in ("", ":memory:") or name.startswith("file:") or "mode=memory" in name:  # the tests' database
            import tempfile

            return Path(tempfile.gettempdir()) / ".trio-online-test.key"
        return Path(name).resolve().parent / ".trio-online.key"
    return Path(settings.BASE_DIR) / "data" / ".trio-online.key"


def _key():
    p = key_path()
    try:
        raw = base64.b64decode(p.read_text(encoding="ascii").strip())
        if len(raw) == 32:
            return raw
    except (OSError, ValueError):
        pass
    raw = os.urandom(32)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(base64.b64encode(raw).decode("ascii"), encoding="ascii")
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass
    return raw


def seal(data):
    """dict → text for the database."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    if not data:
        return ""
    nonce = os.urandom(12)
    ct = AESGCM(_key()).encrypt(nonce, json.dumps(data, ensure_ascii=False).encode("utf-8"), AAD)
    return PREFIX + base64.b64encode(nonce + ct).decode("ascii")


def unseal(text):
    """text from the database → dict ({} when nothing was saved)."""
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    if not text:
        return {}
    if not text.startswith(PREFIX):
        raise ValidationError("بيانات الدخول المحفوظة غير مقروءة — اكتبها مرة أخرى")
    try:
        blob = base64.b64decode(text[len(PREFIX):])
        return json.loads(AESGCM(_key()).decrypt(blob[:12], blob[12:], AAD).decode("utf-8"))
    except (InvalidTag, ValueError):
        raise ValidationError("بيانات الدخول المحفوظة لا تُفتح على هذا الجهاز (نُقلت البيانات من جهاز آخر) — اكتبها مرة أخرى")


def mask(value):
    """«••••••1a2b» — what the page shows of a saved key."""
    v = str(value or "")
    return ("••••••" + v[-4:]) if len(v) > 4 else ("••••" if v else "")
