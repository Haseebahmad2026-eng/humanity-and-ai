#!/usr/bin/env python3
"""Short separate references: short researcher name + short finding + Read more -> research page.
Writer byline shortened to 'The AI Pulse Research Desk'. Idempotent."""
import re, glob, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHORT={
 "Stanford Institute for Human-Centered AI":"Stanford HAI",
 "World Health Organization":"WHO",
 "National Institute of Standards and Technology (NIST)":"NIST",
 "Intergovernmental Panel on Climate Change":"IPCC",
 "International Energy Agency":"IEA",
 "World Economic Forum":"WEF",
 "International Labour Organization":"ILO",
 "International Monetary Fund":"IMF",
 "Office of the UN High Commissioner for Human Rights":"UN Human Rights",
 "European Bioinformatics Institute":"EMBL-EBI",
 "Food and Agriculture Organization of the United Nations":"FAO",
 "American Psychological Association":"APA",
 "U.S. Department of Justice":"U.S. DOJ",
 "NVIDIA Corporation (SEC Filing)":"NVIDIA (SEC filing)",
 "U.S. Senate Banking Committee":"Senate Banking Committee",
 "United Nations":"United Nations",
}
def card(m):
    block=m.group(0)
    name_m=re.search(r'<h4><a href="([^"]+)">(.*?)</a></h4>',block,re.S)
    if not name_m: return block
    href,full=name_m.group(1),name_m.group(2).strip()
    short=SHORT.get(full,full)
    # short name in heading + aria, full name kept as title tooltip
    block=block.replace(f'>{full}</a></h4>',f' title="{full}">{short}</a></h4>')
    block=re.sub(r'aria-label="View research page: [^"]*"',f'aria-label="Read more: {short} research"',block)
    block=block.replace('View research page →','Read more →')
    if 'r-writer' not in block:
        block=block.replace('<p class="r-finding">',f'<p class="r-writer">Writer: The AI Pulse Research Desk · Researcher: {short}</p><p class="r-finding">',1)
    return block

changed=[]
for path in sorted(glob.glob(os.path.join(ROOT,'articles','*.html'))):
    s=open(path).read(); orig=s
    s=s.replace('The AI Pulse Editorial Team','The AI Pulse Research Desk')
    # transform each reference card
    s=re.sub(r'<div class="researcher-card">.*?</div></div>',card,s,flags=re.S)
    # separate short references section heading
    s=s.replace('<section class="researchers" aria-label="Research behind this article"><h3>The research behind this article</h3>',
      '<section class="researchers references-short" aria-label="References"><h2 id="references">References</h2><p class="ref-intro">Short references — tap <strong>Read more</strong> to open the full research page inside The AI Pulse.</p>')
    s=s.replace('<section class="researchers" aria-label="Sources behind this article"><h3>The sources behind this article</h3>',
      '<section class="researchers references-short" aria-label="References"><h2 id="references">References</h2><p class="ref-intro">Short references — tap <strong>Read more</strong> to open the full research page inside The AI Pulse.</p>')
    # remove duplicated long reference/source lists after the cards
    s=re.sub(r'</section>\s*<h2 id="references">References</h2>\s*<ul>.*?</ul>\s*<h2 id="source-list">Source List</h2><ol class="refs">.*?</ol>','</section>',s,flags=re.S)
    if s!=orig:
        open(path,'w').write(s); changed.append(os.path.basename(path))
# short writer name everywhere user-visible (listings, author page, data, templates, generators)
for pat in ['*.html','categories/*.html','authors/*.html','research/*.html','assets/data/articles.json','templates/*.html','tools/generate.py','tools/research_pages.py','tools/design_upgrade.py']:
    for path in glob.glob(os.path.join(ROOT,pat)):
        s=open(path).read()
        if 'The AI Pulse Editorial Team' in s:
            open(path,'w').write(s.replace('The AI Pulse Editorial Team','The AI Pulse Research Desk')); changed.append(os.path.relpath(path,ROOT))
# generators: future cards use Read more
p=os.path.join(ROOT,'tools/research_pages.py'); s=open(p).read()
s2=s.replace('View research page →','Read more →').replace('aria-label="View research page:','aria-label="Read more:')
if s2!=s: open(p,'w').write(s2); changed.append('tools/research_pages.py (Read more)')
print('changed',len(changed)); print('\n'.join(changed))
