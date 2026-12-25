#!/usr/bin/env python3
"""Security + flaw-fix pass for The AI Pulse (idempotent).
Run after any regeneration: python3 tools/security_harden.py
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VER = "20261225-secure1"

HEADERS = """/*
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: accelerometer=(), autoplay=(), camera=(), display-capture=(), encrypted-media=(), fullscreen=(self), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), midi=(), payment=(), picture-in-picture=(), publickey-credentials-get=(), screen-wake-lock=(), sync-xhr=(), usb=(), xr-spatial-tracking=()
  Cross-Origin-Opener-Policy: same-origin-allow-popups
  Cross-Origin-Resource-Policy: same-site
  X-Permitted-Cross-Domain-Policies: none
  Content-Security-Policy: default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://*.googlesyndication.com; font-src 'self' https://fonts.gstatic.com data:; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://www.googletagmanager.com https://pagead2.googlesyndication.com https://*.googlesyndication.com https://*.googleadservices.com https://*.doubleclick.net https://*.google.com https://*.gstatic.com; connect-src 'self' https://*.googlesyndication.com https://*.googleadservices.com https://*.doubleclick.net https://*.google.com https://*.gstatic.com https://www.googletagmanager.com; frame-src https://*.googlesyndication.com https://*.doubleclick.net https://*.google.com; media-src 'self' data: blob: https:; worker-src 'self' blob:; manifest-src 'self'; object-src 'none'; frame-ancestors 'self'; base-uri 'self'; form-action 'self' mailto:; upgrade-insecure-requests

/assets/*
  Cache-Control: public, max-age=31536000, immutable

/assets/data/*
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400

/*.xml
  Cache-Control: public, max-age=3600

/ads.txt
  Cache-Control: public, max-age=86400
  Content-Type: text/plain; charset=utf-8
"""

REDIRECTS = """# Internal build files are not for readers (still in the GitHub repo for publishing)
/tools/* /404.html 404
/templates/* /404.html 404
/promotion/* /404.html 404
/*.md /404.html 404
/.git/* /404.html 404
"""

SECURITY_TXT = """Contact: mailto:asherhaseeb2026@gmail.com
Expires: 2027-12-25T00:00:00.000Z
Preferred-Languages: en, ur
Canonical: https://the-ai-pulse.pages.dev/.well-known/security.txt
"""

def shorten(text, limit):
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:—-")
    return cut + "…"

def main():
    (ROOT / "_headers").write_text(HEADERS)
    (ROOT / "_redirects").write_text(REDIRECTS)
    wk = ROOT / ".well-known"; wk.mkdir(exist_ok=True)
    (wk / "security.txt").write_text(SECURITY_TXT)

    pages = [p for p in ROOT.rglob("*.html") if "templates" not in p.parts]
    for p in pages:
        s = p.read_text(encoding="utf-8"); orig = s
        # remove verification placeholder comment
        s = re.sub(r"<!-- Google Search Console:.*?-->\s*", "", s, flags=re.S)
        # fix broken breadcrumb JSON-LD: "position":3,"Name","item"
        s = re.sub(r'("position":\d+),("(?:[^"\\]|\\.)*"),("item":)', r'\1,"name":\2,\3', s)
        # heading order: researcher h4 under h2 -> h3; footer h3 -> h2
        s = s.replace('<div class="researcher-card">', '<div class="researcher-card">')
        s = re.sub(r'(<div class="researcher-card">.*?)<h4>', r'\1<h3>', s, flags=re.S)
        # close tags for researcher headings: </h4><p class="r-inst">
        s = s.replace('</h4><p class="r-inst">', '</h3><p class="r-inst">')
        s = re.sub(r'<footer class="site">(.*?)</footer>',
                   lambda m: '<footer class="site">' + m.group(1).replace("<h3>", "<h2>").replace("</h3>", "</h2>") + '</footer>',
                   s, flags=re.S)
        # listing pages h1 -> card h3: add sr-only h2 before first card grid if jump
        heads = [int(x) for x in re.findall(r'<h([1-6])\b', s)]
        if heads[:2] == [1, 3] and 'class="sr-only">Explore' not in s:
            s = re.sub(r'(<h3[\s>])', r'<h2 class="sr-only">Explore</h2>\1', s, count=1)
        # external links: noopener noreferrer
        s = s.replace('rel="noopener"', 'rel="noopener noreferrer"')
        def ext(m):
            tag = m.group(0)
            if 'rel=' in tag: return tag
            return tag[:-1] + ' rel="noopener noreferrer">'
        s = re.sub(r'<a\b[^>]*href="https?://(?!(?:the-ai-pulse|humanity-and-ai)\.pages\.dev)[^"]*"[^>]*>', ext, s)
        # buttons without type
        s = re.sub(r'<button(?![^>]*\btype=)', '<button type="button"', s)
        # inline submit handlers -> JS
        s = s.replace(' onsubmit="return false"', ' data-prevent-submit')
        # images decoding
        s = re.sub(r'<img(?![^>]*\bdecoding=)', '<img decoding="async"', s)
        # form hardening
        s = s.replace('<input id="c-name" name="name" required', '<input id="c-name" name="name" required maxlength="100"')
        s = s.replace('<input id="c-email" name="email" type="email" required', '<input id="c-email" name="email" type="email" required maxlength="254"')
        s = s.replace('<input id="c-subject" name="subject" required>', '<input id="c-subject" name="subject" required maxlength="150" autocomplete="off">')
        s = re.sub(r'(<textarea id="c-message"[^>]*?)>', r'\1 maxlength="5000">', s) if 'maxlength="5000"' not in s else s
        s = s.replace('type="email" required placeholder="Your email address"',
                      'type="email" required maxlength="254" placeholder="Your email address"')
        # SEO title/description length (title tag + meta only; OG keeps full)
        m = re.search(r'<title>(.*?)</title>', s, re.S)
        if m and len(html.unescape(m.group(1))) > 70:
            base = re.sub(r'\s*\|\s*The AI Pulse\s*$', '', html.unescape(m.group(1)))
            new = shorten(base, 52) + " | The AI Pulse"
            s = s.replace(m.group(0), f"<title>{html.escape(new)}</title>")
        m = re.search(r'<meta name="description" content="([^"]*)"', s)
        if m and len(html.unescape(m.group(1))) > 165:
            new = shorten(m.group(1), 160)
            s = s.replace(m.group(0), f'<meta name="description" content="{html.escape(new, quote=True)}"')
        # share links encode + X domain
        s = re.sub(r'href="(https://(?:twitter\.com/intent/tweet\?url=[^"&]+&text=|wa\.me/\?text=)[^"]*)"',
                   lambda m: 'href="' + m.group(1).replace(' ', '%20').replace('?', '%3F') + '"', s)
        s = s.replace('https://twitter.com/intent/tweet', 'https://x.com/intent/tweet')
        # cache-bust
        s = re.sub(r'(assets/(?:css/style\.css|js/main\.js))\?v=[^"]+', r'\1?v=' + VER, s)
        if s != orig:
            p.write_text(s, encoding="utf-8")

    # CSS: overflow guard + sr-only + footer/researcher heading selectors
    cssp = ROOT / "assets/css/style.css"; css = cssp.read_text()
    if "secure1" not in css:
        css += """
/* secure1: flaw-fix layer */
html,body{overflow-x:clip}
img,svg,video,iframe{max-width:100%}
pre,table{display:block;max-width:100%;overflow-x:auto}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
footer h2{text-transform:uppercase;letter-spacing:.12em;font-size:.9rem;font-family:var(--sans);font-weight:800;color:#E9CF8F}
.researcher-card h3{margin:2px 0 3px;font-size:1.12rem;line-height:1.3}
.researcher-card h3 a{color:var(--beige-ink)}
a,button,input,textarea,select{touch-action:manipulation}
:focus-visible{outline:3px solid #E3B341;outline-offset:2px}
"""
        cssp.write_text(css)

    # JS: escape search rendering, prevent-submit, newsletter mailto fallback
    jsp = ROOT / "assets/js/main.js"; js = jsp.read_text()
    if "secure1" not in js:
        js = js.replace(
            'const render = (items, q) => {\n    results.innerHTML = items.length\n      ? items.map((a) => `<article class="card"><a class="card-img-link" href="${a.url}" aria-label="Read: ${a.title}"><img decoding="async" src="${a.image}" alt="" loading="lazy" width="640" height="320"></a><div class="pad"><span class="badge">${a.category}</span><h3><a href="${a.url}">${a.title}</a></h3><p>${a.summary}</p><p class="meta">${a.readingTime} min read</p><p><a class="read-link" href="${a.url}">Read article →</a></p></div></article>`).join("")',
            'const esc = (v) => String(v ?? "").replace(/[&<>"\']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;","\'":"&#39;"}[c])); // secure1\n    const render = (items, q) => {\n    results.innerHTML = items.length\n      ? items.map((a) => `<article class="card"><a class="card-img-link" href="${esc(a.url)}" aria-label="Read: ${esc(a.title)}"><img decoding="async" src="${esc(a.image)}" alt="" loading="lazy" width="640" height="320"></a><div class="pad"><span class="badge">${esc(a.category)}</span><h3><a href="${esc(a.url)}">${esc(a.title)}</a></h3><p>${esc(a.summary)}</p><p class="meta">${esc(a.readingTime)} min read</p><p><a class="read-link" href="${esc(a.url)}">Read article →</a></p></div></article>`).join("")')
        js = js.replace(
            'if (!endpoint) {\n    if (CONFIG.contactEmail && form.id === "contact-form") {',
            'if (!endpoint) {\n    if (CONFIG.contactEmail && form.id === "newsletter-form") {\n      const data = new FormData(form);\n      window.location.href = "mailto:" + CONFIG.contactEmail + "?subject=" + encodeURIComponent("Subscribe to The AI Pulse") + "&body=" + encodeURIComponent("Please subscribe " + (data.get("email") || "") + " to The AI Pulse newsletter.");\n      if (msg) msg.textContent = "Opening your email app to confirm…";\n    } else if (CONFIG.contactEmail && form.id === "contact-form") {')
        js += '\ndocument.querySelectorAll("form[data-prevent-submit]").forEach((f) => f.addEventListener("submit", (e) => e.preventDefault()));\n'
        jsp.write_text(js)
    print(f"hardened {len(pages)} pages")

if __name__ == "__main__":
    main()
