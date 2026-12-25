#!/usr/bin/env python3
"""Compact HUMAN -> 4 strings -> AI circle logo for the top header.

Same chosen design as the homepage hero sign, reduced to menu-bar size:
gold/white HUMAN heartbeat on the left, four strings (gold, beige, light
blue, blue) into a dashed AI circle. The beat is strictly sequential
(aik tartib se): heartbeat -> string 1, heartbeat -> string 2, heartbeat
-> string 3, heartbeat -> string 4, loop. SMIL begin offsets keep only
one string active at a time (Android/in-app browsers, no cached-CSS
dependency). Idempotent. Run after regeneration / human_ai_sign.py.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261225-headerlogo1"

ECG = "M3 29h11q3-5 6 0h6l3 4 6-18 7 28 4-14q4-7 8 0h6"
STRINGS = [
    ("M60 25 C76 15 90 15 104 22", "#E8A33D"),
    ("M60 28 C77 23 91 23 103 27", "#FFF3D6"),
    ("M60 31 C77 35 91 35 103 32", "#A8D8F0"),
    ("M60 34 C76 44 90 43 104 37", "#38BDF8"),
]

CYCLE = 8.8
ECG_DUR = 1.0
STRING_DUR = 1.2
BEAT = ECG_DUR + STRING_DUR


def _frac(t):
    return f"{t / CYCLE:.4f}"


def _travel(path, begin, seg, r, fill, stroke=None, max_opacity=1):
    end = _frac(seg)
    stroke_attr = f' stroke="{stroke}" stroke-width="1.4"' if stroke else ""
    return (
        f'<circle r="{r}" fill="{fill}"{stroke_attr} opacity="0">'
        f'<animate attributeName="opacity" values="0;{max_opacity};{max_opacity};0;0" '
        f'keyTimes="0;{_frac(0.08)};{_frac(seg - 0.08)};{end};1" '
        f'dur="{CYCLE}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<animateMotion dur="{CYCLE}s" begin="{begin:.1f}s" '
        f'repeatCount="indefinite" calcMode="linear" '
        f'keyPoints="0;1;1" keyTimes="0;{end};1" path="{path}"/>'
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
    out = []
    for i in range(4):
        begin = i * BEAT
        out.append(_highlight(ECG, begin, ECG_DUR, "#FFFBEF", 4.6))
        out.append(_travel(ECG, begin, ECG_DUR, 6.5, "#E8A33D", max_opacity=.35))
        out.append(_travel(ECG, begin, ECG_DUR, 3.4, "#FFFBEF"))
    return "".join(out)


def _strings():
    out = []
    for i, (d, c) in enumerate(STRINGS):
        begin = i * BEAT + ECG_DUR
        out.append(f'<path d="{d}" stroke="{c}" stroke-width="2.1" fill="none" stroke-linecap="round"/>')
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
        begin = f"{i * 1.1:.1f}s"
        out.append(
            f'<circle cx="{x}" cy="{y}" r="3.4" fill="#0B1B33" stroke="#7DD3FC" stroke-width="1.6">'
            f'<animate attributeName="r" values="3.4;4.6;3.4;3.4" keyTimes="0;.06;.12;1" '
            f'dur="8.8s" begin="{begin}" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="1.3" fill="#FFF3D6"/>')
    return "".join(out)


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
    '<animate attributeName="r" values="3.6;3.6;5.6;3.6;3.6" keyTimes="0;.32;.48;.64;1" '
    'dur="2.2s" repeatCount="indefinite"/></circle>'
    # four strings into the AI centre, one beat at a time
    + _strings() +
    # AI centre medallion, glows as each string's beat arrives
    '<circle cx="118" cy="29" r="12.5" fill="#071426" stroke="url(#hlRing)" stroke-width="1.8"/>'
    '<circle cx="118" cy="29" r="13.5" fill="none" stroke="#FFF3D6" stroke-width="2" opacity="0">'
    '<animate attributeName="opacity" values="0;0;.9;0" keyTimes="0;.8;.95;1" '
    'dur="2.2s" repeatCount="indefinite"/>'
    '<animate attributeName="r" values="12.5;12.5;15;16" keyTimes="0;.8;.95;1" '
    'dur="2.2s" repeatCount="indefinite"/></circle>'
    '<text x="118" y="34" text-anchor="middle" font-family="Georgia,serif" '
    'font-size="12.5" font-weight="bold" fill="#F3E9CF">AI</text>'
    '</svg>'
)

CSS = """
/* ===== HEADER HUMAN -> AI LOGO (2026-12-25) =====
   Same 4-strings AI-circle design as the hero sign, small in the top
   menu bar, live sequential beat. Hero sign unchanged. */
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
