# Up Three
### Does the path to a lead matter?

[Interactive story](https://upthree.shenshaojun.com/) · [Two-page brief (PDF)](docs/Up-Three.pdf) · [Research notes](docs/research.md) · [Method and limitations](docs/methods.md) · [Alternative link](https://up-three.shaojun.chatgpt.site/)

[![Virginia Tech and Maryland reached the same 60–57 score after opposite six-point shifts.](site/cover.png)](https://upthree.shenshaojun.com/)

**Shaojun Shen · UIUC Gies MSBA**<br>
An independent student project using the 2027 BTAA Data Viz Championship dataset.

Open the [90-second story](https://upthree.shenshaojun.com/) using the clock at the top of the page. Two teams lead 60–57. Both look like they have the momentum, depending on when you start counting. Follow four short scenes and check what you remember. The full study lets you trace individual groups, adjust the forecast and challenge it with your own bonus for a rally.

- **Change the window.** Among 1,575 three-point leads at 5:00, 316 (20.1%) changed from a net gain to a net loss or vice versa when the view narrowed from five minutes to one.
- **Put the rally on the scoreboard.** A six-point gain versus a six-point loss at equal strength was worth an estimated 0.04 points of lead in the fitted model. Its 95% interval runs from −0.36 to +0.46 points. Readers can test six alternative weights on later seasons.
- **Ask where the evidence holds.** Pregame Elo reduced forecast error by 2.80% over margin and venue in 4,510 close games. Adding five-minute movement reduced it by less than 0.01%. Both estimates have intervals spanning zero in the smaller set of 490 games up exactly three.

Use the [replay](https://upthree.shenshaojun.com/), [trace the same games](https://upthree.shenshaojun.com/#story), [simulate the lead](https://upthree.shenshaojun.com/#lab) or [inspect the forecasts](https://upthree.shenshaojun.com/#test). The extra tests are exploratory. No causal interpretation is intended.

## Explore locally

Open [site/index.html](site/index.html) in a browser. The site also works from a static server.

```sh
python3 -m http.server 8000 --directory site
```

No build, login or third-party chart service is required. The display uses bundled fonts, two simplified step paths, aggregate tables and fitted coefficients. There is no raw feed or export control.

## Reproduce the analysis

Tested on macOS with Python 3.14.7. Use the exact files in [inputs.json](inputs.json). The six official Parquet files total about 709 MB. Obtain them from the dataset linked by the [organizer](https://btaa.org/technology/love-data-week/data-viz-student-championship) and place them under the ignored raw directory, or set WBB_RAW to their directory. Source data are excluded from this repository.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export WBB_RAW="$PWD/raw"
./run.sh
```

For the separate format audit, include the six CSVs and dictionary (rename the latter dictionary.docx) and use `./run.sh --csv`. This requires roughly 9.2 GB of input files. Never use the maintainer’s manifest-recording flag for normal verification. The pipeline checks release hashes, writes intermediate Parquet files only to .cache, regenerates results and site/data.js, and runs numerical assertions. Floating-point last digits may vary by platform.

|Stage|Implementation|Evidence|
|---|---|---|
|Input verification|[check.py](analysis/check.py)|[Formats](results/parity_formats.csv)|
|Fields, joins and idea screen|[audit.py](analysis/audit.py)|[Fields](results/fields.csv), [seasons](results/seasons.csv), [topic selection](docs/selection.md)|
|Pregame features|[core.py](analysis/core.py)|[Cohort](results/cohort.csv), [selection](results/selection.csv)|
|Forecasts and bootstrap|[model.py](analysis/model.py)|[Losses](results/metrics.json), [contrasts](results/contrasts.json), [calibration](results/calibration.csv)|
|Alternative specifications|[stress.py](analysis/stress.py)|[Sensitivity](results/sensitivity.csv), [stress checks](results/stress.json)|
|Windows, streaks and likely possession|[possession.py](analysis/possession.py)|[Flow counts](results/windows.json), [paired comparisons](results/extension.json), [diagnostic](results/control_check.csv)|
|Scoreboard units and fixed bonuses|[benchmark.py](analysis/benchmark.py)|[All weights](results/benchmark.json), [exploratory plan](docs/extension-plan.md)|
|Graphics inputs|[publish.py](analysis/publish.py)|[Story](site/), [submission copy](submission/entry.md)|

### Browser checks

```sh
python -m pip install playwright==1.66.0
python -m playwright install chromium
python tests/browser.py
python tests/first_visit.py
python tests/cover.py
python analysis/brief.py
```

Set BROWSER_CHANNEL=chrome to use installed Chrome. For other engines, install the corresponding Playwright browser and set ENGINE=webkit or ENGINE=firefox. For automated accessibility checks, set AXE_PATH to a local axe-core 4.14.1 axe.min.js. A public URL may be passed to tests/browser.py. The test exercises viewport widths from 320 to 1440 pixels and all 160 team-season choices. No site credentials are needed.

## Provenance and assistance

Official competition files originate from ESPN via SportsDataverse/wehoop according to the supplied dictionary. See [methods](docs/methods.md) for sources and [entry notes](submission/entry.md) for full AI disclosure. OpenAI Codex assisted with research, analysis, writing, design and development. The project is independent of the NCAA, member schools and the competition organizers. Font licenses are included alongside the files.
