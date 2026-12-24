#!/usr/bin/env python3
"""Professional design upgrade for HUMANITY & AI (idempotent).

- Adds Google Fonts (Fraunces + Inter, display=swap) to every page.
- Gives each of the 20 articles a distinct theme: accent colour, hero
  pattern, layout variant, editorial-lens callouts, pull quote, drop cap.
- Generates a unique local SVG featured image + in-article visual per
  article in assets/images/articles/ (illustrations, not evidence).
- Points articles.json and article cards at the new images.
Run: python3 tools/design_upgrade.py  (safe to re-run)
"""
import json, re, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,600&family=Inter:wght@400;550;650;800&display=swap" rel="stylesheet">\n')

# slug: (accent, accent2, soft, ink, hero-pattern, layout, motif, alt-subject)
THEMES = {
 "ai-and-humanity":        ("#2456C8","#6FB7E8","#E9EEF9","#1B439E","orbit","classic","globe","diverse people connected around a glowing globe by an artificial intelligence network"),
 "benefits-of-ai-for-humanity":("#1E7A46","#6FBF8A","#E6F3EA","#17603A","rays","wide","sun","hands raised toward a rising sun symbolising benefits of artificial intelligence for humanity"),
 "ai-risks":               ("#A82A1E","#E07A6B","#F9E9E6","#872115","diagonal","reverse","shield","a warning shield with a crack symbolising risks and dangers of artificial intelligence"),
 "ai-and-jobs":            ("#4540A8","#9690D8","#ECEAF6","#37318C","gridlines","centered","briefcase","a briefcase beside rising and falling bars symbolising artificial intelligence and the future of jobs"),
 "ai-in-healthcare":       ("#177052","#5FB894","#E4F2EA","#11573F","waves","classic","pulse","a heart with a medical pulse line symbolising artificial intelligence in healthcare"),
 "ai-in-education":        ("#673AB5","#A98BDB","#EFEAF8","#532E94","dots","wide","book","an open book with a glowing light bulb symbolising artificial intelligence in education"),
 "ai-vs-human-intelligence":("#1A6491","#63A8CC","#E5F0F6","#14506F","orbit","reverse","brain","a human brain beside a circuit chip symbolising artificial intelligence versus human intelligence"),
 "can-machines-understand-human-emotions":("#A82E5C","#DB84A8","#F8E8EE","#87244A","glow","centered","face","a human face profile with a heart symbolising machines and human emotions"),
 "ai-and-the-future-of-human-relationships":("#B04A24","#E08A63","#F8EBE2","#8C3A1C","waves","classic","people","two people connected by a glowing thread symbolising artificial intelligence and human relationships"),
 "can-humanity-control-advanced-ai":("#27448F","#7E9BD6","#E8ECF6","#1F3873","gridlines","wide","dial","a control dial with a human hand symbolising humanity controlling advanced artificial intelligence"),
 "the-impact-of-ai-on-children-s-development":("#27784A","#7FBF97","#E8F3EB","#226B44","dots","reverse","child","a child reading with a small robot companion symbolising artificial intelligence and child development"),
 "ai-and-personal-privacy":("#63309E","#B18FD9","#F1EAF7","#4E2780","diagonal","centered","lock","a padlock over personal data cards symbolising artificial intelligence and personal privacy"),
 "how-ai-is-accelerating-scientific-discoveries":("#176B82","#5FB0C4","#E4F0F3","#125668","rays","classic","flask","a laboratory flask with orbiting atoms symbolising artificial intelligence accelerating scientific discoveries"),
 "ai-and-the-global-economy":("#14665E","#5FB8AC","#E3F1EE","#0E5049","gridlines","wide","chart","a world map outline with rising chart bars symbolising artificial intelligence and the global economy"),
 "the-environmental-impact-of-ai":("#4A7A1E","#93BC5E","#EDF3E0","#3A6117","waves","reverse","leaf","a green leaf with circuit lines symbolising the environmental impact of artificial intelligence"),
 "ai-and-the-future-of-developing-countries":("#9A5608","#E0A83E","#F8EEDC","#7C4506","rays","centered","city","a rising city skyline at sunrise symbolising artificial intelligence in developing countries"),
 "deepfakes-and-the-future-of-truth":("#8E2A86","#C97FC2","#F5E9F4","#71216B","diagonal","classic","mask","two overlapping faces, one real and one digital, symbolising deepfakes and the future of truth"),
 "ai-ethics-and-human-rights":("#7E5A24","#C9A227","#F5EEDD","#64471B","minimal","wide","scales","balanced scales symbolising artificial intelligence ethics and human rights"),
 "ai-in-everyday-life":    ("#2456C8","#8FB4E8","#E9EEF9","#1B439E","dots","reverse","phone","a smartphone with home, map and message icons symbolising artificial intelligence in everyday life"),
 "what-could-human-life-look-like-in-2050":("#2B4C9B","#86A8E0","#E9EEF8","#223D7D","glow","centered","future","a futuristic green city under a large moon symbolising human life in 2050"),
 "when-the-doctor-is-far-away-what-ai-can-and-cannot-do-for-our-health":("#0E6E6B","#5FB8B2","#E2F1F0","#0B5754","waves","wide","stethoscope","a stethoscope and a distant village home symbolising artificial intelligence helping health care reach faraway families"),
 "the-farmer-the-forecast-and-the-phone-ai-in-the-fields-we-eat-from":("#7A5A14","#D9B45B","#F6EED8","#63490F","rays","classic","wheat","golden wheat ears under a sun and rain cloud symbolising artificial intelligence, weather forecasts and farming"),
 "a-companion-that-never-sleeps-loneliness-chatbots-and-the-human-heart":("#5B3A8E","#A98BD6","#EEE8F7","#482E73","glow","reverse","moonchat","a crescent moon over two speech bubbles symbolising a lonely person talking with an AI companion at night"),
}

def motif_svg(motif, a, a2):
    """Simple geometric editorial motifs (original, abstract)."""
    s = f'stroke="{a2}" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    f = f'fill="{a2}"'
    shapes = {
     "globe": f'<circle cx="600" cy="300" r="150" {s}/><ellipse cx="600" cy="300" rx="70" ry="150" {s}/><path d="M450 300h300M475 215h250M475 385h250" {s}/><circle cx="600" cy="300" r="16" {f}/>',
     "sun": f'<circle cx="600" cy="320" r="95" {f} opacity=".9"/><path d="M600 140v-55M470 200l-40-40M730 200l40-40M420 320h-60M840 320h-60" {s}/><path d="M330 500q270-90 540 0" {s}/>',
     "shield": f'<path d="M600 130l150 55v130c0 105-65 175-150 215-85-40-150-110-150-215V185z" {s}/><path d="M600 240v120M600 420v8" {s}/>',
     "briefcase": f'<rect x="420" y="250" width="360" height="230" rx="26" {s}/><path d="M520 250v-45a35 35 0 0 1 35-35h90a35 35 0 0 1 35 35v45M420 345h360" {s}/><rect x="565" y="325" width="70" height="45" rx="10" {f}/>',
     "pulse": f'<path d="M600 500C420 380 400 250 500 205c55-25 100 15 100 45 0-30 45-70 100-45 100 45 80 175-100 295z" {s}/><path d="M430 330h90l30-60 45 110 30-50h145" {s}/>',
     "book": f'<path d="M600 230c-70-45-160-50-240-25v300c80-25 170-20 240 25 70-45 160-50 240-25V205c-80-25-170-20-240 25z" {s}/><path d="M600 230v300" {s}/><circle cx="600" cy="140" r="42" {f} opacity=".9"/>',
     "brain": f'<path d="M520 180a85 85 0 0 1 80 60v220a85 85 0 0 1-80 60c-70 0-120-55-120-125 0-35 15-65 38-85-8-70 30-130 82-130z" {s}/><rect x="660" y="215" width="170" height="170" rx="22" {s}/><path d="M700 215v-45M745 215v-45M790 215v-45M700 430v-45M745 430v-45M790 430v-45" {s}/><circle cx="745" cy="300" r="34" {f}/>',
     "face": f'<circle cx="560" cy="300" r="155" {s}/><circle cx="505" cy="270" r="13" {f}/><circle cx="615" cy="270" r="13" {f}/><path d="M495 375q65 55 130 0" {s}/><path d="M800 420c-55-38-62-80-35-105 20-18 35-2 35 10 0-12 15-28 35-10 27 25 20 67-35 105z" {f}/>',
     "people": f'<circle cx="470" cy="240" r="62" {s}/><circle cx="730" cy="240" r="62" {s}/><path d="M370 500c15-90 65-135 100-135s85 45 100 135M630 500c15-90 65-135 100-135s85 45 100 135" {s}/><path d="M532 240q68-55 136 0" {s}/><circle cx="600" cy="205" r="15" {f}/>',
     "dial": f'<path d="M400 450a220 220 0 0 1 400 0" {s}/><path d="M600 450L715 300" {s}/><circle cx="600" cy="450" r="26" {f}/><path d="M430 400l-35 20M770 400l35 20M600 235v-45" {s}/>',
     "child": f'<circle cx="520" cy="235" r="58" {s}/><path d="M440 500c10-95 45-145 80-145s70 50 80 145" {s}/><rect x="690" y="270" width="130" height="115" rx="26" {s}/><circle cx="728" cy="320" r="12" {f}/><circle cx="782" cy="320" r="12" {f}/><path d="M755 270v-42M755 228h0" {s}/><circle cx="755" cy="215" r="14" {f}/>',
     "lock": f'<rect x="455" y="285" width="290" height="220" rx="28" {s}/><path d="M520 285v-60a80 80 0 0 1 160 0v60" {s}/><circle cx="600" cy="380" r="30" {f}/><path d="M600 400v48" {s}/>',
     "flask": f'<path d="M545 140h110M575 140v110L460 470a40 40 0 0 0 36 58h208a40 40 0 0 0 36-58L625 250V140" {s}/><path d="M505 390h190" {s}/><circle cx="560" cy="445" r="15" {f}/><circle cx="635" cy="465" r="11" {f}/><ellipse cx="600" cy="300" rx="235" ry="80" {s} opacity=".55" transform="rotate(-18 600 300)"/>',
     "chart": f'<path d="M360 520h480M430 520V390M545 520V320M660 520V255M775 520V180" {s}/><path d="M410 360l120-70 115-60 130-85" {s}/><circle cx="775" cy="145" r="16" {f}/>',
     "leaf": f'<path d="M800 130C560 150 410 300 400 520c220-10 370-160 400-390z" {s}/><path d="M420 500C540 380 660 270 790 150" {s}/><circle cx="560" cy="380" r="14" {f}/><circle cx="660" cy="285" r="14" {f}/>',
     "city": f'<path d="M330 520V330h95v190M425 520V240h110v280M535 520V360h90v160M625 520V200h115v320M740 520V300h95v220" {s}/><circle cx="845" cy="175" r="52" {f} opacity=".9"/><path d="M300 520h600" {s}/>',
     "mask": f'<circle cx="520" cy="300" r="140" {s}/><circle cx="680" cy="300" r="140" {s} opacity=".65"/><circle cx="475" cy="270" r="12" {f}/><circle cx="565" cy="270" r="12" {f}/><path d="M470 380q50 40 100 0M635 270h12M725 270h12M640 385q40-35 80 0" {s}/>',
     "scales": f'<path d="M600 140v340M470 520h260M600 190H420M600 190h180" {s}/><path d="M420 190l-70 130h140zM780 190l-70 130h140z" {s}/><circle cx="600" cy="140" r="17" {f}/>',
     "phone": f'<rect x="495" y="115" width="210" height="400" rx="34" {s}/><path d="M495 185h210M495 445h210" {s}/><circle cx="600" cy="480" r="11" {f}/><path d="M555 315l45-42 45 42M570 300v55h60v-55" {s}/>',
     "stethoscope": f'<path d="M470 200v150a95 95 0 0 0 190 0V200" {s}/><circle cx="470" cy="185" r="20" {f}/><circle cx="660" cy="185" r="20" {f}/><path d="M565 445v25a70 70 0 0 0 70 70h35" {s}/><circle cx="725" cy="540" r="34" {s}/><path d="M330 500h90l25-45 35 80 25-35h60" {s}/>',
     "wheat": f'<path d="M600 540V250" {s}/><path d="M600 300c-70-10-110-60-115-130 70 10 110 60 115 130zM600 300c70-10 110-60 115-130-70 10-110 60-115 130zM600 400c-70-10-110-60-115-130 70 10 110 60 115 130zM600 400c70-10 110-60 115-130-70 10-110 60-115 130z" {s}/><circle cx="830" cy="180" r="55" {f} opacity=".9"/><path d="M300 540h600" {s}/>',
     "moonchat": f'<path d="M760 130a150 150 0 1 0 110 235A175 175 0 0 1 760 130z" {s}/><rect x="330" y="330" width="300" height="140" rx="36" {s}/><path d="M420 470l-25 70 95-70" {s}/><circle cx="420" cy="400" r="14" {f}/><circle cx="480" cy="400" r="14" {f}/><circle cx="540" cy="400" r="14" {f}/>',
     "future": f'<circle cx="815" cy="175" r="70" {s}/><path d="M320 520V370h80v150M400 520V285h95v235M495 520V395h80v125M575 520V240h105v280M680 520V340h85v180" {s}/><path d="M285 520h630" {s}/><circle cx="455" cy="350" r="9" {f}/><circle cx="625" cy="320" r="9" {f}/>',
    }
    return shapes.get(motif, shapes["globe"])

def make_svg(slug, a, a2, motif, variant):
    pat = ""
    if variant == 1:
        pat = "".join(f'<circle cx="{90+i*95}" cy="{80+(i%3)*40}" r="3.5" fill="#A8C4E4" opacity=".5"/>' for i in range(12))
        ring = f'<circle cx="600" cy="300" r="215" fill="none" stroke="{a2}" stroke-width="2" opacity=".35"/><circle cx="600" cy="300" r="262" fill="none" stroke="{a2}" stroke-width="1.5" opacity=".2"/>'
    else:
        pat = "".join(f'<path d="M0 {90+i*95} H1200" stroke="#A8C4E4" stroke-width="1" opacity=".1"/>' for i in range(6))
        ring = f'<rect x="355" y="55" width="490" height="490" rx="36" fill="none" stroke="{a2}" stroke-width="2" opacity=".3"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600" role="img" aria-label="Editorial illustration for {slug.replace("-"," ")}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B1220"/><stop offset=".62" stop-color="#16283F"/><stop offset="1" stop-color="{a}"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".48" r=".55"><stop offset="0" stop-color="{a2}" stop-opacity=".38"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></radialGradient></defs>
<rect width="1200" height="600" fill="url(#g)"/><rect width="1200" height="600" fill="url(#glow)"/>{pat}{ring}
{motif_svg(motif, a, a2)}
<rect x="60" y="500" width="72" height="4" fill="#C9A227"/>
<text x="60" y="548" font-family="Georgia,serif" font-size="30" letter-spacing="4" fill="#E8DFC8">HUMANITY &amp; AI</text>
</svg>
'''


# --- Researcher / institution cards -------------------------------------
# Name card with initials avatar for each cited research source. No fake
# portraits and no copied logos: institutions are named, not impersonated.
FINDINGS = [
 ("unesco", "Sets the global ethics baseline: human rights, dignity, transparency and human oversight in AI."),
 ("oecd", "Tracks AI policy and evidence across countries, showing how governments are responding."),
 ("stanford", "Measures AI capability, adoption and investment trends year by year in the AI Index."),
 ("nist", "Provides the risk-management framework used to identify, measure and manage AI harms."),
 ("world health", "Warns that health AI must protect patients, privacy and equity before it is scaled."),
 ("who", "Warns that health AI must protect patients, privacy and equity before it is scaled."),
 ("european commission", "Classifies AI systems by risk and sets legal obligations for the riskiest uses."),
 ("world economic forum", "Surveys employers on how jobs and skills are changing as AI spreads."),
 ("ilo", "Studies how automation affects workers, job quality and labour rights."),
 ("unicef", "Focuses on children's rights, safety and learning in a digital world."),
 ("alphafold", "Predicted protein structures at a scale that changed biology research."),
 ("european bioinformatics", "Hosts the AlphaFold database so researchers worldwide can use predicted protein structures."),
 ("nature", "Peer-reviewed evidence, checked by independent scientists before publication."),
 ("international monetary fund", "Analyses how AI may affect growth, jobs and inequality across economies."),
 ("world bank", "Examines development, poverty and access — who gains from new technology and who is left behind."),
 ("iea", "Tracks energy demand, including the electricity cost of data centres and AI."),
 ("ipcc", "Assesses the settled climate science that AI's footprint and climate tools must answer to."),
 ("ohchr", "Defends human rights where automated systems affect freedom, privacy and equality."),
 ("united nations", "Coordinates global rules so AI benefits are shared across countries."),
 ("food and agriculture", "Documents how digital tools and AI are changing farming and food systems."),
 ("american psychological association", "Advises that chatbots should not replace qualified mental-health care."),
]
def finding_for(publisher, title):
    text = (publisher + " " + title).lower()
    for key, line in FINDINGS:
        if key in text: return line
    return "Source cited for the evidence discussed in this article."

def initials(name):
    words = [w for w in re.findall(r"[A-Za-z]+", name) if w.lower() not in ("of","the","and","for")]
    if len(words) == 1: return words[0][:2].upper()
    return "".join(w[0] for w in words[:3]).upper()

def source_refs():
    """slug -> [(title, publisher, url)] parsed from article source frontmatter."""
    out = {}
    src_dir = ROOT / "tools/article-sources"
    for md in sorted(src_dir.glob("*.md")):
        text = md.read_text(encoding="utf-8")
        fm = text.split("---")[1] if text.count("---") >= 2 else ""
        title_m = re.search(r'^title:\s*"(.*?)"', fm, re.M)
        refs = re.findall(r'- title:\s*"(.*?)"\s*\n\s*publisher:\s*"(.*?)"\s*\n\s*url:\s*"(.*?)"', fm)
        if title_m and refs:
            slug = re.sub(r"[^a-z0-9]+", "-", title_m.group(1).lower()).strip("-")
            out[slug] = refs
            # numbered files with FILE_MAP names in generate.py
            num = md.name[:2]
            file_map = {"01":"ai-and-humanity","04":"ai-and-jobs","05":"ai-in-healthcare","06":"ai-in-education","03":"ai-risks"}
            if num in file_map: out[file_map[num]] = refs
    return out

REFS_BY_SLUG = source_refs()

def researcher_cards(slug):
    refs = REFS_BY_SLUG.get(slug, [])
    if not refs: return ""
    cards = []
    for title, publisher, url in refs:
        cards.append(
            f'<div class="researcher-card"><div class="researcher-avatar" aria-hidden="true">{initials(publisher)}</div>'
            f'<div><h4>{html.escape(publisher)}</h4>'
            f'<p class="r-inst">{html.escape(title)}</p>'
            f'<p class="r-finding">{html.escape(finding_for(publisher, title))}</p>'
            f'<a class="r-link" href="{html.escape(url)}" rel="noopener">Read the research →</a></div></div>')
    return ('<section class="researchers" aria-label="Research behind this article">'
            '<h3>The research behind this article</h3><div class="researcher-grid">'
            + "".join(cards) + '</div></section>\n')

LENS = '''<div class="editorial-lens" aria-label="Editorial lens">
<div class="lens evidence"><h3>Evidence</h3><p>What the research shows, with sources you can check in the <a href="#references">references</a>.</p></div>
<div class="lens limits"><h3>Limitations</h3><p>What is uncertain or unproven is stated openly in <a href="#risks-and-limitations">risks and limitations</a>.</p></div>
<div class="lens views"><h3>Opposing viewpoints</h3><p>Different expert positions are weighed in <a href="#expert-perspectives">expert perspectives</a>.</p></div>
</div>
'''

def add_fonts(s):
    if "fonts.googleapis.com" in s: return s
    return s.replace('<link rel="stylesheet"', FONT + '<link rel="stylesheet"', 1)

img_dir = ROOT / "assets/images/articles"; img_dir.mkdir(parents=True, exist_ok=True)
for slug,(a,a2,soft,ink,hero,layout,motif,alt) in THEMES.items():
    (img_dir/f"{slug}.svg").write_text(make_svg(slug,a,a2,motif,1),encoding="utf-8")
    (img_dir/f"{slug}-detail.svg").write_text(make_svg(slug,a,a2,motif,2),encoding="utf-8")

for f in sorted(ROOT.rglob("*.html")):
    s = f.read_text(encoding="utf-8"); orig = s
    s = add_fonts(s)
    slug = f.stem
    if f.parent.name == "articles" and slug in THEMES:
        a,a2,soft,ink,hero,layout,motif,alt = THEMES[slug]
        # body theme classes + accent variables
        s = re.sub(r'<body[^>]*>', f'<body class="article-page theme-{slug} hero-{hero} layout-{layout}" style="--a:{a};--a2:{a2};--a-soft:{soft};--a-ink:{ink}">', s, count=1)
        # featured image -> unique article image
        s = re.sub(r'<img src="\.\./assets/images/categories/[^"]+" alt="[^"]*" width="1200" height="600"[^>]*>',
                   f'<img class="featured-img" src="../assets/images/articles/{slug}.svg" alt="Editorial illustration: {alt}" width="1200" height="600">', s, count=1)
        # section accent classes
        for hid, cls in [("scientific-evidence","sec-evidence"),("benefits-for-humanity","sec-benefits"),
                         ("risks-and-limitations","sec-risks"),("future-implications","sec-future")]:
            s = s.replace(f'<h2 id="{hid}">', f'<h2 id="{hid}" class="{cls}">')
        # drop cap on prose
        s = s.replace('<article class="prose">', '<article class="prose dropcap">', 1)
        # editorial lens after summary box
        if "editorial-lens" not in s:
            s = re.sub(r'(<div class="summary-box">.*?</div>\n)', r'\1' + LENS, s, count=1, flags=re.S)
        # pull quote from summary first sentence, before Background heading
        if "pullquote" not in s:
            m = re.search(r'<div class="summary-box"><strong>Summary\.</strong>\s*([^<]+)</div>', s)
            if m:
                first = html.unescape(m.group(1)).strip().split(". ")[0].rstrip(".") + "."
                s = s.replace('<h2 id="background-and-context">',
                              f'<blockquote class="pullquote">{html.escape(first)}</blockquote>\n<h2 id="background-and-context">', 1)
        # researcher/institution name cards before References
        if "researcher-card" not in s:
            cards_html = researcher_cards(slug)
            if cards_html:
                s = s.replace('<h2 id="references">', cards_html + '<h2 id="references">', 1)
        # in-article visual before Real-World Applications
        if f"{slug}-detail.svg" not in s:
            fig = (f'<figure class="article-figure"><img src="../assets/images/articles/{slug}-detail.svg" '
                   f'alt="Editorial illustration: {alt} (detail view)" loading="lazy" width="1200" height="600" '
                   f'style="border-radius:14px;width:100%"><figcaption class="meta" style="margin-top:8px">'
                   f'Illustration created for HUMANITY &amp; AI. Artwork only — not research evidence.</figcaption></figure>\n')
            s = s.replace('<h2 id="real-world-applications"', fig + '<h2 id="real-world-applications"', 1)
    # cards everywhere: point card image at the article's own image
    def card_img(m):
        block = m.group(0)
        link = re.search(r'href="(?:\.\./)?articles/([a-z0-9-]+)\.html"', block)
        if link and link.group(1) in THEMES:
            s_slug = link.group(1)
            prefix = "../" if "../articles/" in block else ""
            block = re.sub(r'<img src="[^"]+" alt="[^"]*"',
                           f'<img src="{prefix}assets/images/articles/{s_slug}.svg" alt="Editorial illustration: {THEMES[s_slug][7]}"', block, count=1)
        return block
    s = re.sub(r'<article class="card".*?</article>', card_img, s, flags=re.S)
    if s != orig: f.write_text(s, encoding="utf-8")

# articles.json image fields
p = ROOT/"assets/data/articles.json"; data = json.loads(p.read_text(encoding="utf-8"))
for art in data["articles"]:
    slug = Path(art["url"]).stem
    if slug in THEMES: art["image"] = f"assets/images/articles/{slug}.svg"
p.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
print("design upgrade applied:", len(THEMES), "article themes + images")
