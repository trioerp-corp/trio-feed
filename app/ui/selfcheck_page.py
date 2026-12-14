"""1.29 «الفحص الذاتي» for the owner: the last result, «افحص الآن», and the short code for Trio when offline."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render

from core import selfcheck as SC
from pos.voids import is_owner

NAMES = {"files": "ملفات البرنامج", "db": "قاعدة البيانات", "migrations": "تحديثات قاعدة البيانات", "ledger": "توازن القيود",
         "stock": "أرصدة المخزن", "backup": "النسخ الاحتياطي", "disk": "مساحة الجهاز", "errors": "أخطاء التشغيل", "selfcheck": "الفحص نفسه"}
STATUS = {"ok": ("✔", "سليم"), "fixed": ("🔧", "أُصلح تلقائيًا"), "warn": ("⚠", "تنبيه"), "error": ("✖", "يحتاج مراجعة")}


@login_required
def page(request):
    if not is_owner(request.user):
        raise PermissionDenied
    if request.method == "POST":
        st = SC.run(fix=True)
        sent = SC.send(st)
        messages.success(request, f"تم الفحص — {sent}")
        return redirect("selfcheck")
    st = SC.state()
    if st.get("worst", 0) >= 2 and not st.get("seen", True):
        st["seen"] = True
        SC._save(st)
    rows = [dict(r, name=NAMES.get(r["c"], r["c"]), icon=STATUS[r["s"]][0], label=STATUS[r["s"]][1]) for r in st.get("results", [])]
    return render(request, "ui/selfcheck.html", dict(st=st, rows=rows, code=SC.offline_code(st) if st.get("pending") else ""))
