#!/usr/bin/env python3
"""Professional menu bar (top-website masthead) for The AI Pulse. Idempotent.
Menu button LEFT, frosted sticky header, pulse logo, clean nav (Contact Us
last), search + Subscribe actions, mobile glass dropdown, no category pills.
Run after regeneration, before QA."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
VER = "20261225-menubar"
BARS = ('<span class="menu-bars" aria-hidden="true"><span></span><span></span>'
        '<span></span></span><span class="menu-label">Menu</span>')
SEARCH_SVG = ('<svg width="19" height="19" viewBox="0 0 24 24" fill="none" '
              'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
              'aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>')

CSS = """
/* ===== PROFESSIONAL MENU BAR (2026-12-25) =====
   Top-website masthead: menu LEFT, centred pulse logo, search + Subscribe
   right, clean uppercase nav row (Contact Us last), frosted sticky glass,
   mobile glass dropdown. No category pills in the menu. */
.topbar{background:#04070E;padding:7px 14px}
header.site{position:sticky;top:0;z-index:60;
 background:linear-gradient(180deg,rgba(9,16,32,.92),rgba(7,13,26,.88));
 -webkit-backdrop-filter:blur(16px) saturate(1.45);backdrop-filter:blur(16px) saturate(1.45);
 border-bottom:1px solid rgba(240,199,94,.38);
 box-shadow:0 10px 34px rgba(3,7,16,.42),inset 0 1px 0 rgba(247,237,210,.08);
 transition:box-shadow .25s ease,background .25s ease}
header.site.scrolled{background:linear-gradient(180deg,rgba(7,13,26,.97),rgba(6,11,22,.95));
 box-shadow:0 16px 44px rgba(3,7,16,.58),inset 0 1px 0 rgba(247,237,210,.08)}
header.site::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:1px;
 background:linear-gradient(90deg,transparent,#D9A62E 22%,#FFF3CF 50%,#5EC8F2 78%,transparent);opacity:.75}
.nav{display:grid;grid-template-columns:1fr auto 1fr;
 grid-template-areas:"menu logo actions" "nav nav nav";
 align-items:center;column-gap:18px;row-gap:0;
 max-width:1400px;margin:0 auto;padding:14px 28px 0;transition:padding .25s ease}
header.site.scrolled .nav{padding-top:9px}
.menu-btn{grid-area:menu;justify-self:start;order:0;margin:0;
 display:inline-flex!important;align-items:center;gap:10px;min-height:46px;
 padding:10px 16px;border-radius:999px;cursor:pointer;font:inherit;
 font-size:.82rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;
 color:#F7EDD2;background:rgba(247,237,210,.06);
 border:1px solid rgba(240,199,94,.5);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.14);
 transition:background .2s ease,color .2s ease,border-color .2s ease,transform .2s ease}
.menu-btn:hover{background:linear-gradient(180deg,#F0C75E,#C99727);color:#171106;border-color:#F0C75E}
.menu-btn:active{transform:scale(.97)}
.menu-bars{display:inline-flex;flex-direction:column;gap:4.5px;width:19px}
.menu-bars span{display:block;height:2.2px;border-radius:2px;background:currentColor;
 transition:transform .28s cubic-bezier(.22,.61,.36,1),opacity .2s ease}
.menu-bars span:nth-child(2){width:72%}
.menu-btn[aria-expanded="true"] .menu-bars span:nth-child(1){transform:translateY(6.7px) rotate(45deg)}
.menu-btn[aria-expanded="true"] .menu-bars span:nth-child(2){opacity:0;transform:scaleX(.2)}
.menu-btn[aria-expanded="true"] .menu-bars span:nth-child(3){transform:translateY(-6.7px) rotate(-45deg)}
.logo{grid-area:logo;justify-self:center;display:inline-flex;align-items:center;gap:11px;
 margin:0;text-decoration:none;white-space:nowrap}
.logo:hover{text-decoration:none}
.logo-mark{width:56px;height:auto;flex:0 0 auto}
.nav-actions{grid-area:actions;justify-self:end;display:flex;align-items:center;gap:10px}
.nav-search{display:inline-flex;align-items:center;justify-content:center;width:46px;height:46px;
 border-radius:50%;color:#F7EDD2;background:rgba(247,237,210,.06);
 border:1px solid rgba(240,199,94,.5);text-decoration:none;
 transition:background .2s ease,color .2s ease,transform .2s ease}
.nav-search:hover{background:rgba(240,199,94,.2);color:#FFF3CF;text-decoration:none;transform:translateY(-1px)}
.nav-subscribe{display:inline-flex;align-items:center;min-height:46px;padding:10px 22px;
 border-radius:999px;font-size:.85rem;font-weight:850;letter-spacing:.08em;text-transform:uppercase;
 color:#171106;background:linear-gradient(180deg,#F6D67C,#D9A62E);
 border:1px solid rgba(255,243,207,.7);text-decoration:none;
 box-shadow:0 10px 26px rgba(217,166,46,.38),inset 0 1px 0 #FFF8E6;
 transition:transform .2s ease,box-shadow .2s ease,filter .2s ease}
.nav-subscribe:hover{color:#171106;text-decoration:none;transform:translateY(-1px);
 filter:brightness(1.06);box-shadow:0 14px 32px rgba(217,166,46,.48),inset 0 1px 0 #FFF8E6}
.nav nav{grid-area:nav;display:flex;justify-content:center;align-items:stretch;gap:2px;
 margin:12px 0 0;padding:0;border-top:1px solid rgba(247,237,210,.14);flex-wrap:wrap}
.nav nav a{position:relative;display:inline-flex;align-items:center;min-height:48px;
 padding:10px 17px;border:0;border-radius:0;background:none;
 font-size:.82rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;
 color:#EADFC4;text-decoration:none;transition:color .18s ease,background .18s ease}
.nav nav a + a::before{content:"";position:absolute;left:0;top:50%;width:1px;height:16px;
 transform:translateY(-50%);background:rgba(247,237,210,.18)}
.nav nav a::after{content:"";position:absolute;left:17px;right:17px;bottom:7px;height:2.5px;
 border-radius:3px;background:linear-gradient(90deg,#D9A62E,#FFF3CF,#5EC8F2);
 transform:scaleX(0);transform-origin:left;transition:transform .26s cubic-bezier(.22,.61,.36,1)}
.nav nav a:hover{color:#FFF3CF;background:rgba(247,237,210,.05);text-decoration:none}
.nav nav a:hover::after,.nav nav a[aria-current="page"]::after{transform:scaleX(1)}
.nav nav a[aria-current="page"]{color:#F0C75E;background:none;box-shadow:none;border:0}
@media(max-width:1023px){
 .nav{grid-template-columns:auto 1fr auto;padding:11px 14px}
 header.site.scrolled .nav{padding-top:8px;padding-bottom:8px}
 .logo{justify-self:start;font-size:1.42rem;gap:8px}
 .logo-mark{width:44px}
 .menu-btn{padding:10px 13px;min-height:46px}
 .menu-label{display:none}
 .nav-search{width:44px;height:44px}
 .nav-subscribe{min-height:44px;padding:9px 16px;font-size:.78rem}
 .nav nav{display:none;flex-direction:column;align-items:stretch;gap:2px;
  margin:12px 0 4px;padding:10px;border:1px solid rgba(240,199,94,.42);border-radius:18px;
  background:linear-gradient(180deg,rgba(19,32,58,.92),rgba(7,13,26,.94));
  -webkit-backdrop-filter:blur(18px) saturate(1.4);backdrop-filter:blur(18px) saturate(1.4);
  box-shadow:0 28px 64px rgba(0,0,0,.55),inset 0 1px 0 rgba(247,237,210,.12)}
 .nav nav.open{display:flex;animation:menuDrop .32s cubic-bezier(.22,.61,.36,1)}
 @keyframes menuDrop{from{opacity:0;transform:translateY(-10px)}to{opacity:1;transform:none}}
 .nav nav a{min-height:52px;padding:13px 16px;border-radius:12px;font-size:.92rem}
 .nav nav a + a::before{display:none}
 .nav nav a::after{display:none}
 .nav nav a:hover,.nav nav a[aria-current="page"]{background:rgba(240,199,94,.13);color:#FFF3CF}
 .nav nav a[aria-current="page"]{box-shadow:inset 3px 0 0 #D9A62E}
}
@media(max-width:430px){
 .logo{font-size:1.24rem}.logo-mark{width:38px}
 .nav-subscribe{padding:9px 13px;letter-spacing:.04em}
 .nav{gap:10px;padding-left:10px;padding-right:10px}
}
@media(prefers-reduced-motion:reduce){
 .menu-bars span,.nav nav a::after,.menu-btn,.nav-search,.nav-subscribe,header.site,.nav{transition:none}
 .nav nav.open{animation:none}
 .menu-btn:active,.nav-search:hover,.nav-subscribe:hover{transform:none}}
@media print{.nav-actions{display:none!important}}
"""

JS = """
// Professional menu bar: frosted header deepens/shrinks on scroll,
// mobile glass menu closes on outside tap.
(function () {
  const header = document.querySelector("header.site");
  if (header) {
    let ticking = false;
    const onScroll = () => {
      if (ticking) return; ticking = true;
      requestAnimationFrame(() => {
        header.classList.toggle("scrolled", scrollY > 24);
        ticking = false;
      });
    };
    addEventListener("scroll", onScroll, { passive: true }); onScroll();
  }
  const btn = document.querySelector(".menu-btn");
  const nav = document.getElementById("main-nav");
  if (btn && nav) {
    document.addEventListener("click", (e) => {
      if (nav.classList.contains("open") && !e.target.closest("header.site")) {
        nav.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
        btn.setAttribute("aria-label", "Open menu");
      }
    });
  }
})();
"""

def actions(prefix):
    return ('<div class="nav-actions">'
            f'<a class="nav-search" href="{prefix}search.html" aria-label="Search articles">{SEARCH_SVG}</a>'
            f'<a class="nav-subscribe" href="{prefix}index.html#newsletter">Subscribe</a></div>')

def patch_html(s, prefix):
    # hamburger bars (keep button DOM-left of logo)
    s = s.replace(">☰ Menu</button>", ">" + BARS + "</button>")
    if 'class="nav-actions"' not in s:
        s = s.replace("</nav></div></header>",
                      "</nav>" + actions(prefix) + "</div></header>", 1)
    s = re.sub(r'(assets/(?:css/style\.css|js/main\.js))(\?v=[^"]*)?',
               r'\1?v=' + VER, s)
    return s

def main():
    cssp = ROOT / "assets/css/style.css"; css = cssp.read_text()
    if "PROFESSIONAL MENU BAR" not in css:
        cssp.write_text(css.rstrip() + "\n" + CSS)
    jsp = ROOT / "assets/js/main.js"; js = jsp.read_text()
    if "Professional menu bar:" not in js:
        jsp.write_text(js.rstrip() + "\n" + JS)
    changed = 0
    for p in sorted(x for x in ROOT.rglob("*.html") if "templates" not in x.parts):
        s = p.read_text(); o = s
        m = re.search(r'href="((?:\.\./)*)search\.html"', s)
        prefix = m.group(1) if m else ""
        s = patch_html(s, prefix)
        if p.name == "index.html" and p.parent == ROOT:
            s = s.replace('<section class="newsletter" aria-labelledby="nl-h">',
                          '<section class="newsletter" id="newsletter" aria-labelledby="nl-h">')
        if s != o:
            p.write_text(s); changed += 1
    # generators inherit the professional menu bar
    gen = ROOT / "tools/generate.py"
    if gen.exists():
        s = gen.read_text(); o = s
        s = s.replace(">☰ Menu</button>", ">" + BARS + "</button>")
        if 'class="nav-actions"' not in s:
            s = s.replace('</nav></div></header>',
                          '</nav><div class="nav-actions">'
                          '<a class="nav-search" href="{rel(depth)}search.html" aria-label="Search articles">'
                          + SEARCH_SVG + '</a>'
                          '<a class="nav-subscribe" href="{rel(depth)}index.html#newsletter">Subscribe</a>'
                          '</div></div></header>', 1)
        # menu button DOM-left of logo in the generator template
        btn = re.search(r'(<button type="button" class="menu-btn".*?</button>)\n', s, re.S)
        if btn and s.find('class="logo"') < btn.start():
            s = s.replace(btn.group(0), "", 1)
            s = s.replace('<div class="nav">\n', '<div class="nav">\n' + btn.group(1) + "\n", 1)
        if s != o: gen.write_text(s)
    rp = ROOT / "tools/research_pages.py"
    if rp.exists():
        s = rp.read_text(); o = s
        s = s.replace(">☰ Menu</button>", ">" + BARS + "</button>")
        if 'class="nav-actions"' not in s and "</nav></div></header>" in s:
            s = s.replace("</nav></div></header>",
                          "</nav>" + actions("../") + "</div></header>", 1)
        btn = re.search(r'(<button type="button" class="menu-btn".*?</button>)\n', s, re.S)
        if btn and 'class="logo"' in s and s.find('class="logo"') < btn.start():
            s = s.replace(btn.group(0), "", 1)
            s = re.sub(r'(<div class="nav">)', r'\1\n' + btn.group(1), s, count=1)
        if s != o: rp.write_text(s)
    print(f"professional menu bar applied ({changed} pages changed)")

if __name__ == "__main__":
    main()
