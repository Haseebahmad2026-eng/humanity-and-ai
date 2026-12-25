#!/usr/bin/env python3
"""HUMAN heartbeat -> 4 strings -> AI circle hero sign (2026-12-25).

Recreates Asher's chosen screenshot design as a crisp animated SVG:
gold/white ECG on the left labelled HUMAN, four strings (gold, beige,
light blue, blue) flowing into a large dashed-ring circle with network
nodes and an AI centre, INTELLIGENCE below. Live dots travel the ECG
and each string (SMIL animateMotion, works in Android/in-app browsers
without depending on cached CSS). Idempotent. Run after regeneration.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261225-humanai1"

ECG = "M18 208h42q10-16 20 0h22l9 12 17-82 19 118 12-48q12-22 24 0h24"
STRINGS = [
    ("M207 192 C285 150 365 150 448 186", "#E8A33D", "0s"),
    ("M207 204 C290 182 370 182 446 202", "#FFF3D6", "0.35s"),
    ("M207 216 C290 232 370 232 446 218", "#A8D8F0", "0.7s"),
    ("M207 228 C285 268 365 266 448 234", "#38BDF8", "1.05s"),
]

def _strings():
    out = []
    for d, c, begin in STRINGS:
        out.append(f'<path d="{d}" stroke="{c}" stroke-width="4" fill="none" stroke-linecap="round"/>')
        out.append(f'<circle r="6" fill="#FFFBEF" stroke="{c}" stroke-width="2">'
                   f'<animateMotion dur="2.4s" begin="{begin}" repeatCount="indefinite" path="{d}"/></circle>')
    return "".join(out)

# network nodes inside the big circle (centre 478,208 r=148)
NODES = [(392, 118), (392, 208), (392, 298), (478, 96), (564, 118),
         (564, 298), (478, 320)]
LINKS = ("M392 118L478 208L564 118M392 298L478 208L564 298"
         "M478 96V320M392 118V298M564 118V298M392 208H564")

def _nodes():
    out = []
    for i, (x, y) in enumerate(NODES):
        begin = f"{i * 0.3:.1f}s"
        out.append(
            f'<circle cx="{x}" cy="{y}" r="13" fill="#38BDF8" opacity=".16"/>'
            f'<circle cx="{x}" cy="{y}" r="7" fill="#0B1B33" stroke="#7DD3FC" stroke-width="3">'
            f'<animate attributeName="r" values="7;9.5;7" dur="2.4s" begin="{begin}" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="2.6" fill="#FFF3D6"/>')
    return "".join(out)

SIGN = (
    '<div class="orb pulse-hero human-ai-sign">'
    '<svg viewBox="-6 0 652 420" role="img" '
    'aria-label="A human heartbeat pulse flowing through four strings into an AI intelligence circle">'
    '<defs>'
    '<radialGradient id="haCircle" cx="50%" cy="42%">'
    '<stop offset="0%" stop-color="#1D3A66"/><stop offset="62%" stop-color="#10233F"/>'
    '<stop offset="100%" stop-color="#081426"/></radialGradient>'
    '<linearGradient id="haEcg" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/>'
    '<stop offset="1" stop-color="#A8D8F0"/></linearGradient>'
    '<linearGradient id="haRing" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/>'
    '<stop offset="1" stop-color="#38BDF8"/></linearGradient>'
    '</defs>'
    # big AI circle + dashed outer ring
    '<circle cx="478" cy="208" r="166" fill="none" stroke="#38BDF8" stroke-width="2" '
    'stroke-dasharray="3 11" opacity=".5"/>'
    '<circle cx="478" cy="208" r="148" fill="url(#haCircle)"/>'
    '<circle cx="478" cy="208" r="148" fill="none" stroke="url(#haRing)" stroke-width="2.4" opacity=".85"/>'
    # dashed circuit traces feeding the circle (left side, as screenshot)
    '<path d="M330 118h62M330 298h62M330 118v180" fill="none" stroke="#7DD3FC" '
    'stroke-width="2.4" stroke-dasharray="6 7" opacity=".65"/>'
    # network links + nodes
    f'<path d="{LINKS}" fill="none" stroke="#38BDF8" stroke-width="1.8" opacity=".55"/>'
    + _nodes() +
    # HUMAN heartbeat ECG (glow layers + live dot)
    f'<path d="{ECG}" stroke="url(#haEcg)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="15" opacity=".14"/>'
    f'<path d="{ECG}" stroke="url(#haEcg)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="9" opacity=".24"/>'
    f'<path d="{ECG}" stroke="url(#haEcg)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="5"/>'
    f'<circle r="7" fill="#FFFBEF"><animateMotion dur="2.4s" repeatCount="indefinite" path="{ECG}"/></circle>'
    '<circle cx="128" cy="138" r="8" fill="#FFF3D6">'
    '<animate attributeName="r" values="8;12;8" dur="1.2s" repeatCount="indefinite"/>'
    '<animate attributeName="opacity" values="1;.55;1" dur="1.2s" repeatCount="indefinite"/></circle>'
    '<text x="112" y="300" text-anchor="middle" font-family="Arial,sans-serif" '
    'font-size="19" letter-spacing="6" fill="#E8DCC3">HUMAN</text>'
    # four strings into the AI centre
    + _strings() +
    # AI centre
    '<circle cx="478" cy="208" r="52" fill="#071426" stroke="url(#haRing)" stroke-width="3.4"/>'
    '<circle cx="478" cy="208" r="42" fill="none" stroke="#38BDF8" stroke-width="1.6" '
    'stroke-dasharray="4 6" opacity=".55"/>'
    '<text x="478" y="226" text-anchor="middle" font-family="Georgia,serif" '
    'font-size="46" font-weight="bold" fill="#F3E9CF">AI</text>'
    '<text x="478" y="398" text-anchor="middle" font-family="Arial,sans-serif" '
    'font-size="19" letter-spacing="6" fill="#E8DCC3">INTELLIGENCE</text>'
    '</svg></div>'
)

CSS = """
/* ===== HUMAN -> AI CIRCLE SIGN (2026-12-25, Asher's chosen design) ===== */
.human-ai-sign{order:-1;width:100%;padding:18px 10px 8px;border-radius:22px;
 background:radial-gradient(circle at 78% 42%,rgba(56,189,248,.16),transparent 46%),
 radial-gradient(circle at 12% 88%,rgba(232,163,61,.14),transparent 42%),
 linear-gradient(rgba(125,211,252,.055) 1px,transparent 1px),
 linear-gradient(90deg,rgba(125,211,252,.055) 1px,transparent 1px),
 linear-gradient(160deg,#0C1B33,#060D1B 72%);
 background-size:auto,auto,44px 44px,44px 44px,auto;
 border:1px solid rgba(240,199,94,.38);
 box-shadow:0 26px 60px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,243,214,.12)}
.human-ai-sign svg{width:100%;height:auto;max-width:560px;margin:0 auto;display:block;
 filter:drop-shadow(0 0 22px rgba(56,189,248,.25)) drop-shadow(0 14px 30px rgba(201,162,39,.16))}
@media(max-width:760px){.pulse-hero.human-ai-sign{display:block;padding:12px 4px 4px}
 .human-ai-sign svg{max-width:100%}}
@media print{.human-ai-sign{box-shadow:none}}
"""

def main():
    changed = 0
    for p in sorted(ROOT.rglob("*.html")):
        if "templates" in p.parts:
            continue
        s = p.read_text(); n = s
        if "pulse-hero" in n:
            n = re.sub(r'<div class="orb pulse-hero[^"]*">.*?</svg></div>', SIGN, n, flags=re.S)
        n = re.sub(r'style\.css(\?v=[^"]*)?', f'style.css?v={CSS_VER}', n)
        if n != s:
            p.write_text(n); changed += 1
    cssp = ROOT / "assets/css/style.css"; css = cssp.read_text()
    css = re.sub(r'\n/\* ===== HUMAN -> AI CIRCLE SIGN.*?(?=\n/\*|\Z)', '', css, flags=re.S)
    cssp.write_text(css.rstrip() + "\n" + CSS)
    print(f"human-ai sign applied, {changed} files changed")

if __name__ == "__main__":
    main()
