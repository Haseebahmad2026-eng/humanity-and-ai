#!/usr/bin/env python3
"""Legit free everywhere-ranking assets: news sitemap, llms.txt, robots, promotion. Idempotent."""
import json, os
from xml.sax.saxutils import escape
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE="https://the-ai-pulse.pages.dev"
data=json.load(open(os.path.join(ROOT,"assets/data/articles.json")))
arts=sorted(data["articles"],key=lambda a:a["pubDate"],reverse=True)
latest=arts[0]["pubDate"]
# Google News sitemap: articles from latest 2 days window (latest date and day before approx: >=2026-12-25 when latest 26)
from datetime import date,timedelta
cut=(date.fromisoformat(latest)-timedelta(days=1)).isoformat()
news=[a for a in arts if a["pubDate"]>=cut]
out=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">']
for a in news:
 out.append(f'  <url><loc>{BASE}/{a["url"]}</loc><news:news><news:publication><news:name>The AI Pulse</news:name><news:language>en</news:language></news:publication><news:publication_date>{a["pubDate"]}</news:publication_date><news:title>{escape(a["title"])}</news:title></news:news></url>')
out.append('</urlset>')
open(os.path.join(ROOT,"news-sitemap.xml"),"w").write("\n".join(out)+"\n")
# llms.txt for AI search engines
lines=["# The AI Pulse","","> Independent research magazine on how artificial intelligence affects humanity — jobs, healthcare, education, privacy, economy and our future. Evidence, limitations and opposing viewpoints in every article.","",f"Homepage: {BASE}/",f"RSS: {BASE}/rss.xml",f"Sitemap: {BASE}/sitemap.xml","","## Latest articles"]
for a in arts[:15]: lines.append(f"- [{a['title']}]({BASE}/{a['url']}): {a['summary'][:180]}")
lines+=["","## Categories",f"- [All categories]({BASE}/categories.html)",f"- [Research library]({BASE}/research.html)",f"- [About]({BASE}/about.html)"]
open(os.path.join(ROOT,"llms.txt"),"w").write("\n".join(lines)+"\n")
# robots: allow all incl AI crawlers, both sitemaps
robots="User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n\nUser-agent: Google-Extended\nAllow: /\n\nUser-agent: Bingbot\nAllow: /\n\n"+f"Sitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/news-sitemap.xml\n"
open(os.path.join(ROOT,"robots.txt"),"w").write(robots)
# sitemap lastmod bump for homepage/latest/trending/articles to latest date
import re
p=os.path.join(ROOT,"sitemap.xml"); s=open(p).read()
for loc in [BASE+"/",BASE+"/latest.html",BASE+"/trending.html",BASE+"/articles.html"]:
 s=re.sub(r'(<loc>'+re.escape(loc)+r'</loc><lastmod>)[^<]+',r'\g<1>'+latest,s)
open(p,"w").write(s)
# promotion: newest article copy if absent
pp=os.path.join(ROOT,"promotion/PROMOTION-PACK.md"); t=open(pp).read()
a=arts[0]
if a["url"] not in t.split("## Per-article")[0]:
 add=f"\n- New — {a['title']}: {a['summary'][:220]} {BASE}/{a['url']} #AI #TheAIPulse\n"
 t=t.replace("\n## Per-article share copy",add+"\n## Per-article share copy",1)
 open(pp,"w").write(t)
print(f"news {len(news)} llms robots sitemap promotion done latest={latest}")
