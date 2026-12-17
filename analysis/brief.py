"""Render the two-page handout from the embedded display data using Playwright."""

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

base = Path(__file__).resolve().parents[1]
(base / ".cache").mkdir(exist_ok=True)
data = json.loads(
    (base / "site/data.js").read_text().split(" = ", 1)[1].strip().rstrip(";")
)
style = """
@page{size:8.5in 11in;margin:0}
@font-face{font-family:DM;src:url(../site/fonts/dm-sans.woff2);font-weight:100 1000}
@font-face{font-family:News;src:url(../site/fonts/newsreader.woff2);font-weight:200 800}
@font-face{font-family:B;src:url(../site/fonts/barlow.woff2);font-weight:800}
*{box-sizing:border-box}body{margin:0;color:#102421;font:15px/1.39 DM;font-variant-numeric:tabular-nums}section{position:relative;width:816px;height:1056px;padding:45px 55px;background:#fbfaf5;break-after:page}
header,footer{display:flex;align-items:center;justify-content:space-between;font-size:12px;letter-spacing:.07em;font-weight:650;text-transform:uppercase;border-bottom:1.5px solid;padding-bottom:13px}
footer{position:absolute;bottom:35px;left:55px;right:55px;border:none;border-top:1px solid #abbcb5;padding:14px 0 0}
h1{font:800 74px/.98 B;letter-spacing:-.02em;margin:0 0 16px}h1 span{color:#ff8553}
h2{font:500 47px/1.03 News;letter-spacing:-.035em;margin:19px 0 12px}
h3{font:570 26px/1.1 News;letter-spacing:-.018em;margin:18px 0 7px}
p{margin:0 0 12px}a{color:#105c48;text-underline-offset:3px}
.hero{display:grid;grid-template-columns:40% 60%;align-items:center;margin:18px 0 16px;padding:20px;background:#102421;color:#fbfaf5}
.hero p{font:460 21px/1.15 News;letter-spacing:-.02em;margin:0;max-width:19ch}
.note{font-size:13px;color:#496257;line-height:1.35}.hero .note{color:#d5e8e0;margin:10px 0 0;font:13px/1.35 DM;max-width:36ch}
table{border-collapse:collapse;width:100%;font-size:15px;margin:11px 0 8px}th,td{text-align:right;padding:6px 0;border-bottom:1px solid #bccac4}th:first-child,td:first-child{text-align:left}th{color:#1a5849;font-size:12px;text-transform:uppercase;letter-spacing:.025em}
.contrast{display:grid;grid-template-columns:1fr 1fr;gap:25px;background:#e8eee7;padding:14px 20px;margin:15px 0}
.contrast b{font:500 42px/1.1 News;letter-spacing:-.04em;color:#0e5f49;display:block;margin-top:8px}
.contrast span{display:block;font-size:14px}
.contrast strong{font-size:15px}.link{font-weight:700}
"""


def top(n):
    return f"<header><span>UP THREE &nbsp; / &nbsp; WOMEN’S COLLEGE BASKETBALL</span><span>GIES MSBA &nbsp; · &nbsp; RESEARCH BRIEF &nbsp; 0{n}</span></header>"


def foot(n):
    return f'<footer><span>Shaojun Shen &nbsp; · &nbsp; University of Illinois Urbana-Champaign</span><a href="https://upthree.shenshaojun.com/">upthree.shenshaojun.com</a></footer>'


def lines():
    out = '<svg viewBox="0 0 410 219" style="width:100%">'
    X = lambda t: 40 + t * 1.08
    Y = lambda m: 25 + (9 - m) * 11.8

    def label(x, y, t, c="#fbfaf5", a="start"):
        return f'<text x="{x}" y="{y}" text-anchor="{a}" fill="{c}" font-size="14" font-family="DM">{t}</text>'

    for m in [-3, 0, 3, 6, 9]:
        out += f'<path d="M40 {Y(m)}h324" fill="none" stroke="#61766f"/>' + label(
            29, Y(m) + 4, "Tie" if m == 0 else f"{m:+d}", "#c0d5cd", "end"
        )
    for g, c, j in zip(data["games"], ["#a3efd1", "#ff8553"], [0, 1]):
        d = (
            "".join(
                (
                    "M40 " + str(Y(h - a))
                    if t == 0
                    else "H" + str(X(t)) + "V" + str(Y(h - a))
                )
                for t, h, a in g["steps"]
                if t <= 300
            )
            + "H364"
        )
        out += (
            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="3.5" stroke-dasharray="{"7 4" if j else "none"}"/>'
            + label(43, 15 if j else 186, g["name"], c)
        )
    for t in range(0, 301, 60):
        out += label(X(t), 212, str(10 - t // 60) + ":00", "#dbe9e4", "middle")
    return (
        out
        + '<circle cx="364" cy="95.8" r="5" fill="white"/>'
        + label(374, 101, "+3")
        + "</svg>"
    )


html = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Up Three · Research brief · Shaojun Shen</title><style>{style}</style>
<section>{top(1)}
<div class="hero"><div><h1>UP <span>THREE</span></h1><p>Five minutes left. Two teams lead 60–57. Which lead would you take?</p><div class="note">Home margin in points during the first half of the fourth quarter.</div></div>{lines()}</div>
<h2>How long does a rally last?</h2>
<p>Virginia Tech opened the fourth down three against North Carolina. Maryland was up nine against Michigan State. By 5:00, both led by three. But at 6:00, Tech led by six and Maryland was tied. Over that one minute, both scoring trends reversed. Both teams held on to win.</p>
<p>In seven seasons of NCAA women’s basketball, <b>316 of 1,575 three-point leads (20.1%)</b> switched from a gain to a loss or vice versa when we shortened the window from five minutes to one. In 543 games at least one window was even. The other 716 kept the same direction.</p>
<table><thead><tr><th>What the leader brought to 5:00</th><th>Wins / games</th><th>Win rate</th><th>95% interval</th></tr></thead><tbody>"""
w = data["windows"]["all"]
for j, (n, k, lo, hi) in enumerate(w["net5"] + w["rating"]):
    row = dict(n=n, wins=k, rate=k / n, lo=lo, hi=hi)
    name = [
        "Gained ground",
        "Margin unchanged",
        "Lost ground",
        "Rated at least 50 Elo points higher",
        "Less than 50 Elo points apart",
        "Rated at least 50 Elo points lower",
    ][j]
    html += f"""<tr style="background:{"#edf1eb" if j >= 3 else "transparent"}"><td>{name}</td><td>{row["wins"]} / {row["n"]}</td><td><b>{row["rate"]:.1%}</b></td><td>{row["lo"]:.1%}–{row["hi"]:.1%}</td></tr>"""
html += f"""</tbody></table><p class="note">The top three rows use the change since the third-quarter horn. The bottom three use pregame ratings based on prior results. Each game appears once in each grouping. Wilson intervals assume independent outcomes.</p>
<h3>Same margin, different evidence</h3><p>The leaders gaining ground and those losing it both won about seven in ten. Pregame strength separated the groups more sharply. Different schedules and venues can also separate them, so the next test holds the game situation steady.</p>{foot(1)}</section>
<section>{top(2)}<h2>What improves a forecast?</h2>
<p>We compared logistic models at 5:00 in <b>15,104 games</b> within ten points, including ties. Seasons ending 2020–23 supplied 8,090 training games. The 2024 season supplied 2,504 validation games. We tested fixed coefficients on the last 4,510 games in 2025 and 2026.</p>
<table><thead><tr><th>Model inputs</th><th>Brier error</th><th>Log loss</th><th>Gain in Brier score</th></tr></thead>
<tr><td>Current margin and venue</td><td>0.147826</td><td>0.454813</td><td>Baseline</td></tr>
<tr><td>Add pregame Elo gap</td><td>0.143694</td><td>0.443777</td><td>+0.004132</td></tr>
<tr><td>Add five-minute net change</td><td>0.143693</td><td>0.443775</td><td>+0.000001</td></tr></table>
<p class="note">Brier error averages the squared difference between a forecast and the binary result. Lower error is better. Gains compare each model with the one above it. All outcomes include overtime.</p>
<p>Pregame ratings reduced error by 2.8% relative to the baseline. The 95% interval for the absolute improvement was 0.002473 to 0.005877. Adding net movement barely helped (−0.000018 to +0.000022). In the 490 test games with a three-point lead, both gains were uncertain.</p>
<h3>Is a rally worth a point?</h3>
<p>At +3 on a neutral court, the model gives a six-point gain versus a six-point loss the same edge as <b>0.04 points of lead</b> (95% interval −0.36 to +0.46). Compare that with the rating gap below.</p>
<div class="contrast"><div><strong>Evenly matched opponents</strong><span>From three down vs. nine up</span><b>+0.25 pp</b><span>95% range −2.35 to +3.02 pp</span></div><div><strong>No change in margin</strong><span>Elo advantage of +100 vs. −100</span><b>+14.97 pp</b><span>95% range +12.89 to +17.06 pp</span></div></div>
<p class="note">pp = percentage points. We refit on 1,000 resamples of training weeks for these model ranges and used 5,000 paired resamples of test weeks for error comparisons. Repeated teams can make intervals too narrow.</p>
<h3>Where the inference stops</h3><p>Exploratory tests of unanswered points and inferred possession reused the test years. Neither clearly cut error across all 4,510 games. Coverage is incomplete, and these comparisons cannot identify causal effects.</p>
<p class="note">Data from the 2027 BTAA NCAA Women’s Basketball Dataset, ESPN via SportsDataverse and wehoop. OpenAI Codex assisted with research, analysis, writing, design, implementation and testing. <a class="link" href="https://github.com/Bulitofo/up-three">Methods</a> &nbsp; · &nbsp; <a class="link" href="https://upthree.shenshaojun.com/">Story</a></p>{foot(2)}</section></html>"""
tmp = base / ".cache/brief.html"
tmp.write_text(html)
pdf = base / "docs/Up-Three.pdf"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL") or None)
    page = b.new_page()
    page.goto(tmp.resolve().as_uri())
    page.evaluate("document.fonts.ready")
    print(
        page.evaluate(
            """[...document.querySelectorAll('section')].map(s=>s.querySelector('footer').getBoundingClientRect().top-s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom)"""
        )
    )
    assert page.evaluate(
        """[...document.querySelectorAll('section')].every(s=>s.querySelector('footer').getBoundingClientRect().top-s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom>9)"""
    )
    page.pdf(
        path=str(pdf), print_background=True, prefer_css_page_size=True, tagged=True
    )
    b.close()
