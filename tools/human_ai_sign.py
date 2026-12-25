#!/usr/bin/env python3
"""HUMAN one beat -> 5 strings -> AI corners -> AI text hero sign (2026-12-25).

One beat from HUMAN converts into five strings barabar, then a beat goes inside AI: first around its 4 corners, then one beat inside to the AI text, then the AI text highlights/glows. Smooth spline SMIL (Android/in-app browsers, no cached-CSS dependency).
Idempotent. Run after regeneration.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261225-5strings-ai-text1"

ECG = "M18 208h42q10-16 20 0h22l9 12 17-82 19 118 12-48q12-22 24 0h24"
STRINGS = [
    ("M207 208 C285 156 368 144 452 164", "#E8A33D"),
    ("M207 208 C290 182 370 180 448 186", "#F5D9A8"),
    ("M207 208 C295 208 375 208 446 208", "#FFF3D6"),
    ("M207 208 C290 234 370 236 448 230", "#A8D8F0"),
    ("M207 208 C285 260 368 272 452 252", "#38BDF8"),
]

# Timeline (9.5s loop, smooth professional): ONE beat from HUMAN
# first (0-1.2s), then it converts into FIVE beats - each separate
# in its own string, all five barabar: same start, same 1.8s
# duration, same spline easing, arriving together (1.2-3.0s) -
# then a beat goes inside AI: first around its 4 corners
# (3.0-6.2s), then one beat inside to the AI text (6.2-7.4s),
# then the AI text highlights/glows (7.4-8.7s), pause, loop.
CYCLE = 9.5
ECG_DUR = 1.2
STRING_DUR = 1.8  # all five strings barabar: same start + duration
ORBIT_BEGIN = ECG_DUR + STRING_DUR
ORBIT_DUR = 3.2
INNER_BEGIN = ORBIT_BEGIN + ORBIT_DUR
INNER_DUR = 1.2
TEXT_BEGIN = INNER_BEGIN + INNER_DUR
TEXT_DUR = 1.3

def _frac(t):
    return f"{t / CYCLE:.4f}"

def _travel(path, begin, seg, r, fill, stroke=None, sw=2, max_opacity=1, cls=None):
    """Dot that travels `path` only during [begin, begin+seg] of each
    9.0s cycle and is invisible the rest of the cycle."""
    end = _frac(seg)
    fade_in = _frac(min(0.08, seg / 4))
    fade_out = _frac(max(seg - 0.08, seg / 2))
    stroke_attr = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    cls_attr = f' class="{cls}"' if cls else ""
    return (
        f'<circle{cls_attr} r="{r}" fill="{fill}"{stroke_attr} opacity="0">'
        f'<animate attributeName="opacity" values="0;{max_opacity};{max_opacity};0;0" '
        f'keyTimes="0;{fade_in};{fade_out};{end};1" '
        f'dur="{CYCLE}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<animateMotion dur="{CYCLE}s" begin="{begin:.1f}s" '
        f'repeatCount="indefinite" calcMode="spline" '
        f'keyPoints="0;1;1" keyTimes="0;{end};1" '
        f'keySplines="0.42 0 0.58 1;0 0 1 1" path="{path}"/>'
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
    """ONE beat from HUMAN at the start of each cycle."""
    return (_highlight(ECG, 0, ECG_DUR, "#FFFBEF", 8)
            + _travel(ECG, 0, ECG_DUR, 13, "#E8A33D", max_opacity=.35)
            + _travel(ECG, 0, ECG_DUR, 7, "#FFFBEF"))

def _strings():
    out = []
    for i, (d, c) in enumerate(STRINGS):
        begin = ECG_DUR  # barabar: all five string beats start together
        out.append(f'<path d="{d}" stroke="{c}" stroke-width="3.6" fill="none" stroke-linecap="round"/>')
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
        begin = f"{i * 0.9:.1f}s"
        out.append(
            f'<circle cx="{x}" cy="{y}" r="13" fill="#38BDF8" opacity=".16"/>'
            f'<circle cx="{x}" cy="{y}" r="7" fill="#0B1B33" stroke="#7DD3FC" stroke-width="3">'
            f'<animate attributeName="r" values="7;9.5;7;7" keyTimes="0;.06;.12;1" dur="{CYCLE}s" begin="{begin}" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="2.6" fill="#FFF3D6"/>')
    return "".join(out)


# Orbit around the AI circle (centre 478,208, r=166): the beat keeps
# running around it, passing the 4 corners (diagonals), each corner
# flashing as the beat reaches it.
ORBIT = "M478 42 A166 166 0 1 1 477.9 42"
CORNERS = [(595, 91), (595, 325), (361, 325), (361, 91)]  # NE SE SW NW

def _orbit():
    out = [f'<circle cx="478" cy="208" r="166" fill="none" stroke="#7DD3FC" '
           f'stroke-width="3" opacity="0">'
           f'<animate attributeName="opacity" values="0;0;.45;.45;0;0" '
           f'keyTimes="0;{_frac(ORBIT_BEGIN)};{_frac(ORBIT_BEGIN + .3)};'
           f'{_frac(ORBIT_BEGIN + ORBIT_DUR - .3)};{_frac(ORBIT_BEGIN + ORBIT_DUR)};1" '
           f'dur="{CYCLE}s" repeatCount="indefinite"/></circle>']
    for i, (x, y) in enumerate(CORNERS):
        # clockwise from top: corners reached at 1/8, 3/8, 5/8, 7/8 of orbit
        hit = ORBIT_BEGIN + ORBIT_DUR * (2 * i + 1) / 8
        out.append(
            f'<circle class="ai-corner" cx="{x}" cy="{y}" r="9" fill="#0B1B33" '
            f'stroke="#7DD3FC" stroke-width="3">'
            f'<animate attributeName="r" values="9;9;16;9;9" '
            f'keyTimes="0;{_frac(hit - .18)};{_frac(hit)};{_frac(hit + .35)};1" '
            f'dur="{CYCLE}s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke" values="#7DD3FC;#7DD3FC;#FFF3D6;#7DD3FC;#7DD3FC" '
            f'keyTimes="0;{_frac(hit - .18)};{_frac(hit)};{_frac(hit + .35)};1" '
            f'dur="{CYCLE}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="3" fill="#FFF3D6"/>')
    out.append(_travel(ORBIT, ORBIT_BEGIN, ORBIT_DUR, 15, "#38BDF8",
                       max_opacity=.35, cls="orbit-beat"))
    out.append(_travel(ORBIT, ORBIT_BEGIN, ORBIT_DUR, 7.5, "#FFFBEF",
                       stroke="#38BDF8", sw=3, cls="orbit-beat"))
    return "".join(out)

def _medallion_glow():
    """AI text highlight glow after the inner beat reaches the text."""
    vals = ["0", "0", ".95", ".95", "0", "0"]
    times = ["0", _frac(TEXT_BEGIN), _frac(TEXT_BEGIN + .25),
             _frac(TEXT_BEGIN + TEXT_DUR - .3), _frac(TEXT_BEGIN + TEXT_DUR), "1"]
    return (f'<circle class="ai-text-glow" cx="478" cy="208" r="56" fill="none" stroke="#FFF3D6" '
            f'stroke-width="5" opacity="0">'
            f'<animate attributeName="opacity" values="{";".join(vals)}" '
            f'keyTimes="{";".join(times)}" dur="{CYCLE}s" '
            f'repeatCount="indefinite"/></circle>'
            f'<circle class="ai-text-glow" cx="478" cy="208" r="46" fill="#FFF3D6" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;.28;.28;0;0" '
            f'keyTimes="{";".join(times)}" dur="{CYCLE}s" '
            f'repeatCount="indefinite"/></circle>')

INNER = "M478 42 C575 72 592 195 522 252 C470 294 414 252 478 208"

def _inner_beat():
    """One beat inside AI, spiralling to the AI text after the corners."""
    return (_highlight(INNER, INNER_BEGIN, INNER_DUR, "#FFF3D6", 8)
            + _travel(INNER, INNER_BEGIN, INNER_DUR, 14, "#38BDF8",
                      max_opacity=.35, cls="ai-inner-beat")
            + _travel(INNER, INNER_BEGIN, INNER_DUR, 7.5, "#FFFBEF",
                      stroke="#38BDF8", sw=3, cls="ai-inner-beat"))

def _ai_text():
    times = ";".join(["0", _frac(TEXT_BEGIN), _frac(TEXT_BEGIN + .25),
                      _frac(TEXT_BEGIN + TEXT_DUR - .3),
                      _frac(TEXT_BEGIN + TEXT_DUR), "1"])
    return ('<text class="ai-text" x="478" y="226" text-anchor="middle" '
            'font-family="Georgia,serif" font-size="46" font-weight="bold" fill="#F3E9CF">'
            f'<animate attributeName="fill" values="#F3E9CF;#F3E9CF;#FFFFFF;#FFE9A8;#F3E9CF;#F3E9CF" '
            f'keyTimes="{times}" dur="{CYCLE}s" repeatCount="indefinite"/>'
            f'<animate attributeName="font-size" values="46;46;53;53;46;46" '
            f'keyTimes="{times}" dur="{CYCLE}s" repeatCount="indefinite"/>'
            'AI</text>')

SIGN = (
    '<div class="orb pulse-hero human-ai-sign">'
    '<svg viewBox="-6 0 652 420" role="img" '
    'aria-label="One human heartbeat beat converting into five strings barabar into an AI intelligence circle, then a beat around its four corners, then inside to the AI text which highlights">'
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
    f'<animate attributeName="r" values="8;13;8;8" keyTimes="0;{_frac(.66)};{_frac(ECG_DUR)};1" dur="{CYCLE}s" repeatCount="indefinite"/>'
    f'<animate attributeName="opacity" values=".7;1;.7;.7" keyTimes="0;{_frac(.66)};{_frac(ECG_DUR)};1" dur="{CYCLE}s" repeatCount="indefinite"/></circle>'
    '<text x="112" y="300" text-anchor="middle" font-family="Arial,sans-serif" '
    'font-size="19" letter-spacing="6" fill="#E8DCC3">HUMAN</text>'
    # five strings into the AI centre, one beat each, barabar together
    + _strings() +
    # AI centre
    '<circle cx="478" cy="208" r="52" fill="#071426" stroke="url(#haRing)" stroke-width="3.4"/>'
    '<circle cx="478" cy="208" r="42" fill="none" stroke="#38BDF8" stroke-width="1.6" '
    'stroke-dasharray="4 6" opacity=".55"/>'
    + _orbit() + _inner_beat() + _medallion_glow() + _ai_text() +
    '<text x="478" y="398" text-anchor="middle" font-family="Arial,sans-serif" '
    'font-size="19" letter-spacing="6" fill="#E8DCC3">INTELLIGENCE</text>'
    '</svg></div>'
)

CSS = """
/* ===== HUMAN -> AI CIRCLE SIGN (2026-12-25, Asher's chosen design) ===== */
.human-ai-sign{order:-1;width:100%;padding:18px 10px 8px;border-radius:22px;
 background:radial-gradient(circle at 78% 42%,rgba(56,189,248,.22),transparent 48%),
 radial-gradient(circle at 8% 96%,rgba(232,163,61,.24),transparent 46%),
 radial-gradient(circle at 50% 0%,rgba(255,243,214,.08),transparent 42%),
 linear-gradient(rgba(125,211,252,.055) 1px,transparent 1px),
 linear-gradient(90deg,rgba(125,211,252,.055) 1px,transparent 1px),
 linear-gradient(160deg,#0D2142,#050B16 72%);
 background-size:auto,auto,auto,44px 44px,44px 44px,auto;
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
