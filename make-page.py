"""Write index.html from ~/chamilla-project/ads/winter-2026 (ad-scripts.txt + images/).
Run: python3 make-page.py
"""
import html
import pathlib
import re
import shutil

HERE = pathlib.Path(__file__).parent
SRC = pathlib.Path.home() / "chamilla-project/ads/winter-2026"
SETS = {"1": ["1a-fri", "1b-nyttarsforsett", "1c-vinter"],
        "2": ["2a-historie", "2b-erfaring", "2c-sitat"],
        "3": ["3a-kontroll", "3b-kjenner-igjen", "3c-kalender"]}

(HERE / "images").mkdir(exist_ok=True)
for f in (SRC / "images").glob("*.png"):
    shutil.copy(f, HERE / "images" / f.name)

text = (SRC / "ad-scripts.txt").read_text()
blocks = [b.strip() for b in re.split(r"\n═+\n", text) if b.strip()]
intro, blocks = blocks[0], blocks[1:]


def pre(t):
    return f'<div class="txt">{html.escape(t.strip())}</div>'


def grid(names):
    return '<div class="grid">' + "".join(
        f'<a href="images/{n}.png" target="_blank"><img src="images/{n}.png" alt="{n}"><span>{n}</span></a>' for n in names) + "</div>"


sections, nav = [], []
for i, b in enumerate(blocks):
    if b.startswith("BILDEANNONSER"):
        parts = re.split(r"\n(?=SETT \d|MÅLRETTING)", b)
        for p in parts[1:]:
            title, body = p.split("\n", 1)
            m = re.match(r"SETT (\d)", title)
            sid = f"sett{m.group(1)}" if m else "maalretting"
            nav.append((sid, title.split("(")[0].strip().title()))
            sections.append(f'<section id="{sid}"><h2>{html.escape(title)}</h2>'
                            + (grid(SETS[m.group(1)]) if m else "") + pre(body) + "</section>")
    else:
        title, body = b.split("\n", 1)
        sid = f"video{i}"
        nav.append((sid, title.split("—")[0].strip().title()))
        sections.append(f'<section id="{sid}"><h2>{html.escape(title)}</h2>{pre(body)}</section>')

navhtml = "".join(f'<a href="#{s}">{html.escape(t)}</a>' for s, t in nav)
page = f"""<!DOCTYPE html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Lederglød – vinterannonser</title>
<style>
:root{{--bg:#F2E8ED;--ink:#2E2436;--pink:#E8368C;--card:#FBF6F8;color-scheme:light}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 -apple-system,'Helvetica Neue',Arial,sans-serif;overflow-wrap:anywhere}}
header{{background:var(--ink);color:#fff;padding:40px 16px 28px}}
.wrap{{max-width:900px;margin:0 auto}}
header h1{{font-family:Georgia,serif;font-size:34px;margin:0 0 8px}}
header p{{margin:0;color:#E2DAE8}}
nav{{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}}
nav a{{color:#fff;text-decoration:none;border:1px solid rgba(255,255,255,.35);border-radius:999px;padding:6px 14px;font-size:14px}}
main{{padding:8px 16px 64px}}
h2{{font-family:Georgia,serif;font-size:26px;line-height:1.25;margin:48px 0 16px;padding-top:12px;border-top:3px solid var(--pink)}}
.txt{{white-space:pre-wrap;background:var(--card);border-radius:12px;padding:20px 22px}}
.note{{white-space:pre-wrap;font-size:15px;color:#5A4A64;margin-top:20px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-bottom:18px}}
.grid a{{color:inherit;text-decoration:none;font-size:13px}}
.grid img{{width:100%;display:block;border-radius:10px;box-shadow:0 6px 24px rgba(46,36,54,.18)}}
</style></head><body>
<header><div class="wrap"><h1>Lederglød – vinterannonser</h1>
<p>Chamilla Skjelstad · videomanus, annonsetekster og bildeannonser for vinteren 2026/27, til godkjenning.</p>
<nav>{navhtml}</nav></div></header>
<main><div class="wrap"><div class="note">{html.escape(intro)}</div>{''.join(sections)}</div></main></body></html>"""
(HERE / "index.html").write_text(page, encoding="utf-8")
print("ok", len(sections), "sections")
