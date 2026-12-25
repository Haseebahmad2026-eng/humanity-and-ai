#!/usr/bin/env python3
"""HUMAN heartbeat -> 4 strings -> AI circle hero sign (2026-12-25).

Recreates Asher's chosen screenshot design as a crisp animated SVG:
gold/white ECG on the left labelled HUMAN, four strings (gold, beige,
light blue, blue) flowing into a large dashed-ring circle with network
nodes and an AI centre, INTELLIGENCE below. The beat runs in strict
sequence (aik tartib se): heartbeat, then string 1, heartbeat, then
string 2, heartbeat, then string 3, heartbeat, then string 4, loop.
SMIL begin offsets + keyPoints keep only one string active at a time
(works in Android/in-app browsers without depending on cached CSS).
Idempotent. Run after regeneration.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261225-humanai-seq1"

ECG = "M18 208h42q10-16 20 0h22l9 12 17-82 19 118 12-48q12-22 24 0h24"
STRINGS = [
    ("M207 192 C285 150 365 150 448 186", "#E8A33D"),
    ("M207 204 C290 182 370 182 446 202", "#FFF3D6"),
    ("M207 216 C290 232 370 232 446 218", "#A8D8F0"),
    ("M207 228 C285 268 365 266 448 234", "#38BDF8"),
]

# Sequential timeline: 4 beats x 2.2s = 8.8s loop.
# Each beat: ECG dot 0.0-1.0s, then ONLY that beat's string 1.0-2.2s.
CYCLE = 8.8
ECG_DUR = 1.0
STRING_DUR = 1.2
BEAT = ECG_DUR + STRING_DUR

def _frac(t):
    return f"{t / CYCLE:.4f}"

def _travel(path, begin, seg, r, fill, stroke=None, sw=2, max_opacity=1):
    """Dot that travels `path` only during [begin, begin+seg] of each
    8.8s cycle and is invisible the rest of the cycle."""
    end = _frac(seg)
    fade_in = _frac(min(0.08, seg / 4))
    fade_out = _frac(max(seg - 0.08, seg / 2))
    stroke_attr = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return (
        f'<circle r="{r}" fill="{fill}"{stroke_attr} opacity="0">'
        f'<animate attributeName="opacity" values="0;{max_opacity};{max_opacity};0;0" '
        f'keyTimes="0;{fade_in};{fade_out};{end};1" '
        f'dur="{CYCLE}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<animateMotion dur="{CYCLE}s" begin="{begin:.1f}s" '
        f'repeatCount="indefinite" calcMode="linear" '
        f'keyPoints="0;1;1" keyTimes="0;{end};1" path="{path}"/>'
        f'</circle>')

def _highlight(path, begin, seg, colour, width):
    """Soft glow overlay on a path, visible only during its segment."""
    end = _frac(seg)
    return (
        f'<path d="{path}" stroke="{colour}" stroke-width="{width}" '
        f'fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0">'
        f'<animate attributeName="opacity" values="0;.55;.55;0;0" '
        f'keyTimes="0;{_frac(0.1)};{_frac(max(seg - 0.1, seg / 2))};{end};1" '
        f'dur="{CYCLE}s" begin="{begin:.1f}s" repeatCount="indefinite"/></path>')

def _ecg_beats():
    """One ECG beat before each string, in sequence."""
    out = []
    for i in range(4):
        begin = i * BEAT
        out.append(_highlight(ECG, begin, ECG_DUR, "#FFFBEF", 8))
        out.append(_travel(ECG, begin, ECG_DUR, 13, "#E8A33D", max_opacity=.35))
        # glow dot uses low opacity via a second, smaller white core on top
        out.append(_travel(ECG, begin, ECG_DUR, 7, "#FFFBEF"))
    return "".join(out)

def _strings():
    out = []
    for i, (d, c) in enumerate(STRINGS):
        begin = i * BEAT + ECG_DUR  # string starts right after its beat
        out.append(f'<path d="{d}" stroke="{c}" stroke-width="4" fill="none" stroke-linecap="round"/>')
        out.append(_highlight(d, begin, STRING_DUR, c, 9))
        out.append(_travel(d, begin, STRING_DUR, 12, c, max_opacity=.35))
        out.append(_travel(d, begin, STRING_DUR, 6.5, "#FFFBEF", stroke=c, sw=2.5))
    return "".join(out)

# network nodes inside the big circle (centre 478,208 r=148)
NODES = [(392, 118), (392, 208), (392, 298), (478, 96), (564, 118),
         (564, 298), (478, 320)]
LINKS = ("M392 118L478 208L564 118M392 298L478 208L564 298"
         "M478 96V320M392 118V298M564 118V298M392 208H564")

def _nodes():
    out = []
    for i, (x, y) in enumerate(NODES):
        begin = f"{i * 1.1:.1f}s"
        out.append(
            f'<circle cx="{x}" cy="{y}" r="13" fill="#38BDF8" opacity=".16"/>'
            f'<circle cx="{x}" cy="{y}" r="7" fill="#0B1B33" stroke="#7DD3FC" stroke-width="3">'
            f'<animate attributeName="r" values="7;9.5;7;7" keyTimes="0;.06;.12;1" dur="8.8s" begin="{begin}" repeatCount="indefinite"/></circle>'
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
    + _ecg_beats() +
    '<circle cx="128" cy="138" r="8" fill="#FFF3D6">'
    '<animate attributeName="r" values="8;8;13;8;8" keyTimes="0;.32;.48;.64;1" dur="2.2s" repeatCount="indefinite"/>'
    '<animate attributeName="opacity" values=".7;.7;1;.7;.7" keyTimes="0;.32;.48;.64;1" dur="2.2s" repeatCount="indefinite"/></circle>'
    '<text x="112" y="300" text-anchor="middle" font-family="Arial,sans-serif" '
    'font-size="19" letter-spacing="6" fill="#E8DCC3">HUMAN</text>'
    # four strings into the AI centre
    + _strings() +
    # AI centre
    '<circle cx="478" cy="208" r="52" fill="#071426" stroke="url(#haRing)" stroke-width="3.4"/>'
    '<circle cx="478" cy="208" r="42" fill="none" stroke="#38BDF8" stroke-width="1.6" '
    'stroke-dasharray="4 6" opacity=".55"/>'
    # AI medallion glows as each string's beat arrives (end of each 2.2s beat)
    '<circle cx="478" cy="208" r="56" fill="none" stroke="#FFF3D6" stroke-width="4" opacity="0">'
    '<animate attributeName="opacity" values="0;0;.9;0" keyTimes="0;.8;.95;1" dur="2.2s" repeatCount="indefinite"/>'
    '<animate attributeName="r" values="52;52;60;64" keyTimes="0;.8;.95;1" dur="2.2s" repeatCount="indefinite"/></circle>'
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
