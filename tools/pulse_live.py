#!/usr/bin/env python3
"""Top-notch LIVE heartbeat pulse sign for The AI Pulse (2026-12-25).
True ECG (P-wave, QRS complex, T-wave) -> circuit step -> node, like a
heart monitor: bright head + fading trail travel the trace in heartbeat
rhythm (fast QRS burst, rest pause), QRS peak glows lub-dub, end circuit
node blinks as the beat arrives. Gold -> beige -> sky gradient, layered
glow, crisp SVG, light (CSS only), prefers-reduced-motion respected.
Idempotent. Run after regeneration / design_premium.py."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261225-livepulse4"

GRAD = ('<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#8A6D1F"/><stop offset=".28" stop-color="#E3B341"/>'
        '<stop offset=".52" stop-color="#FFF3D6"/><stop offset=".78" stop-color="#A8D8F0"/>'
        '<stop offset="1" stop-color="#38BDF8"/></linearGradient>')

# ---- logo mark (header, every page) ----
LOGO_D = "M1 20h7q2.5-4.5 5 0h4.5l2.2 3.4L25 4.5l5 26L33.5 20q3.5-6 7 0h5l3-4.5h6.5"
LOGO = ('<svg class="logo-mark" viewBox="-2 0 60 36" aria-hidden="true" focusable="false">'
        '<defs>' + GRAD.format(i="apPulse") + '</defs>'
        f'<path d="{LOGO_D}" stroke="url(#apPulse)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="8.6" opacity=".13"/>'
        f'<path d="{LOGO_D}" stroke="url(#apPulse)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="5.4" opacity=".22"/>'
        f'<path class="pulse-line" d="{LOGO_D}" stroke="url(#apPulse)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.9"/>'
        f'<path class="pulse-trail" d="{LOGO_D}" fill="none" stroke="#E3B341" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>'
        f'<path class="pulse-head" d="{LOGO_D}" fill="none" stroke="#FFFBEF" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>'
        '<circle r="3.2" fill="#FFFBEF"><animateMotion dur="2.2s" repeatCount="indefinite" path="'+LOGO_D+'"/></circle>'
        '<circle class="pulse-peak" cx="25" cy="4.5" r="2.4" fill="#FFF3D6"/>'
        '<circle class="pulse-node" cx="55" cy="15.5" r="2.1" fill="#7DD3FC"/></svg>')

# ---- homepage divider: ECG beat -> circuit steps -> node (the screenshot sign) ----
DIV_D = "M0 22h330q16-11 32 0h18l11 9L411 4l24 34 15-16q15-13 30 0h150l26-12h150l22 12h372"
DIVIDER = ('<div class="pulse-divider" aria-hidden="true"><svg viewBox="0 0 1200 44" preserveAspectRatio="none">'
           '<defs>' + GRAD.format(i="dividerGrad") +
           '<pattern id="ecgGrid" width="30" height="11" patternUnits="userSpaceOnUse">'
           '<path d="M30 0H0v11" fill="none" stroke="#7DD3FC" stroke-width=".6" opacity=".14"/></pattern></defs>'
           '<rect width="1200" height="44" fill="url(#ecgGrid)"/>'
           f'<path d="{DIV_D}" stroke="url(#dividerGrad)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="8" opacity=".13"/>'
           f'<path d="{DIV_D}" stroke="url(#dividerGrad)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="5" opacity=".22"/>'
           f'<path class="pulse-line" d="{DIV_D}" stroke="url(#dividerGrad)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.7"/>'
           f'<path class="pulse-trail" d="{DIV_D}" fill="none" stroke="#E3B341" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>'
           f'<path class="pulse-head" d="{DIV_D}" fill="none" stroke="#FFFBEF" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>'
           '<circle r="5" fill="#FFFBEF"><animateMotion dur="2.6s" repeatCount="indefinite" path="'+DIV_D+'"/></circle>'
           '<circle class="pulse-peak" cx="411" cy="4" r="3.2" fill="#FFF3D6"/>'
           '<circle class="pulse-node" cx="806" cy="10" r="3" fill="#7DD3FC"/>'
           '<circle class="pulse-node d2" cx="1196" cy="22" r="3.4" fill="#7DD3FC"/></svg></div>')

CSS = """
/* ===== LIVE HEARTBEAT PULSE SIGN v3 (2026-12-25) =====
   Original screenshot sign kept as-is (thin elegant gold ECG -> beige
   circuit step -> sky node); only a subtle advance: a soft live beam
   travels the trace like a heartbeat. v1 beam was too faint/invisible
   on phones; v2 was too thick. v3: original strokes, visible beam. */
.pulse-line{stroke-dasharray:none;animation:none}
.pulse-trail{stroke-dasharray:26 74;opacity:.8;animation:pulseTrail 2.4s linear infinite}
.pulse-head{stroke-dasharray:7 93;filter:drop-shadow(0 0 5px rgba(255,243,214,.95)) drop-shadow(0 0 11px rgba(227,179,65,.8));animation:pulseHead 2.4s linear infinite}
@keyframes pulseHead{0%{stroke-dashoffset:7;opacity:0}5%{opacity:1}88%{stroke-dashoffset:-86;opacity:1}94%,100%{stroke-dashoffset:-93;opacity:0}}
@keyframes pulseTrail{0%{stroke-dashoffset:26;opacity:0}5%{opacity:.8}88%{stroke-dashoffset:-55;opacity:.8}94%,100%{stroke-dashoffset:-74;opacity:0}}
.pulse-peak{transform-box:fill-box;transform-origin:center;filter:drop-shadow(0 0 6px rgba(255,243,214,.9));animation:pulsePeak 2.4s linear infinite}
@keyframes pulsePeak{0%,28%{transform:scale(.8);opacity:.7}36%{transform:scale(1.9);opacity:1}44%{transform:scale(1);opacity:.9}50%{transform:scale(1.5);opacity:1}60%,100%{transform:scale(.8);opacity:.7}}
.pulse-node{transform-box:fill-box;transform-origin:center;filter:drop-shadow(0 0 6px rgba(125,211,252,.9));animation:pulseNode 2.4s linear infinite}
.pulse-node.d2{animation-delay:.25s}
@keyframes pulseNode{0%,74%{transform:scale(.85);opacity:.65}84%{transform:scale(2);opacity:1}94%,100%{transform:scale(.85);opacity:.65}}
.circuit-live{stroke-dasharray:7 5;animation:circuitFlow 1.6s linear infinite}
@keyframes circuitFlow{to{stroke-dashoffset:-24}}
.pulse-divider{padding:0;line-height:0;background:linear-gradient(180deg,#070E1C,#0B1220 70%,transparent)}
.pulse-divider svg{height:44px;width:100%;display:block}
.logo-mark{overflow:visible}
@media(max-width:760px){.pulse-hero{display:block}.pulse-hero svg{max-width:350px}}
@media(prefers-reduced-motion:reduce){
 .pulse-trail,.pulse-head,.pulse-peak,.pulse-node,.circuit-live{animation:none}
 .pulse-head{opacity:1;stroke-dashoffset:-45}.pulse-trail{opacity:.6;stroke-dashoffset:-10}}
@media print{.pulse-trail,.pulse-head{display:none}}
"""

def patch_html(s):
    s = re.sub(r'<svg class="logo-mark".*?</svg>', LOGO, s, flags=re.S)
    s = re.sub(r'<div class="pulse-divider".*?</div>', DIVIDER, s, flags=re.S)
    # hero ECG: add trail/head over existing trace, tag peak/node/circuit
    hero_d = "M6 150h28q8-13 16 0h16l7 9 13-63 15 92 9-38q10-18 20 0h20"
    if hero_d in s and 'pulse-hero' in s and s.count('pulse-trail') < 3:
        add = (f'<path class="pulse-trail" d="{hero_d}" fill="none" stroke="#E3B341" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>'
               f'<path class="pulse-head" d="{hero_d}" fill="none" stroke="#FFFBEF" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>')
        s = s.replace('<circle cx="86" cy="96" r="11"', add + '<circle cx="86" cy="96" r="11"', 1)
        s = s.replace('<circle cx="86" cy="96" r="5" fill="#F3E9CF"/>',
                      '<circle class="pulse-peak" cx="86" cy="96" r="5" fill="#FFF3D6"/>', 1)
        s = s.replace('<circle cx="150" cy="150" r="3.6" fill="#7DD3FC"/>',
                      '<circle class="pulse-node" cx="150" cy="150" r="3.6" fill="#7DD3FC"/>', 1)
        s = s.replace('<path d="M150 150h34l20-30h34M150 150h26l24 32h38M204 120V84h36M200 182v38h40"',
                      '<path class="circuit-live" d="M150 150h34l20-30h34M150 150h26l24 32h38M204 120V84h36M200 182v38h40"', 1)
    s = re.sub(r'style\.css(\?v=[^"]*)?', f'style.css?v={CSS_VER}', s)
    return s

def main():
    changed = 0
    for p in sorted(ROOT.rglob("*.html")):
        if "templates" in p.parts:
            continue
        s = p.read_text(); n = patch_html(s)
        if n != s:
            p.write_text(n); changed += 1
    # generators keep the live sign on regeneration
    for rel in ["tools/generate.py", "tools/research_pages.py"]:
        p = ROOT / rel; s = p.read_text()
        n = re.sub(r'<svg class="logo-mark".*?</svg>', LOGO, s, flags=re.S)
        if n != s:
            p.write_text(n); changed += 1
    cssp = ROOT / "assets/css/style.css"; css = cssp.read_text()
    css = re.sub(r'\n/\* ===== LIVE HEARTBEAT PULSE SIGN.*?(?=\n/\*|\Z)', '', css, flags=re.S)
    cssp.write_text(css.rstrip() + "\n" + CSS)
    print(f"live pulse applied, {changed} files changed")

if __name__ == "__main__":
    main()
