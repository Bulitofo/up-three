"""Simulated first visit. Timings below are a reading budget, not participant data."""

import os, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = sys.argv[1] if len(sys.argv) > 1 else (root / "site/index.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL") or None)
    for w, h in [
        (320, 568),
        (360, 740),
        (375, 667),
        (390, 844),
        (430, 932),
        (768, 1024),
        (1024, 768),
        (1440, 900),
    ]:
        pg = b.new_page(
            viewport=dict(width=w, height=h), is_mobile=w < 800, has_touch=w < 800
        )
        pg.goto(url)
        pg.evaluate("document.fonts.ready")
        get = pg.locator

        def go(s):
            (get(s).tap if w < 800 else get(s).click)()

        assert get("#tourStart").bounding_box()["y"] < h - 45
        if os.getenv("AXE_PATH") and w in [320, 390, 1440]:
            pg.add_script_tag(path=os.environ["AXE_PATH"])
        go("#tourStart")
        get("#tour").wait_for(state="visible", timeout=5000)
        words = 0
        for j in range(4):
            if j:
                go("#next")
            get("#count").filter(has_text=f"{j + 1} / 4").wait_for(timeout=5000)
            if j == 3:
                go('[data-recall="trend"]')
                get("#feedback").filter(has_text="Exactly.").wait_for(timeout=5000)
            d = get("#pageTurn").evaluate(
                "e=>[e.scrollHeight-e.clientHeight,e.scrollWidth-e.clientWidth]"
            )
            assert max(d) <= 1, (w, j, d)
            assert get("#next").bounding_box()["height"] >= 44
            words += sum(
                len(re.findall(r"\S+", get(el).inner_text()))
                for el in ["#tourTitle", "#cue", "#take", "#next"]
            )
            if j == 3:
                words += len(re.findall(r"\S+", get("#checkRead").inner_text()))
            if os.getenv("AXE_PATH") and w in [320, 390, 1440]:
                v = pg.evaluate(
                    "async()=>(await axe.run(document.querySelector('#tour'))).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])"
                )
                assert not v, v
        # Prose, questions, answers, feedback and forward labels. Allow 5 seconds per
        # chart and two seconds for each of five taps through the recall response.
        seconds = 60 * words / 120 + 4 * 5 + 5 * 2
        print(w, h, words, round(seconds, 1), flush=True)
        assert seconds <= 90
        go("#next")
        assert not get("#tour").is_visible() and get("#story").is_visible()
        pg.close()
    b.close()
