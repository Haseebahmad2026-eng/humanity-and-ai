#!/usr/bin/env python3
"""Remove visible RSS Feed / Follow column from menu/footer on all pages.

Owner order 2026-12-26: "Menu me rss feed ko khatam kro".
Keeps rss.xml file and the invisible <link rel="alternate"> head tag for SEO/news.
Idempotent.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAT = re.compile(
    r'<div><h[23]>Follow</h[23]><a href="(?:\.\./)?rss\.xml">RSS Feed</a></div>\n?'
)

changed = 0
for f in sorted(ROOT.rglob("*.html")):
    if "templates" in f.parts:
        continue
    t = f.read_text(encoding="utf-8")
    n = PAT.sub("", t)
    if n != t:
        f.write_text(n, encoding="utf-8")
        changed += 1
print(f"removed visible RSS Feed column from {changed} pages")
assert (ROOT / "rss.xml").exists(), "rss.xml must stay for SEO"
left = [str(f.relative_to(ROOT)) for f in ROOT.rglob("*.html")
        if "templates" not in f.parts and ">RSS Feed<" in f.read_text(encoding="utf-8")]
assert not left, f"visible RSS Feed still on: {left}"
print("OK: no visible RSS Feed link; rss.xml kept")
