# The AI Pulse — SEO Guide

Canonical base used throughout the package: **https://humanity-and-ai.pages.dev**
(the expected free Cloudflare Pages address). If Cloudflare assigns a different
subdomain, update it everywhere before submitting to Google: search-and-replace
`https://humanity-and-ai.pages.dev` in the HTML files, `sitemap.xml`, `robots.txt`
and `rss.xml` — or edit `SITE_URL` in `tools/generate.py` and regenerate.

**No ranking or indexing is guaranteed.** Google decides what to index and rank.
This guide makes the site technically ready and easy to monitor.

## Already implemented

- Unique SEO title + meta description on every page (automated check in QA-REPORT.md)
- Canonical URL on every page; clean, descriptive URLs
- Open Graph + Twitter/X cards with image
- Article JSON-LD on article and research pages; Breadcrumb JSON-LD; Organization
  JSON-LD on the homepage (independent publication — no fake affiliation/address)
- 20 research-source pages (`research/<slug>.html`) in sitemap, internally linked
  from every citing article card and the Research Library index
- `sitemap.xml` (published pages only; drafts excluded), `robots.txt`, `rss.xml`
- Descriptive image alt text; lazy-loaded, sized images; mobile-first responsive layout
- Internal linking: nav, breadcrumbs, related articles, category chips
- Draft articles carry `noindex` until human editorial approval

## Google Search Console setup (free)

1. Go to Google Search Console and sign in with your Google account.
2. Add property → **URL prefix** → enter `https://humanity-and-ai.pages.dev`
   (or your actual assigned subdomain).
3. Verify ownership with the **HTML tag** method: copy the verification code into
   the commented placeholder in every page `<head>`
   (`<!-- <meta name="google-site-verification" ...> -->` — uncomment it and paste
   your code), redeploy, then click Verify. Alternatively use the DNS method if you
   later connect a custom domain.
4. **Sitemaps** (left menu) → enter `sitemap.xml` → Submit.
5. **URL Inspection**: paste a page URL to see indexing status; use
   “Request indexing” for the homepage and important new articles after approval.

## Checking indexing status

- Search Console → **Pages** report: indexed vs not indexed, with reasons.
- `site:humanity-and-ai.pages.dev` in Google search shows indexed pages (approximate).
- New sites take time; drafts with `noindex` correctly stay out until published.

## Fixing common crawl errors

- **Discovered – currently not indexed / Crawled – not indexed:** improve internal
  links to the page, check content quality/uniqueness, request indexing again.
- **Duplicate without user-selected canonical:** confirm the page's canonical tag
  matches its real URL and the sitemap entry.
- **404 errors:** fix or redirect broken internal links; the package ships a `404.html`.
- **Blocked by robots.txt:** drafts are intentionally `noindex`; published pages must
  not be blocked — check `robots.txt` allows `/`.
- **Mobile usability / Core Web Vitals:** test with PageSpeed Insights (free);
  keep images small, avoid adding heavy scripts.

## Performance monitoring (free)

- Search Console → **Performance**: clicks, impressions, queries, average position.
- Cloudflare dashboard → Web Analytics (free, privacy-friendly) for visits.
- Optional Google Analytics: set `gaMeasurementId` in `assets/js/main.js`
  (update the Privacy Policy before enabling any analytics or AdSense).
- Re-check monthly: indexing coverage, top queries, crawl errors, page speed.

## After Cloudflare goes live — exact order (do not submit before live)

1. Confirm the actual assigned `pages.dev` address opens the homepage, an
   article, a research page, `sitemap.xml` and `robots.txt` in a browser.
2. If the assigned subdomain differs from `humanity-and-ai.pages.dev`,
   search-and-replace the canonical base everywhere and redeploy first.
3. Search Console → Add property (URL prefix, actual address) → HTML-tag
   verification → redeploy → Verify.
4. Sitemaps → submit `sitemap.xml`; check it reads 74 URLs (23 articles,
   20 research pages, indexes, categories, policy pages).
5. URL Inspection → Request indexing: homepage, research.html, then top
   articles. Indexing/ranking is Google's decision — never guaranteed,
   and a new site commonly takes weeks to appear meaningfully.
6. Note: responsive viewport restored 2026-12-25 (fixed 1280 viewport
   removed — phone text was unreadable), which also helps Google
   mobile-usability signals.

- Rebrand 2026-12-25: HUMANITY & AI → **The AI Pulse** everywhere user-visible (masthead/logo, titles, OG site_name, footer, policies, RSS, articles.json, structured data); address/canonicals/repo unchanged.
