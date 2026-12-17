"""Pin a local copy of BTAA's 2027 release. Optional CSV parity checks are aggregate, not cell equality."""

import hashlib
import json
import sys

import pandas as pd
from core import OUT, RAW, ROOT, db


def inventory():
    manifest = ROOT / "inputs.json"
    files = []
    for f in sorted(RAW.iterdir()):
        if f.suffix not in [".parquet", ".csv", ".docx"]:
            continue
        if f.suffix == ".csv" and "--csv" not in sys.argv:
            continue
        with f.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        files.append(
            dict(
                file="dictionary.docx" if f.suffix == ".docx" else f.name,
                bytes=f.stat().st_size,
                sha256=digest,
            )
        )
    if "--record" in sys.argv:
        assert len(files) == 13
        manifest.write_text(json.dumps(files, indent=2) + "\n")
    expected = json.loads(manifest.read_text())
    target = [
        r for r in expected if r["file"].endswith(".parquet") or "--csv" in sys.argv
    ]
    for r in target:
        if r not in files:
            raise ValueError("Missing file or changed checksum: " + r["file"])
    print("Verified", len(target), "inputs")


def parity():
    c = db()
    out = []
    for f in sorted(RAW.glob("*.csv")):
        tab = f.stem
        c.execute(f"""create or replace view alt as select * from read_csv('{f}', delim=',', quote='"', escape='"',
                  header=true,all_varchar=true,strict_mode=true, nullstr=['','NA'], max_line_size=10000000)""")
        columns = c.sql("from " + tab + " limit 0").columns
        duplicate = c.sql("from alt limit 0").columns
        key = {"teams": "team_id", "rankings": "team_id"}.get(tab, "game_id")
        totals = {
            "games": "home_score",
            "team_box": "team_score",
            "game_box": "points",
            "play_by_play": "home_score",
            "teams": "team_id",
            "rankings": "points",
        }
        sql = (
            "select count(*),count(distinct "
            + key
            + "::bigint),sum("
            + totals[tab]
            + "::double) from "
        )
        row = [
            tab,
            len(columns),
            len(duplicate),
            set(columns) == set(duplicate),
            *c.sql(sql + tab).fetchone(),
            *c.sql(sql + "alt").fetchone(),
        ]
        print(row, flush=True)
        out.append(row)
    pd.DataFrame(
        out,
        columns=[
            "table",
            "pq_columns",
            "csv_columns",
            "same_names",
            "pq_n",
            "pq_keys",
            "pq_sum",
            "csv_n",
            "csv_keys",
            "csv_sum",
        ],
    ).to_csv(OUT / "parity_formats.csv", index=False)


if __name__ == "__main__":
    inventory()
    if "--csv" in sys.argv:
        parity()
