"""«دليل البرنامج» inside the program (1.21): the guide of this shop's business — read it here or download the PDF."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from core import guide as G
from core import menu
from core.models import CompanySettings


SITE = "https://trioerp.pages.dev/guides/"  # 1.26.3: the PDFs live on the site (≈70 MB kept out of every update)


def _pdf_name(key, lang="ar"):
    return f"guide-{key}-{lang}.pdf" if lang in ("en", "fr") else f"guide-{key}.pdf"


@login_required
def page(request):
    s = CompanySettings.get()
    key = G.key_for(s)
    lang = getattr(request, "trio_lang", "ar")
    title = G.tr(G.TITLES[key], lang)
    if request.GET.get("pdf"):
        return redirect(SITE + _pdf_name(key, lang))  # always the newest guide, from the site (needs internet; this page works offline)
    secs = G.localized(G.sections(key, menu.words(s)), lang)
    return render(request, "ui/guide.html", dict(key=key, title=title, secs=secs, has_pdf=True))
