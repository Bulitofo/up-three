"""Run with Playwright and Chromium or an installed Chrome. No sign-in or server required."""

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = sys.argv[1] if len(sys.argv) > 1 else (root / "site/index.html").as_uri()
widths = (320, 390, 768, 1024, 1440)
with sync_playwright() as p:
    b = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL") or None, headless=True)
    for width in widths:
        touch = width < 800
        page = b.new_page(
            viewport={"width": width, "height": 844},
            has_touch=touch,
            is_mobile=touch,
            reduced_motion="reduce",
        )
        err = []
        page.on("pageerror", lambda e: err.append(str(e)))
        page.on(
            "response",
            lambda r: err.append((r.status, r.url)) if r.status >= 400 else None,
        )
        page.goto(url, wait_until="load", timeout=60000)
        page.evaluate("document.fonts.ready")
        get = page.locator

        def text(s):
            return get(s).inner_text()

        def click(s):
            get(s).tap() if touch else get(s).click()

        def check():
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert len(err) == 0, err
            assert not any(t in text("body") for t in ("NaN", "undefined", "Infinity"))

        check()
        assert text("#scores").count("60–57") == 2 and text("#clock") == "5:00"
        get("#scrub").press("Home")
        assert (
            text("#clock") == "10:00"
            and "49–52" in text("#scores")
            and "57–48" in text("#scores")
        )
        click("#replay")
        assert text("#replay") == "Pause"
        click("#replay")
        click('[data-pick="2"]')
        assert (
            text("#clock") == "0:00"
            and "73–69" in text("#scores")
            and "72–66" in text("#scores")
        )
        click('[data-sort="change"]')
        assert "70.9%" in text("#splitChart")
        click("#hold")
        assert "72.0%" in text("#splitChart")
        click('[data-sort="strength"]')
        assert "75.1%" in text("#splitChart")
        click("#hold")
        assert "79.9%" in text("#splitChart")
        assert "+0.25" in text("#sim") and "−2.35" in text("#sim")
        click('[data-set="elo"]')
        assert "+14.97" in text("#sim")
        click('[data-set="both"]')
        assert "B has the higher" in text("#sim")
        get("#venue").select_option("-1")
        get("#run").press("Home")
        get("#rating").press("Home")
        get("#lead").press("End")
        assert "A −150" in text("#ratingText") and "+10" in text("#leadText")
        click("#audit summary")
        get("#cal svg").wait_for()
        assert "0.143693" in text("#metricTable")
        assert "29 wins in 35" in text("#teamSummary")
        if width == 390:
            assert (
                page.evaluate("""() => {
             const s=document.querySelector('#school'), t=document.querySelector('#season');
             let n=0;
             for (const opt of s.options) for(const yr of t.options) {
               s.value=opt.value;t.value=yr.value;t.dispatchEvent(new Event('change'));
               if(/NaN|undefined|Infinity/.test(document.querySelector('#teamChart').textContent))throw Error('invalid team output');
               n++;
             }return n}""")
                == 160
            )
        get("#school").select_option("All teams")
        get("#season").select_option("All seasons")
        assert "11,595 wins in 14,300" in text("#teamSummary")
        for s in get("#methods summary").all():
            s.click()
        assert "0.00105" in text("#methods")
        check()
        if os.getenv("AXE_PATH"):
            page.add_script_tag(path=os.environ["AXE_PATH"])
            issues = page.evaluate(
                """async()=> (await axe.run()).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])"""
            )
            assert not issues, issues
        print(width, "px passed", flush=True)
        page.close()
    b.close()
