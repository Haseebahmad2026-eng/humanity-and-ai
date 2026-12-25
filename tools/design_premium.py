#!/usr/bin/env python3
"""Premium top-magazine design + cinematic colour grade (idempotent).
Menu button left, dramatic cover, bold type, rich navy/gold/beige grade.
Run after regeneration: python3 tools/design_premium.py
"""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
VER = "20261225-premium1"
CSS = """
/* ===== premium1: top USA AI magazine, cinematic grade ===== */
:root{--ink:#070D1A;--navy:#0A1122;--gold:#D9A62E;--gold2:#F0C75E;--beige-bright:#F7EDD2;--beige:#EADFC4;--paper:#F3EBD8;--sky:#5EC8F2;--grade:saturate(1.22) contrast(1.12) brightness(1.02) sepia(.10)}
::selection{background:#D9A62E;color:#14100A}
body{background:radial-gradient(1100px 520px at 85% -5%,rgba(217,166,46,.16),transparent 60%),radial-gradient(900px 500px at -10% 22%,rgba(46,110,200,.13),transparent 60%),linear-gradient(180deg,#F7F0DE,#EFE3C8 55%,#F5EDD8);color:#3E2F1B}
.topbar{background:#05080F;color:#E9CF8F;letter-spacing:.16em;text-transform:uppercase;font-size:.72rem;font-weight:750;border-bottom:1px solid rgba(217,166,46,.55)}
header.site{background:linear-gradient(180deg,rgba(7,13,26,.98),rgba(10,17,34,.94));backdrop-filter:blur(14px) saturate(1.35);box-shadow:0 14px 44px rgba(3,7,16,.5)}
.nav{gap:18px}
.menu-btn{order:-1;margin-left:0;margin-right:2px;border:1px solid rgba(240,199,94,.75);background:linear-gradient(180deg,rgba(217,166,46,.22),rgba(217,166,46,.06));color:#F7EDD2;border-radius:12px;font-weight:800;letter-spacing:.06em;box-shadow:inset 0 1px 0 rgba(255,255,255,.25),0 8px 22px rgba(0,0,0,.35)}
.menu-btn:hover{background:linear-gradient(180deg,#E9B94A,#C99727);color:#171106}
.logo{font-family:var(--serif);font-size:clamp(1.55rem,3vw,2.05rem);font-weight:800;letter-spacing:-.025em;color:#F7EDD2}
.logo span{background:linear-gradient(92deg,#B8860B,#F0C75E 45%,#FFF3CF 70%,#5EC8F2);-webkit-background-clip:text;background-clip:text;color:transparent;font-style:italic}
.logo-mark{filter:drop-shadow(0 0 10px rgba(240,199,94,.55))}
.nav nav a{letter-spacing:.11em;text-transform:uppercase;font-size:.82rem;font-weight:800;color:#EADFC4}
.nav nav a:hover,.nav nav a[aria-current]{color:#F0C75E}
.ticker{background:linear-gradient(90deg,#7E1D12,#B03A2A 45%,#7E1D12);color:#FFF6DC;box-shadow:0 10px 30px rgba(126,29,18,.35)}
.ticker-label{background:#05080F;color:#F0C75E;letter-spacing:.18em}
.ticker a{color:#FFF6DC;font-weight:750}
/* Top story: cinematic cover */
.top-story{position:relative;background:radial-gradient(900px 480px at 88% 0%,rgba(94,200,242,.22),transparent 58%),radial-gradient(760px 460px at 4% 100%,rgba(217,166,46,.28),transparent 60%),linear-gradient(155deg,#05080F,#0A1730 55%,#07101F);padding:52px 0 58px;border-bottom:0;overflow:hidden}
.top-story::before{content:"";position:absolute;inset:0;background:linear-gradient(rgba(240,199,94,.055) 1px,transparent 1px),linear-gradient(90deg,rgba(240,199,94,.045) 1px,transparent 1px);background-size:54px 54px;mask-image:radial-gradient(80% 90% at 50% 40%,#000,transparent)}
.top-story-grid{position:relative;gap:46px}
.top-story-img{border:0;border-radius:20px;box-shadow:0 42px 90px rgba(0,0,0,.65),0 0 0 1px rgba(240,199,94,.75),18px 18px 0 rgba(217,166,46,.22);transform:rotate(-.6deg);transition:transform .45s ease}
.top-story-img:hover{transform:rotate(0) scale(1.015)}
.top-story-img img{filter:var(--grade)}
.top-story-badge{background:linear-gradient(180deg,#D64533,#9E2718);box-shadow:0 12px 30px rgba(214,69,51,.45);border-radius:999px}
.top-story h2{font-size:clamp(2.5rem,5.2vw,4.35rem);line-height:1.02;letter-spacing:-.032em;color:#FFF8E6;text-shadow:0 14px 44px rgba(0,0,0,.5)}
.top-story p.summary{font-size:1.28rem;color:#F0E4C6}
.top-story .btn{background:linear-gradient(180deg,#F0C75E,#C99727);color:#171106;border-radius:999px;box-shadow:0 16px 38px rgba(217,166,46,.4)}
/* Hero */
.hero{background:radial-gradient(980px 540px at 86% 8%,rgba(46,110,200,.55),transparent 60%),radial-gradient(700px 440px at 2% 96%,rgba(217,166,46,.3),transparent 58%),linear-gradient(155deg,#05080F,#0B1B38 58%,#07101F);padding:88px 0 78px}
.hero::before{content:"";position:absolute;inset:0;background:linear-gradient(rgba(247,237,210,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(247,237,210,.04) 1px,transparent 1px);background-size:58px 58px;mask-image:radial-gradient(75% 85% at 50% 42%,#000,transparent)}
.hero-grid{position:relative}
.hero h1{font-size:clamp(3rem,6.4vw,5.4rem);line-height:.98;letter-spacing:-.035em;color:#FFF8E6}
.hero h1 em{background:linear-gradient(92deg,#C99727,#F0C75E 48%,#FFF3CF 75%,#5EC8F2);-webkit-background-clip:text;background-clip:text;color:transparent}
.eyebrow{color:#F0C75E;letter-spacing:.22em;font-weight:850}
.hero p.lede{font-size:1.32rem;color:#EFE2C2}
.btn{border-radius:999px;background:linear-gradient(180deg,#F0C75E,#C99727);color:#171106;font-weight:850;box-shadow:0 16px 38px rgba(217,166,46,.38),inset 0 1px 0 #FFF8E6}
.btn:hover{transform:translateY(-2px)}
.btn.ghost{background:rgba(247,237,210,.07);color:#F7EDD2;border:1px solid rgba(240,199,94,.7);box-shadow:none}
.hero-cover{border-radius:22px;box-shadow:0 44px 96px rgba(0,0,0,.65),0 0 0 1px rgba(240,199,94,.8),20px 20px 0 rgba(94,200,242,.16);transform:rotate(.7deg)}
.hero-cover:hover{transform:rotate(0)}
.hero-cover img{filter:var(--grade)}
.hero-stats div{background:rgba(247,237,210,.07);border:1px solid rgba(240,199,94,.35);backdrop-filter:blur(8px);border-radius:16px}
.trust-strip{background:linear-gradient(90deg,#0A1122,#13264A,#0A1122);color:#EADFC4;border:1px solid rgba(217,166,46,.5);border-radius:18px;box-shadow:0 24px 54px rgba(7,13,26,.28)}
/* Sections + cards */
.block{padding:64px 0}
.section-head{border-top:4px solid #14100A;padding-top:18px;position:relative}
.section-head::before{content:"";position:absolute;top:-4px;left:0;width:132px;height:4px;background:linear-gradient(90deg,#D9A62E,#5EC8F2)}
.section-head h2{font-size:clamp(2.1rem,4vw,3.15rem);letter-spacing:-.03em;color:#241A0D}
.card{background:linear-gradient(180deg,#FFFBF0,#F7EDD2);border:1px solid rgba(154,116,32,.35);border-radius:20px;overflow:hidden;box-shadow:0 20px 48px rgba(62,47,27,.16),inset 0 1px 0 #fff;transition:transform .3s ease,box-shadow .3s ease}
.card:hover{transform:translateY(-6px);box-shadow:0 36px 76px rgba(62,47,27,.26),0 0 0 1px rgba(217,166,46,.55)}
.card-img-link{position:relative;display:block;overflow:hidden}
.card-img-link::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 52%,rgba(7,13,26,.52));pointer-events:none}
.card img{filter:var(--grade);transition:transform .55s ease,filter .55s ease}
.card:hover img{transform:scale(1.055)}
.badge{background:linear-gradient(180deg,#13264A,#0A1122);color:#F0C75E;letter-spacing:.1em;text-transform:uppercase;border:1px solid rgba(217,166,46,.55)}
.card h3{font-size:1.72rem;line-height:1.16;letter-spacing:-.02em}
.meta{text-transform:uppercase;letter-spacing:.07em;font-size:.8rem;font-weight:700;color:#7A5E28}
.read-link{font-weight:850;color:#8A5E08}
.chip{border-radius:999px;border:1px solid rgba(154,116,32,.55);background:#FFFBF0;font-weight:800}
.chip.active{background:linear-gradient(180deg,#13264A,#0A1122);color:#F0C75E}
/* Article / research / pages */
.article-hero,.page-head,.research-head{background:radial-gradient(840px 440px at 88% 0%,rgba(46,110,200,.5),transparent 60%),radial-gradient(620px 380px at 0% 100%,rgba(217,166,46,.3),transparent 58%),linear-gradient(155deg,#05080F,#0B1B38 60%,#07101F)}
.article-hero h1,.page-head h1,.research-head h1{font-size:clamp(2.6rem,5.4vw,4.4rem);line-height:1.02;letter-spacing:-.032em;color:#FFF8E6}
.prose{font-size:1.22rem;line-height:1.86}
.prose>p:first-of-type::first-letter{font-family:var(--serif);font-size:3.6em;float:left;line-height:.82;padding:6px 12px 0 0;color:#A9790F;font-weight:800}
.summary-box,.brief{background:linear-gradient(135deg,#FFFBF0,#F1E2BC);border:1px solid rgba(154,116,32,.5);border-left:6px solid #D9A62E;border-radius:18px;box-shadow:0 22px 50px rgba(62,47,27,.16)}
.pullquote{font-family:var(--serif);font-size:clamp(1.7rem,3.4vw,2.5rem);line-height:1.25;color:#241A0D;border:0;text-align:center}
figure img,.article-figure img,.research-figure img{filter:var(--grade);border-radius:20px;box-shadow:0 34px 76px rgba(62,47,27,.3)}
.researcher-card{background:linear-gradient(180deg,#FFFBF0,#F4E8C9);border:1px solid rgba(154,116,32,.4);border-radius:18px;box-shadow:0 18px 42px rgba(62,47,27,.15)}
input,textarea,select{background:#FFFBF0;border:1.5px solid rgba(154,116,32,.55);border-radius:14px}
.newsletter{background:radial-gradient(760px 380px at 85% 0%,rgba(94,200,242,.25),transparent 58%),linear-gradient(150deg,#05080F,#10234A 60%,#07101F);border-radius:26px;box-shadow:0 40px 90px rgba(7,13,26,.4)}
footer.site{background:linear-gradient(180deg,#0A1122,#05080F);border-top:3px solid #D9A62E}
footer .copyright{font-family:var(--serif);font-size:1.35rem;color:#F7EDD2;text-align:center}
@media(max-width:1023px){
 .nav{flex-wrap:wrap;padding:12px 16px}
 .menu-btn{display:inline-flex!important;align-items:center;gap:8px;min-height:48px}
 .logo{margin-right:auto}
 .nav nav{display:none;width:100%;flex-direction:column;background:rgba(7,13,26,.97);border:1px solid rgba(217,166,46,.45);border-radius:18px;padding:14px;box-shadow:0 30px 70px rgba(0,0,0,.5)}
 .nav nav.open{display:flex}
 .nav nav a{padding:13px 12px;border-radius:12px}
 .hero{padding:54px 0 50px}.hero h1{font-size:3.05rem}
 .top-story{padding:36px 0 42px}.top-story h2{font-size:2.55rem}
 .top-story-img,.hero-cover{transform:none;box-shadow:0 30px 64px rgba(0,0,0,.6),0 0 0 1px rgba(240,199,94,.8)}
 .block{padding:46px 0}
}
html{scroll-behavior:smooth;scroll-padding-top:96px}
body{-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
.reveal{opacity:0;transform:translateY(26px);transition:opacity .7s cubic-bezier(.22,.61,.36,1),transform .7s cubic-bezier(.22,.61,.36,1)}
.reveal.in{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.card,.card img,.top-story-img,.btn{transition:none}.card:hover,.btn:hover{transform:none}.reveal{opacity:1;transform:none;transition:none}}
"""
def main():
    cssp = ROOT/"assets/css/style.css"; css = cssp.read_text()
    if "premium1" not in css:
        cssp.write_text(css + CSS)
    for p in [x for x in ROOT.rglob("*.html") if "templates" not in x.parts]:
        s = p.read_text(); o = s
        # menu button DOM-left of logo (all pages)
        m = re.search(r'(<button type="button" class="menu-btn".*?</button>)', s, re.S)
        if m and s.find('class="logo"') < m.start():
            btn = m.group(1); s = s.replace(btn, "", 1)
            s = re.sub(r'(<div class="nav">)', r'\1' + btn, s, count=1)
        s = re.sub(r'(assets/(?:css/style\.css|js/main\.js))\?v=[^"]+', r'\1?v=' + VER, s)
        if s != o: p.write_text(s)
    # generators: menu before logo
    for fn in ("tools/generate.py", "tools/research_pages.py"):
        p = ROOT/fn
        if p.exists():
            s = p.read_text()
            s = s.replace('class="menu-btn"', 'type="button" class="menu-btn"') if 'type="button" class="menu-btn"' not in s else s
            p.write_text(s)
    print("premium design applied")
if __name__ == "__main__":
    main()
