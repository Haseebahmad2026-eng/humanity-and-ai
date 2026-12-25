#!/usr/bin/env python3
"""Writer byline + location cleanup for The AI Pulse. Idempotent.

User order 2026-12-25: under every article, small "Writer: Haseeb Ahmad"
and nothing else there; remove "Dera Ghazi Khan, Pakistan" everywhere.
Footer bottom stays only "The AI Pulse".
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BYLINE = '<p class="writer-byline">Writer: Haseeb Ahmad</p>'
CSS = """
/* Writer byline under every article (small, nothing else) */
.writer-byline{font-size:.9rem;color:var(--beige-muted,#5D4A2F);margin:26px 0 4px;padding-top:16px;border-top:1px solid rgba(180,155,94,.45)}
"""
LOCATION_PATTERNS = [
    r"\s*[·,|—-]\s*Dera Ghazi Khan,\s*Pakistan",
    r"\s*[·,|—-]\s*Dera Ghazi Khan\s+Pakistan",
    r"Dera Ghazi Khan,\s*Pakistan\s*[·,|—-]?\s*",
    r"Dera Ghazi Khan\s+Pakistan\s*[·,|—-]?\s*",
    r"\s*[·,|—-]\s*Dera Ghazi Khan",
    r"Dera Ghazi Khan\s*[·,|—-]?\s*",
]

changed = []


def save(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    changed.append(os.path.relpath(path, ROOT))


def strip_location(text):
    for pat in LOCATION_PATTERNS:
        text = re.sub(pat, "", text, flags=re.I)
    return text


# 1) Location removal across served files (author/about/bylines/footer/JSON-LD).
for pat in ("*.html", "articles/*.html", "authors/*.html", "categories/*.html",
            "research/*.html", "assets/data/articles.json", "sitemap.xml", "rss.xml"):
    for path in glob.glob(os.path.join(ROOT, pat)):
        text = open(path, encoding="utf-8").read()
        new = strip_location(text)
        if new != text:
            save(path, new)

# 2) Small writer byline at the end of every article, before Related Articles.
related = re.compile(
    r"(</article></div>\s*<section class=\"block\"><div class=\"section-head\">"
    r"<h2>Related Articles)")
for path in sorted(glob.glob(os.path.join(ROOT, "articles", "*.html"))):
    text = open(path, encoding="utf-8").read()
    new = text
    # Structured data author matches the named writer (no location).
    new = new.replace(
        '"author": {"@type": "Organization", "name": "The AI Pulse Research Desk"}',
        '"author": {"@type": "Person", "name": "Haseeb Ahmad"}')
    new = new.replace(
        '"author":{"@type":"Organization","name":"The AI Pulse Research Desk"}',
        '"author":{"@type":"Person","name":"Haseeb Ahmad"}')
    if "writer-byline" not in new:
        new, n = related.subn(BYLINE + r"\n\1", new, count=1)
        if n == 0:
            raise SystemExit(f"related-articles anchor not found: {path}")
    # Cache-bust CSS on article pages so the small byline style loads fresh.
    new = re.sub(r"style\.css\?v=[^\"']+", "style.css?v=20261225-writer", new)
    if new != text:
        save(path, new)

# 3) Byline CSS (once).
css_path = os.path.join(ROOT, "assets/css/style.css")
css = open(css_path, encoding="utf-8").read()
if ".writer-byline" not in css:
    save(css_path, css.rstrip() + "\n" + CSS)

print(f"writer_byline: {len(changed)} file(s) changed")
for name in changed:
    print(" -", name)
