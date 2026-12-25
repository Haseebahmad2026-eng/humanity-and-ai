#!/usr/bin/env python3
"""Idempotent: hreflang en/en-US/en-GB/en-CA/x-default -> canonical (USA/UK/Canada targeting),
404 noindex + remove 404 from sitemap. Run after generation."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
changed = []
for p in sorted(ROOT.rglob("*.html")):
    if "templates" in p.parts: continue
    s = p.read_text(encoding="utf-8"); orig = s
    m = re.search(r'<link rel="canonical" href="([^"]+)">', s)
    if p.name == "404.html":
        if 'name="robots"' not in s:
            s = s.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1)
    elif m and "hreflang" not in s:
        url = m.group(1)
        tags = "".join(f'\n<link rel="alternate" hreflang="{h}" href="{url}">' for h in ("en","en-US","en-GB","en-CA","x-default"))
        s = s.replace(m.group(0), m.group(0) + tags, 1)
    if s != orig:
        p.write_text(s, encoding="utf-8"); changed.append(str(p.relative_to(ROOT)))
sm = ROOT / "sitemap.xml"; s = sm.read_text(encoding="utf-8")
s2 = re.sub(r'\s*<url><loc>https://the-ai-pulse\.pages\.dev/404\.html</loc>.*?</url>', '', s)
if s2 != s: sm.write_text(s2, encoding="utf-8"); changed.append("sitemap.xml")
print(f"changed {len(changed)} files"); print("\n".join(changed))
