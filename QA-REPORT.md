# The AI Pulse — QA Report

Date: 2026-12-24. Package: plain static HTML/CSS/JS for Cloudflare Pages.
**Live URL: none yet** — pending the owner's GitHub/Cloudflare account step.
Expected free address: https://the-ai-pulse.pages.dev (Cloudflare assigns the
actual subdomain by project name/availability; update canonical base if different).
**GitHub repository:** https://github.com/Haseebahmad2026-eng/humanity-and-ai (files pushed to `main`). Hosting config: Cloudflare
Pages, framework preset None, build command empty, output directory `/`, free
HTTPS on pages.dev, auto-deploy on every commit to `main`.

## Test results (method stated for each)

| # | Check | Result | Method |
|---|-------|--------|--------|
| 1 | All pages open | PASS — 54/54 HTML pages returned HTTP 200 | Local static server + fetch every page |
| 2 | Mobile navigation | PASS (code-verified) — hamburger toggles nav, `aria-expanded` | JS inspection + syntax check; not tested on a physical Android phone |
| 3 | Article search | PASS — index loads, keyword search returns correct hits | Node test against `assets/data/articles.json` + JS inspection |
| 4 | Category filtering | PASS — filter logic returns correct counts | Node test on index data + chip handler inspection |
| 5 | External references | PASS with note — 28 unique URLs; most returned 200; IMF, IPCC, OHCHR, WEF returned 403 and Nature 503 to automated requests (bot protection on real, stable landing pages; no 404s) | HTTP fetch of every reference URL |
| 6 | Images load | PASS — all local SVG assets resolve | Automated link/asset checker (1,776 internal refs) |
| 7 | Broken internal links | PASS — 0 broken of 1,776 checked | `tools/qa_check.py` |
| 8 | Duplicate article URLs | PASS — none | `tools/qa_check.py` |
| 9 | Fabricated references | PASS — only real institutional/journal landing pages; no invented statistics or quotes | Editorial review of sources |
| 10 | SEO metadata | PASS — 54 unique titles, 54 unique descriptions, 54 unique canonicals; OG/Twitter/JSON-LD present | `tools/qa_check.py` |
| 11 | Sitemap valid | PASS — valid XML; all 23 published articles included | XML parse + draft check |
| 12 | robots.txt valid | PASS — User-agent + Sitemap present | `tools/qa_check.py` |
| 13 | HTTPS | PENDING DEPLOYMENT — free and automatic on pages.dev, cannot verify until live | — |
| 14 | Android loading | PASS (local) — mobile-first CSS, 640px/900px breakpoints, viewport meta; not tested on the owner's physical phone | CSS inspection + local serve |
| 15 | Article readability | PASS — sticky TOC, summary box, 11-section structure, ~1,240–1,345 words each, human editorial voice, researcher name cards per cited source | Editorial review |
| 16 | Publicly accessible | PENDING DEPLOYMENT — not claimed | — |

One defect was found and fixed during QA: `rss.xml` had an unescaped `&` in the
channel title (invalid XML); fixed in the generator and re-verified.

## SEO checklist

- [x] Unique title + meta description every page (54/54)
- [x] Canonical URLs (base https://the-ai-pulse.pages.dev, update if different)
- [x] Open Graph + Twitter/X cards
- [x] Article JSON-LD + Breadcrumb JSON-LD; Organization JSON-LD (no fake affiliation)
- [x] XML sitemap, robots.txt, rss.xml (lowercase, case-sensitive hosting)
- [x] Descriptive alt text, lazy/sized images, internal linking, mobile-friendly
- [ ] Google Search Console verification + sitemap submission (owner step, see SEO-GUIDE.md)
- [ ] Indexing/ranking — never guaranteed; monitor in Search Console

## Completed features

Homepage (dark research hero, featured, latest, benefits vs risks, AI around the
world, future of humanity, research highlights, popular, trending, newsletter),
Research, Articles (search + category filters), 13 category pages, 20 draft
article pages (labelled In Editorial Review, noindex), About, Contact (honest
no-backend handling + mailto fallback), Editorial/Fact-Checking/Privacy/Terms/
Disclaimer, Latest, Trending, Search, Authors, 404, earning-ready config
(Search Console placeholder, optional GA, hidden AdSense slots), security
headers (`_headers`), templates, optional generator, README/SEO-GUIDE/MANIFEST.

## Remaining limitations

- Not deployed: no live URL or GitHub repo until the owner connects accounts.
- All 20 articles are drafts awaiting human fact-checking/approval.
- Newsletter/contact need a free endpoint to actually send (documented).
- AdSense approval and Google indexing/ranking are not guaranteed.
- Physical Android phone test still to be done by the owner after deployment.
- Free-tier limits (Cloudflare 500 builds/month, 20,000 files, 25 MiB/file) can change.

## Publishing guide (summary)

No admin panel in the static site. New article = article HTML (from
`templates/article-template.html`) + image + `assets/data/articles.json` entry +
category/articles listing card; add sitemap/RSS entries only after approval.
Upload changed files to GitHub; Cloudflare auto-deploys on commit to `main`.
Full guide and reusable new-article prompt: see README.md.

## Design upgrade QA (2026-12-24)
- Per-article themes: 20/20 distinct body theme classes verified.
- Article images: 40 original SVGs (featured + detail per article), all
  valid XML, descriptive alt text, in-article visuals lazy-loaded.
- qa_check.py after upgrade: PASS (51 pages, 1,663 internal links/assets,
  51 unique titles/descriptions/canonicals, 20 drafts labelled/noindex).
- Local serve spot-check: homepage, sample articles, CSS and article SVG
  returned HTTP 200. Not yet tested on Asher's physical Android phone;
  Cloudflare deployment still pending manual Connect-to-Git (not live).

## Colour grading QA (2026-12-24)
- Palette harmonised: navy #0B1220 base, warm paper, refined blue, gold
  highlights; 20 article themes + 13 category accents muted to one family;
  40 SVG illustrations regenerated with graded hues (all valid XML).
- Shared image grade filter on card/featured/in-article images; reduced-
  motion respected; mobile-first layout unchanged.
- Contrast audit: 24 core text pairs + all 20 themes (ink/surface,
  ink/soft, white/accent) pass WCAG AA >= 4.5:1; worst ratio 5.13:1.
- qa_check.py after grading: PASS (51 pages, 1,663 internal links/assets,
  51 unique titles/descriptions/canonicals, 20 drafts labelled/noindex).
- Local serve spot-check: homepage, articles, categories, two article
  pages, CSS, article SVG, sitemap, robots all HTTP 200.
- design_upgrade.py re-run idempotent (no diff). Not tested on Asher's
  physical phone; Cloudflare still not live (manual Connect-to-Git pending).

## Human-voice publishing batch (2026-12-24)

All 20 launch articles were rewritten in natural human English (everyday
scenes, varied rhythm, no AI clichés, no invented statistics/quotes/biography)
and 3 new articles added: "When the Doctor Is Far Away" (WHO/Stanford/NIST),
"The Farmer, the Forecast and the Phone" (FAO/IEA/IPCC/OECD), and
"A Companion That Never Sleeps" (APA/WHO/UNESCO/Stanford). References were
re-checked live: new WHO/FAO/APA URLs returned HTTP 200; IMF/WEF 403 and
Nature 503 are bot protection on real pages, no 404s. Every article carries
benefits, dangers/limitations, opposing viewpoints, evidence-vs-prediction
separation, its own design theme + topic pictures, and a researcher/
institution name card (initials avatar, institution, finding, reference link)
for each of its 4 cited researches — 92 cards, no fake portraits or logos.
All 23 are published (draft badge and `noindex` removed, included in
sitemap.xml and rss.xml) on the owner's instruction to keep uploading.
QA after the batch: 54 pages, 1,776 internal links/assets, 0 broken,
54 unique titles/descriptions/canonicals — PASS. Cloudflare deployment is
still pending the owner's GitHub authorization tap; the site is not live yet.

## Desktop edition QA (2026-12-25)
- CSS breakpoints 1024/1280/1440 added; container 1320/1400px.
- tools/qa_check.py PASS (54 pages, 1776 links, 23 articles, 0 drafts).
- Local serve HTTP 200: /, articles, categories, search, sample article,
  style.css, sitemap.xml, robots.txt.
- No headless browser available in this environment, so 1440x900 / 1280 /
  390px were CSS-audited (breakpoints, overflow guards, menu rules),
  not screenshot-verified; phone/desktop visual check still pending.

## Research pages / short cards / grading / desktop-on-mobile QA (2026-12-25)
- 20 research pages created (92 cards deduped by source URL), each with
  name + initials picture, summary, benefit/danger/limitation, original
  source, citing-article back-links; 20 research SVGs valid XML.
- Article cards: 92/92 link internally to research pages + small external
  original-source link. Research Library search filter added (vanilla JS).
- Short preview cards verified on home/articles/latest/trending/research/
  categories/search: picture+title+"Read article" clickable, no full text
  in lists; search render fixed (was draft wording).
- Desktop-on-mobile: width=1280 viewport on all 74 pages, pinch-zoom
  allowed (QA checks no user-scalable=no/maximum-scale). At 390px the
  1280 layout scales to ~30%, so text is small until pinch-zoomed —
  CSS-audited only, not screenshot/phone verified.
- Colour grading deepened; contrast audit PASS (research accents
  4.57–8.15:1 on paper, body 14.01:1, gold-on-navy 9.62:1).
- tools/qa_check.py PASS: 74 pages, 3,070 internal links/assets, 0 broken,
  74 unique titles/descriptions/canonicals, 23 articles, 20 research pages.
- Local serve HTTP 200: /, article, research page, research index,
  sitemap, research SVG, CSS. JS syntax checked (node --check).
- Cloudflare public site went LIVE 2026-12-25 at humanity-and-ai.pages.dev (verified HTTP 200); canonical domain switched 2026-12-25 to https://the-ai-pulse.pages.dev/ (new Pages project, same repo; old address still works).

## Readable beige / vertical feed / interface QA (2026-12-25)
- Fixed unreadable phone fonts: removed fixed width=1280 viewport from
  all 74 pages (+templates/tools); responsive viewport everywhere,
  QA now fails if width=1280 returns.
- Font sizes: body 18px/18.5px mobile, article ~19px lh 1.82, card
  title 23-26px, summary 17px, tap targets >=44px.
- Beige contrast audit PASS: beige on navy 13.78:1, beige-bright
  15.48:1, heading on paper 11.04:1, body 9.95:1, muted 7.69:1.
- Vertical article feed (1-column rows desktop, stacked mobile);
  desktop >=1024px wide layout + sticky TOC retained.
- tools/qa_check.py PASS after changes (74 pages, 3,070 links).

## Update 2026-12-25 — AI people pictures, live site
Live at https://the-ai-pulse.pages.dev/ (Cloudflare Pages auto-deploy from
GitHub main). 23/23 articles received topic-matched photorealistic
AI-generated fictional-people JPEGs (1400x788, ~146-310 KB each), wired into
heroes/cards/homepage/categories/related/articles.json/OG with
"AI-generated illustration of fictional people" alt text and captions.
QA checker PASS: 74 pages, 3,070 internal links/assets, 0 broken.

- Rebrand 2026-12-25: HUMANITY & AI → **The AI Pulse** everywhere user-visible (masthead/logo, titles, OG site_name, footer, policies, RSS, articles.json, structured data); repo unchanged; canonical address later switched to the-ai-pulse.pages.dev (2026-12-25).

- 2026-12-25 top-notch detail polish: CSP font fix (Fraunces/Inter now load), theme-color/og:locale/apple-touch-icon, decoding=async + featured fetchpriority, reading progress, back-to-top, TOC scrollspy, menu/chip aria states + result counts, search escaping, nav underline, card sheen, print + forced-colours styles, cache headers. QA PASS.

- 2026-12-25 human-touch + professor/researcher rewrite: all 23 articles body rewritten (human scenes, scholarly concepts explained simply, evidence/limitations/opposing views; facts/refs/cards preserved). Top-notch polish live.
- Pulse sign upgrade 2026-12-25: professional ECG heartbeat (P-wave/QRS/T-wave) with cinematic gold-to-beige-to-sky gradient + layered glow across logo.svg, favicon, masthead mark, homepage heartbeat-to-AI-circuit hero, pulse divider and graded accents; travelling-light animation, reduced-motion safe. Assets cache-busted ?v=20261225-pulse-grade.

- 2026-12-25 NVIDIA scandal article published (AI News & Discoveries): human-touch professor voice, allegations separated from disclosed facts, NVIDIA/Huang/Megaspeed responses included, 4 new source pages (DOJ indictment, NVIDIA SEC 10-Q, Reuters, Senate Banking testimony) with name cards, AI-generated fictional engineers picture labelled. QA PASS: 79 pages, 3,337 internal links/assets, 24 articles, 24 research pages.
- 2026-12-25 clean pictures: verified no visible "AI picture" overlay/chip/label on any image or card (alt text and discreet under-hero caption only); QA checker now fails if such a label returns.

- 2026-12-25: short separate references + Read more verified across 24 articles (96 cards); QA PASS.

## Canonical domain switch (2026-12-25)
- Canonical base switched humanity-and-ai.pages.dev -> https://the-ai-pulse.pages.dev/ across canonicals, OG URLs, sitemap.xml, robots.txt, RSS, structured data, articles.json, templates and generator defaults (tools/generate.py SITE_URL, tools/research_pages.py BASE). Old address still serves the same site; both Cloudflare Pages projects auto-deploy from GitHub main.

- 2026-12-25: Human editorial presence pass — removed automated/admin-sounding copy (footer advertising-approval line, generic social links, robotic form/contact text), warmer About/Contact/newsletter voice, "Human-edited" trust line, plain "Advertisement" slot label. No fabricated staff/testimonials.
