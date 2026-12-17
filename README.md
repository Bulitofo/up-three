# Up Three
### Does the path to a lead matter?

[Interactive story](https://upthree.shenshaojun.com/) · [Two-page brief (PDF)](docs/Up-Three.pdf) · [Research notes](docs/research.md) · [Method and limitations](docs/methods.md) · [Alternative link](https://up-three.shaojun.chatgpt.site/)

[![Virginia Tech and Maryland reached the same 60–57 score after opposite six-point shifts.](site/cover.png)](https://upthree.shenshaojun.com/)

**Shaojun Shen · UIUC Gies MSBA**<br>
An independent student project using the 2027 BTAA Data Viz Championship dataset.

With five minutes left in a women’s college basketball game, should a three-point lead feel safer if you just came from behind? The interactive story begins with two real games and compares the information in recent scoring with the information in pregame team strength.

- **1,575 games up three.** Leaders gaining at least two points of margin won 70.9%. Leaders giving up at least two won 71.2%.
- **4,510 later games within ten.** Adding pregame Elo to margin and venue reduced Brier error from 0.147826 to 0.143694. Adding the five-minute change in margin gave 0.143693.
- **490 exact-three test games.** Neither gain was clear in that smaller slice. Net scoring is only one definition of momentum. This analysis cannot establish causal effects.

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
|Graphics inputs|[publish.py](analysis/publish.py)|[Story](site/), [submission copy](submission/entry.md)|

### Browser checks

```sh
python -m pip install playwright==1.66.0
python -m playwright install chromium
python tests/browser.py
python tests/cover.py
python analysis/brief.py
```

Set BROWSER_CHANNEL=chrome to use installed Chrome. For automated accessibility checks, set AXE_PATH to a local axe-core 4.14.1 axe.min.js. A public URL may be passed to tests/browser.py. The test exercises viewport widths from 320 to 1440 pixels and all 160 team-season choices. No site credentials are needed.

## Provenance and assistance

Official competition files originate from ESPN via SportsDataverse/wehoop according to the supplied dictionary. See [methods](docs/methods.md) for sources and [entry notes](submission/entry.md) for full AI disclosure. OpenAI Codex assisted with research, statistical programming, interpretation, writing, design, implementation, testing and publication. The project is independent of the NCAA, member schools and the competition organizers. Font licenses are included alongside the files.
