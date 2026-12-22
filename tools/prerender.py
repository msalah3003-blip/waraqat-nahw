#!/usr/bin/env python3
"""Pre-render the lesson directory into index.html.

The page builds its cards in the browser from assets/content.js, so a crawler that
runs no JavaScript sees an empty list. This writes the same markup the page's own
script produces into #cards-root, between two markers, so the content is in the
HTML and the browser still replaces it with the identical list on load.

    python3 tools/prerender.py

Idempotent: it rewrites only what sits between the markers.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
START = "<!-- prerender:start -->"
END = "<!-- prerender:end -->"
ORDER = [
    "الصف الثاني الابتدائي",
    "الصف الثالث الابتدائي",
    "الصف الرابع الابتدائي",
    "الصف الخامس الابتدائي",
    "الصف السادس الابتدائي",
]


def esc(s):
    return html.escape("" if s is None else str(s), quote=True)


def ar(n):
    return re.sub(r"[0-9]", lambda m: "٠١٢٣٤٥٦٧٨٩"[int(m.group(0))], "" if n is None else str(n))


def load_content():
    src = (ROOT / "assets" / "content.js").read_text(encoding="utf-8")
    body = src[src.index("{"):src.rindex("}") + 1]
    return json.loads(body)


def render(lessons, meta):
    by_grade, groups = {}, []
    for L in lessons:
        g = L.get("grade") or meta.get("grade") or ""
        if g not in by_grade:
            by_grade[g] = []
            groups.append(g)
        by_grade[g].append(L)
    groups.sort(key=lambda g: ORDER.index(g) if g in ORDER else 99)

    out = []
    for g in groups:
        out.append('<h2 class="grade-h" style="margin:34px 0 14px;font-size:1.25rem">%s</h2><ul class="cards">' % esc(g))
        for L in sorted(by_grade[g], key=lambda x: (x.get("bookPages") or [0])[0]):
            pages = "، ".join(ar(p) for p in (L.get("bookPages") or []))
            meta_bits = [L.get("bookLesson"), L.get("section"),
                         ar(len(L.get("items") or [])) + " أسئلة ومفتاح إجابة"]
            meta_txt = " · ".join(esc(b) for b in meta_bits if b)
            unit = (" · " + esc(L["unit"])) if L.get("unit") else ""
            out.append(
                '<li><p class="t">%s</p>'
                '<p class="m" style="margin:2px 0 6px">صفحة %s%s</p>'
                '<p class="m">%s</p>'
                '<p class="m" style="margin-top:10px"><a class="btn" href="lesson.html?l=%s">افتح الورقة</a></p></li>'
                % (esc(L.get("title")), pages, unit, meta_txt, esc(L.get("id")))
            )
        out.append("</ul>")
    return "".join(out)


def main():
    data = load_content()
    block = START + render(data.get("lessons") or [], data.get("meta") or {}) + END
    page = ROOT / "index.html"
    text = page.read_text(encoding="utf-8")
    m = re.search(r'<div id="cards-root"[^>]*>(.*?)</div>', text, re.S)
    if not m:
        raise SystemExit("cards-root not found in index.html")
    inner = block if START not in m.group(1) else block
    new = text[:m.start(1)] + inner + text[m.end(1):]
    page.write_text(new, encoding="utf-8")
    print("index.html: %d lessons rendered, %d bytes" % (len(data.get("lessons") or []), len(new)))


if __name__ == "__main__":
    main()
