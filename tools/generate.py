#!/usr/bin/env python3
"""
The AI Pulse static site generator (optional tool — the delivered site is
plain HTML/CSS/JS and needs NO build step to deploy).

Usage:
    pip install pyyaml          # one-time, free
    python3 tools/generate.py   # regenerates every .html file from sources

Article sources live in tools/article-sources/*.md (Markdown + YAML frontmatter).
Edit a source, re-run this script, then re-upload / push to GitHub.
Set `draft: false` in a source ONLY after human fact-checking and editorial
approval; drafts are labelled "In editorial review" everywhere.
"""
import html, json, re, shutil, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from share_buttons import share_block
from pathlib import Path
from datetime import date

try:
    import yaml
except ImportError:
    raise SystemExit("PyYAML is required:  pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "article-sources"
SITE_URL = "https://the-ai-pulse.pages.dev"  # change if your pages.dev subdomain differs
SITE_NAME = "The AI Pulse"
TAGLINE = "AI Is Changing the World. Let’s Understand What It Means for Humanity."
TODAY = date.today().isoformat()

CATEGORIES = [
    # slug, file, name, intro
    ("ai-humanity", "humanity", "AI & Humanity", "How artificial intelligence is reshaping what it means to be human — our work, relationships, values and shared future."),
    ("benefits-of-ai", "benefits", "Benefits of Artificial Intelligence", "Where AI genuinely helps: saving time, widening access to expertise, and solving problems that were previously out of reach."),
    ("risks-dangers-of-ai", "risks", "Risks & Dangers of AI", "Bias, misinformation, loss of control and other harms — examined calmly, with evidence, and without hype in either direction."),
    ("ai-future-of-jobs", "jobs", "AI & Future of Jobs", "Which tasks AI can automate, which it creates, and how workers, employers and governments are adapting."),
    ("ai-healthcare", "healthcare", "AI in Healthcare", "From medical imaging to drug discovery: where AI improves care, where it falls short, and how patients are protected."),
    ("ai-education", "education", "AI in Education", "Personal tutors, new forms of cheating, and the changing role of teachers — what research says about learning with AI."),
    ("ai-science-research", "science", "AI in Science & Research", "AI as a research instrument: protein folding, climate models, mathematics and the limits of machine discovery."),
    ("ai-human-psychology", "psychology", "AI & Human Psychology", "How people think about, trust, and form relationships with intelligent machines — and how machines differ from minds."),
    ("ai-ethics-human-rights", "ethics", "AI Ethics & Human Rights", "Privacy, fairness, accountability and dignity in the age of automated decisions."),
    ("ai-economy", "economy", "AI & Economy", "Productivity, inequality, developing countries and the global race to build and govern AI."),
    ("ai-environment", "environment", "AI & Environment", "The energy and water cost of AI — and the ways AI can help protect the planet it draws resources from."),
    ("ai-news-discoveries", "news", "AI News & Discoveries", "Important developments explained with context: what happened, why it matters, and what remains uncertain."),
    ("future-of-civilization", "future", "Future of Civilization", "Long-horizon thinking about superintelligence, control, and what human life may look like in 2050 and beyond."),
]
CAT = {c[0]: c for c in CATEGORIES}
AUTHORS = {
    "editorial-team": ("The AI Pulse Research Desk", "Research & Editorial",
        "The AI Pulse editorial team researches how artificial intelligence is transforming society, science, education, healthcare, business and the future of civilization. Articles are written from reliable sources, reviewed before publication, and corrected transparently when needed."),
    "haseeb-ahmad": ("Haseeb Ahmad", "Founder & Editor",
        "Haseeb Ahmad is the founder and editor of The AI Pulse, an independent educational publication exploring what artificial intelligence means for humanity. He oversees editorial review: no article is published without human fact-checking and approval."),
}
# The five article filenames named in the project structure map to these sources.
FILE_MAP = {
    "01": "ai-and-humanity", "04": "ai-and-jobs", "05": "ai-in-healthcare",
    "06": "ai-in-education", "03": "ai-risks",
}

def esc(s): return html.escape(str(s), quote=True)

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")

def md_inline(s):
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    return s

def md_to_html(md):
    """Minimal Markdown: H2/H3, paragraphs, lists, blockquotes. Returns (html, toc)."""
    out, toc, para, lst = [], [], [], None
    def flush_para():
        if para: out.append("<p>" + md_inline(" ".join(para)) + "</p>"); para.clear()
    def flush_list():
        nonlocal lst
        if lst: out.append("<ul>" + "".join(f"<li>{md_inline(i)}</li>" for i in lst) + "</ul>"); lst = None
    for raw in md.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            flush_para(); flush_list()
            text = line[3:].strip(); anchor = slugify(text); toc.append((anchor, text))
            out.append(f'<h2 id="{anchor}">{esc(text)}</h2>')
        elif line.startswith("### "):
            flush_para(); flush_list(); out.append(f"<h3>{esc(line[4:].strip())}</h3>")
        elif line.startswith("# "):
            flush_para(); flush_list()  # H1 comes from frontmatter title
        elif re.match(r"^[-*] ", line):
            flush_para(); lst = (lst or []) + [line[2:]]
        elif re.match(r"^\d+\. ", line):
            flush_para(); lst = (lst or []) + [re.sub(r"^\d+\. ", "", line)]
        elif line.startswith("> "):
            flush_para(); flush_list(); out.append(f"<blockquote>{md_inline(line[2:])}</blockquote>")
        elif not line:
            flush_para(); flush_list()
        else:
            para.append(line)
    flush_para(); flush_list()
    return "\n".join(out), toc

def load_articles():
    arts = []
    for path in sorted(SRC.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        if not m: raise SystemExit(f"Missing frontmatter: {path.name}")
        meta, body = yaml.safe_load(m.group(1)), m.group(2).strip()
        num = path.name[:2]
        meta["_file"] = FILE_MAP.get(num, slugify(meta["title"])) + ".html"
        meta["_body"] = body
        meta["_words"] = len(re.findall(r"\S+", re.sub(r"[#>*\-\[\]()]", " ", body)))
        meta["readingTime"] = max(1, round(meta["_words"] / 200))
        meta["pubDate"] = str(meta["pubDate"]); meta["updatedDate"] = str(meta["updatedDate"])
        arts.append(meta)
    return arts

ARTICLES = load_articles()
PUBLISHED = [a for a in ARTICLES if not a.get("draft", True)]
DRAFTS = [a for a in ARTICLES if a.get("draft", True)]

def rel(depth): return "../" * depth

def head(title, description, path, depth, og_type="website", extra=""):
    url = f"{SITE_URL}/{path}" if path else SITE_URL + "/"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/assets/images/og-cover.svg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{SITE_URL}/assets/images/og-cover.svg">
<meta name="google-site-verification" content="t-WdIDZ9pKG4CEAunu0GuwyCmiNP07i0fwPE6Aa3-vY" />
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1955707310300013" crossorigin="anonymous"></script>
<link rel="icon" href="{rel(depth)}assets/images/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME} RSS" href="{rel(depth)}rss.xml">
<link rel="stylesheet" href="{rel(depth)}assets/css/style.css">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">{esc(TAGLINE)}</div></div>
<header class="site"><div class="nav">
<button type="button" class="menu-btn" aria-expanded="false" aria-controls="main-nav" aria-label="Open menu"><span class="menu-bars" aria-hidden="true"><span></span><span></span><span></span></span><span class="menu-label">Menu</span></button>
<a class="logo" href="{rel(depth)}index.html"><svg class="logo-mark human-ai-logo" viewBox="0 0 150 58" aria-hidden="true" focusable="false"><defs><radialGradient id="hlCircle" cx="50%" cy="42%"><stop offset="0%" stop-color="#1D3A66"/><stop offset="100%" stop-color="#081426"/></radialGradient><linearGradient id="hlEcg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/><stop offset="1" stop-color="#A8D8F0"/></linearGradient><linearGradient id="hlRing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/><stop offset="1" stop-color="#38BDF8"/></linearGradient></defs><circle cx="118" cy="29" r="27" fill="none" stroke="#38BDF8" stroke-width="1.1" stroke-dasharray="2 5" opacity=".55"/><circle cx="118" cy="29" r="24" fill="url(#hlCircle)"/><circle cx="118" cy="29" r="24" fill="none" stroke="url(#hlRing)" stroke-width="1.4" opacity=".9"/><path d="M101 14L118 29L135 14M101 44L118 29L135 44M118 8V50M101 14V44M135 14V44" fill="none" stroke="#38BDF8" stroke-width=".9" opacity=".55"/><circle cx="101" cy="14" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/></circle><circle cx="101" cy="14" r="1.3" fill="#FFF3D6"/><circle cx="101" cy="29" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="0.9s" repeatCount="indefinite"/></circle><circle cx="101" cy="29" r="1.3" fill="#FFF3D6"/><circle cx="101" cy="44" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="1.8s" repeatCount="indefinite"/></circle><circle cx="101" cy="44" r="1.3" fill="#FFF3D6"/><circle cx="118" cy="8" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="2.7s" repeatCount="indefinite"/></circle><circle cx="118" cy="8" r="1.3" fill="#FFF3D6"/><circle cx="135" cy="14" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="3.6s" repeatCount="indefinite"/></circle><circle cx="135" cy="14" r="1.3" fill="#FFF3D6"/><circle cx="135" cy="44" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="4.5s" repeatCount="indefinite"/></circle><circle cx="135" cy="44" r="1.3" fill="#FFF3D6"/><circle cx="118" cy="50" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="5.4s" repeatCount="indefinite"/></circle><circle cx="118" cy="50" r="1.3" fill="#FFF3D6"/><path d="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6" stroke="url(#hlEcg)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="7" opacity=".16"/><path d="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6" stroke="url(#hlEcg)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.7"/><path d="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6" stroke="#FFFBEF" stroke-width="4.6" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1158;0.1263;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/></path><circle r="6.5" fill="#E8A33D" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="0.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6"/></circle><circle r="3.4" fill="#FFFBEF" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="0.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6"/></circle><circle cx="35" cy="15" r="3.6" fill="#FFF3D6"><animate attributeName="r" values="3.6;5.6;3.6;3.6" keyTimes="0;0.0695;0.1053;1" dur="9.5s" repeatCount="indefinite"/></circle><path d="M60 29 C76 15 90 13 105 17" stroke="#E8A33D" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C76 15 90 13 105 17" stroke="#E8A33D" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#E8A33D" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 15 90 13 105 17"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#E8A33D" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 15 90 13 105 17"/></circle><path d="M60 29 C77 21 91 20 104 23" stroke="#F5D9A8" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C77 21 91 20 104 23" stroke="#F5D9A8" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#F5D9A8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 21 91 20 104 23"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#F5D9A8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 21 91 20 104 23"/></circle><path d="M60 29 C78 29 92 29 104 29" stroke="#FFF3D6" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C78 29 92 29 104 29" stroke="#FFF3D6" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#FFF3D6" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C78 29 92 29 104 29"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#FFF3D6" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C78 29 92 29 104 29"/></circle><path d="M60 29 C77 37 91 38 104 35" stroke="#A8D8F0" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C77 37 91 38 104 35" stroke="#A8D8F0" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#A8D8F0" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 37 91 38 104 35"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#A8D8F0" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 37 91 38 104 35"/></circle><path d="M60 29 C76 43 90 45 105 41" stroke="#38BDF8" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C76 43 90 45 105 41" stroke="#38BDF8" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#38BDF8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 43 90 45 105 41"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#38BDF8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 43 90 45 105 41"/></circle><circle cx="118" cy="29" r="12.5" fill="#071426" stroke="url(#hlRing)" stroke-width="1.8"/><circle class="ai-corner" cx="137" cy="10" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.3389;0.3579;0.3947;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-corner" cx="137" cy="48" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.4232;0.4421;0.4789;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-corner" cx="99" cy="48" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.5074;0.5263;0.5632;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-corner" cx="99" cy="10" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.5916;0.6105;0.6474;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="orbit-beat" r="5.5" fill="#38BDF8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.3284;0.3368;1" dur="9.5s" begin="3.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="3.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.3368;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 A27 27 0 1 1 117.9 2"/></circle><circle class="orbit-beat" r="2.9" fill="#FFFBEF" stroke="#38BDF8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.3284;0.3368;1" dur="9.5s" begin="3.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="3.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.3368;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 A27 27 0 1 1 117.9 2"/></circle><path d="M118 2 C142 8 146 32 128 44 C114 53 104 42 118 29" stroke="#FFF3D6" stroke-width="4.6" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1158;0.1263;1" dur="9.5s" begin="6.2s" repeatCount="indefinite"/></path><circle class="ai-inner-beat" r="6" fill="#38BDF8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="6.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="6.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 C142 8 146 32 128 44 C114 53 104 42 118 29"/></circle><circle class="ai-inner-beat" r="3.1" fill="#FFFBEF" stroke="#38BDF8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="6.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="6.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 C142 8 146 32 128 44 C114 53 104 42 118 29"/></circle><circle class="ai-text-glow" cx="118" cy="29" r="14.5" fill="none" stroke="#FFF3D6" stroke-width="2.4" opacity="0"><animate attributeName="opacity" values="0;0;.95;.95;0;0" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-text-glow" cx="118" cy="29" r="11" fill="#FFF3D6" opacity="0"><animate attributeName="opacity" values="0;0;.3;.3;0;0" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/></circle><text class="ai-text" x="118" y="34" text-anchor="middle" font-family="Georgia,serif" font-size="12.5" font-weight="bold" fill="#F3E9CF"><animate attributeName="fill" values="#F3E9CF;#F3E9CF;#FFFFFF;#FFE9A8;#F3E9CF;#F3E9CF" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/><animate attributeName="font-size" values="12.5;12.5;14.5;14.5;12.5;12.5" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/>AI</text></svg>The AI <span>Pulse</span></a>
<nav id="main-nav" aria-label="Main">
<a href="{rel(depth)}index.html">Home</a>
<a href="{rel(depth)}research.html">Research</a>
<a href="{rel(depth)}articles.html">Articles</a>
<a href="{rel(depth)}categories.html">Categories</a>
<a href="{rel(depth)}about.html">About</a>
<a href="{rel(depth)}search.html">Search</a>
<a href="{rel(depth)}contact.html">Contact Us</a>
</nav><div class="nav-actions"><a class="nav-search" href="{rel(depth)}search.html" aria-label="Search articles"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg></a><a class="nav-subscribe" href="{rel(depth)}index.html#newsletter">Subscribe</a></div></div></header>
<main id="main">
"""

def foot(depth, follow=False):  # visible RSS/Follow removed by owner order 2026-12-26; rss.xml kept for SEO
    r = rel(depth)
    follow_col = ""  # no visible RSS Feed in menu/footer
    return f"""</main>
<footer class="site"><div class="wrap">
<div class="cols">
<div><h3>The AI Pulse</h3><p>{esc(TAGLINE)}</p><p>Independent, research-based and free to read.</p></div>
<div><h3>Publication</h3><a href="{r}about.html">About Us</a><a href="mailto:asherhaseeb2026@gmail.com">asherhaseeb2026@gmail.com</a><a href="{r}research.html">Research &amp; Studies</a><a href="{r}authors/index.html">Authors</a><a href="{r}contact.html">Contact Us</a></div>
<div><h3>Policies</h3><a href="{r}editorial-policy.html">Editorial Policy</a><a href="{r}fact-checking-policy.html">Fact-Checking Policy</a><a href="{r}privacy-policy.html">Privacy Policy</a><a href="{r}terms.html">Terms &amp; Conditions</a><a href="{r}disclaimer.html">Disclaimer</a></div>
{follow_col}
</div>
<p class="copyright">The AI Pulse</p>
</div></footer>
<script src="{r}assets/js/main.js" defer></script>
</body>
</html>
"""

def write(path, content):
    p = ROOT / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8"); return path

def card(a, depth):
    r = rel(depth); cat = CAT[a["category"]]
    badge = '<span class="badge draft">In editorial review</span>' if a.get("draft", True) else '<span class="badge">Published</span>'
    return f"""<article class="card" data-category="{a['category']}">
<img src="{r}assets/images/categories/{cat[1]}.svg" alt="{esc(a.get('imageAlt',''))}" loading="lazy" width="640" height="320">
<div class="pad">{badge} <span class="badge">{esc(cat[2])}</span>
<h3><a href="{r}articles/{a['_file']}">{esc(a['title'])}</a></h3>
<p>{esc(a['summary'])}</p>
<p class="meta">{esc(AUTHORS[a['author']][0])} · {a['pubDate']} · {a['readingTime']} min read</p>
</div></article>"""

def cards(arts, depth, cls="grid"):
    if not arts:
        return '<div class="notice">No articles in this section yet. New research is added after editorial review — see <a href="' + rel(depth) + 'articles.html">all articles</a>.</div>'
    return f'<div class="{cls}">' + "\n".join(card(a, depth) for a in arts) + "</div>"

def newsletter(depth):
    return """<div class="wrap"><section class="newsletter" aria-labelledby="nl-h">
<h2 id="nl-h">The AI Pulse Briefing</h2>
<p>One thoughtful email on the research that matters — benefits, risks and what it means for people. Free, no spam, unsubscribe any time.</p>
<form id="newsletter-form" novalidate>
<label class="hp" for="nl-website">Leave this field empty</label><input class="hp" id="nl-website" name="website" tabindex="-1" autocomplete="off">
<label for="nl-email" style="position:absolute;left:-9999px">Email address</label>
<input id="nl-email" name="email" type="email" required placeholder="Your email address" autocomplete="email">
<button type="submit">Subscribe free</button>
<p class="form-msg" role="status"></p></form></section></div>"""

def ad_slot():
    return '<div class="ad-slot" aria-label="Advertisement"><span class="ad-label">Advertisement</span><ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-1955707310300013" data-ad-format="auto" data-full-width-responsive="true"></ins></div>'

ORB = """<svg viewBox="0 0 300 300" role="img" aria-label="Glowing blue orbital emblem representing artificial intelligence">
<defs><radialGradient id="g" cx="50%" cy="45%"><stop offset="0%" stop-color="#7dd3fc"/><stop offset="55%" stop-color="#2563EB"/><stop offset="100%" stop-color="#0B1220"/></radialGradient></defs>
<circle cx="150" cy="150" r="72" fill="url(#g)" opacity=".95"/>
<ellipse cx="150" cy="150" rx="138" ry="48" fill="none" stroke="#38bdf8" stroke-width="2" transform="rotate(-18 150 150)"/>
<ellipse cx="150" cy="150" rx="138" ry="48" fill="none" stroke="#2563EB" stroke-width="2" transform="rotate(24 150 150)"/>
<ellipse cx="150" cy="150" rx="110" ry="110" fill="none" stroke="#1e40af" stroke-width="1.5" stroke-dasharray="4 7"/>
<circle cx="268" cy="104" r="6" fill="#7dd3fc"/><circle cx="44" cy="205" r="5" fill="#38bdf8"/><circle cx="205" cy="262" r="4" fill="#93c5fd"/>
<text x="150" y="172" text-anchor="middle" font-family="Georgia,serif" font-size="74" fill="#ffffff" font-weight="bold">AI</text></svg>"""

def by_cat(slug): return [a for a in ARTICLES if a["category"] == slug]

ORG_JSONLD = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "Organization", "name": SITE_NAME,
    "url": SITE_URL + "/", "description": TAGLINE,
    "logo": SITE_URL + "/assets/images/favicon.svg"}) + '</script>\n'

def homepage():
    featured = [a for a in ARTICLES if a.get("featured")][:3]
    latest = sorted(ARTICLES, key=lambda a: (a["pubDate"], a["_file"]), reverse=True)[:6]
    benefits = by_cat("benefits-of-ai") + by_cat("ai-healthcare") + by_cat("ai-education")
    risks = by_cat("risks-dangers-of-ai") + by_cat("ai-ethics-human-rights")
    world = [a for a in ARTICLES if a["_file"] in ("ai-and-the-future-of-developing-countries.html", "the-farmer-the-forecast-and-the-phone-ai-in-the-fields-we-eat-from.html", "deepfakes-and-the-future-of-truth.html")] or ARTICLES[13:16]
    future = by_cat("future-of-civilization")
    trending = ARTICLES[3:9]
    body = f"""
<section class="hero"><div class="wrap hero-grid">
<div><p class="eyebrow">Independent AI Research Magazine</p>
<h1>Understanding AI. Protecting Humanity. Exploring Our Future.</h1>
<p class="lede">Independent research and insights into how artificial intelligence is transforming human civilization.</p>
<a class="btn" href="research.html">Explore the research</a><a class="btn ghost" href="categories.html">Browse categories</a>
<div class="hero-stats"><div><strong>Categories</strong>Research areas</div><div><strong>{len(PUBLISHED)}</strong>Published articles</div><div><strong>100%</strong>Sources cited</div></div></div>
<div class="orb">{ORB}</div></div></section>
<div class="wrap">
<div class="notice"><strong>Editorial note:</strong> {len(PUBLISHED)} research articles are published after human fact-checking and editorial approval; {len(DRAFTS)} remain <em>in editorial review</em> and are labelled as drafts, per our <a href="editorial-policy.html">Editorial Policy</a>.</div>
<section class="block"><div class="section-head"><h2>Featured Research</h2><a href="research.html">All research →</a></div>{cards(featured,0)}</section>
{ad_slot()}
<section class="block"><div class="section-head"><h2>Latest Research</h2><a href="latest.html">Latest articles →</a></div>{cards(latest,0)}</section>
<section class="block"><div class="section-head"><h2>AI Benefits vs AI Risks</h2></div>
<div class="split">
<div class="panel benefits"><span class="badge benefit">Opportunities</span><h3>What AI can do for humanity</h3>
<ul><li>Better healthcare, education and scientific discovery</li><li>Access to expertise for people far from specialists</li><li>Time saved on repetitive work</li></ul>
<p><a href="categories/benefits.html">Explore the benefits of AI →</a></p></div>
<div class="panel risks"><span class="badge risk">Challenges</span><h3>What humanity must guard against</h3>
<ul><li>Bias, misinformation and deepfakes</li><li>Privacy loss and unaccountable decisions</li><li>Job disruption and concentration of power</li></ul>
<p><a href="categories/risks.html">Explore the risks of AI →</a></p></div></div>
{cards((benefits[:2]+risks[:1]),0)}</section>
<section class="block"><div class="section-head"><h2>AI Around the World</h2><a href="categories/news.html">AI news &amp; discoveries →</a></div>{cards(world,0)}</section>
<section class="block"><div class="section-head"><h2>Future of Humanity</h2><a href="categories/future.html">Future of civilization →</a></div>{cards(future,0,"grid two")}<div class="panel" style="margin-top:20px"><h3>The questions we exist to explore</h3><ul>
<li>Will AI make humanity more powerful — or more dependent?</li>
<li>Can AI create a better world?</li>
<li>Will machines replace human creativity?</li>
<li>Can AI threaten human freedom?</li>
<li>How can humanity benefit from AI without losing control?</li></ul>
<p>The AI Pulse is a serious independent research publication — not just AI tools information. Learn. Research. Discover. Transform.</p></div></section>
<section class="block"><div class="section-head"><h2>Research Highlights</h2><a href="research.html">Research &amp; studies →</a></div>{cards(ARTICLES[6:9],0)}</section>
<section class="block"><div class="section-head"><h2>Popular Articles</h2><a href="articles.html">All articles →</a></div>{cards(ARTICLES[9:12],0)}</section>
<section class="block"><div class="section-head"><h2>Trending Articles</h2><a href="trending.html">Trending →</a></div>{cards(trending,0)}</section>
</div>
{newsletter(0)}
"""
    return head(f"{SITE_NAME} — Understanding AI. Protecting Humanity.", TAGLINE, "", 0, extra=ORG_JSONLD) + body + foot(0)

def page_head(title, intro, crumbs):
    return f'<section class="page-head"><div class="wrap"><p class="breadcrumbs">{crumbs}</p><h1>{esc(title)}</h1><p>{esc(intro)}</p></div></section>'

def listing_page(fname, title, intro, arts, depth=0, path=None):
    body = page_head(title, intro, f'<a href="{rel(depth)}index.html">Home</a> › {esc(title)}')
    body += f'<div class="wrap"><section class="block">{cards(arts, depth)}</section>{ad_slot()}</div>' + newsletter(depth)
    return write(fname, head(f"{title} | {SITE_NAME}", intro[:160], path or fname, depth) + body + foot(depth))

def simple_page(fname, title, description, body_html, depth=0):
    body = page_head(title, description, f'<a href="{rel(depth)}index.html">Home</a> › {esc(title)}')
    body += f'<div class="wrap prose-page"><div class="prose">{body_html}</div></div>'
    return write(fname, head(f"{title} | {SITE_NAME}", description[:160], fname, depth) + body + foot(depth, follow=fname != "about.html"))

def article_page(a):
    cat = CAT[a["category"]]; author = AUTHORS[a["author"]]
    body_html, toc = md_to_html(a["_body"])
    draft = a.get("draft", True)
    related = [x for x in ARTICLES if x is not a and x["category"] == a["category"]][:3] or [x for x in ARTICLES if x is not a][:3]
    url = f"{SITE_URL}/articles/{a['_file']}"
    jsonld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"],
              "description": a["seoDescription"], "author": {"@type": "Person", "name": "Haseeb Ahmad"},
              "datePublished": a["pubDate"], "dateModified": a["updatedDate"],
              "mainEntityOfPage": url, "image": f"{SITE_URL}/assets/images/categories/{cat[1]}.svg"}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
        {"@type": "ListItem", "position": 2, "name": cat[2], "item": f"{SITE_URL}/categories/{cat[1]}.html"},
        {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]}
    extra = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>\n'
    extra += f'<script type="application/ld+json">{json.dumps(crumbs)}</script>\n' 
    if draft:
        extra += '<meta name="robots" content="noindex">\n'  # drafts must not be indexed as published
    toc_html = "".join(f'<li><a href="#{anchor}">{esc(text)}</a></li>' for anchor, text in toc)
    refs = "".join(f'<li>{esc(r["title"])} — {esc(r["publisher"])}. <a href="{esc(r["url"])}" rel="noopener">{esc(r["url"])}</a></li>' for r in a.get("references", []))
    share_url = url
    draft_notice = ('<div class="notice"><strong>Draft — in editorial review.</strong> This article has not yet completed human fact-checking and editorial approval and is not presented as published research. It is excluded from search-engine indexing until approved.</div>' if draft else "")
    body = f"""
<section class="article-hero"><div class="wrap">
<p class="breadcrumbs"><a href="../index.html">Home</a> › <a href="../categories.html">Categories</a> › <a href="../categories/{cat[1]}.html">{esc(cat[2])}</a> › {esc(a['title'])}</p>
{'<span class="badge draft">In editorial review</span>' if draft else '<span class="badge">Published</span>'} <span class="badge">{esc(cat[2])}</span>
<h1>{esc(a['title'])}</h1><p class="subtitle">{esc(a['subtitle'])}</p>
<p class="meta" style="color:#c7d5ee">By <a href="../authors/{a['author']}.html" style="color:#fff">{esc(author[0])}</a> · Published {a['pubDate']} · Last updated {a['updatedDate']} · {a['readingTime']} min read</p>
</div></section>
<div class="wrap">{draft_notice}
<img src="../assets/images/categories/{cat[1]}.svg" alt="{esc(a.get('imageAlt',''))}" width="1200" height="600" style="border-radius:14px;margin-top:10px">
<div class="article-layout">
<aside class="toc" aria-label="Table of contents"><h2>Contents</h2><ol>{toc_html}</ol></aside>
<article class="prose">
<div class="summary-box"><strong>Summary.</strong> {esc(a['summary'])}</div>
{body_html}
<h2 id="source-list">Source List</h2><ol class="refs">{refs}</ol>
<p class="meta">Tags: {esc(', '.join(a.get('tags', [])))}</p>
{share_block(a['title'], share_url)}
{ad_slot()}
<p class="writer-byline">Writer: Haseeb Ahmad</p>
</article></div>
<section class="block"><div class="section-head"><h2>Related Articles</h2></div>{cards(related,1)}</section>
</div>"""
    html_doc = head(a.get("seoTitle", a["title"]), a.get("seoDescription", a["summary"]),
                    f"articles/{a['_file']}", 1, og_type="article", extra=extra) + body + foot(1)
    return write(f"articles/{a['_file']}", html_doc)

def category_pages():
    out = []
    for slug, file, name, intro in CATEGORIES:
        arts = by_cat(slug)
        body = page_head(name, intro, f'<a href="../index.html">Home</a> › <a href="../categories.html">Categories</a> › {esc(name)}')
        body += f'<div class="wrap"><section class="block"><div class="section-head"><h2>Articles in {esc(name)}</h2></div>{cards(arts,1)}</section></div>' + newsletter(1)
        out.append(write(f"categories/{file}.html",
                         head(f"{name} | {SITE_NAME}", intro[:160], f"categories/{file}.html", 1) + body + foot(1)))
    # Categories index
    items = "".join(f'<article class="card"><img src="assets/images/categories/{c[1]}.svg" alt="Illustration for {esc(c[2])}" loading="lazy" width="640" height="320"><div class="pad"><h3><a href="categories/{c[1]}.html">{esc(c[2])}</a></h3><p>{esc(c[3])}</p><p class="meta">{len(by_cat(c[0]))} article{'s' if len(by_cat(c[0]))!=1 else ''}</p></div></article>' for c in CATEGORIES)
    body = page_head("Categories", "Research areas covering how artificial intelligence affects humanity, society, science and the future of civilization.",
                     '<a href="index.html">Home</a> › Categories')
    body += f'<div class="wrap"><section class="block"><div class="cat-list">{items}</div></section></div>' + newsletter(0)
    out.append(write("categories.html", head(f"Categories | {SITE_NAME}", "The AI Pulse research categories.", "categories.html", 0) + body + foot(0)))
    return out

def author_pages():
    out = []
    items = "".join(f'<article class="card"><div class="pad"><span class="badge">{esc(role)}</span><h3><a href="{slug}.html">{esc(name)}</a></h3><p>{esc(bio)}</p></div></article>' for slug, (name, role, bio) in AUTHORS.items())
    body = page_head("Authors", "The people and editorial team behind The AI Pulse. No university or institutional affiliation is claimed.",
                     '<a href="../index.html">Home</a> › Authors')
    body += f'<div class="wrap"><section class="block"><div class="grid two">{items}</div></section></div>'
    out.append(write("authors/index.html", head(f"Authors | {SITE_NAME}", "The AI Pulse authors and editorial team.", "authors/index.html", 1) + body + foot(1)))
    for slug, (name, role, bio) in AUTHORS.items():
        arts = [a for a in ARTICLES if a["author"] == slug]
        body = page_head(name, role, f'<a href="../index.html">Home</a> › <a href="index.html">Authors</a> › {esc(name)}')
        body += f'<div class="wrap prose-page"><div class="prose"><p>{esc(bio)}</p></div><section class="block"><div class="section-head"><h2>Articles</h2></div>{cards(arts,1)}</section></div>'
        out.append(write(f"authors/{slug}.html", head(f"{name} | {SITE_NAME}", bio[:160], f"authors/{slug}.html", 1) + body + foot(1)))
    return out

def research_page():
    highlights = [a for a in ARTICLES if a.get("featured")] + ARTICLES[6:8]
    sources = []
    seen = set()
    for a in ARTICLES:
        for r in a.get("references", []):
            if r["url"] not in seen:
                seen.add(r["url"]); sources.append(r)
    src_html = "".join(f'<li>{esc(r["title"])} — {esc(r["publisher"])}. <a href="{esc(r["url"])}" rel="noopener">{esc(r["url"])}</a></li>' for r in sources[:24])
    body = page_head("Research & Studies", "Scientific highlights and study summaries, each linked to its original institution, journal or official source. We claim no university or institutional affiliation.",
                     '<a href="index.html">Home</a> › Research &amp; Studies')
    body += f"""<div class="wrap">
<section class="block"><div class="section-head"><h2>Scientific Highlights</h2></div>{cards(highlights,0)}</section>
<section class="block"><div class="prose"><h2>Sources We Rely On</h2>
<p>Every article cites its sources with direct links and publication information where available. The institutions and publications below are sources we read and cite — not affiliations or endorsements.</p>
<ol class="refs">{src_html}</ol></div></section></div>""" + newsletter(0)
    return write("research.html", head(f"Research & Studies | {SITE_NAME}", "AI research highlights and studies with direct source links.", "research.html", 0) + body + foot(0))

def articles_page():
    featured = [a for a in ARTICLES if a.get("featured")]
    body = page_head("All Articles", "Every The AI Pulse research article, written in plain human language with sources you can check. Anything still labelled “In editorial review” is a draft awaiting approval.",
                     '<a href="index.html">Home</a> › Articles')
    body += f"""<div class="wrap">
<form action="search.html" method="get" role="search" style="margin:26px 0">
<label for="articles-search">Search articles by title or keyword</label>
<div style="display:flex;gap:10px;flex-wrap:wrap"><input id="articles-search" name="q" type="search" placeholder="e.g. jobs, privacy, healthcare" style="flex:1;min-width:220px">
<button type="submit">Search</button></div></form>
<section class="block"><div class="section-head"><h2>Featured</h2></div>{cards(featured,0)}</section>
<section class="block">{cards(ARTICLES,0)}</section>{ad_slot()}</div>""" + newsletter(0)
    return write("articles.html", head(f"All Articles | {SITE_NAME}", "Read every The AI Pulse article on AI and humanity: jobs, healthcare, education, privacy, deepfakes, the economy and life in 2050, sources included.", "articles.html", 0) + body + foot(0))

def search_page():
    body = page_head("Search", "Search article titles, summaries, categories and keywords.",
                     '<a href="index.html">Home</a> › Search')
    body += """<div class="wrap"><form role="search" style="margin:26px 0" data-prevent-submit>
<label for="search-input">Search The AI Pulse</label>
<input id="search-input" type="search" placeholder="Type a keyword, e.g. education" autocomplete="off"></form>
<section class="block"><div id="search-results" class="grid" aria-live="polite"></div></section></div>"""
    return write("search.html", head(f"Search | {SITE_NAME}", "Search The AI Pulse research articles.", "search.html", 0) + body + foot(0))

POLICIES = {
    "about.html": ("About Us", "About The AI Pulse: an independent, evidence-first research magazine examining how AI affects humanity, work, health, education and freedom.",
        """<p class="about-description">The AI Pulse is an independent research magazine exploring how artificial intelligence affects people, work, health, education, privacy and our shared future.</p><h2>Our Purpose</h2><p>The AI Pulse is an independent educational and research-based digital publication exploring how artificial intelligence is transforming humanity, society, science, technology, education, healthcare, business and the future of civilization.</p>
<h2>Our Vision</h2><p>AI is changing the world. We help international readers — students, researchers, educators, technology professionals and the general public — understand what it means for humanity, in clear language and with evidence.</p>
<h2>Independence</h2><p>We are independent. We claim no university, institutional or corporate affiliation, and no organisation endorses or controls our editorial decisions. Sources we cite are credited in every article.</p>
<h2>Educational Mission</h2><p>We distinguish verified facts from opinion and prediction, present benefits and risks together, explain limitations and uncertainty, and never fabricate statistics, research papers, authors or quotations. No article is published without human fact-checking and editorial approval.</p>
<h2>The Questions We Exist to Explore</h2>
<ul><li>Will AI make humanity more powerful — or more dependent?</li>
<li>Can AI create a better world?</li>
<li>Will machines replace human creativity?</li>
<li>Can AI threaten human freedom?</li>
<li>How can humanity benefit from AI without losing control?</li></ul>
<p>We are a serious independent research publication, not just a source of AI tools information: Learn. Research. Discover. Transform.</p>
<h2>Who We Are</h2><p>Meet our <a href="authors/index.html">authors and editorial team</a>, read our <a href="editorial-policy.html">Editorial Policy</a>, or <a href="contact.html">contact us</a>.</p><p class="owner-line">Owner: Haseeb Ahmad</p>"""),
    "editorial-policy.html": ("Editorial Policy", "How The AI Pulse researches, fact-checks, references and corrects its articles.",
        """<h2>Research Standards</h2><p>Articles are based on reliable sources: peer-reviewed research, universities, research institutions and official reports where available. Every article includes references with direct source links.</p>
<h2>Fact-Checking</h2><p>Drafts are reviewed by a human editor before publication. We never invent research, statistics, authors, quotations or references, and we separate evidence from prediction.</p>
<h2>Our Editorial Principle</h2>
<p><strong>Every research article contains evidence, limitations and opposing viewpoints.</strong> This is how we build credibility: readers should always be able to see what is known, what is uncertain, and what reasonable people disagree about.</p>
<h2>Balance and Independence</h2><p>We present positive and negative consequences, disclose limitations and uncertainty, and keep editorial decisions independent of advertisers or sponsors. We claim no institutional affiliation.</p>
<h2>Corrections</h2><p>When we make a mistake, we correct it transparently and update the article's “last updated” date. Readers can report errors via the <a href="contact.html">contact page</a>.</p>
<h2>Responsible AI Reporting</h2><p>AI tools may assist research and drafting, but automatically generated articles are never published without human fact-checking and editorial approval. Drafts in review are labelled as such and excluded from search indexing.</p>"""),
    "fact-checking-policy.html": ("Fact-Checking Policy", "How The AI Pulse verifies claims, sources and statistics before publication.",
        """<h2>Verification</h2><p>Claims are checked against primary or authoritative sources. Statistics are used only when they come from a cited, verifiable source; otherwise we describe findings qualitatively.</p>
<h2>Sources</h2><p>We prefer peer-reviewed journals, universities, research institutions and official reports, with direct links and publication dates where available.</p>
<h2>Uncertainty</h2><p>Where evidence is limited or experts disagree, we say so. Predictions about the future are labelled as predictions, not facts.</p>
<h2>Corrections</h2><p>Verified errors are corrected promptly, the update date is changed, and significant corrections are noted in the article.</p>"""),
    "privacy-policy.html": ("Privacy Policy", "What data The AI Pulse does and does not collect.",
        """<h2>What We Collect</h2><p>This website uses Google AdSense to show advertisements. Google and its partners may use cookies and similar technologies to serve and measure ads, including personalised ads based on your visits to this and other websites. Reading articles requires no account, and we do not sell your personal data.</p>
<h2>Forms</h2><p>The newsletter and contact forms only transmit data if the site owner connects a free form endpoint (documented in the README). Until then, submitting a form sends nothing and the page tells you so.</p>
<h2>Advertising &amp; Cookies</h2><p>Google AdSense serves ads on this site. You can control ad personalisation in your Google Ads Settings, and block or delete cookies in your browser settings. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this website or other websites.</p>
<h2>External Links</h2><p>Articles link to external sources. We are not responsible for the privacy practices of other websites.</p>"""),
    "terms.html": ("Terms & Conditions", "Terms of use for The AI Pulse.",
        """<h2>Educational Use</h2><p>Content on The AI Pulse is provided for general education and information. It is not medical, legal, financial or professional advice.</p>
<h2>Intellectual Property</h2><p>Original articles, design and branding belong to The AI Pulse. You may share links and quote short excerpts with attribution and a link back. Cited sources remain the property of their respective publishers.</p>
<h2>Acceptable Use</h2><p>Do not misuse the site, attempt to disrupt it, or present our draft/in-review material as published research.</p>
<h2>Changes</h2><p>These terms may be updated; the current version on this page applies.</p>"""),
    "disclaimer.html": ("Disclaimer", "Educational disclaimer for The AI Pulse.",
        """<h2>Educational Disclaimer</h2><p>The AI Pulse publishes independent educational research and analysis. Articles summarise and interpret sources; they are not a substitute for the original research or for professional advice.</p>
<h2>Accuracy</h2><p>We work to be accurate and to correct errors, but we cannot guarantee that every statement is complete or current. Always check cited sources for decisions that matter.</p>
<h2>Drafts</h2><p>Material labelled “In editorial review” is a draft awaiting human fact-checking and approval and should not be cited as published research.</p>
<h2>No Affiliation</h2><p>We claim no university or institutional affiliation. Naming a source does not imply endorsement by that source.</p>"""),
}

def contact_page():
    body = page_head("Contact Us", "Questions, corrections and research suggestions are welcome.",
                     '<a href="index.html">Home</a> › Contact')
    body += """<div class="wrap prose-page">
<div class="notice"><strong>We read every message.</strong> Spotted an error in an article? Have a question the research left unanswered, or a topic you would like us to explore? Write to the desk below. Corrections are especially welcome — they make the publication better, and we will always tell you honestly whether your message was sent.</div>
<div class="notice"><strong>Email us directly:</strong> <a href="mailto:asherhaseeb2026@gmail.com">asherhaseeb2026@gmail.com</a> — questions, corrections and research suggestions are all welcome.</div>
<div class="prose"><form id="contact-form" novalidate>
<div class="field"><label for="c-name">Your name</label><input id="c-name" name="name" required autocomplete="name"></div>
<div class="field"><label for="c-email">Your email</label><input id="c-email" name="email" type="email" required autocomplete="email"></div>
<div class="field"><label for="c-subject">Subject</label><input id="c-subject" name="subject" required></div>
<div class="field"><label for="c-message">Message</label><textarea id="c-message" name="message" rows="7" required></textarea></div>
<label class="hp" for="c-website">Leave this field empty</label><input class="hp" id="c-website" name="website" tabindex="-1" autocomplete="off">
<button type="submit">Send message</button>
<p class="form-msg" role="status"></p></form></div></div>"""
    return write("contact.html", head(f"Contact Us | {SITE_NAME}", "Contact The AI Pulse by email at asherhaseeb2026@gmail.com.", "contact.html", 0) + body + foot(0))

def svg_image(title, subtitle="The AI Pulse"):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 1200 600" role="img" aria-label="{esc(title)}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B1220"/><stop offset="1" stop-color="#17305e"/></linearGradient>
<radialGradient id="orb" cx="50%" cy="45%"><stop offset="0" stop-color="#7dd3fc"/><stop offset="60%" stop-color="#2563EB"/><stop offset="100%" stop-color="#0B1220"/></radialGradient></defs>
<rect width="1200" height="600" fill="url(#bg)"/>
<circle cx="950" cy="300" r="150" fill="url(#orb)" opacity=".92"/>
<ellipse cx="950" cy="300" rx="235" ry="82" fill="none" stroke="#38bdf8" stroke-width="3" transform="rotate(-16 950 300)"/>
<ellipse cx="950" cy="300" rx="235" ry="82" fill="none" stroke="#2563EB" stroke-width="3" transform="rotate(22 950 300)"/>
<text x="950" y="345" text-anchor="middle" font-family="Georgia,serif" font-size="110" fill="#ffffff" font-weight="bold">AI</text>
<text x="80" y="255" font-family="Georgia,serif" font-size="58" fill="#ffffff" font-weight="bold">{esc(title)}</text>
<text x="82" y="320" font-family="Arial,sans-serif" font-size="30" fill="#9db4d8">{esc(subtitle)}</text></svg>
"""

def assets():
    out = []
    for slug, file, name, intro in CATEGORIES:
        out.append(write(f"assets/images/categories/{file}.svg", svg_image(name)))
    out.append(write("assets/images/og-cover.svg", svg_image("The AI Pulse", "Understanding AI. Protecting Humanity.")))
    out.append(write("assets/images/favicon.svg",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0B1220"/><circle cx="32" cy="32" r="17" fill="#2563EB"/><ellipse cx="32" cy="32" rx="27" ry="10" fill="none" stroke="#38bdf8" stroke-width="2.5" transform="rotate(-18 32 32)"/><text x="32" y="40" text-anchor="middle" font-family="Georgia,serif" font-size="19" fill="#fff" font-weight="bold">AI</text></svg>\n'))
    # JSON article index — search / filter / latest / featured / related read this.
    index = {"generated": TODAY, "articles": [
        {"title": a["title"], "subtitle": a["subtitle"], "summary": a["summary"],
         "category": CAT[a["category"]][2], "categorySlug": a["category"],
         "author": AUTHORS[a["author"]][0], "pubDate": a["pubDate"], "updatedDate": a["updatedDate"],
         "readingTime": a["readingTime"], "featured": bool(a.get("featured")),
         "draft": bool(a.get("draft", True)), "tags": a.get("tags", []),
         "url": f"articles/{a['_file']}", "image": f"assets/images/categories/{CAT[a['category']][1]}.svg"}
        for a in ARTICLES]}
    out.append(write("assets/data/articles.json", json.dumps(index, indent=2, ensure_ascii=False) + "\n"))
    return out

def seo_files(pages):
    urls = [("", "1.0")] + [(p, "0.8") for p in pages if p != "index.html" and not p.startswith("articles/")]
    # Draft article pages are noindex and deliberately excluded from the sitemap.
    urls += [(f"articles/{a['_file']}", "0.9") for a in PUBLISHED]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, prio in urls:
        sm.append(f"  <url><loc>{SITE_URL}/{path}</loc><lastmod>{TODAY}</lastmod><priority>{prio}</priority></url>")
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    # Flipboard/RSS 2.0: RFC822 dates with timezone, dc:creator, image enclosure.
    from datetime import datetime, timezone, timedelta
    from email.utils import format_datetime
    def _rfc(d):
        return format_datetime(datetime.strptime(str(d), "%Y-%m-%d").replace(hour=14, tzinfo=timezone(timedelta(hours=5))))
    def _item(a):
        slug = a['_file'][:-5]
        img = f"{SITE_URL}/og/{slug}.jpg"
        return f"""<item><title>{esc(a['title'])}</title><link>{SITE_URL}/articles/{a['_file']}</link>
<guid>{SITE_URL}/articles/{a['_file']}</guid><pubDate>{_rfc(a['pubDate'])}</pubDate>
<description>{esc(a['summary'])}</description><category>{esc(CAT[a['category']][2])}</category><dc:creator>{esc(AUTHORS[a['author']][0])}</dc:creator><enclosure url="{img}" type="image/jpeg" length="0"/><media:content url="{img}" medium="image" type="image/jpeg"/></item>\n"""
    items = "".join(_item(a) for a in PUBLISHED)
    if not items:
        items = f"""<item><title>The AI Pulse — first articles in editorial review</title><link>{SITE_URL}/articles.html</link>
<guid>{SITE_URL}/articles.html</guid><pubDate>{_rfc(TODAY)}</pubDate>
<description>Our first research articles are in editorial review and will appear here after human fact-checking and approval.</description></item>\n"""
    write("rss.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/"><channel><title>{esc(SITE_NAME)}</title><link>{SITE_URL}/</link>
<description>{esc(TAGLINE)}</description><language>en</language><atom:link href="{SITE_URL}/rss.xml" rel="self" type="application/rss+xml"/><lastBuildDate>{_rfc(TODAY)}</lastBuildDate>
{items}</channel></rss>
""")
    from security_harden import HEADERS as _H, REDIRECTS as _R, SECURITY_TXT as _S
    write("_headers", _H); write("_redirects", _R)
    (ROOT/".well-known").mkdir(exist_ok=True); write(".well-known/security.txt", _S)

def templates():
    write("templates/article-template.html", """<!DOCTYPE html>
<!-- The AI Pulse article template. Copy this file to articles/your-article.html,
     replace every {{FIELD}}, then update assets/data/articles.json, sitemap.xml
     and rss.xml (see README "Publishing a new article"). Keep the draft notice
     and noindex tag until human fact-checking and editorial approval are done. -->
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{SEO_TITLE}} | The AI Pulse</title>
<meta name="description" content="{{SEO_DESCRIPTION}}">
<link rel="canonical" href="https://the-ai-pulse.pages.dev/articles/{{FILE}}.html">
<meta property="og:title" content="{{TITLE}}"><meta property="og:description" content="{{SUMMARY}}">
<meta property="og:type" content="article">
<meta name="robots" content="noindex"><!-- remove ONLY after editorial approval -->
<link rel="stylesheet" href="../assets/css/style.css"></head>
<body><!-- Copy header/footer from any existing article page, then: -->
<main id="main">
<section class="article-hero"><div class="wrap">
<p class="breadcrumbs"><a href="../index.html">Home</a> › <a href="../categories.html">Categories</a> › {{CATEGORY}}</p>
<span class="badge draft">In editorial review</span> <span class="badge">{{CATEGORY}}</span>
<h1>{{HEADLINE}}</h1><p class="subtitle">{{SUBTITLE}}</p>
<p class="meta">By The AI Pulse Research Desk · Published {{DATE}} · Last updated {{DATE}} · {{N}} min read</p>
</div></section>
<div class="wrap">
<img src="../assets/images/categories/{{CATEGORY_IMAGE}}.svg" alt="{{IMAGE_ALT}}" width="1200" height="600">
<div class="article-layout">
<aside class="toc"><h2>Contents</h2><ol><!-- one <li> per H2 below --></ol></aside>
<article class="prose">
<div class="summary-box"><strong>Executive summary.</strong> {{SUMMARY}}</div>
<h2 id="introduction">Introduction</h2><p>{{...}}</p>
<h2 id="background-and-context">Background and Context</h2><p>{{...}}</p>
<h2 id="what-does-the-research-investigate">What Does the Research Investigate?</h2><p>{{...}}</p>
<h2 id="scientific-evidence">Scientific Evidence</h2><p>{{...}}</p>
<h2 id="benefits-for-humanity">Benefits for Humanity</h2><p>{{...}}</p>
<h2 id="risks-and-limitations">Risks and Limitations</h2><p>{{...}}</p>
<h2 id="real-world-applications">Real-World Applications</h2><p>{{...}}</p>
<h2 id="expert-perspectives">Expert Perspectives</h2><p>{{...}}</p>
<h2 id="future-implications">Future Implications</h2><p>{{...}}</p>
<h2 id="conclusion">Conclusion</h2><p>{{...}}</p>
<h2 id="references">References</h2><ol class="refs"><li>{{Source — Publisher. URL}}</li></ol>
<!-- Share buttons: run python3 tools/share_buttons.py after creating the article; it inserts Facebook / X / Gmail buttons here, above the writer byline. -->
<div class="share" aria-label="Share this article"><span class="share-label">Share</span><!-- Facebook / X / Gmail buttons inserted by tools/share_buttons.py --></div>
<p class="writer-byline">Writer: Haseeb Ahmad</p>
</article></div>
<section class="block"><h2>Related Articles</h2><!-- copy 3 article cards --></section>
</div></main>
<script src="../assets/js/main.js" defer></script></body></html>
""")
    write("templates/category-template.html", """<!DOCTYPE html>
<!-- The AI Pulse category template. Copy to categories/your-category.html,
     replace {{FIELDS}}, add article cards, and link it from categories.html.
     Header/footer: copy from any existing category page. -->
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{CATEGORY}} | The AI Pulse</title>
<meta name="description" content="{{CATEGORY_INTRO}}">
<link rel="canonical" href="https://the-ai-pulse.pages.dev/categories/{{FILE}}.html">
<link rel="stylesheet" href="../assets/css/style.css"></head>
<body><main id="main">
<section class="page-head"><div class="wrap">
<p class="breadcrumbs"><a href="../index.html">Home</a> › <a href="../categories.html">Categories</a> › {{CATEGORY}}</p>
<h1>{{CATEGORY}}</h1><p>{{CATEGORY_INTRO}}</p></div></section>
<div class="wrap"><section class="block"><h2>Articles in {{CATEGORY}}</h2>
<div class="grid"><!-- article cards copied from articles.html --></div></section></div>
</main><script src="../assets/js/main.js" defer></script></body></html>
""")
    write("templates/article-source-template.md", """---
title: "Your Article Title"
subtitle: "One-line subtitle"
category: "ai-humanity"        # category slug, see README
author: "editorial-team"
pubDate: 2026-12-24
updatedDate: 2026-12-24
featuredImage: "/images/categories/ai-humanity.svg"
imageAlt: "Descriptive alt text for the featured image"
summary: "Two-sentence summary for cards and search."
references:
  - title: "Source title"
    publisher: "Publisher"
    url: "https://example.org/"
sourceLinks:
  - "https://example.org/"
seoTitle: "Your Article Title | The AI Pulse"
seoDescription: "Under 160 characters."
tags: ["artificial intelligence"]
featured: false
draft: true   # set false ONLY after human fact-checking and editorial approval
---

## Introduction
...

## Background and Context
...

## What Does the Research Investigate?
...

## Scientific Evidence
...

## Benefits for Humanity
...

## Risks and Limitations
...

## Real-World Applications
...

## Expert Perspectives
...

## Future Implications
...

## Conclusion
...

## References
- Source title — Publisher. https://example.org/
""")

def main():
    pages = []
    pages.append(write("index.html", homepage()))
    pages.append(research_page()); pages.append(articles_page()); pages.append(search_page())
    pages.append(listing_page("latest.html", "Latest Articles", "The most recent The AI Pulse research, newest first. Drafts are labelled until editorial approval.", sorted(ARTICLES, key=lambda a: (a["pubDate"], a["_file"]), reverse=True)))
    pages.append(listing_page("trending.html", "Trending Articles", "The research readers are exploring most. Drafts are labelled until editorial approval.", ARTICLES[3:12]))
    for fname, (title, desc, body) in POLICIES.items():
        pages.append(simple_page(fname, title, desc, body))
    pages.append(contact_page())
    pages += category_pages(); pages += author_pages()
    for a in ARTICLES:
        pages.append(article_page(a))
    assets(); templates()
    body404 = page_head("Page Not Found", "The page you are looking for does not exist or has moved.",
                        '<a href="index.html">Home</a> › 404')
    body404 += '<div class="wrap prose-page"><div class="prose"><p>Try <a href="search.html">search</a>, browse <a href="categories.html">categories</a>, or return to the <a href="index.html">homepage</a>.</p></div></div>'
    pages.append(write("404.html", head(f"Page Not Found | {SITE_NAME}", "Page not found.", "404.html", 0) + body404 + foot(0)))
    seo_files([p for p in pages if p.endswith(".html")])
    print(f"Generated {len(pages)} HTML pages, {len(ARTICLES)} articles "
          f"({len(PUBLISHED)} published, {len(DRAFTS)} drafts in editorial review).")
    for a in ARTICLES:
        print(f"  {a['_file']}: {a['_words']} words, draft={a.get('draft', True)}, category={a['category']}")

if __name__ == "__main__":
    main()
