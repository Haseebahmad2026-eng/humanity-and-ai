# The AI Pulse — Static Website

Independent AI research magazine.
> **Rebrand 2026-12-25:** renamed from HUMANITY & AI to **The AI Pulse** (owner's choice). Canonical address: https://the-ai-pulse.pages.dev/ (new Cloudflare Pages project `the-ai-pulse`, same GitHub repo; old humanity-and-ai.pages.dev still works). Repo name unchanged. New pulse-line logo/favicon in `assets/images/logo.svg` + `favicon.svg`.
 **Pure static HTML5 / CSS3 / vanilla JavaScript.**
No server, no database, no paid API, no Node.js required to run or deploy.
Works on Cloudflare Pages free tier with a free `pages.dev` subdomain and free HTTPS.

> **Important:** This static package has **no admin panel** and cannot save articles
> from a dashboard. Publishing is file-based via GitHub (guide below). The separate
> Muse-hosted edition has an admin; the Cloudflare static site is file-based.
> **24 articles are published**: the 20 launch articles rewritten
> in natural human English plus 3 new ones (2026-12-24), plus the NVIDIA
> scandal article (2026-12-25, allegations labelled, NVIDIA response included), each with benefits, dangers,
> opposing viewpoints, 4 cited researches, and a researcher/institution name
> card (initials avatar — never a fake portrait) for every cited source.
> New future articles still start as drafts until fact-checked and approved.

## Structure

```
humanity-and-ai/
├── index.html  about.html  research.html  articles.html  categories.html
├── contact.html  editorial-policy.html  fact-checking-policy.html
├── privacy-policy.html  terms.html  disclaimer.html
├── latest.html  trending.html  search.html  404.html
├── research/          24 clickable research-source pages (name + picture)
├── articles/          24 article pages (incl. ai-and-humanity, ai-and-jobs,
│                      ai-in-healthcare, ai-in-education, ai-risks)
├── categories/        13 category pages (benefits, risks, science, healthcare,
│                      future, humanity, jobs, education, psychology, ethics,
│                      economy, environment, news)
├── authors/           author index + profiles
├── assets/css/style.css
├── assets/js/main.js
├── assets/data/articles.json   article index (search/filter/latest/featured)
├── assets/images/     local SVG images (categories/, og-cover, favicon)
├── templates/         article + category HTML templates, Markdown source template
├── tools/             optional generator + article Markdown sources
├── robots.txt  sitemap.xml  rss.xml  _headers
├── MANIFEST.md        every file, purpose and size
└── README.md
```

Note: the RSS file is lowercase **`rss.xml`** everywhere (not `RSS.xml`) because
web hosting paths are case-sensitive.

## Deploy on Cloudflare Pages — Direct Upload (from Android)

1. Download `humanity-and-ai.zip` and unzip it on your phone (Files app → Extract).
   You should see the `humanity-and-ai/` folder with `index.html` inside it.
2. In Chrome, open the Cloudflare dashboard, sign in (free account, no card for Pages free tier).
3. **Workers & Pages → Create → Pages → Upload assets.**
4. Project name: `the-ai-pulse` (this becomes `the-ai-pulse.pages.dev` if available).
5. Upload the **contents of the `humanity-and-ai/` folder** (so `index.html` is at the root of the upload).
6. **Build command: none / leave empty. Output directory: `/` (root).**
7. Deploy. Open your `*.pages.dev` address and test Home, Articles, Categories, Search on your phone.
8. HTTPS is automatic on `pages.dev`.

If the subdomain differs from `the-ai-pulse.pages.dev`, update the canonical/sitemap
domain: search-and-replace `https://the-ai-pulse.pages.dev` in the HTML files,
`sitemap.xml`, `robots.txt`, `rss.xml` (or edit `SITE_URL` in `tools/generate.py` and regenerate).

## Deploy via GitHub (recommended for updates)

1. Create a free GitHub account and a new **public** repository, e.g. `humanity-and-ai`.
2. Upload all files from the `humanity-and-ai/` folder to the repository root
   (GitHub web → Add file → Upload files; on Android use Chrome with **Desktop site** mode).
3. In Cloudflare: **Workers & Pages → Create → Pages → Connect to Git** → choose the repository.
4. Framework preset: **None**. **Build command: leave empty. Build output directory: `/`.**
5. Deploy. **Cloudflare auto-deploys on every GitHub repository change: every commit to the `main` branch automatically redeploys the live site** (free tier: 500 builds/month). You never rebuild or re-upload the whole website for a new article — upload only the changed files to GitHub and Cloudflare does the rest.

## Publishing a new article (Android + GitHub mobile browser)

There is no admin panel in the static site. For each new article, update exactly these files:

1. **Article HTML** — copy `templates/article-template.html` to `articles/your-article.html`,
   fill every field (headline, subtitle, category, author, dates, reading time, image,
   executive summary, 11 sections, references, related, sharing).
2. **Image** — add it under `assets/images/` (or reuse a category image) with descriptive alt text.
3. **`assets/data/articles.json`** — add one entry (example below). Search, filtering,
   latest/featured and related recommendations read this index.
4. **`sitemap.xml`** — add the article URL **only after** editorial approval.
5. **`rss.xml`** — add an `<item>` **only after** editorial approval.
6. **Category page** (`categories/<category>.html`) — add the article card; also add it to
   `articles.html` (and homepage featured/latest if you want it there).

Easier alternative: write the article as Markdown in `tools/article-sources/`
(copy `templates/article-source-template.md`), then run the generator on any computer:

```bash
pip install pyyaml
python3 tools/generate.py
```

That regenerates every page, `articles.json`, `sitemap.xml`, `rss.xml` and `robots.txt`
consistently. Then upload/push the changed files.

### Draft → review → publish

- New articles start as drafts: keep the **“In editorial review”** badge and the
  `<meta name="robots" content="noindex">` tag, and keep them out of `sitemap.xml`/`rss.xml`.
- After human fact-checking and editorial approval: remove the badge + `noindex`,
  set `"draft": false` in `articles.json` (or `draft: false` in the Markdown source and
  regenerate), and add the sitemap/RSS entries.
- Never publish automatically generated articles without fact-checking and approval.

### `articles.json` entry format

```json
{
  "title": "AI in Everyday Life",
  "subtitle": "How AI already shapes ordinary days",
  "summary": "Two-sentence summary used on cards and in search.",
  "category": "AI & Humanity",
  "categorySlug": "ai-humanity",
  "author": "The AI Pulse Editorial Team",
  "pubDate": "2026-12-24",
  "updatedDate": "2026-12-24",
  "readingTime": 6,
  "featured": false,
  "draft": true,
  "tags": ["artificial intelligence", "daily life"],
  "url": "articles/ai-in-everyday-life.html",
  "image": "assets/images/categories/humanity.svg"
}
```

Category slugs: `ai-humanity`, `benefits-of-ai`, `risks-dangers-of-ai`, `ai-future-of-jobs`,
`ai-healthcare`, `ai-education`, `ai-science-research`, `ai-human-psychology`,
`ai-ethics-human-rights`, `ai-economy`, `ai-environment`, `ai-news-discoveries`,
`future-of-civilization`.

## Earning-ready configuration (all optional, off by default)

Edit the `CONFIG` block at the top of `assets/js/main.js`:

- `newsletterEndpoint` / `contactEndpoint` — free form endpoints (e.g. Formspree/Web3Forms free tier).
  Empty = forms honestly say they are not connected; nothing is faked.
- `contactEmail` — optional public editorial email; enables a mailto fallback on the contact form.
- `gaMeasurementId` — optional Google Analytics. Cloudflare Web Analytics can also be enabled
  free in the Cloudflare dashboard without code.
- `adsensePublisherId` — set **only after** Google AdSense approval. Ad slots stay hidden until
  then. **AdSense approval is not guaranteed**; original content, quality and publisher policies matter.
- Google Search Console: verify the site (HTML-tag method — a commented placeholder is in every
  page `<head>`), then submit `https://your-subdomain.pages.dev/sitemap.xml`.

## Free-tier limitations

- Cloudflare Pages free: 500 builds/month (Git-connected), 20,000 files/site, 25 MiB per file,
  free `pages.dev` subdomain, free HTTPS. **Free service limits can change over time.**
- A custom `.com` domain is **not** free; it can be connected later if you choose to buy one.
- No server/database: forms and newsletter need a free external endpoint (above).
- GitHub Pages (1 GB site, 100 GB/month soft bandwidth), Blogger (limited design/SEO control)
  and WordPress.com Free (1 GB, platform ads shown) were considered; Cloudflare Pages fits best.

## Maintenance

- Backups: keep the GitHub repository as the source of truth; every commit is a backup.
- Update `updatedDate` when an article changes; correct errors transparently (see Editorial Policy).
- Test after each change: homepage, navigation, search, category filters, mobile layout, article links.
- Assemble on Android if needed: unzip, edit files in a text-editor app, re-zip the **contents**
  with `index.html` at the top level for direct upload, or commit via GitHub in Chrome desktop-site mode.

## QA checklist

- [ ] Every page opens; navigation works on mobile and desktop
- [ ] Search finds articles by title/keyword; category filters work
- [ ] No broken internal links or missing images
- [ ] Drafts labelled “In editorial review”, `noindex`, absent from sitemap/RSS
- [ ] Newsletter/contact forms behave honestly with no endpoint configured
- [ ] `sitemap.xml`, `robots.txt`, `rss.xml` match the live domain

## Reusable prompt: publish a new article (never rebuild the whole website)

Copy-paste this to Muse whenever you want a new article:

> Publish a new research article on The AI Pulse using the existing design and
> article template. Topic: [YOUR TOPIC]. Write an original headline and a
> research-based article with reliable, verifiable references, a featured image,
> summary, category, publication date, reading time, SEO title and description,
> and related-article links. Verify every reference and claim; never invent
> statistics, papers, authors or quotations. Generate the article HTML file,
> update the `assets/data/articles.json` index, the homepage latest section if
> necessary, the category listing, `sitemap.xml` and `rss.xml`. Preserve the
> existing design and articles — never delete or overwrite existing content.
> Return the changed files plus exact Android GitHub upload instructions.
> The article remains unpublished (draft, labelled "In editorial review") until I approve it.

Workflow: give Muse the topic → receive the article HTML + `articles.json` entry +
sitemap/RSS updates → upload those changed files to GitHub (Chrome, Desktop site mode) →
Cloudflare auto-deploys on the commit to `main`. After you approve the article,
remove its draft badge/`noindex` and confirm its sitemap/RSS entries in the same way.

Expected free address: **https://the-ai-pulse.pages.dev** — Cloudflare assigns the
actual subdomain from the project name and its availability. If Cloudflare assigns a
different name, update the canonical/sitemap base everywhere (search-and-replace
`https://the-ai-pulse.pages.dev`, or edit `SITE_URL` in `tools/generate.py` and regenerate).

## Design system (professional upgrade, 2026-12-24)

- Fonts: Fraunces (display serif) + Inter (body/UI) via Google Fonts with
  Georgia/system fallbacks and `display=swap` for fast loading.
- Every article has its own design treatment — accent colour, hero pattern
  (orbit/gridlines/dots/rays/waves/diagonal/glow/minimal), layout variant
  (classic/reverse/centered/wide), editorial-lens callouts
  (evidence / limitations / opposing viewpoints), pull quote and drop cap —
  implemented with body theme classes + CSS variables in
  `assets/css/style.css`, not separate stylesheets.
- Each article has a unique topic-matching featured illustration plus an
  in-article detail visual in `assets/images/articles/` (original local SVG
  artwork, descriptive alt text, lazy loading; illustrations only, never
  presented as research evidence). Homepage/category cards and
  `assets/data/articles.json` use these images.
- Re-apply/extend with `python3 tools/design_upgrade.py` (idempotent), then
  run `python3 tools/qa_check.py` before publishing.

## Colour grading (2026-12-24)

- Cinematic editorial grade across all 54 pages: deep navy `#0B1220`
  shadows with vignette heroes, warm paper `#F6F4EF` background, warm-white
  surfaces, refined blue accent `#2456C8`, gold `#C9A227` highlights
  (eyebrows, logo accent, rules, footer/hero hairlines, featured-image frames).
- The 20 per-article themes and 13 category accents were muted into one
  saturation/lightness family so articles stay distinct but harmonised;
  values live in `tools/design_upgrade.py` THEMES (re-running it regenerates
  the graded SVG artwork with gold rule and warmer navy gradient).
- Imagery shares one CSS grade (`--grade`: saturation/contrast/warmth) on
  card, featured and in-article images, with a gentle hover lift on cards.
- Text contrast audited WCAG AA: all body/UI pairs >= 4.5:1 (worst
  per-article theme text pair 5.13:1; body text 14:1 on paper).

## Desktop edition (2026-12-25)

- Responsive desktop layout in the same site (no separate duplicate):
  breakpoints at 1024px, 1280px and 1440px; container widens to
  1320px / 1400px with comfortable gutters.
- Desktop masthead with full navigation (no hamburger), utility topbar,
  search in nav; cover-story split hero with larger headline and orb.
- Homepage: 3-column featured/latest grids (long grids 4-across at
  1440px+), Benefits vs Risks side-by-side, wide newsletter band,
  multi-column footer.
- Articles: sticky left table-of-contents rail, ~72ch readable measure,
  wide hero, researcher name cards in a 2-column grid, related 3-column.
- Smooth surfing: smooth scrolling (prefers-reduced-motion respected),
  lazy images with width/height + aspect-ratio (no layout shift),
  transform/opacity-only transitions, sticky nav/TOC, lightweight JS
  (main.js ~5.4 KB, unchanged), font preconnect retained.
- Mobile layout unchanged (menu under 640px, single column).

## Research pages, short cards, desktop-on-mobile (2026-12-25)

- Every cited research/institution (92 cards deduped to 20 unique sources)
  has its own page inside the website at `research/<slug>.html`: name +
  initials name-card picture (no fake portraits/logos), plain-words summary,
  benefit / danger / limitation, original-source link, and back-links to
  citing articles. Article cards link internally ("View research page")
  with a small "Original source" external link. `research.html` has a
  searchable Research Library. Generator: `tools/research_pages.py`
  (idempotent; run after adding articles/cards).
- Lists show SHORT preview cards only (picture, title, short summary,
  category, reading time, "Read article →"); image/title/button click
  opens the full article. Search results render the same short cards.
- Desktop version opens on mobile too (owner order) — SUPERSEDED
  2026-12-25: the fixed 1280 viewport made phone fonts unreadable
  ("Font baht chote hain"), so the responsive viewport was restored
  (see readable beige section below).
- Further colour grading: teal-navy shadows, warm gold highlights,
  harmonised jewel-tone research accents, graded images, soft vignettes;
  WCAG AA contrast audited (all research accents >=4.5:1 on paper after
  darkening UNICEF blue; body text 14.01:1).

## Readable beige fonts, vertical feed, professional interface (2026-12-25)

- Responsive viewport restored on all pages
  (`width=device-width, initial-scale=1`); mobile shows the same
  desktop-style magazine design adapted readably, not tiny scaled
  desktop. Desktop >=1024px keeps the wide layout/sticky TOC.
- Larger fonts: body 18px (18.5px mobile), article text ~19px/1.82
  line-height, card titles ~23-26px, summaries ~17px, nav/menu/chips/
  buttons >=44px tap targets.
- Beige font colour: warm beige #E8DCC3/#F3E9CF on dark navy;
  deep beige-brown #43331D headings / #4A3A22 body / #5D4A2F muted
  on light paper (WCAG AA: 7.7-15.5:1).
- Articles arranged top-to-bottom in a vertical editorial feed
  (professional rows: picture, title, summary, category, reading
  time, Read article) on home/articles/latest/trending/categories/
  research lists; stacked cards on mobile.
- Professional interface polish: masthead/nav states, hero, cards,
  buttons, search/filter chips, categories, article/research pages,
  footer — consistent spacing, hover/focus states, smooth surfing.
- Stylesheet cache-busted (`style.css?v=20261225-beige-readable`).

## AI people pictures (2026-12-25)
Each of the 24 articles has a photorealistic AI-generated picture of fictional
real-looking people in a scene matching the article topic, under
`assets/images/articles/people/<slug>.svg` (1400x788, JPEG embedded in SVG for GitHub text push). Used as article
hero, short-card thumbnail, homepage/category/related image and OG image.
Pictures are clean — no "AI picture" overlay, chip or label on any image or
card (QA-enforced). Alt text (and, where present, a discreet caption line
under the article hero) identifies each as an AI-generated illustration of
fictional people — not a photograph of real individuals, not a researcher
portrait and not research evidence. Researcher name cards are unchanged.
- Pulse sign upgrade 2026-12-25: professional ECG heartbeat (P-wave/QRS/T-wave) with cinematic gold-to-beige-to-sky gradient + layered glow across logo.svg, favicon, masthead mark, homepage heartbeat-to-AI-circuit hero, pulse divider and graded accents; travelling-light animation, reduced-motion safe. Assets cache-busted ?v=20261225-pulse-grade.

- 2026-12-25 references UX: every article complete (title/subtitle/picture/summary/sections/benefits/risks-limitations/conclusion/related/share/dates/reading time); references separate short cards (short researcher name, writer "The AI Pulse Research Desk", short finding, Read more → in-site research page, original source secondary); duplicated long Source List removed. QA guards this.
