#!/usr/bin/env python3
"""Remove the gold-to-blue ECG pulse divider strip (owner order 2026-12-25:
"Ye hata do", screenshot of the divider). Keeps the HUMAN -> AI hero sign
and the small header logo untouched. Idempotent: rerun = 0 changes.
Also strips the divider from tools/pulse_live.py so it cannot return,
removes its dead CSS, cache-busts style.css, and adds a QA guard."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VER = "20261225-4strings-barabar1"
DIVIDER_RE = re.compile(r'<div class="pulse-divider".*?</div>\n?', re.S)


def main():
    changed = 0
    for p in sorted(ROOT.rglob("*.html")):
        if "templates" in p.parts:
            continue
        s = p.read_text(encoding="utf-8")
        n = DIVIDER_RE.sub("", s)
        n = re.sub(r'style\.css\?v=[^"]*', f"style.css?v={CSS_VER}", n)
        if n != s:
            p.write_text(n, encoding="utf-8")
            changed += 1

    cssp = ROOT / "assets/css/style.css"
    css = cssp.read_text(encoding="utf-8")
    n = re.sub(r"(?m)^\.pulse-divider[^\n]*\n", "", css)
    if n != css:
        cssp.write_text(n, encoding="utf-8")
        changed += 1

    # pulse_live.py must strip, never re-insert, the divider
    p = ROOT / "tools/pulse_live.py"
    s = p.read_text(encoding="utf-8")
    n = s.replace(
        "s = re.sub(r'<div class=\"pulse-divider\".*?</div>', DIVIDER, s, flags=re.S)",
        "# pulse divider removed 2026-12-25 (owner: \"Ye hata do\") - strip, never re-add\n"
        "    s = re.sub(r'<div class=\"pulse-divider\".*?</div>', '', s, flags=re.S)",
    )
    n = re.sub(r"(?m)^\.pulse-divider[^\n]*\n", "", n)
    if n != s:
        p.write_text(n, encoding="utf-8")
        changed += 1

    # QA guard: divider must stay gone, hero sign must stay
    p = ROOT / "tools/qa_check.py"
    s = p.read_text(encoding="utf-8")
    guard = (
        'if \'class="pulse-divider"\' in _idx or "dividerGrad" in _idx:\n'
        '    errors.append("index.html: pulse divider strip present (removed 2026-12-25, must stay gone)")\n'
    )
    if "pulse divider strip present" not in s:
        anchor = 'if \'class="orb pulse-hero human-ai-sign"\' not in _idx:\n'
        assert anchor in s
        # insert guard after the hero-missing two-line check
        idx = s.index(anchor)
        end = s.index("\n", s.index("errors.append", idx)) + 1
        s = s[:end] + guard + s[end:]
        p.write_text(s, encoding="utf-8")
        changed += 1

    print(f"pulse divider removed, {changed} files changed")


if __name__ == "__main__":
    main()
