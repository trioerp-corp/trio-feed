/* Trio language menu: turns each row of language links (.lng, .langs, .lsw)
   into one globe button that opens a small menu. The links stay in the page
   (search engines and visitors without JavaScript still see them). */
(function () {
  var NAMES = { ar: "العربية", en: "English", fr: "Français" };
  var SHORT = { ar: "ع", en: "EN", fr: "FR" };
  var GLOBE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/><path d="M2.8 12h18.4M12 2.8c2.6 2.6 3.9 5.7 3.9 9.2s-1.3 6.6-3.9 9.2M12 2.8C9.4 5.4 8.1 8.5 8.1 12s1.3 6.6 3.9 9.2"/></svg>';
  var CSS =
    ".tl{position:relative;display:inline-flex;vertical-align:middle}" +
    ".tl-b{display:inline-flex;align-items:center;gap:6px;height:38px;padding:0 12px;border-radius:999px;border:1px solid rgba(127,140,160,.35);background:rgba(255,255,255,.08);color:inherit;font:700 13px/1 system-ui,sans-serif;cursor:pointer}" +
    ".tl-b:hover,.tl.open .tl-b{background:rgba(127,140,160,.18)}" +
    ".tl-b:focus-visible{outline:2px solid #3cc3b5;outline-offset:2px}" +
    ".tl-b .tl-c{font-size:12px;opacity:.9}" +
    ".tl-m{display:none!important;position:absolute;top:calc(100% + 8px);inset-inline-end:0;z-index:1000;width:auto!important;min-width:160px;flex-direction:column!important;align-items:stretch!important;gap:2px;padding:6px!important;margin:0!important;border-radius:14px!important;overflow:visible!important;background:#fff!important;box-shadow:0 12px 32px rgba(10,30,50,.22),0 0 0 1px rgba(10,30,50,.08)}" +
    ".tl.open .tl-m{display:flex!important}" +
    ".tl-m a{display:flex!important;align-items:center;justify-content:space-between!important;text-align:start!important;width:auto!important;gap:12px;margin:0!important;padding:10px 12px!important;border-radius:10px!important;background:none!important;color:#0f2a40!important;font:600 14px/1.2 system-ui,sans-serif!important;text-decoration:none!important;white-space:nowrap;border:0!important;box-shadow:none!important}" +
    ".tl-m a:hover{background:#eef4f8!important}" +
    ".tl-m a.on{color:#17698F!important}.tl-m a.on::after{content:'✓';font-weight:800}" +
    ".lsw-bar{justify-content:flex-end!important;padding-inline:16px!important}" +
    ".lsw-bar .tl-b{color:#0f2a40;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.12)}";

  function code(a) {
    var c = a.getAttribute("hreflang") || a.lang || "";
    return NAMES[c] ? c : "";
  }

  function build(box) {
    if (box.closest(".tl")) return;
    var links = [].filter.call(box.querySelectorAll("a"), code);
    if (links.length < 2) return;
    var cur = "ar";
    links.forEach(function (a) {
      var c = code(a);
      if (/(^|\s)on(\s|$)/.test(a.className) || a.getAttribute("aria-current")) cur = c;
      a.textContent = NAMES[c];
      a.setAttribute("lang", c);
      a.setAttribute("dir", c === "ar" ? "rtl" : "ltr");
    });
    var wrap = document.createElement("span");
    wrap.className = "tl";
    var b = document.createElement("button");
    b.type = "button";
    b.className = "tl-b";
    b.setAttribute("aria-haspopup", "true");
    b.setAttribute("aria-expanded", "false");
    b.setAttribute("aria-label", cur === "ar" ? "اللغة" : cur === "fr" ? "Langue" : "Language");
    b.innerHTML = GLOBE + '<span class="tl-c">' + SHORT[cur] + "</span>";
    box.parentNode.insertBefore(wrap, box);
    wrap.appendChild(b);
    wrap.appendChild(box);
    box.classList.add("tl-m");
    function set(open) {
      wrap.classList.toggle("open", open);
      b.setAttribute("aria-expanded", open ? "true" : "false");
    }
    b.addEventListener("click", function (e) {
      e.stopPropagation();
      set(!wrap.classList.contains("open"));
    });
    document.addEventListener("click", function (e) { if (!wrap.contains(e.target)) set(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") { set(false); } });
  }

  function run() {
    if (!document.getElementById("tl-css")) {
      var s = document.createElement("style");
      s.id = "tl-css";
      s.textContent = CSS;
      document.head.appendChild(s);
    }
    document.querySelectorAll(".lng,.langs,.lsw").forEach(build);
    remember();
  }

  /* Remember the language the visitor picks; on a later visit that lands on another language
     (from search or a link outside the site) open the same page in the language they chose. */
  function store(v) { try { if (v === undefined) return localStorage.getItem("trio_lang"); localStorage.setItem("trio_lang", v); } catch (e) { return null; } }
  function remember() {
    var cur = (document.documentElement.lang || "ar").slice(0, 2);
    var links = [].filter.call(document.querySelectorAll(".tl-m a, .lng a, .langs a, .lsw a"), code);
    links.forEach(function (a) { a.addEventListener("click", function () { store(code(a)); }); });
    var want = store();
    if (!want || want === cur || !NAMES[want] || /bot|crawl|spider|slurp/i.test(navigator.userAgent)) return;
    var ref = document.referrer || "";
    if (ref && ref.indexOf(location.origin) === 0) return; // moving inside the site: respect the page they opened
    if (/[?&]lang=/.test(location.search)) return;
    var go = links.filter(function (a) { return code(a) === want; })[0];
    if (go && go.href && go.href !== location.href) location.replace(go.href);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run);
  else run();
})();
