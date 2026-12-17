"""Render the opening data graphic as a static thumbnail in two aspect ratios."""

import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL") or None)
    for w, h, filename in [
        (1200, 630, root / "site/cover.png"),
        (1080, 1080, root / "submission/square.png"),
    ]:
        page = b.new_page(viewport=dict(width=w, height=h))
        page.goto((root / "site/index.html").as_uri())
        page.add_style_tag(
            content="""
        body{background:#102421}header,.decision,footer,main>section:not(.open),#scrub,.bare,.lens,.court figcaption{display:none}
        .front{height:100vh;padding:0;gap:5%}.clockrow{font-size:1.05rem}.clockrow output{margin-left:auto;margin-right:0;font-size:2rem}
        .scores .score{float:none;display:block;font-size:1.45rem}.scores b{font-size:1.2rem}
        .lede h1{font-size:10.7vw}.eyebrow{font-size:.93rem}.deck{font-size:2.5rem;max-width:20ch}
        @media(max-width:1100px){
         .front{display:flex;justify-content:center;align-items:stretch;flex-direction:column;gap:55px}
         .wide{width:82%}.lede h1{font-size:13rem;margin:18px 0 28px}.intro,.by{display:none}
         .deck{max-width:none;font-size:2.7rem}.eyebrow{font-size:1.45rem}
         .scores .score{float:right}.scores b{font-size:1.5rem}.scores small{font-size:1.05rem}
         .clockrow{font-size:1.4rem}.clockrow output{font-size:2.25rem}
         svg text{font-size:18px}
        }"""
        )
        page.evaluate("document.fonts.ready")
        page.evaluate("pathChart()")
        page.screenshot(path=str(filename))
    b.close()

shutil.copyfile(root / "site/cover.png", root / "submission/thumbnail.png")
