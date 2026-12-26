#!/usr/bin/env python3
"""Point og:image/twitter:image/JSON-LD image at /og/*.jpg routes.

Facebook/X/LinkedIn do not render SVG share images. Article photos live as
JPEGs embedded in people/*.svg (GitHub snapshot push is UTF-8 only), and
functions/_middleware.js serves /og/<slug>.jpg by decoding that JPEG.
Non-article pages use /og/cover.jpg. Idempotent.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://the-ai-pulse.pages.dev"
changed = []

for f in sorted(ROOT.rglob("*.html")):
    if "templates" in f.parts:
        continue
    s = orig = f.read_text(encoding="utf-8")
    # article photo -> its own og jpg
    s = re.sub(
        r'(property="og:image" content="|name="twitter:image" content=")'
        + re.escape(BASE) + r'/assets/images/articles/people/([a-z0-9-]+)\.svg"',
        r'\1' + BASE + r'/og/\2.jpg"', s)
    # everything else svg share image -> cover jpg
    s = re.sub(
        r'(property="og:image" content="|name="twitter:image" content=")'
        + re.escape(BASE) + r'/assets/images/[^"]+\.svg"',
        r'\1' + BASE + r'/og/cover.jpg"', s)
    # JSON-LD image: article pages get their photo, others the cover
    if f.parent.name == "articles":
        s = re.sub(r'"image": "' + re.escape(BASE) + r'/assets/images/[^"]+\.svg"',
                   f'"image": "{BASE}/og/{f.stem}.jpg"', s)
    else:
        s = re.sub(r'"image": "' + re.escape(BASE) + r'/assets/images/[^"]+\.svg"',
                   f'"image": "{BASE}/og/cover.jpg"', s)
    if s != orig:
        f.write_text(s, encoding="utf-8")
        changed.append(f.relative_to(ROOT).as_posix())

print(f"changed {len(changed)} files")
for c in changed:
    print(c)
