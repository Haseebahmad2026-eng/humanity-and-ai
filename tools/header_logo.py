#!/usr/bin/env python3
"""Compact HUMAN one beat -> 5 strings -> AI corners -> AI text logo, top header.

One beat from HUMAN converts into five strings barabar, then a beat goes inside AI: first around its 4 corners, then inside to the AI text, then the AI text highlights. Smooth spline SMIL. Idempotent. Run after regeneration / human_ai_sign.py.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261225-5strings-ai-text1"

ECG = "M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6"
STRINGS = [
    ("M60 29 C76 15 90 13 105 17", "#E8A33D"),
    ("M60 29 C77 21 91 20 104 23", "#F5D9A8"),
    ("M60 29 C78 29 92 29 104 29", "#FFF3D6"),
    ("M60 29 C77 37 91 38 104 35", "#A8D8F0"),
    ("M60 29 C76 43 90 45 105 41", "#38BDF8"),
]

# Same timeline as hero: one HUMAN beat first, then five beats
# barabar, then inside AI around 4 corners, then inner beat to the
# AI text, then AI text highlights. 9.5s loop.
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


def _travel(path, begin, seg, r, fill, stroke=None, max_opacity=1, cls=None):
    end = _frac(seg)
    stroke_attr = f' stroke="{stroke}" stroke-width="1.4"' if stroke else ""
    cls_attr = f' class="{cls}"' if cls else ""
    return (
        f'<circle{cls_attr} r="{r}" fill="{fill}"{stroke_attr} opacity="0">'
        f'<animate attributeName="opacity" values="0;{max_opacity};{max_opacity};0;0" '
        f'keyTimes="0;{_frac(0.08)};{_frac(seg - 0.08)};{end};1" '
        f'dur="{CYCLE}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<animateMotion dur="{CYCLE}s" begin="{begin:.1f}s" '
        f'repeatCount="indefinite" calcMode="spline" '
        f'keyPoints="0;1;1" keyTimes="0;{end};1" '
        f'keySplines="0.42 0 0.58 1;0 0 1 1" path="{path}"/>'
        f'</circle>')


def _highlight(path, begin, seg, colour, width):
    end = _frac(seg)
    return (
        f'<path d="{path}" stroke="{colour}" stroke-width="{width}" '
        f'fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0">'
        f'<animate attributeName="opacity" values="0;.55;.55;0;0" '
        f'keyTimes="0;{_frac(0.1)};{_frac(seg - 0.1)};{end};1" '
        f'dur="{CYCLE}s" begin="{begin:.1f}s" repeatCount="indefinite"/></path>')


def _ecg_beats():
    """ONE beat from HUMAN at the start of each cycle."""
    return (_highlight(ECG, 0, ECG_DUR, "#FFFBEF", 4.6)
            + _travel(ECG, 0, ECG_DUR, 6.5, "#E8A33D", max_opacity=.35)
            + _travel(ECG, 0, ECG_DUR, 3.4, "#FFFBEF"))


def _strings():
    out = []
    for i, (d, c) in enumerate(STRINGS):
        begin = ECG_DUR  # barabar: all five together
        out.append(f'<path d="{d}" stroke="{c}" stroke-width="1.9" fill="none" stroke-linecap="round"/>')
        out.append(_highlight(d, begin, STRING_DUR, c, 4.8))
        out.append(_travel(d, begin, STRING_DUR, 6, c, max_opacity=.35))
        out.append(_travel(d, begin, STRING_DUR, 3.2, "#FFFBEF", stroke=c))
    return "".join(out)


# network nodes inside the AI circle (centre 118,29 r=25)
NODES = [(101, 14), (101, 29), (101, 44), (118, 8), (135, 14), (135, 44), (118, 50)]
LINKS = "M101 14L118 29L135 14M101 44L118 29L135 44M118 8V50M101 14V44M135 14V44"


def _nodes():
    out = []
    for i, (x, y) in enumerate(NODES):
        begin = f"{i * 0.9:.1f}s"
        out.append(
            f'<circle cx="{x}" cy="{y}" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6">'
            f'<animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" '
            f'dur="{CYCLE}s" begin="{begin}" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="1.3" fill="#FFF3D6"/>')
    return "".join(out)



ORBIT = "M118 2 A27 27 0 1 1 117.9 2"
CORNERS = [(137, 10), (137, 48), (99, 48), (99, 10)]  # NE SE SW NW

def _orbit():
    out = []
    for i, (x, y) in enumerate(CORNERS):
        hit = ORBIT_BEGIN + ORBIT_DUR * (2 * i + 1) / 8
        out.append(
            f'<circle class="ai-corner" cx="{x}" cy="{y}" r="2.6" fill="#0B1B33" '
            f'stroke="#7DD3FC" stroke-width="1.4">'
            f'<animate attributeName="r" values="2.6;2.6;4.6;2.6;2.6" '
            f'keyTimes="0;{_frac(hit - .18)};{_frac(hit)};{_frac(hit + .35)};1" '
            f'dur="{CYCLE}s" repeatCount="indefinite"/></circle>')
    out.append(_travel(ORBIT, ORBIT_BEGIN, ORBIT_DUR, 5.5, "#38BDF8",
                       max_opacity=.35, cls="orbit-beat"))
    out.append(_travel(ORBIT, ORBIT_BEGIN, ORBIT_DUR, 2.9, "#FFFBEF",
                       stroke="#38BDF8", cls="orbit-beat"))
    return "".join(out)

def _medallion_glow():
    """AI text highlight glow after the inner beat reaches the text."""
    times = ";".join(["0", _frac(TEXT_BEGIN), _frac(TEXT_BEGIN + .25),
                      _frac(TEXT_BEGIN + TEXT_DUR - .3),
                      _frac(TEXT_BEGIN + TEXT_DUR), "1"])
    return (f'<circle class="ai-text-glow" cx="118" cy="29" r="14.5" fill="none" stroke="#FFF3D6" '
            f'stroke-width="2.4" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;.95;.95;0;0" '
            f'keyTimes="{times}" dur="{CYCLE}s" repeatCount="indefinite"/></circle>'
            f'<circle class="ai-text-glow" cx="118" cy="29" r="11" fill="#FFF3D6" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;.3;.3;0;0" '
            f'keyTimes="{times}" dur="{CYCLE}s" repeatCount="indefinite"/></circle>')

INNER = "M118 2 C142 8 146 32 128 44 C114 53 104 42 118 29"

def _inner_beat():
    return (_highlight(INNER, INNER_BEGIN, INNER_DUR, "#FFF3D6", 4.6)
            + _travel(INNER, INNER_BEGIN, INNER_DUR, 6, "#38BDF8",
                      max_opacity=.35, cls="ai-inner-beat")
            + _travel(INNER, INNER_BEGIN, INNER_DUR, 3.1, "#FFFBEF",
                      stroke="#38BDF8", cls="ai-inner-beat"))

def _ai_text():
    times = ";".join(["0", _frac(TEXT_BEGIN), _frac(TEXT_BEGIN + .25),
                      _frac(TEXT_BEGIN + TEXT_DUR - .3),
                      _frac(TEXT_BEGIN + TEXT_DUR), "1"])
    return ('<text class="ai-text" x="118" y="34" text-anchor="middle" '
            'font-family="Georgia,serif" font-size="12.5" font-weight="bold" fill="#F3E9CF">'
            f'<animate attributeName="fill" values="#F3E9CF;#F3E9CF;#FFFFFF;#FFE9A8;#F3E9CF;#F3E9CF" '
            f'keyTimes="{times}" dur="{CYCLE}s" repeatCount="indefinite"/>'
            f'<animate attributeName="font-size" values="12.5;12.5;14.5;14.5;12.5;12.5" '
            f'keyTimes="{times}" dur="{CYCLE}s" repeatCount="indefinite"/>'
            'AI</text>')

LOGO = (
    '<svg class="logo-mark human-ai-logo" viewBox="0 0 150 58" aria-hidden="true" focusable="false">'
    '<defs>'
    '<radialGradient id="hlCircle" cx="50%" cy="42%">'
    '<stop offset="0%" stop-color="#1D3A66"/><stop offset="100%" stop-color="#081426"/>'
    '</radialGradient>'
    '<linearGradient id="hlEcg" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/>'
    '<stop offset="1" stop-color="#A8D8F0"/></linearGradient>'
    '<linearGradient id="hlRing" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#E8A33D"/><stop offset=".55" stop-color="#FFF3D6"/>'
    '<stop offset="1" stop-color="#38BDF8"/></linearGradient>'
    '</defs>'
    # AI circle + dashed outer ring
    '<circle cx="118" cy="29" r="27" fill="none" stroke="#38BDF8" stroke-width="1.1" '
    'stroke-dasharray="2 5" opacity=".55"/>'
    '<circle cx="118" cy="29" r="24" fill="url(#hlCircle)"/>'
    '<circle cx="118" cy="29" r="24" fill="none" stroke="url(#hlRing)" stroke-width="1.4" opacity=".9"/>'
    f'<path d="{LINKS}" fill="none" stroke="#38BDF8" stroke-width=".9" opacity=".55"/>'
    + _nodes() +
    # HUMAN heartbeat ECG
    f'<path d="{ECG}" stroke="url(#hlEcg)" fill="none" stroke-linecap="round" '
    f'stroke-linejoin="round" stroke-width="7" opacity=".16"/>'
    f'<path d="{ECG}" stroke="url(#hlEcg)" fill="none" stroke-linecap="round" '
    f'stroke-linejoin="round" stroke-width="2.7"/>'
    + _ecg_beats() +
    '<circle cx="35" cy="15" r="3.6" fill="#FFF3D6">'
    f'<animate attributeName="r" values="3.6;5.6;3.6;3.6" keyTimes="0;{_frac(.66)};{_frac(1.0)};1" '
    f'dur="{CYCLE}s" repeatCount="indefinite"/></circle>'
    # five strings into the AI centre, one beat each, barabar together
    + _strings() +
    # AI centre medallion; text highlights after inner beat
    '<circle cx="118" cy="29" r="12.5" fill="#071426" stroke="url(#hlRing)" stroke-width="1.8"/>'
    + _orbit() + _inner_beat() + _medallion_glow() + _ai_text() +
    '</svg>'
)

CSS = """
/* ===== HEADER HUMAN -> AI LOGO (2026-12-25) =====
   Same 5-strings AI design as the hero sign, small in the top
   menu bar, live barabar 5-strings beat, corners, inner beat, AI text highlight. */
.logo-mark.human-ai-logo{width:98px;height:auto;flex:0 0 auto;overflow:visible;
 filter:drop-shadow(0 0 7px rgba(240,199,94,.45)) drop-shadow(0 0 9px rgba(56,189,248,.3))}
.logo:hover .logo-mark.human-ai-logo{transform:scale(1.04)}
@media(max-width:1023px){.logo-mark.human-ai-logo{width:82px}}
@media(max-width:640px){
 .nav{gap:8px}
 .logo{font-size:1.14rem;gap:6px}
 .logo-mark.human-ai-logo{width:68px}
 .nav-search{width:42px;height:42px}
 .nav-subscribe{min-height:42px;padding:8px 13px;font-size:.72rem}}
@media(max-width:430px){
 .nav{gap:7px;padding-left:10px;padding-right:10px}
 .logo{font-size:1.03rem;gap:5px}
 .logo-mark.human-ai-logo{width:60px}
 .menu-btn{padding:9px 11px;min-height:44px}
 .nav-search{width:40px;height:40px}
 .nav-subscribe{min-height:40px;padding:8px 10px;font-size:.66rem;letter-spacing:.03em}}
@media(prefers-reduced-motion:reduce){.logo:hover .logo-mark.human-ai-logo{transform:none}}
"""

LOGO_RE = re.compile(r'<svg class="logo-mark[^"]*"[^>]*>.*?</svg>', re.S)


def patch(s):
    s, n = LOGO_RE.subn(LOGO, s, count=1)
    s = re.sub(r'style\.css(\?v=[^"]*)?', f'style.css?v={CSS_VER}', s)
    return s, n


def main():
    changed = 0
    for p in sorted(ROOT.rglob("*.html")):
        if "templates" in p.parts:
            continue
        s = p.read_text()
        n, replaced = patch(s)
        if replaced != 1:
            print(f"WARNING {p.relative_to(ROOT)}: logo svg not found")
        if n != s:
            p.write_text(n)
            changed += 1
    # generators inherit the header logo
    for name in ("tools/generate.py", "tools/research_pages.py"):
        p = ROOT / name
        if p.exists():
            s = p.read_text()
            n, replaced = LOGO_RE.subn(LOGO, s, count=1)
            if n != s:
                p.write_text(n)
                print(f"{name}: header logo updated")
    # hero sign tool must not revert the cache-bust version
    p = ROOT / "tools/human_ai_sign.py"
    if p.exists():
        s = p.read_text()
        n = re.sub(r'CSS_VER = "[^"]*"', f'CSS_VER = "{CSS_VER}"', s, count=1)
        if n != s:
            p.write_text(n)
    cssp = ROOT / "assets/css/style.css"
    css = cssp.read_text()
    css = re.sub(r'\n/\* ===== HEADER HUMAN -> AI LOGO.*?(?=\n/\*|\Z)', '', css, flags=re.S)
    cssp.write_text(css.rstrip() + "\n" + CSS)
    print(f"header human-ai logo applied, {changed} pages changed")


if __name__ == "__main__":
    main()
