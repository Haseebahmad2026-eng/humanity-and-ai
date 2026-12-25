#!/usr/bin/env python3
"""Generate clickable in-website RESEARCH PAGES for The AI Pulse.

Each unique cited research/institution (deduped by source URL from the 92
researcher cards in articles/) gets research/<slug>.html with name +
picture (initials name-card SVG visual; no fake portraits, no copied
logos), human-English summary, benefits/dangers relevance, limitations,
original-source link and back-links to citing articles. Article cards are
rewritten to link internally ("View research page") + small external
"Original source" link. Also: research library index section in
research.html, short preview cards (image/title/Read article clickable),
sitemap + articles.json researchPages. Idempotent. Run after content edits.
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://the-ai-pulse.pages.dev"

# url -> slug, name, research title, initials, accent, finding, summary, benefit, danger, limit
R = {
"https://www.unesco.org/en/artificial-intelligence/recommendation-ethics": (
 "unesco-ethics-of-ai","UNESCO","Recommendation on the Ethics of Artificial Intelligence","UN","#2456C8",
 "Sets the global ethics baseline: human rights, dignity, transparency and human oversight in AI.",
 "When governments argue about what AI should and should not be allowed to do, this is one of the documents they reach for. UNESCO's recommendation asks a simple human question first — what does this technology do to people's rights and dignity — and only then talks about the technology itself. It covers fairness, transparency, human oversight, privacy, and making sure the benefits of AI are shared rather than locked away.",
 "It gives ordinary people and smaller countries a shared language to demand AI that respects them, instead of accepting whatever large companies ship.",
 "Ethics language can become decoration: a company or government can praise these principles while building systems that quietly break them.",
 "A recommendation is not a law. It guides, but it cannot force anyone to comply, and progress depends on each country acting on it."),
"https://oecd.ai/": (
 "oecd-ai-policy-observatory","OECD","OECD AI Policy Observatory","OE","#176B82",
 "Tracks AI policy and evidence across countries, showing how governments are responding.",
 "Think of this as a watching brief over how the world's governments are handling AI. The OECD collects policies, strategies and evidence from many countries in one place, so a reader can see who is regulating, who is investing, and who is still deciding. For a magazine like ours, it is a reality check against headlines: claims about what 'countries are doing' can be checked here.",
 "It helps smaller and developing countries learn from others instead of starting from zero, and it keeps policy honest with comparable evidence.",
 "Policy tracking can flatter governments — a published strategy is not the same as a working safeguard in people's daily lives.",
 "It mostly reflects member and partner countries, so the experience of much of the world is thinner in the picture."),
"https://aiindex.stanford.edu/report/": (
 "stanford-ai-index","Stanford Institute for Human-Centered AI","AI Index Report","SH","#8A3B12",
 "Measures AI capability, adoption and investment trends year by year in the AI Index.",
 "Every year this report takes the temperature of artificial intelligence: how capable the systems have become, how fast businesses and governments are adopting them, where the money is flowing, and what the public thinks. It is one of the few places where the hype has to sit next to measurements. When our articles say AI is spreading quickly or concentrating in few hands, this is often the evidence underneath.",
 "It gives students, journalists and policymakers shared facts instead of competing press releases, which makes public debate healthier.",
 "Numbers about capability and investment can be misread as proof that AI is good for society; speed is not the same as benefit.",
 "An annual snapshot ages fast in a field moving monthly, and what gets measured — benchmarks, deals — is easier to count than human impact."),
"https://www.nist.gov/itl/ai-risk-management-framework": (
 "nist-ai-risk-management-framework","National Institute of Standards and Technology (NIST)","Artificial Intelligence Risk Management Framework","NI","#5B4A8A",
 "Provides the risk-management framework used to identify, measure and manage AI harms.",
 "This framework is the unglamorous work that keeps AI safer: before a system reaches people, someone should ask how it can fail, who it can hurt, and how those harms will be measured and managed over its whole life — not just on launch day. NIST wrote it so organisations of any size can govern, map, measure and manage AI risk in a common language.",
 "Used properly, it turns vague promises of 'responsible AI' into checklists, tests and accountability that protect real users.",
 "A framework can become paperwork: boxes ticked, risks documented, and the harmful system shipped anyway.",
 "It is voluntary guidance, not regulation, and it depends on organisations choosing to apply it honestly."),
"https://www.who.int/health-topics/artificial-intelligence": (
 "who-artificial-intelligence-health","World Health Organization","Artificial Intelligence in Health","WH","#0E7A5F",
 "Warns that health AI must protect patients, privacy and equity before it is scaled.",
 "The WHO looks at AI through a patient's eyes. A tool that helps a doctor catch disease earlier is welcome; a tool that misleads, discriminates, or leaks private health data is not — however clever it looks in a demo. Its guidance keeps returning to the same ground rules: evidence before scale, privacy by design, and fairness for the people with the least power in the system.",
 "It pushes health AI toward the places that need help most, including clinics far from specialists, without lowering the bar for safety.",
 "Rushed deployment in healthcare can harm the very patients it claims to help, especially where oversight is weak.",
 "Global guidance must be adapted to each country's laws, languages and health system; it cannot certify any single product."),
"https://www.who.int/publications/i/item/9789240084759": (
 "who-large-multi-modal-models","World Health Organization","Ethics and Governance of AI for Health: Guidance on Large Multi-Modal Models","WH","#0E7A5F",
 "Sets out how large multi-modal AI models in health should be governed to protect patients and equity.",
 "Large multi-modal models — the systems that can read text, images and more, and answer like a person — are arriving in clinics and health apps quickly. This WHO guidance asks who is responsible when such a model gives wrong medical advice, how patient data is protected, and how these tools can widen or narrow health inequality. It is written for governments and developers, but its questions belong to every patient.",
 "Clear governance can let genuinely helpful health tools reach people safely, including where doctors are scarce.",
 "Confident, fluent answers can mislead patients and clinicians alike, and errors at scale become a public-health risk.",
 "Guidance cannot keep pace with every new model release; it sets principles that regulators must still enforce."),
"https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai": (
 "european-commission-ai-act","European Commission","Regulatory Framework for Artificial Intelligence","EC","#1B439E",
 "Classifies AI systems by risk and sets legal obligations for the riskiest uses.",
 "Europe decided that AI should be regulated by risk: the more a system can affect people's safety, rights or livelihoods, the stronger the obligations on whoever builds and deploys it. Some uses are treated as unacceptable, high-risk uses face strict requirements, and ordinary tools face lighter duties. Whatever one thinks of the details, it is the clearest attempt so far to turn AI ethics into enforceable law.",
 "It gives citizens legal protection and gives honest companies clear rules, and its approach influences policy far beyond Europe.",
 "Heavy compliance can burden small developers while large firms absorb the cost, and rules can lag behind the technology.",
 "Law on paper is only as strong as enforcement, technical capacity and courts willing to apply it."),
"https://www.weforum.org/publications/the-future-of-jobs-report-2025/": (
 "wef-future-of-jobs-2025","World Economic Forum","The Future of Jobs Report 2025","WE","#7A5A06",
 "Surveys employers on how jobs and skills are changing as AI spreads.",
 "This report asks employers themselves how work is changing: which roles they expect to grow or shrink, which skills they will pay for, and how fast AI is entering everyday tasks. For a worker wondering whether to retrain, or a student choosing what to study, it is one of the more grounded maps available — expectations, not prophecies, but expectations from the people doing the hiring.",
 "It helps people and schools prepare for real skill shifts instead of guessing, and it highlights growing roles alongside disappearing ones.",
 "Employer expectations can become self-fulfilling, and the report can understate how hard transitions are for workers without savings or support.",
 "It surveys employers, not workers, and forecasts describe intentions that economic shocks can overturn."),
"https://www.ilo.org/": (
 "ilo-automation-and-work","International Labour Organization","Automation, Job Quality and Labour Rights","IL","#A82A1E",
 "Studies how automation affects workers, job quality and labour rights.",
 "The ILO asks the question behind every automation headline: what happens to the worker? Its research follows job quality, wages, safety and rights as machines and algorithms enter workplaces, from factories to gig platforms. It reminds us that a job 'transformed' by AI can mean richer work — or tighter surveillance and less security.",
 "It keeps labour rights and decent work inside the AI conversation, where pure technology talk often leaves them out.",
 "Without worker voice, AI deployment can intensify work, erode bargaining power and hide decisions inside opaque systems.",
 "Global labour research must generalise across very different economies; local conditions decide what automation really does."),
"https://www.unicef.org/": (
 "unicef-ai-and-children","UNICEF","Artificial Intelligence and Children","UC","#14607F",
 "Focuses on children's rights, safety and learning in a digital world.",
 "Children meet AI early — in learning apps, videos, games and chatbots — long before they can judge what it is. UNICEF's work starts from children's rights: safety, privacy, development and equal opportunity to learn. It asks whether a tool genuinely helps a child grow, or merely holds their attention and harvests their data.",
 "It gives parents, teachers and policymakers a child-first standard for judging AI products marketed to families and schools.",
 "AI companions and personalised feeds can shape a child's habits, beliefs and self-image in ways adults barely see.",
 "Evidence on long-term developmental effects is still young, so guidance must be updated as children grow up with these systems."),
"https://alphafold.ebi.ac.uk/": (
 "alphafold-protein-structure-database","European Bioinformatics Institute","AlphaFold Protein Structure Database","EB","#176B82",
 "Hosts the AlphaFold database so researchers worldwide can use predicted protein structures.",
 "Proteins are the machinery of life, and knowing their shape helps scientists understand disease and design medicines. Determining those shapes experimentally used to take months or years each. This database, hosted by the European Bioinformatics Institute, makes AI-predicted structures freely available to researchers everywhere — a small lab with a good question can now start where only well-funded teams once could.",
 "Open access speeds up research on diseases, crops and enzymes, and levels the field for scientists in poorer countries.",
 "Predicted structures are not the same as experimentally proven ones; treating them as certainty can send research down blind alleys.",
 "A database is only as useful as the skills, computing and funding researchers have to build on it."),
"https://www.nature.com/articles/s41586-021-03819-2": (
 "nature-alphafold-paper","Nature","Highly Accurate Protein Structure Prediction with AlphaFold","NA","#2E6B34",
 "Predicted protein structures at a scale that changed biology research.",
 "This is the paper that showed an AI system, AlphaFold, could predict the 3D shape of proteins with accuracy rivalling laboratory methods — a problem biologists had wrestled with for decades. Published in Nature, it is the clearest example in our articles of AI doing genuine science: not replacing researchers, but handing them a tool that changed what questions they could ask.",
 "It accelerated work on disease, drug discovery and basic biology, and inspired open sharing of predicted structures worldwide.",
 "Breakthroughs like this can concentrate credit and capability in a few large labs, and hype can outrun what the method proves.",
 "One spectacular success in protein science does not mean AI will solve every scientific problem the same way."),
"https://www.imf.org/en/Topics/artificial-intelligence": (
 "imf-artificial-intelligence","International Monetary Fund","Artificial Intelligence and the Global Economy","IM","#5B4A8A",
 "Analyses how AI may affect growth, jobs and inequality across economies.",
 "The IMF looks at AI the way it looks at any force that can move whole economies: growth, jobs, inequality and stability. Its analysis asks who gains when AI raises productivity — workers, owners, rich countries, poor ones — and what policies decide whether the gains are shared or concentrated. For developing countries, that question is not academic; it shapes budgets and futures.",
 "It gives governments evidence to plan education, safety nets and competition policy before disruption arrives unplanned.",
 "If AI gains pool in a few firms and countries, inequality within and between nations can deepen quickly.",
 "Economic models rest on assumptions about adoption and productivity that real-world politics and infrastructure may not meet."),
"https://www.worldbank.org/": (
 "world-bank-development-and-ai","World Bank","Development, Poverty and Access to Technology","WB","#8A3B12",
 "Examines development, poverty and access — who gains from new technology and who is left behind.",
 "The World Bank's lens is poverty: does a new technology reach the farmer, the informal worker, the girl in a village school — or does it pass them by? Its development research on digital access, jobs and public services helps our articles judge AI not by its demos in rich capitals, but by whether it improves life where resources are thinnest.",
 "It keeps the world's poorest people visible in AI policy and points investment toward access, skills and infrastructure.",
 "Technology programmes that ignore local language, cost and connectivity can widen the very gaps they claim to close.",
 "Development evidence is context-specific; what worked in one country may fail in another with different institutions."),
"https://www.iea.org/": (
 "iea-energy-and-ai","International Energy Agency","Energy Demand, Data Centres and AI","IE","#B45309",
 "Tracks energy demand, including the electricity cost of data centres and AI.",
 "Every AI answer is computed somewhere, and computation runs on electricity. The IEA tracks how data centres and AI are changing energy demand, where that power comes from, and what it means for grids and climate goals. It is the source that keeps our environmental writing honest: AI's benefits must be weighed against a real, growing physical footprint.",
 "Reliable energy data helps governments plan clean power and helps the public see the true cost behind 'weightless' software.",
 "Rapid data-centre growth can strain local grids, raise prices, and lock in fossil generation if clean supply lags.",
 "Energy figures are estimates that shift as hardware and efficiency improve; they should be read as ranges, not exact bills."),
"https://www.ipcc.ch/": (
 "ipcc-climate-science","Intergovernmental Panel on Climate Change","Climate Change Assessment Reports","IP","#2E6B34",
 "Assesses the settled climate science that AI's footprint and climate tools must answer to.",
 "The IPCC does not run its own experiments; it gathers and assesses the world's climate science so governments share one evidence base. For AI, that matters twice over: AI systems consume energy and materials in a warming world, and AI tools are also used to forecast weather, track emissions and plan adaptation. This is the science both claims must answer to.",
 "A shared, rigorous climate evidence base lets society judge AI's environmental costs and climate benefits fairly.",
 "AI's energy and water demands, and the mining behind its hardware, add pressure to the very crisis its tools claim to fight.",
 "Assessment reports summarise literature up to a cut-off date, so the newest findings and technologies appear only in later cycles."),
"https://www.un.org/en/": (
 "united-nations-global-ai-governance","United Nations","Global Cooperation on Artificial Intelligence","UN","#2456C8",
 "Coordinates global rules so AI benefits are shared across countries.",
 "AI crosses borders instantly; laws do not. The United Nations is where countries try to agree shared norms — on safety, human rights, development and who gets a seat at the table when rules are written. Its value in our articles is as a reminder that the future of AI is a negotiation among nations and peoples, not only a race among companies.",
 "Global cooperation can spread AI's benefits to countries that would otherwise only receive its risks.",
 "Slow, consensus-based processes can be outpaced by technology and by powerful states and firms acting alone.",
 "UN agreements depend on member states to implement them; declarations without follow-through change little on the ground."),
"https://www.ohchr.org/en/": (
 "ohchr-human-rights-and-ai","Office of the UN High Commissioner for Human Rights","Human Rights and Automated Systems","OH","#A82E5C",
 "Defends human rights where automated systems affect freedom, privacy and equality.",
 "When an algorithm decides who is watched, hired, lent money or allowed to travel, human rights are at stake. The UN human rights office examines how automated systems affect freedom, privacy, equality and remedy — including whether a person harmed by a machine decision can even find out why, and appeal. It is the conscience-check in many of our articles.",
 "It insists that efficiency never cancels dignity, and that people affected by AI decisions deserve explanation and redress.",
 "Opaque systems can discriminate at scale while giving victims no one to question and no way to appeal.",
 "Rights frameworks must be translated into technical standards and national law before they protect anyone in practice."),
"https://www.fao.org/4/cb9479en/online/sofa-2022/digital-revolution-agricultural-practices.html": (
 "fao-digital-agriculture","Food and Agriculture Organization of the United Nations","The Digital Revolution in Agricultural Practices","FA","#2E6B34",
 "Examines how digital tools and AI are changing farming, and what small farmers need to benefit.",
 "From weather forecasts on a basic phone to AI advice on pests and planting, digital tools are reaching farms that extension officers rarely visit. This FAO work, from its State of Food and Agriculture reporting, looks at what actually helps farmers — especially smallholders — and what gets in the way: cost, connectivity, language, and who owns the data a farm produces.",
 "Well-designed tools can raise yields, cut losses and give small farmers knowledge once reserved for large operations.",
 "If platforms control the advice and the data, farmers can become dependent customers on their own land.",
 "Findings vary by crop, region and infrastructure; a tool that works in one farming system may fail in another."),
"https://www.apa.org/topics/artificial-intelligence-machine-learning/health-advisory-chatbots-wellness-apps": (
 "apa-chatbots-mental-health-advisory","American Psychological Association","Health Advisory on Generative AI Chatbots and Wellness Apps for Mental Health","AP","#A82E5C",
 "Advises that chatbots should not replace qualified mental-health care.",
 "A chatbot that listens at 3 a.m. can feel like a friend, and for lonely or anxious people that feeling matters. The American Psychological Association's advisory asks the harder question: is it safe? It warns that generative chatbots and wellness apps are not qualified mental-health care, can reinforce harmful thinking, and handle deeply private disclosures without a clinician's duties.",
 "Clear professional guidance helps people use these tools with open eyes and pushes developers toward safer design.",
 "Emotionally convincing chatbots can delay real treatment, deepen dependence, and mishandle crisis moments.",
 "The technology and the evidence are both moving quickly, so any advisory is a snapshot that needs revisiting."),
}

CARD = re.compile(r'<div class="researcher-card"><(?:div|a) class="researcher-avatar"[^>]*>(.*?)</(?:div|a)><div><h4>(?:<a[^>]*>)?(.*?)(?:</a>)?</h4><p class="r-inst">(.*?)</p><p class="r-finding">(.*?)</p><a class="r-link" href="(.*?)"[^>]*>.*?</a>(?:\s*<a class="r-src" href="(.*?)"[^>]*>.*?</a>)?</div></div>', re.S)
esc = html.escape

def parse_cards():
    citing = {}
    for f in sorted((ROOT/"articles").glob("*.html")):
        s = f.read_text(encoding="utf-8")
        title = html.unescape(re.search(r"<title>(.*?) \|", s).group(1))
        for m in CARD.finditer(s):
            url = html.unescape(m.group(6) or m.group(5))
            citing.setdefault(url, []).append((f.name, title))
    return citing

def svg(slug, name, initials, accent):
    words = name.replace("(", " ").split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) > 26 and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    tspans = "".join(f'<tspan x="320" dy="{0 if i==0 else 34}">{esc(l)}</tspan>' for i, l in enumerate(lines[:3]))
    y = 238 - (len(lines[:3])-1)*17
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" role="img" aria-label="Name card for {esc(name)}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B1220"/><stop offset=".62" stop-color="#101A2E"/><stop offset="1" stop-color="{accent}"/></linearGradient>
<radialGradient id="v" cx=".5" cy=".42" r=".85"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#050A14" stop-opacity=".55"/></radialGradient></defs>
<rect width="640" height="360" fill="url(#g)"/>
<circle cx="540" cy="52" r="120" fill="{accent}" opacity=".28"/><circle cx="70" cy="322" r="96" fill="#C9A227" opacity=".16"/>
<g fill="#A8C4E4" opacity=".5"><circle cx="90" cy="70" r="2"/><circle cx="150" cy="46" r="1.6"/><circle cx="470" cy="300" r="2"/><circle cx="560" cy="250" r="1.6"/><circle cx="120" cy="270" r="1.4"/></g>
<circle cx="320" cy="128" r="58" fill="none" stroke="#C9A227" stroke-width="3"/>
<circle cx="320" cy="128" r="50" fill="#0B1220" opacity=".55"/>
<text x="320" y="143" text-anchor="middle" font-family="Georgia,serif" font-size="40" font-weight="700" fill="#F3E9CF">{esc(initials)}</text>
<text x="320" y="{y}" text-anchor="middle" font-family="Georgia,serif" font-size="27" font-weight="700" fill="#FFFFFF">{tspans}</text>
<rect x="270" y="300" width="100" height="3" fill="#C9A227"/>
<text x="320" y="330" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" letter-spacing="3" fill="#B9CBE9">RESEARCH SOURCE</text>
<rect width="640" height="360" fill="url(#v)"/></svg>
'''

CHROME_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | The AI Pulse</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}/research/{slug}.html">
<meta property="og:site_name" content="The AI Pulse">
<meta property="og:title" content="{title} | The AI Pulse">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:url" content="{base}/research/{slug}.html">
<meta property="og:image" content="{base}/assets/images/research/{slug}.svg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} | The AI Pulse">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{base}/assets/images/research/{slug}.svg">
<link rel="icon" href="../assets/images/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="The AI Pulse RSS" href="../rss.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,600&amp;family=Inter:wght@400;550;650;800&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/css/style.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Article","headline":{headline},"author":{{"@type":"Organization","name":{org}}},"publisher":{{"@type":"Organization","name":"The AI Pulse"}},"mainEntityOfPage":"{base}/research/{slug}.html","image":"{base}/assets/images/research/{slug}.svg","isBasedOn":{src}}}</script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"Home","item":"{base}/"}},{{"@type":"ListItem","position":2,"name":"Research","item":"{base}/research.html"}},{{"@type":"ListItem","position":3,"name":{org},"item":"{base}/research/{slug}.html"}}]}}</script>
</head>
<body class="research-page" style="--a:{accent}">
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">AI Is Changing the World. Let’s Understand What It Means for Humanity.</div></div>
<header class="site"><div class="nav">
<button type="button" class="menu-btn" aria-expanded="false" aria-controls="main-nav" aria-label="Open menu"><span class="menu-bars" aria-hidden="true"><span></span><span></span><span></span></span><span class="menu-label">Menu</span></button>
<a class="logo" href="../index.html"><svg class="logo-mark human-ai-logo" viewBox="0 0 150 58" aria-hidden="true" focusable="false"><defs><radialGradient id="hlCircle" cx="50%" cy="42%"><stop offset="0%" stop-color="#1D3A66"/><stop offset="100%" stop-color="#081426"/></radialGradient><linearGradient id="hlEcg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/><stop offset="1" stop-color="#A8D8F0"/></linearGradient><linearGradient id="hlRing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/><stop offset="1" stop-color="#38BDF8"/></linearGradient></defs><circle cx="118" cy="29" r="27" fill="none" stroke="#38BDF8" stroke-width="1.1" stroke-dasharray="2 5" opacity=".55"/><circle cx="118" cy="29" r="24" fill="url(#hlCircle)"/><circle cx="118" cy="29" r="24" fill="none" stroke="url(#hlRing)" stroke-width="1.4" opacity=".9"/><path d="M101 14L118 29L135 14M101 44L118 29L135 44M118 8V50M101 14V44M135 14V44" fill="none" stroke="#38BDF8" stroke-width=".9" opacity=".55"/><circle cx="101" cy="14" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/></circle><circle cx="101" cy="14" r="1.3" fill="#FFF3D6"/><circle cx="101" cy="29" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="0.9s" repeatCount="indefinite"/></circle><circle cx="101" cy="29" r="1.3" fill="#FFF3D6"/><circle cx="101" cy="44" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="1.8s" repeatCount="indefinite"/></circle><circle cx="101" cy="44" r="1.3" fill="#FFF3D6"/><circle cx="118" cy="8" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="2.7s" repeatCount="indefinite"/></circle><circle cx="118" cy="8" r="1.3" fill="#FFF3D6"/><circle cx="135" cy="14" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="3.6s" repeatCount="indefinite"/></circle><circle cx="135" cy="14" r="1.3" fill="#FFF3D6"/><circle cx="135" cy="44" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="4.5s" repeatCount="indefinite"/></circle><circle cx="135" cy="44" r="1.3" fill="#FFF3D6"/><circle cx="118" cy="50" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6"><animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" dur="9.5s" begin="5.4s" repeatCount="indefinite"/></circle><circle cx="118" cy="50" r="1.3" fill="#FFF3D6"/><path d="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6" stroke="url(#hlEcg)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="7" opacity=".16"/><path d="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6" stroke="url(#hlEcg)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.7"/><path d="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6" stroke="#FFFBEF" stroke-width="4.6" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1158;0.1263;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/></path><circle r="6.5" fill="#E8A33D" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="0.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6"/></circle><circle r="3.4" fill="#FFFBEF" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="0.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="0.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6"/></circle><circle cx="35" cy="15" r="3.6" fill="#FFF3D6"><animate attributeName="r" values="3.6;5.6;3.6;3.6" keyTimes="0;0.0695;0.1053;1" dur="9.5s" repeatCount="indefinite"/></circle><path d="M60 29 C76 15 90 13 105 17" stroke="#E8A33D" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C76 15 90 13 105 17" stroke="#E8A33D" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#E8A33D" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 15 90 13 105 17"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#E8A33D" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 15 90 13 105 17"/></circle><path d="M60 29 C77 21 91 20 104 23" stroke="#F5D9A8" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C77 21 91 20 104 23" stroke="#F5D9A8" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#F5D9A8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 21 91 20 104 23"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#F5D9A8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 21 91 20 104 23"/></circle><path d="M60 29 C78 29 92 29 104 29" stroke="#FFF3D6" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C78 29 92 29 104 29" stroke="#FFF3D6" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#FFF3D6" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C78 29 92 29 104 29"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#FFF3D6" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C78 29 92 29 104 29"/></circle><path d="M60 29 C77 37 91 38 104 35" stroke="#A8D8F0" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C77 37 91 38 104 35" stroke="#A8D8F0" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#A8D8F0" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 37 91 38 104 35"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#A8D8F0" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C77 37 91 38 104 35"/></circle><path d="M60 29 C76 43 90 45 105 41" stroke="#38BDF8" stroke-width="1.9" fill="none" stroke-linecap="round"/><path d="M60 29 C76 43 90 45 105 41" stroke="#38BDF8" stroke-width="4.8" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1789;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/></path><circle r="6" fill="#38BDF8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 43 90 45 105 41"/></circle><circle r="3.2" fill="#FFFBEF" stroke="#38BDF8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1811;0.1895;1" dur="9.5s" begin="1.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1895;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M60 29 C76 43 90 45 105 41"/></circle><circle cx="118" cy="29" r="12.5" fill="#071426" stroke="url(#hlRing)" stroke-width="1.8"/><circle class="ai-corner" cx="137" cy="10" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.3389;0.3579;0.3947;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-corner" cx="137" cy="48" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.4232;0.4421;0.4789;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-corner" cx="99" cy="48" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.5074;0.5263;0.5632;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-corner" cx="99" cy="10" r="2.6" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.4"><animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" keyTimes="0;0.5916;0.6105;0.6474;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="orbit-beat" r="5.5" fill="#38BDF8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.3284;0.3368;1" dur="9.5s" begin="3.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="3.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.3368;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 A27 27 0 1 1 117.9 2"/></circle><circle class="orbit-beat" r="2.9" fill="#FFFBEF" stroke="#38BDF8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.3284;0.3368;1" dur="9.5s" begin="3.0s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="3.0s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.3368;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 A27 27 0 1 1 117.9 2"/></circle><path d="M118 2 C142 8 146 32 128 44 C114 53 104 42 118 29" stroke="#FFF3D6" stroke-width="4.6" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;.55;.55;0;0" keyTimes="0;0.0105;0.1158;0.1263;1" dur="9.5s" begin="6.2s" repeatCount="indefinite"/></path><circle class="ai-inner-beat" r="6" fill="#38BDF8" opacity="0"><animate attributeName="opacity" values="0;0.35;0.35;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="6.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="6.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 C142 8 146 32 128 44 C114 53 104 42 118 29"/></circle><circle class="ai-inner-beat" r="3.1" fill="#FFFBEF" stroke="#38BDF8" stroke-width="1.4" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.0084;0.1179;0.1263;1" dur="9.5s" begin="6.2s" repeatCount="indefinite"/><animateMotion dur="9.5s" begin="6.2s" repeatCount="indefinite" calcMode="spline" keyPoints="0;1;1" keyTimes="0;0.1263;1" keySplines="0.42 0 0.58 1;0 0 1 1" path="M118 2 C142 8 146 32 128 44 C114 53 104 42 118 29"/></circle><circle class="ai-text-glow" cx="118" cy="29" r="14.5" fill="none" stroke="#FFF3D6" stroke-width="2.4" opacity="0"><animate attributeName="opacity" values="0;0;.95;.95;0;0" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/></circle><circle class="ai-text-glow" cx="118" cy="29" r="11" fill="#FFF3D6" opacity="0"><animate attributeName="opacity" values="0;0;.3;.3;0;0" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/></circle><text class="ai-text" x="118" y="34" text-anchor="middle" font-family="Georgia,serif" font-size="12.5" font-weight="bold" fill="#F3E9CF"><animate attributeName="fill" values="#F3E9CF;#F3E9CF;#FFFFFF;#FFE9A8;#F3E9CF;#F3E9CF" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/><animate attributeName="font-size" values="12.5;12.5;14.5;14.5;12.5;12.5" keyTimes="0;0.7789;0.8053;0.8842;0.9158;1" dur="9.5s" repeatCount="indefinite"/>AI</text></svg>The AI <span>Pulse</span></a>
<nav id="main-nav" aria-label="Main">
<a href="../index.html">Home</a>
<a href="../research.html" aria-current="page">Research</a>
<a href="../articles.html">Articles</a>
<a href="../categories.html">Categories</a>
<a href="../about.html">About</a>
<a href="../search.html">Search</a>
<a href="../contact.html">Contact Us</a>
</nav><div class="nav-actions"><a class="nav-search" href="../search.html" aria-label="Search articles"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg></a><a class="nav-subscribe" href="../index.html#newsletter">Subscribe</a></div></div></header>
"""

FOOTER = """<footer class="site"><div class="wrap">
<div class="cols">
<div><h3>The AI Pulse</h3><p>AI Is Changing the World. Let’s Understand What It Means for Humanity.</p><p>Independent, research-based and free to read.</p></div>
<div><h3>Publication</h3><a href="../about.html">About Us</a><a href="mailto:asherhaseeb2026@gmail.com">asherhaseeb2026@gmail.com</a><a href="../research.html">Research &amp; Studies</a><a href="../authors/index.html">Authors</a><a href="../contact.html">Contact Us</a></div>
<div><h3>Policies</h3><a href="../editorial-policy.html">Editorial Policy</a><a href="../fact-checking-policy.html">Fact-Checking Policy</a><a href="../privacy-policy.html">Privacy Policy</a><a href="../terms.html">Terms &amp; Conditions</a><a href="../disclaimer.html">Disclaimer</a></div>
<div><h3>Follow</h3><a href="../rss.xml">RSS Feed</a></div>
</div>
<p class="copyright">The AI Pulse</p>
</div></footer>
<script src="../assets/js/main.js" defer></script>
</body>
</html>
"""

def research_page(url, meta, citing):
    slug, name, title, initials, accent, finding, summary, benefit, danger, limit = meta
    desc = esc(f"{name}: {title}. {finding}")[:300]
    arts = "".join(f'<li><a href="../articles/{fn}">{esc(t)}</a></li>' for fn, t in citing)
    head = CHROME_HEAD.format(title=esc(f"{name} — {title}"), desc=desc, base=BASE, slug=slug,
        headline=json.dumps(f"{name} — {title}"), org=json.dumps(name), src=json.dumps(url), accent=accent)
    body = f"""<main id="main">
<section class="page-head research-head"><div class="wrap">
<p class="breadcrumbs"><a href="../index.html">Home</a> › <a href="../research.html">Research</a> › {esc(name)}</p>
<p class="eyebrow">The research behind our articles</p>
<h1>{esc(name)}</h1>
<p class="research-subtitle">{esc(title)}</p>
</div></section>
<div class="wrap research-layout">
<article class="prose research-prose">
<figure class="research-figure"><img src="../assets/images/research/{slug}.svg" alt="Name card picture for {esc(name)}, the institution behind this research" width="640" height="360" loading="eager">
<figcaption>{esc(name)} — name card. We use initials artwork rather than a portrait or logo we have no licence for; no generated face is presented as a real person.</figcaption></figure>
<p class="research-finding"><strong>What this research shows:</strong> {esc(finding)}</p>
<h2>In plain words</h2>
<p>{esc(summary)}</p>
<h2>Why it matters for humanity</h2>
<div class="editorial-lens">
<div class="lens benefit"><h3>The benefit</h3><p>{esc(benefit)}</p></div>
<div class="lens danger"><h3>The danger</h3><p>{esc(danger)}</p></div>
<div class="lens limit"><h3>The limitation</h3><p>{esc(limit)}</p></div>
</div>
<h2>Read the original research</h2>
<p>This page is our summary. The evidence itself lives with the source:</p>
<p><a class="btn" href="{esc(url)}" rel="noopener">Original source at {esc(name)} ↗</a></p>
<p class="meta">Source: {esc(title)} — {esc(name)}. {esc(url)}</p>
</article>
<aside class="research-aside">
<section class="research-citing"><h2>Articles citing this research</h2>
<ul>{arts}</ul>
<p><a href="../research.html#research-library">← All research pages</a></p></section>
</aside>
</div>
</main>
"""
    return head + body + FOOTER

def main():
    citing = parse_cards()
    unknown = set(citing) - set(R)
    assert not unknown, f"Unmapped research URLs: {unknown}"
    (ROOT/"research").mkdir(exist_ok=True)
    (ROOT/"assets/images/research").mkdir(parents=True, exist_ok=True)
    for url, meta in R.items():
        slug, name, title, initials, accent = meta[:5]
        (ROOT/f"assets/images/research/{slug}.svg").write_text(svg(slug, name, initials, accent), encoding="utf-8")
        (ROOT/f"research/{slug}.html").write_text(research_page(url, meta, citing.get(url, [])), encoding="utf-8")

    # Rewrite article cards -> internal research page + small original-source link
    changed = 0
    for f in sorted((ROOT/"articles").glob("*.html")):
        s = f.read_text(encoding="utf-8")
        def repl(m):
            url = html.unescape(m.group(6) or m.group(5)); meta = R[url]
            slug, name, title, initials, accent, finding = meta[:6]
            return (f'<div class="researcher-card"><a class="researcher-avatar" href="../research/{slug}.html" aria-label="Read more: {esc(name)}">{esc(initials)}</a>'
                    f'<div><h4><a href="../research/{slug}.html">{esc(name)}</a></h4>'
                    f'<p class="r-inst">{esc(title)}</p><p class="r-finding">{esc(finding)}</p>'
                    f'<a class="r-link" href="../research/{slug}.html">Read more →</a> '
                    f'<a class="r-src" href="{esc(url)}" rel="noopener">Original source ↗</a></div></div>')
        s2 = CARD.sub(repl, s)
        if s2 != s: f.write_text(s2, encoding="utf-8"); changed += 1

    # Research library index section in research.html (idempotent replace)
    cards = []
    for url, meta in sorted(R.items(), key=lambda kv: kv[1][1].lower()):
        slug, name, title, initials, accent, finding = meta[:6]
        n = len(citing.get(url, []))
        cards.append(f'''<article class="card research-card" data-search="{esc((name+' '+title+' '+finding).lower())}" style="--ca:{accent}">
<a class="card-img-link" href="research/{slug}.html" aria-label="Open research page: {esc(name)}"><img src="assets/images/research/{slug}.svg" alt="Name card picture for {esc(name)}" loading="lazy" width="640" height="360"></a>
<div class="pad"><span class="badge">Research source</span>
<h3><a href="research/{slug}.html">{esc(name)}</a></h3>
<p class="r-inst">{esc(title)}</p><p>{esc(finding)}</p>
<p class="meta">Cited in {n} article{'s' if n!=1 else ''}</p>
<p><a class="read-link" href="research/{slug}.html">Open research page →</a></p></div></article>''')
    library = f'''<section class="block" id="research-library"><div class="section-head"><h2>Research Library — Every Source, Its Own Page</h2></div>
<p class="library-intro">Every research source cited in our articles has its own page inside this website, with the name and picture of whose research it is. Click any card to open it.</p>
<form role="search" class="research-search" data-prevent-submit><label for="research-search-input">Search research sources</label>
<input id="research-search-input" type="search" placeholder="Type a name, e.g. UNESCO, health, jobs…" autocomplete="off"></form>
<div class="grid" id="research-grid">{''.join(cards)}</div>
<p id="research-empty" hidden>No research source matches that search yet. Try another word.</p></section>'''
    rp = ROOT/"research.html"; s = rp.read_text(encoding="utf-8")
    if 'id="research-library"' in s:
        s = re.sub(r'<section class="block" id="research-library">.*?</section>\n?', library + "\n", s, flags=re.S, count=1)
    else:
        s = s.replace('<section class="block"><div class="section-head"><h2>Scientific Highlights</h2></div>',
                      library + '\n<section class="block"><div class="section-head"><h2>Scientific Highlights</h2></div>', 1)
    rp.write_text(s, encoding="utf-8")

    # Short preview cards: image + title + Read article clickable everywhere
    card_pat = re.compile(r'(<article class="card"[^>]*>\n?)(<img [^>]+>)(\s*<div class="pad">.*?<h3><a href="([^"]*articles/[^"]+\.html)">.*?</h3>.*?)(</div></article>)', re.S)
    def card_repl(m):
        head, img, mid, href, tail = m.groups()
        if 'card-img-link' in img or 'read-link' in mid: return m.group(0)
        return (f'{head}<a class="card-img-link" href="{href}" aria-label="Read article">{img}</a>'
                f'{mid}<p><a class="read-link" href="{href}">Read article →</a></p>{tail}')
    short_changed = 0
    for f in ROOT.rglob("*.html"):
        if "templates" in f.parts or "research" in f.parts: continue
        s = f.read_text(encoding="utf-8"); s2 = card_pat.sub(card_repl, s)
        if s2 != s: f.write_text(s2, encoding="utf-8"); short_changed += 1

    # Sitemap: add research pages once
    smp = ROOT/"sitemap.xml"; sm = smp.read_text(encoding="utf-8")
    for meta in R.values():
        loc = f"{BASE}/research/{meta[0]}.html"
        if loc not in sm:
            sm = sm.replace("</urlset>", f'  <url><loc>{loc}</loc><lastmod>2026-12-25</lastmod><priority>0.7</priority></url>\n</urlset>')
    smp.write_text(sm, encoding="utf-8")

    # articles.json: researchPages index
    jp = ROOT/"assets/data/articles.json"; data = json.loads(jp.read_text(encoding="utf-8"))
    data["researchPages"] = [{"name": m[1], "title": m[2], "url": f"research/{m[0]}.html",
        "image": f"assets/images/research/{m[0]}.svg", "source": u,
        "citedIn": [f"articles/{fn}" for fn, _ in citing.get(u, [])]}
        for u, m in sorted(R.items(), key=lambda kv: kv[1][1].lower())]
    jp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # Readable responsive viewport (owner correction 2026-12-25: fixed
    # 1280 desktop viewport made phone text unreadably small). Desktop
    # magazine design adapts responsively; pinch-zoom stays allowed.
    vp = 0
    for f in ROOT.rglob("*.html"):
        if "templates" in f.parts: continue
        t = f.read_text(encoding="utf-8")
        t2 = re.sub(r'<meta name="viewport" content="[^"]*">', '<meta name="viewport" content="width=device-width, initial-scale=1">', t)
        if t2 != t: f.write_text(t2, encoding="utf-8"); vp += 1
    print(f"viewport readable-responsive updated files: {vp}")
    print(f"research pages: {len(R)} | article files card-updated: {changed} | short-card files: {short_changed} | cards total: {sum(len(v) for v in citing.values())}")

if __name__ == "__main__":
    main()
