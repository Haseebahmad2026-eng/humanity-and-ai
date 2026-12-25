#!/usr/bin/env python3
"""USA top-magazine design layer (2026-12-25). Idempotent.
Original design inspired by the calibre of MIT Technology Review /
The Verge / Wired — no copied logos, text or layouts.
Keeps: beige readable fonts, vertical feed, pulse branding, navy/gold,
AdSense slots, contact email, footer bottom only 'The AI Pulse'."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
VER = "20261225-usa-top"

CSS = r"""
/* ===== USA TOP MAGAZINE LAYER (2026-12-25) =====
   Dateline masthead, cover-story hero, numbered trending, editorial
   rules, refined type scale. Beige fonts + vertical feed preserved. */
:root{--rule:#D8C9A6;--kicker:#7A5A06}
.topbar{background:#050A14;font-size:.86rem;letter-spacing:.01em}
.topbar-in{gap:18px}
.topbar-date{color:#E9CF8F;font-weight:700;letter-spacing:.05em;text-transform:uppercase;font-size:.74rem;white-space:nowrap}
header.site{background:linear-gradient(180deg,rgba(14,24,48,.97),rgba(11,18,32,.97));backdrop-filter:blur(10px) saturate(1.25);-webkit-backdrop-filter:blur(10px) saturate(1.25)}
.logo{font-size:1.72rem;letter-spacing:.045em}
.logo span{font-style:italic}
.nav nav a{text-transform:uppercase;letter-spacing:.09em;font-size:.86rem;font-weight:700;padding:9px 13px}
.nav nav a::after{left:13px;right:13px;bottom:3px}
/* Latest ticker (homepage) */
.ticker{display:flex;align-items:center;gap:16px;background:#FFFEFA;border-bottom:1px solid var(--rule);padding:11px 0;font-size:1rem}
.ticker-label{flex:none;background:linear-gradient(180deg,#B03A2A,#8E2A1E);color:#FFF6DC;font-weight:800;letter-spacing:.1em;text-transform:uppercase;font-size:.74rem;padding:6px 12px;border-radius:4px}
.ticker a{color:var(--beige-ink);font-weight:650}
.ticker a:hover{color:var(--kicker);text-decoration:none}
.ticker .ticker-more{margin-left:auto;flex:none;font-weight:750;color:var(--kicker)}
/* Hero cover story */
.hero{padding:72px 0 64px}
.hero h1{font-size:clamp(2.7rem,5.8vw,4.6rem);letter-spacing:-.022em}
.hero p.lede{font-size:1.3rem;max-width:33em}
.hero-stats{border-top:1px solid rgba(232,220,195,.32);padding-top:22px;margin-top:38px}
.hero-stats strong{font-size:1.9rem;line-height:1}
.hero-cover{border-radius:6px;border-color:rgba(227,179,65,.8)}
.hero-cover-chip{border-radius:4px;letter-spacing:.12em}
.hero-cover-title{font-size:clamp(1.35rem,2.5vw,1.75rem)}
.btn{border-radius:4px;text-transform:uppercase;letter-spacing:.07em;font-size:.94rem;font-weight:750;padding:15px 26px}
.btn.ghost{border-radius:4px}
/* Section heads: kicker rule + big serif */
.section-head{border-bottom:3px double var(--beige-ink);border-image:none;padding-bottom:16px;margin-bottom:30px;align-items:flex-end}
.section-head h2{font-size:clamp(1.9rem,3.4vw,2.5rem);letter-spacing:-.02em;padding-bottom:0}
.section-head h2::after{bottom:-19px;width:96px;height:4px}
.section-head>a{text-transform:uppercase;letter-spacing:.08em;font-size:.86rem;color:var(--kicker)}
/* Cards: editorial rows */
.card{border-radius:6px;border-top-width:3px}
.card .pad{background:#FFFEFA;padding:28px 32px}
.card h3{font-size:1.66rem;letter-spacing:-.014em}
.card h3 a{background-image:linear-gradient(90deg,#C9A227,#38BDF8);background-size:0 3px;background-repeat:no-repeat;background-position:0 100%;transition:background-size .28s ease}
.card:hover h3 a{background-size:100% 3px}
.card .badge{background:transparent;border:0;padding:0;color:var(--kicker);letter-spacing:.13em;font-size:.78rem}
.card .meta{text-transform:uppercase;letter-spacing:.06em;font-size:.82rem}
.read-link{text-transform:uppercase;letter-spacing:.07em;font-size:.92rem;color:var(--kicker)}
.trust-strip{border-radius:6px}
/* Trending numbers */
body[data-page="trending"] .grid{counter-reset:trend}
body[data-page="trending"] .card{counter-increment:trend;position:relative}
body[data-page="trending"] .card .pad::before{content:counter(trend,decimal-leading-zero);font-family:var(--serif);font-size:2.3rem;font-weight:750;line-height:1;color:transparent;-webkit-text-stroke:1.5px #B49B5E}
/* Chips + search */
.chip{border-radius:999px;text-transform:uppercase;letter-spacing:.06em;font-size:.84rem;font-weight:700}
.chip.active,.chip[aria-pressed="true"]{background:var(--navy);border-color:var(--navy);color:var(--beige-bright)}
.research-search input,#search-input{border-radius:4px;border-width:2px;font-size:1.15rem;padding:16px 18px}
.result-count{text-transform:uppercase;letter-spacing:.07em;font-size:.86rem}
/* Article page */
.article-hero h1{letter-spacing:-.02em}
.article-hero .badge{background:transparent;box-shadow:none;padding:0;color:#E9CF8F;letter-spacing:.14em;font-size:.82rem}
.breadcrumbs{text-transform:uppercase;letter-spacing:.07em;font-size:.8rem}
.prose{border-radius:6px}
.summary-box{border-radius:0 6px 6px 0;background:#FBF6E8}
.summary-box strong{color:var(--kicker);letter-spacing:.14em}
.pullquote{border-left:0;text-align:center;padding:10px 24px;margin:44px 0;font-size:clamp(1.5rem,3vw,1.9rem)}
.pullquote::before{left:50%;transform:translateX(-50%);top:-38px}
.pullquote::after{content:"";display:block;width:72px;height:3px;margin:20px auto 0;background:var(--pulse-grad);border-radius:3px}
.toc{border-radius:6px;border-top-width:3px}
.toc h2{letter-spacing:.16em}
.share a{border-radius:4px;text-transform:uppercase;letter-spacing:.06em;font-size:.86rem;font-weight:750}
.researcher-card{border-radius:6px}
.researcher-card .r-link{border-radius:4px;text-transform:uppercase;letter-spacing:.06em;font-size:.86rem}
.featured-img{border-radius:6px;padding:0;border:1px solid rgba(201,162,39,.6)}
.article-figure img,.research-figure img{border-radius:6px}
.panel,.newsletter{border-radius:6px}
.newsletter h2{font-size:clamp(1.8rem,3.4vw,2.4rem);letter-spacing:-.018em}
.page-head h1{letter-spacing:-.02em}
.cat-list .card{border-radius:6px}
/* Footer */
footer.site{padding-top:58px}
footer h3{text-transform:uppercase;letter-spacing:.12em;font-size:.9rem;font-family:var(--sans);font-weight:800;color:#E9CF8F}
.copyright{text-align:center;font-family:var(--serif);font-size:1.12rem;letter-spacing:.06em;color:var(--beige-bright);padding-top:22px}
@media(min-width:1024px){
  .toc{background:transparent;border:0;box-shadow:none;border-top:3px solid var(--gold);border-radius:0;padding:20px 4px}
  .hero-grid{gap:64px}
  .card .card-img-link{flex-basis:44%}
}
@media(max-width:760px){
  .topbar-date{display:none}
  .logo{font-size:1.44rem}
  .nav nav a{font-size:.92rem}
  .hero{padding:44px 0 42px}
  .hero h1{font-size:2.6rem}
  .ticker{font-size:.98rem;gap:11px}
  .ticker .ticker-more{display:none}
  .card .pad{padding:22px 21px}
  .card h3{font-size:1.5rem}
  .section-head h2{font-size:1.95rem}
  .pullquote{padding:8px 6px}
}
@media(prefers-reduced-motion:reduce){.card h3 a{transition:none}}
"""

JS = r"""
// USA magazine dateline in the topbar (reader's local date, en-US)
(function () {
  const bar = document.querySelector(".topbar-in");
  if (!bar || bar.querySelector(".topbar-date")) return;
  const d = document.createElement("span");
  d.className = "topbar-date";
  d.textContent = new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
  bar.prepend(d);
})();
"""

def main():
    css = ROOT / "assets/css/style.css"
    s = css.read_text(encoding="utf-8")
    if "USA TOP MAGAZINE LAYER" not in s:
        css.write_text(s.rstrip() + "\n" + CSS, encoding="utf-8")
        print("css layer added")
    js = ROOT / "assets/js/main.js"
    s = js.read_text(encoding="utf-8")
    if "topbar-date" not in s:
        js.write_text(s.rstrip() + "\n" + JS, encoding="utf-8")
        print("js dateline added")
    data = json.loads((ROOT / "assets/data/articles.json").read_text(encoding="utf-8"))
    count = len(data["articles"])
    latest = max(enumerate(data["articles"]), key=lambda p: (p[1].get("pubDate", ""), p[0]))[1]
    changed = 0
    for f in ROOT.rglob("*.html"):
        if "templates" in f.parts:
            continue
        t = f.read_text(encoding="utf-8"); orig = t
        t = re.sub(r"style\.css\?v=[^\"']+", f"style.css?v={VER}", t)
        t = re.sub(r"main\.js\?v=[^\"']+", f"main.js?v={VER}", t)
        if f.name == "trending.html" and 'data-page="trending"' not in t:
            t = t.replace("<body>", '<body data-page="trending">', 1)
        if f == ROOT / "index.html":
            t = re.sub(r"<strong>\d+</strong>Published articles",
                       f"<strong>{count}</strong>Published articles", t)
            # User order 2026-12-25: remove this line from the top (meta description kept)
            t = t.replace('<span>The AI Pulse is an independent research magazine on how artificial intelligence is changing jobs, healthcare, education, privacy and our future.</span>', '', 1)
            t = re.sub(r'<div class="ticker">.*?</div>\n', '', t, count=1, flags=re.S)
            if 'class="ticker"' not in t:
                ticker = (f'<div class="ticker"><div class="wrap" style="display:flex;align-items:center;gap:16px;width:100%">'
                          f'<span class="ticker-label">Latest</span>'
                          f'<a href="{latest["url"]}">{latest["title"]}</a>'
                          f'<a class="ticker-more" href="latest.html">All latest →</a></div></div>\n')
                t = t.replace('<main id="main">', '<main id="main">\n' + ticker, 1)
        if t != orig:
            f.write_text(t, encoding="utf-8"); changed += 1
    print(f"html updated: {changed}, articles: {count}, latest: {latest['title']}")

if __name__ == "__main__":
    main()
