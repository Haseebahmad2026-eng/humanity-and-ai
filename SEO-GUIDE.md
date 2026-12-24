# HUMANITY & AI — SEO Guide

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
- Article JSON-LD on article pages; Breadcrumb JSON-LD; Organization JSON-LD on the
  homepage (independent publication — no fake affiliation or address)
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
