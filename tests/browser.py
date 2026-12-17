"""Run with Playwright and Chromium or an installed Chrome. No sign-in or server required."""

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = sys.argv[1] if len(sys.argv) > 1 else (root / "site/index.html").as_uri()
widths = (320, 390, 768, 1024, 1440)
with sync_playwright() as p:
    engine = os.getenv("ENGINE", "chromium")
    b = getattr(p, engine).launch(
        channel=os.getenv("BROWSER_CHANNEL") if engine == "chromium" else None,
        headless=True,
    )
    for width in widths:
        touch = width < 800
        page = b.new_page(
            viewport={"width": width, "height": 844},
            has_touch=touch,
            is_mobile=touch and engine != "firefox",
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
        if width <= 840:
            click("#navOpen")
            assert get("#sections").is_visible()
            click("#navOpen")
        click("#tourStart")
        assert "49–52" in text("#tour") and "+6" in text("#tour")
        click("#next")
        assert "60–54" in text("#tour") and "−3" in text("#tour")
        click("#prev")
        assert "Which lead feels safer" in text("#tour")
        click("#next")
        click("#next")
        assert get(".swarm circle").count() == 1575 and "316" in text("#take")
        click("#next")
        assert "71.2%" in text("#scene") and "71.6%" in text("#scene")
        click('[data-recall="team"]')
        assert "stayed the same" in text("#feedback")
        click('[data-recall="trend"]')
        assert "Exactly" in text("#feedback")
        click("#closeTour")
        assert not get("#tour").is_visible()
        get("#tourStart").press("Enter")
        page.keyboard.press("Escape")
        get("#tour").wait_for(state="hidden")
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
        click('[data-lens="1"]')
        assert "Net −3" in text("#scores") and "Net +3" in text("#scores")
        get("#scrub").press("Home")
        assert "60–54" in text("#scores") and "57–57" in text("#scores")
        click('[data-lens="5"]')
        assert "Net +6" in text("#scores")
        for choice, expected in enumerate(
            ["Virginia Tech gained", "Maryland lost", "You called it close"]
        ):
            click(f'[data-pick="{choice}"]')
            assert expected in text("#answer")

        assert (
            text("#clock") == "0:00"
            and "73–69" in text("#scores")
            and "72–66" in text("#scores")
        )
        assert "316" in text("#flip") and "20.1%" in text("#flip")
        if width <= 840:
            for btn in get("[data-path]").all():
                rect = btn.bounding_box()
                assert min(rect["width"], rect["height"]) >= 44
                click('[data-path="' + btn.get_attribute("data-path") + '"]')
                assert "games" in text("#detail")
            click('[data-view="flow"]')
        click('[data-route="02"]')
        assert "177" in text('[data-route="02"]')
        assert "118 wins in 177" in text("#detail")
        get('[data-route="20"]').press("Enter")
        assert "97 wins in 139" in text("#detail")
        click('[data-view="grid"]' if width <= 840 else "#matrix summary")
        click('[data-path="11"]')
        assert "Even over five" in text("#detail")
        if width > 840:
            click("#matrix summary")
        for k in (2, 3, 4, 1):
            click(f'[data-min="{k}"]')
            check()
        click("#hold")
        assert "93" in text("#flip") and "490" in text("#scope")
        click("#hold")
        click('[data-sort="net5"]')
        assert "71.2%" in text("#splitChart")
        click("#holdRates")
        assert "71.4%" in text("#splitChart")
        click('[data-sort="rating"]')
        assert "75.1%" in text("#splitChart")
        click("#holdRates")
        assert "79.9%" in text("#splitChart")
        click('[data-sort="net1"]')
        assert "68.6%" in text("#splitChart")
        assert text("#bench").count("73") == 2
        click('button[aria-label="Increase lead"]')
        assert "+4" in text("#leadText")
        click('button[aria-label="Decrease lead"]')
        assert "+3" in text("#leadText")
        assert "+0.04" in text("#effective") and "−0.36" in text("#effective")
        assert "Fewer than ten" in text("#near")
        assert "+0.25" in text("#sim") and "−2.35" in text("#sim")
        click('[data-set="elo"]')
        assert "+14.97" in text("#sim") and "+2.29" in text("#effective")
        click('[data-set="both"]')
        assert "B has the higher" in text("#sim")
        get("#venue").select_option("-1")
        get("#run").press("Home")
        get("#rating").press("Home")
        get("#lead").press("End")
        assert "A −150" in text("#ratingText") and "+10" in text("#leadText")
        assert "2.80%" in text("#verdict")
        click('[data-sample="three"]')
        assert "490" in text("#verdict") and "+0.66%" in text("#gain")
        click('[data-sample="test"]')
        for k in (-1, -0.5, 0, 0.5, 2, 1):
            click(f'[data-bonus="{k}"]')
            check()
        assert "3.5" in text("#bonusRead") and "2.5" in text("#bonusRead")
        assert "−0.19%" in text("#tradeChart") and "+0.40%" in text("#tradeChart")
        for el in get("#test summary").all():
            el.click()
        assert "2026" in text("#sensitivity")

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
