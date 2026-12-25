#!/usr/bin/env python3
"""Professional share buttons under every article: Facebook, X, Gmail.

Idempotent. Run after publishing/editing any article (daily article included)
so new articles inherit the same share row near the Writer byline.
"""
import html
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://the-ai-pulse.pages.dev"
CSS_VER = "20261225-share"

ICONS = {
    "facebook": '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true" focusable="false"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.1-.1-2-.1-2 0-3.4 1.2-3.4 3.5V11H8.5v3H11v7h2.5z"/></svg>',
    "x": '<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true" focusable="false"><path d="M17.8 3h3l-6.7 7.7L22 21h-6.2l-4.8-6.3L5.4 21h-3l7.2-8.2L2 3h6.4l4.4 5.8L17.8 3zm-1.1 16.1h1.7L7.4 4.8H5.6l11.1 14.3z"/></svg>',
    "gmail": '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true" focusable="false"><path d="M3 5.5A1.5 1.5 0 0 1 4.5 4H6l6 4.7L18 4h1.5A1.5 1.5 0 0 1 21 5.5v13A1.5 1.5 0 0 1 19.5 20h-15A1.5 1.5 0 0 1 3 18.5v-13zm2 .9V18h14V6.4l-7 5.5-7-5.5z"/></svg>',
}

CSS = """
/* Share buttons: Facebook / X / Gmail (share_buttons.py) */
.share{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:30px 0 6px;padding-top:22px;border-top:1px solid rgba(138,109,31,.35)}
.share-label{font-size:.82rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:#8A6D1F;margin-right:2px}
.share a{display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:9px 18px;border-radius:999px;border:1.5px solid transparent;color:#fff;font-size:.92rem;font-weight:700;letter-spacing:.01em;text-transform:none;text-decoration:none;box-shadow:0 8px 20px rgba(11,18,32,.18);transition:transform .18s ease,box-shadow .18s ease,filter .18s ease}
.share a:hover{transform:translateY(-2px);filter:brightness(1.08);color:#fff;text-decoration:none;box-shadow:0 12px 26px rgba(11,18,32,.24)}
.share a:focus-visible{outline:3px solid #D9A62E;outline-offset:2px}
.share a svg{flex:0 0 auto}
.share .share-facebook{background:linear-gradient(180deg,#2B7FFF,#166FE5)}
.share .share-x{background:linear-gradient(180deg,#2b2f36,#000)}
.share .share-gmail{background:linear-gradient(180deg,#E4574D,#C5221F)}
@media(max-width:640px){.share{gap:8px}.share a{flex:1 1 auto;justify-content:center;padding:9px 12px}}
@media(prefers-reduced-motion:reduce){.share a{transition:none}.share a:hover{transform:none}}
"""


def share_block(title: str, url: str) -> str:
    u, t = quote(url, safe=""), quote(title, safe="")
    body = quote(f"{title}\n\n{url}\n\n— The AI Pulse", safe="")
    return (
        '<div class="share" aria-label="Share this article">'
        '<span class="share-label">Share</span>'
        f'<a class="share-facebook" href="https://www.facebook.com/sharer/sharer.php?u={u}" '
        f'target="_blank" rel="noopener noreferrer" aria-label="Share on Facebook">{ICONS["facebook"]}<span>Facebook</span></a>'
        f'<a class="share-x" href="https://x.com/intent/tweet?url={u}&amp;text={t}" '
        f'target="_blank" rel="noopener noreferrer" aria-label="Share on X">{ICONS["x"]}<span>X</span></a>'
        f'<a class="share-gmail" href="mailto:?subject={t}&amp;body={body}" '
        f'rel="noopener" aria-label="Share via Gmail">{ICONS["gmail"]}<span>Gmail</span></a>'
        "</div>"
    )


def main() -> None:
    changed = 0
    for f in sorted((ROOT / "articles").glob("*.html")):
        s = f.read_text(encoding="utf-8")
        m = re.search(r"<h1>(.*?)</h1>", s, re.S)
        title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else f.stem
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        url = canon.group(1) if canon else f"{BASE}/articles/{f.name}"
        block = share_block(title, url)
        if re.search(r'<div class="share".*?</div>', s, re.S):
            new = re.sub(r'<div class="share".*?</div>', lambda _: block, s, count=1, flags=re.S)
        elif '<p class="writer-byline">' in s:
            new = s.replace('<p class="writer-byline">', block + '\n<p class="writer-byline">', 1)
        else:
            raise SystemExit(f"{f.name}: no share div or writer byline anchor")
        if new != s:
            f.write_text(new, encoding="utf-8")
            changed += 1
    css = ROOT / "assets/css/style.css"
    s = css.read_text(encoding="utf-8")
    if "share_buttons.py" not in s:
        css.write_text(s.rstrip() + "\n" + CSS, encoding="utf-8")
        changed += 1
    # Cache-bust stylesheet everywhere so new share styles load.
    for f in ROOT.rglob("*.html"):
        if "templates" in f.parts:
            continue
        s = f.read_text(encoding="utf-8")
        new = re.sub(r"style\.css\?v=[^\"']+", f"style.css?v={CSS_VER}", s)
        if new != s:
            f.write_text(new, encoding="utf-8")
    print(f"share buttons applied; files changed: {changed}")


if __name__ == "__main__":
    main()
