"""Data access & pregame features. No downloads or raw records in the site."""

import json
import os
from collections import defaultdict
from pathlib import Path

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.getenv("WBB_RAW", ROOT / "raw"))
OUT = ROOT / "results"
CACHE = ROOT / ".cache"
for path in (OUT, CACHE):
    path.mkdir(exist_ok=True)


def save(name, obj):
    (OUT / (name + ".json")).write_text(
        json.dumps(obj, indent=2, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def db():
    con = duckdb.connect()
    con.execute(
        "SET threads=5; SET memory_limit='4GB'; SET preserve_insertion_order=false; SET temp_directory='"
        + str(CACHE / "duck")
        + "';"
    )
    for f in sorted(RAW.glob("*.parquet")):
        con.read_parquet(str(f)).create_view(f.stem)
    con.execute("""create view clean as select game_id,season,game_date,home_id h,away_id a,
        home_score hs,away_score aws,(home_score>away_score)::int y, (not neutral_site)::int venue,
        home_location hn,away_location an,conference_competition conf,season_type st,status_period periods
        from games where status_type_name='STATUS_FINAL' and home_score>0 and away_score>0
        and home_score<>away_score and home_id<>away_id""")
    return con


def pregame(c, k=24, retain=0.7, bonus=65):
    """Simultaneous same-date updates. Zero-centered ratings in Elo points."""
    games = c.sql("from clean order by season,game_date,game_id").df()
    rating = defaultdict(float)
    prev = {}
    delta = defaultdict(float)
    records = []
    last = None
    old = None
    for r in games.itertuples(index=False):
        if r.game_date != last or r.season != old:
            for i, x in delta.items():
                rating[i] += x
            delta.clear()
            if r.season != old:
                for i in rating:
                    rating[i] *= retain
                prev = {}
            old = r.season
            last = r.game_date
        gap = rating[r.h] - rating[r.a]
        p = 1 / (1 + 10 ** (-(gap + bonus * r.venue) / 400))
        records.append(
            (
                gap,
                p,
                *[(last - prev[i]).days if i in prev else np.nan for i in (r.h, r.a)],
            )
        )
        change = k * (r.y - p)
        delta[r.h] += change
        delta[r.a] -= change
        for i in (r.h, r.a):
            prev[i] = last
    games[["gap", "pregame", "dh", "da"]] = records
    return games
