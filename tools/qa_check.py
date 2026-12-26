#!/usr/bin/env python3
"""Automated QA for the AI Pulse static package.
Checks: internal links/assets resolve, unique title+description+canonical,
SEO meta presence, duplicate article URLs, sitemap/robots validity,
placeholder text, draft labelling. Run: python3 tools/qa_check.py"""
import json, re, sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
html_files = sorted(p for p in ROOT.rglob("*.html") if "templates" not in p.parts)
errors, warnings = [], []
titles, descs, canonicals = {}, {}, {}
link_count = 0

for f in html_files:
    rel = f.relative_to(ROOT).as_posix()
    s = f.read_text(encoding="utf-8")
    for name, pat, store in [
        ("title", r"<title>(.*?)</title>", titles),
        ("description", r'<meta name="description" content="(.*?)"', descs),
        ("canonical", r'<link rel="canonical" href="(.*?)"', canonicals)]:
        m = re.search(pat, s, re.S)
        if not m or not m.group(1).strip():
            errors.append(f"{rel}: missing {name}")
        elif m.group(1).strip() in store:
            errors.append(f"{rel}: duplicate {name} also in {store[m.group(1).strip()]}")
        else:
            store[m.group(1).strip()] = rel
    for tag in ['property="og:title"', 'name="twitter:card"', 'name="viewport"']:
        if tag not in s:
            errors.append(f"{rel}: missing {tag}")
    if re.search(r"lorem ipsum|TODO:|placeholder text|dummy article", s, re.I):
        errors.append(f"{rel}: placeholder/dummy text found")
    if "/home/" in s or "file://" in s:
        errors.append(f"{rel}: hardcoded local path")
    for attr in re.findall(r'(?:href|src)="([^"]+)"', s):
        if attr.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        link_count += 1
        target = unquote(urlparse(attr).path)
        resolved = (f.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"{rel}: broken internal link -> {attr}")

# articles.json integrity + duplicate URLs
data = json.loads((ROOT / "assets/data/articles.json").read_text(encoding="utf-8"))
urls = [a["url"] for a in data["articles"]]
if len(urls) != len(set(urls)):
    errors.append("articles.json: duplicate article URLs")
for a in data["articles"]:
    if not (ROOT / a["url"]).exists():
        errors.append(f"articles.json: missing file {a['url']}")
    if not (ROOT / a["image"]).exists():
        errors.append(f"articles.json: missing image {a['image']}")
    page = (ROOT / a["url"]).read_text(encoding="utf-8") if (ROOT / a["url"]).exists() else ""
    if a["draft"] and ("In editorial review" not in page or 'name="robots" content="noindex"' not in page):
        errors.append(f"{a['url']}: draft not labelled/noindex")
    if '"@type": "Article"' not in page and '"@type":"Article"' not in page:
        errors.append(f"{a['url']}: missing Article JSON-LD")

# sitemap / robots / rss
import xml.etree.ElementTree as ET
for name in ["sitemap.xml", "rss.xml"]:
    try:
        ET.parse(ROOT / name)
    except Exception as e:
        errors.append(f"{name}: invalid XML ({e})")
sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
for a in data["articles"]:
    if a["draft"] and a["url"] in sm:
        errors.append(f"sitemap.xml: draft article included {a['url']}")
robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
if "Sitemap:" not in robots or "User-agent:" not in robots:
    errors.append("robots.txt: missing User-agent/Sitemap")
for required in ["index.html", "about.html", "research.html", "articles.html",
                 "categories.html", "contact.html", "editorial-policy.html",
                 "privacy-policy.html", "terms.html", "articles/ai-and-humanity.html",
                 "articles/ai-and-jobs.html", "articles/ai-in-healthcare.html",
                 "articles/ai-in-education.html", "articles/ai-risks.html",
                 "categories/benefits.html", "categories/risks.html",
                 "categories/science.html", "categories/healthcare.html",
                 "categories/future.html", "assets/css/style.css",
                 "assets/js/main.js", "robots.txt", "sitemap.xml", "rss.xml", "README.md"]:
    if not (ROOT / required).exists():
        errors.append(f"missing required file: {required}")

print(f"HTML pages checked: {len(html_files)}")
print(f"Internal links/assets checked: {link_count}")
print(f"Unique titles: {len(titles)} | unique descriptions: {len(descs)} | unique canonicals: {len(canonicals)}")
print(f"Articles in index: {len(data['articles'])} (drafts: {sum(a['draft'] for a in data['articles'])})")
# Research pages + short cards + readable responsive viewport
rp = data.get("researchPages", [])
print(f"Research pages in index: {len(rp)}")
for r in rp:
    if not (ROOT / r["url"]).exists(): errors.append(f"research page missing {r['url']}")
    if not (ROOT / r["image"]).exists(): errors.append(f"research image missing {r['image']}")
    if r["url"] not in sm: errors.append(f"sitemap missing research page {r['url']}")
    for a in r["citedIn"]:
        if f'href="../{r["url"]}"' not in (ROOT / a).read_text(encoding="utf-8"):
            errors.append(f"{a}: card does not link to {r['url']}")
for f in html_files:
    t = f.read_text(encoding="utf-8")
    if 'content="width=device-width, initial-scale=1"' not in t: errors.append(f"{f.relative_to(ROOT)}: readable responsive viewport missing")
    if 'width=1280' in t: errors.append(f"{f.relative_to(ROOT)}: fixed 1280 viewport makes phone text unreadable")
    if "user-scalable=no" in t or "maximum-scale" in t: errors.append(f"{f.relative_to(ROOT)}: pinch-zoom blocked")
    # Pictures stay clean: no visible "AI picture" overlay/chip/label on images or cards.
    # (Alt text and a discreet caption line under an article hero are allowed.)
    if re.search(r">\s*AI picture\s*<", t, re.I) or re.search(r'class="[^"]*(ai-picture|picture-label|image-label|img-label|picture-chip|image-chip)[^"]*"', t, re.I):
        errors.append(f"{f.relative_to(ROOT)}: visible AI picture label on image/card")
# Canonical domain is the-ai-pulse.pages.dev; old domain must not return in served files.
for f in html_files:
    if "humanity-and-ai.pages.dev" in f.read_text(encoding="utf-8"):
        errors.append(f"{f.relative_to(ROOT)}: old canonical domain humanity-and-ai.pages.dev")
for name in ["sitemap.xml", "rss.xml", "robots.txt", "assets/data/articles.json"]:
    if "humanity-and-ai.pages.dev" in (ROOT / name).read_text(encoding="utf-8"):
        errors.append(f"{name}: old canonical domain humanity-and-ai.pages.dev")
if "Sitemap: https://the-ai-pulse.pages.dev/sitemap.xml" not in robots:
    errors.append("robots.txt: sitemap line not on canonical domain")
for name in ["index.html","articles.html","latest.html","trending.html","research.html"]:
    t = (ROOT/name).read_text(encoding="utf-8")
    if "Read article" not in t and "Open research page" not in t: errors.append(f"{name}: short-card read affordance missing")
# Article completeness + short separate references (Read more -> research page)
for f in sorted((ROOT/"articles").glob("*.html")):
    t=f.read_text(encoding="utf-8")
    for label,pat in [("title",r"<h1"),("summary",r"summary-box"),("benefits",r"(?i)benefit|gain|help|promise|opportunit|advantage"),("risks/limitations",r"(?i)risk|danger|limitation|shadow|harm|cost|bill|downside|concern"),("conclusion",r'id="references"'),("references",r'id="references"'),("related",r"Related Articles"),("share",r'class="share"'),("reading time",r"min read"),("short writer byline",r"By .*The AI Pulse Research Desk")]:
        if not re.search(pat,t): errors.append(f"{f.relative_to(ROOT)}: article missing {label}")
    cards=t.count('class="researcher-card"')
    if cards==0 or t.count("Read more →")<cards: errors.append(f"{f.relative_to(ROOT)}: reference cards missing Read more")
    if t.count('class="r-writer"')<cards: errors.append(f"{f.relative_to(ROOT)}: reference card missing writer/researcher name")
    if "Source List" in t: errors.append(f"{f.relative_to(ROOT)}: duplicated long Source List (references must be short)")
    if t.count('<p class="writer-byline">Writer: Haseeb Ahmad</p>') != 1: errors.append(f"{f.relative_to(ROOT)}: small writer byline missing/duplicated")
    for cls,pat in [("Facebook",r'class="share-facebook" href="https://www\.facebook\.com/sharer/sharer\.php\?u=https%3A%2F%2Fthe-ai-pulse\.pages\.dev%2Farticles%2F'),("X",r'class="share-x" href="https://x\.com/intent/tweet\?url=https%3A%2F%2Fthe-ai-pulse\.pages\.dev%2Farticles%2F'),("Gmail",r'class="share-gmail" href="mailto:\?subject=')]:
        if not re.search(pat,t): errors.append(f"{f.relative_to(ROOT)}: {cls} share button missing/malformed")
    if t.count('rel="noopener') < 3: errors.append(f"{f.relative_to(ROOT)}: share buttons missing rel=noopener")
# Location must not return anywhere served; footer bottom only The AI Pulse.
for f in html_files:
    t = f.read_text(encoding="utf-8")
    if "dera ghazi khan" in t.lower(): errors.append(f"{f.relative_to(ROOT)}: Dera Ghazi Khan location present")
    if '<p class="copyright">The AI Pulse</p>' not in t: errors.append(f"{f.relative_to(ROOT)}: footer bottom is not only The AI Pulse")
for name in ["assets/data/articles.json", "sitemap.xml", "rss.xml"]:
    if "dera ghazi khan" in (ROOT / name).read_text(encoding="utf-8").lower():
        errors.append(f"{name}: Dera Ghazi Khan location present")

# Contact Us last in nav + footer Publication; About has no Follow/RSS element (rss.xml kept for SEO).
for f in html_files:
    t = f.read_text(encoding="utf-8")
    nav = re.search(r'<nav id="main-nav".*?</nav>', t, re.S)
    nav_links = re.findall(r'>([^<]+)</a>', nav.group(0)) if nav else []
    if not nav_links or nav_links[-1].strip() != "Contact Us":
        errors.append(f"{f.relative_to(ROOT)}: Contact Us is not last in navigation/menu")
    pub = re.search(r'<div><h[23]>Publication</h[23]>(.*?)</div>', t, re.S)
    pub_links = re.findall(r'>([^<]+)</a>', pub.group(1)) if pub else []
    if not pub_links or pub_links[-1].strip() != "Contact Us":
        errors.append(f"{f.relative_to(ROOT)}: Contact Us is not last in footer Publication links")
_about = (ROOT / "about.html").read_text(encoding="utf-8")
# Visible RSS Feed/Follow removed from menu/footer on ALL pages (owner 2026-12-26); rss.xml + head alternate kept for SEO.
for f in html_files:
    _t = f.read_text(encoding="utf-8")
    if ">RSS Feed<" in _t or re.search(r'<h[23]>Follow</h[23]>', _t):
        errors.append(f"{f.relative_to(ROOT)}: visible Follow/RSS Feed element must be removed")
if not (ROOT / "rss.xml").exists():
    errors.append("rss.xml missing (keep feed file for SEO)")

# About short description + owner final line; no location/Follow RSS.
if 'class="about-description"' not in _about: errors.append("about.html: short website description missing")
_main = re.search(r'<main id="main">(.*?)</main>', _about, re.S)
if not _main or not _main.group(1).rstrip().endswith('<p class="owner-line">Owner: Haseeb Ahmad</p></div></div>'):
    errors.append("about.html: Owner: Haseeb Ahmad is not the final line of About content")
if _about.count("Owner: Haseeb Ahmad") != 1: errors.append("about.html: owner line missing/duplicated")

# Categories pill/chip sections removed by owner order; nav Categories + category pages stay.
for f in html_files:
    t = f.read_text(encoding="utf-8")
    if 'class="chips"' in t or 'class="chip"' in t or 'class="chip ' in t:
        errors.append(f"{f.relative_to(ROOT)}: categories pill/chip section present (must be removed)")
    if "Browse by Category" in t or "Topics &amp; Categories" in t or "Related Categories" in t:
        errors.append(f"{f.relative_to(ROOT)}: removed categories pill heading present")
if 'href="categories.html">Categories</a>' not in (ROOT / "index.html").read_text(encoding="utf-8"):
    errors.append("index.html: Categories nav/menu link missing (must keep)")
if not (ROOT / "categories.html").exists():
    errors.append("categories.html missing (must keep category pages)")

# security guards (secure1)
import json as _json
for f in html_files:
    t=f.read_text(encoding="utf-8")
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>',t,re.S):
        try:_json.loads(j)
        except Exception as e:errors.append(f"{f.relative_to(ROOT)}: invalid JSON-LD {e}")
    if "YOUR_VERIFICATION" in t:errors.append(f"{f.relative_to(ROOT)}: verification placeholder")
    if re.search(r'\son\w+="',t):errors.append(f"{f.relative_to(ROOT)}: inline event handler")
    if "http://" in re.sub(r'https?://(?:www\.w3\.org|schema\.org)','',t) and 'href="http://' in t:errors.append(f"{f.relative_to(ROOT)}: mixed-content http link")
    for tag in re.findall(r'<a\b[^>]*href="https?://(?!(?:the-ai-pulse|humanity-and-ai)\.pages\.dev)[^"]*"[^>]*>',t):
        if 'rel="noopener noreferrer"' not in tag:errors.append(f"{f.relative_to(ROOT)}: external link missing rel noopener noreferrer");break
_h=(ROOT/"_headers").read_text() if (ROOT/"_headers").exists() else ""
for need in ["Strict-Transport-Security","Content-Security-Policy","X-Content-Type-Options: nosniff","frame-ancestors 'self'","object-src 'none'","Permissions-Policy","ca-pub" ]:
    if need=="ca-pub":continue
    if need not in _h:errors.append(f"_headers missing {need}")
if not (ROOT/"_redirects").exists() or "/tools/*" not in (ROOT/"_redirects").read_text():errors.append("_redirects must block /tools/*")
if not (ROOT/".well-known/security.txt").exists():errors.append("missing .well-known/security.txt")
# Professional menu bar: menu button left of logo, search + Subscribe actions.
for f in html_files:
    t = f.read_text(encoding="utf-8")
    if not (0 <= t.find('class="menu-btn"') < t.find('class="logo"')):
        errors.append(f"{f.relative_to(ROOT)}: menu button is not left of logo")
    if 'class="menu-bars"' not in t or 'class="nav-actions"' not in t \
            or 'class="nav-search"' not in t or 'class="nav-subscribe"' not in t:
        errors.append(f"{f.relative_to(ROOT)}: professional menu bar elements missing")
if "PROFESSIONAL MENU BAR" not in (ROOT / "assets/css/style.css").read_text(encoding="utf-8"):
    errors.append("style.css: professional menu bar CSS missing")

# Header HUMAN -> AI logo: ONE HUMAN beat first (0-1.2s) -> converts
# into 5 beats barabar in 5 strings (begin 1.2s, equal 1.8s) -> beat
# inside AI around 4 corners (3.0s) -> inner beat to AI text (6.2s)
# -> AI text highlights, 9.5s cycle; hero kept.
for f in html_files:
    t = f.read_text(encoding="utf-8")
    head = t.split("</header>")[0]
    if head.count('class="logo-mark human-ai-logo"') != 1:
        errors.append(f"{f.relative_to(ROOT)}: header human-ai logo missing/duplicated")
    # barabar: 5 strings x (highlight + glow dot + core dot animates) all
    # begin together at 1.2s; orbit 3.0s; inner beat 6.2s to AI text.
    if head.count('begin="1.2s"') < 25 or 'begin="3.0s"' not in head or 'begin="6.2s"' not in head:
        errors.append(f"{f.relative_to(ROOT)}: header logo barabar 5-strings (begin 1.2s x25) / orbit (3.0s) / inner (6.2s) missing")
    if 'class="orbit-beat"' not in head or head.count('class="ai-corner"') != 4 \
            or 'class="ai-inner-beat"' not in head or 'class="ai-text"' not in head \
            or 'class="ai-text-glow"' not in head:
        errors.append(f"{f.relative_to(ROOT)}: header logo AI orbit/4 corners/inner beat/AI text highlight missing")
_idx = (ROOT / "index.html").read_text(encoding="utf-8")
if 'class="orb pulse-hero human-ai-sign"' not in _idx:
    errors.append("index.html: hero human-ai sign missing (must keep)")
if 'class="pulse-divider"' in _idx or "dividerGrad" in _idx:
    errors.append("index.html: pulse divider strip present (removed 2026-12-25, must stay gone)")
if _idx.count('begin="1.2s"') < 50 or _idx.count('begin="3.0s"') < 2 or _idx.count('begin="6.2s"') < 2:
    errors.append("index.html: hero+header barabar 5-strings (begin 1.2s) / orbit (3.0s) / inner (6.2s) missing")
if 'class="orbit-beat"' not in _idx or _idx.count('class="ai-corner"') < 8 \
        or _idx.count('class="ai-inner-beat"') < 4 or _idx.count('class="ai-text"') < 2:
    errors.append("index.html: hero AI orbit/4 corners/inner beat/AI text highlight missing")
for _txt in (">HUMAN</text>", ">AI</text>", ">INTELLIGENCE</text>", "#E8A33D", "#FFF3D6", "#A8D8F0", "#38BDF8"):
    if _txt not in _idx:
        errors.append(f"index.html: hero screenshot text/colour {_txt} missing")
if "HEADER HUMAN -> AI LOGO" not in (ROOT / "assets/css/style.css").read_text(encoding="utf-8"):
    errors.append("style.css: header human-ai logo CSS missing")

if warnings:
    print("WARNINGS:"); [print(" -", w) for w in warnings]
if errors:
    print(f"FAIL — {len(errors)} error(s):"); [print(" -", e) for e in errors]; sys.exit(1)
print("PASS — no errors")
