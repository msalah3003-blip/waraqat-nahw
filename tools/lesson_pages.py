# --- ad units (Adsterra + Monetag only: these sites carry no AdSense) ---
_AD_MT = "<script>(function(s){s.dataset.zone='%s',s.src='https://nap5k.com/tag.min.js'})" \
         "([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>"
AD_HEAD = (_AD_MT % "12515460") + (_AD_MT % "12515464")
AD_END = (_AD_MT % "12515465") + (_AD_MT % "12515466")
AD_BANNER = ('<div class="ad-slot ad-slot-a" data-ad-slot="a" style="text-align:center;margin:18px 0;'
             'overflow:hidden;min-height:90px"><script>atOptions = { \'key\' : \'8ea432186d9eb9fa57b73ae557cb0fe2\', '
             '\'format\' : \'iframe\', \'height\' : 90, \'width\' : 728, \'params\' : {} };</script>'
             '<script data-cfasync="false" src="https://bauval.org/22/8ea432186d9eb9fa57b73ae557cb0fe2"></script></div>')
AD_BOX = ('<div class="ad-slot ad-slot-b" data-ad-slot="b" style="text-align:center;margin:18px 0;'
          'overflow:hidden;min-height:250px"><script>atOptions = { \'key\' : \'8447dd9fe112fc63f9d6cfebd56a6566\', '
          '\'format\' : \'iframe\', \'height\' : 250, \'width\' : 300, \'params\' : {} };</script>'
          '<script data-cfasync="false" src="https://bauval.org/22/8447dd9fe112fc63f9d6cfebd56a6566"></script></div>')


def with_ads(html):
    """3 Adsterra units + 4 Monetag tags per page. Never AdSense: one network per page."""
    if not html or "atOptions" in html:
        return html
    html = html.replace("</head>", AD_HEAD + "\n</head>", 1)
    return html.replace("</body>", AD_BANNER + AD_BOX + AD_BANNER + AD_END + "\n</body>", 1)

# --- end ad units ---
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn every lesson in assets/content.js into its own static page.

Why: the site renders a lesson in the browser from ?l=<id>, so a crawler that runs
no JavaScript sees one generic page and 27 lessons that have no URL of their own.
This writes lessons/<id>.html with the whole sheet and its answer key in the HTML,
adds the URLs to sitemap.xml, and keeps the pages deterministic so a re-run with
unchanged content changes nothing.

    python3 tools/lesson_pages.py
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://msalah3003-blip.github.io/waraqat-nahw/"
SITE = "ورقة نحو"


def esc(s):
    return html.escape("" if s is None else str(s), quote=True)


def ar(n):
    return re.sub(r"[0-9]", lambda m: "٠١٢٣٤٥٦٧٨٩"[int(m.group(0))], "" if n is None else str(n))


def load():
    src = (ROOT / "assets" / "content.js").read_text(encoding="utf-8")
    body = src[src.index("{"):src.rindex("}") + 1]
    return json.loads(body)


def source_line(L):
    pages = "، ".join(ar(p) for p in (L.get("bookPages") or []))
    return "%s · %s · كتاب الوزارة صفحة %s" % (L.get("bookLesson") or "", L.get("section") or "", pages)


def sheet(L):
    out = ['<article class="sheet" id="sheet">',
           '<div class="sh-meta"><span>المدرسة: .................</span><span>الاسم: .................</span>'
           '<span>الصف: .................</span><span>التاريخ: .................</span></div>',
           "<h2>%s</h2>" % esc(L.get("title")),
           '<div class="sh-src">%s</div><ol>' % esc(source_line(L))]
    for it in L.get("items") or []:
        out.append("<li><div>%s</div><div class=\"opts\">" % esc(it.get("stem")))
        if it.get("type") == "tf":
            out.append('<span><i class="box"></i>صح</span><span><i class="box"></i>خطأ</span>')
        else:
            for op in it.get("options") or []:
                out.append('<span><i class="box"></i>%s</span>' % esc(op))
        out.append("</div></li>")
    out.append("</ol></article>")
    return "".join(out)


def key(L):
    out = ['<article class="sheet key-sheet" id="key">',
           "<h2>مفتاح الإجابة — %s</h2>" % esc(L.get("title")),
           '<div class="sh-src">%s</div>' % esc(source_line(L)),
           '<table class="key"><thead><tr><th>السؤال</th><th>الإجابة</th><th>ما ينبغي أن يعرفه التلميذ</th><th>صفحة الكتاب</th></tr></thead><tbody>']
    for it in L.get("items") or []:
        if it.get("type") == "tf":
            ans = "صح" if it.get("answer") == 0 else "خطأ"
        else:
            ans = (it.get("options") or [""])[it.get("answer", 0)]
        out.append("<tr><td>%s</td><td><b>%s</b></td><td>%s</td><td>%s</td></tr>"
                   % (esc(it.get("stem")), esc(ans), esc(it.get("knows")), esc(it.get("p"))))
    out.append("</tbody></table></article>")
    return "".join(out)


def page(L, prev, nxt, M):
    title = "ورقة عمل نحو %s — %s | مفتاح الإجابة ورقم صفحة الكتاب" % (L.get("grade") or "", L.get("title") or "")
    desc = ("ورقة عمل نحو عن %s للصف %s، %s أسئلة مع مفتاح الإجابة ورقم صفحة كتاب الوزارة."
            % (L.get("title") or "", L.get("grade") or "", ar(len(L.get("items") or []))))
    url = BASE + "lessons/%s.html" % L.get("id")
    book = L.get("book") or M.get("book") or ""
    bookurl = L.get("url") or M.get("url") or ""
    nav = ['<p class="m" style="margin:18px 0"><a class="btn ghost" href="../index.html">كل الأوراق</a></p>']
    links = []
    if prev:
        links.append('<a href="%s.html">السابق: %s</a>' % (prev.get("id"), esc(prev.get("title"))))
    if nxt:
        links.append('<a href="%s.html">التالي: %s</a>' % (nxt.get("id"), esc(nxt.get("title"))))
    if links:
        nav.append('<p class="m">%s</p>' % " · ".join(links))
    return """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<link rel="stylesheet" href="../assets/style.css?v=2">
</head>
<body>
<header class="site"><div class="wrap">
  <div class="brand">ورقة <span>نحو</span></div>
  <nav class="site"><a href="../index.html">الأوراق</a><a href="../about.html">عن الموقع</a><a href="../privacy.html">الخصوصية</a></nav>
</div></header>
<main>
  <div class="lessonbar"><div class="wrap">
    <h1>{h1}</h1>
    <div class="src">{src}</div>
    <div class="tools"><button class="btn" type="button" onclick="window.print()">اطبع الورقة والمفتاح</button>
      <a class="btn ghost" href="../index.html">كل الأوراق</a></div>
  </div></div>
  <div class="wrap">{sheet}{key}{nav}</div>
</main>
<footer class="site"><div class="wrap"><div class="footcta">
  <p>ورقة نحو — أوراق عمل مجانية من كتاب الوزارة، ومع كل ورقة مفتاح الإجابة ورقم الصفحة. مفيش اشتراك بيحجب أي ورقة.</p>
</div>
<p id="book-credit">الكتاب: <a href="{bookurl}" target="_blank" rel="noopener">{book}</a></p></div></footer>
</body>
</html>
""".format(title=esc(title), desc=esc(desc), url=url,
           h1=esc("ورقة عمل نحو: " + (L.get("title") or "")),
           src=esc(source_line(L)) + ' من <a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(bookurl), esc(book)),
           sheet=sheet(L), key=key(L), nav="".join(nav),
           bookurl=esc(bookurl), book=esc(book))


def write_sitemap(lessons, M):
    p = ROOT / "sitemap.xml"
    old = p.read_text(encoding="utf-8") if p.exists() else ""
    rows = []
    for L in lessons:
        rows.append("  <url><loc>%slessons/%s.html</loc><lastmod>2026-12-23</lastmod><priority>0.7</priority></url>"
                    % (BASE, L.get("id")))
    # keep the pages that were already declared, drop any lesson URLs from a previous run
    keep = [ln for ln in old.splitlines()
            if "<loc>" in ln and "/lessons/" not in ln]
    body = "\n".join(keep)
    if "</urlset>" in body:
        body = body.replace("</urlset>", "\n".join(rows) + "\n</urlset>")
    else:
        body = body + "\n" + "\n".join(rows)
    if not body.lstrip().startswith("<?xml"):
        body = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "\n</urlset>"
    p.write_text(body.rstrip() + "\n", encoding="utf-8")
    return len(rows)


def main():
    data = load()
    lessons = data.get("lessons") or []
    M = data.get("meta") or {}
    out = ROOT / "lessons"
    out.mkdir(exist_ok=True)
    for i, L in enumerate(lessons):
        prev = lessons[i - 1] if i > 0 else None
        nxt = lessons[i + 1] if i + 1 < len(lessons) else None
        (out / ("%s.html" % L["id"])).write_text(page(L, prev, nxt, M), encoding="utf-8")
    n = write_sitemap(lessons, M)
    print("lesson pages: %d written | sitemap URLs added: %d" % (len(lessons), n))


# re-emit every page through with_ads() so the ad units cannot be dropped by a rebuild
_orig_page_fn = page


def page(*a, **k):
    return with_ads(_orig_page_fn(*a, **k))


if __name__ == "__main__":
    main()
