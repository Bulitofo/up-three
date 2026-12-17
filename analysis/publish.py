"""Prepare display aggregates and model draws. No roster, event feed or individual results table."""

import json

import numpy as np
import pandas as pd
from core import CACHE, OUT, ROOT, db
from model import dataset, leaders, wilson


def overlap(z):
    """Counts of neighboring training situations, never game rows or outcomes."""
    train = leaders(z[z.season <= 2023])
    out = {}
    for v in [-1, 0, 1]:
        rows = []
        for m in range(1, 11):
            a = train[(train.site == v) & (abs(train.lead - m) <= 1)]
            rows.append(
                [
                    [int((abs(g.change - d) <= 2).sum()) for d in range(-8, 9)]
                    for g in [
                        a[(abs(a.strength - e) <= 50)] for e in range(-150, 151, 25)
                    ]
                ]
            )
        out[str(v)] = rows
    return out


def build():
    c = db()
    z = dataset().query("prefix_ok and abs(m300)<=10")
    l = leaders(z)
    full = pd.read_parquet(CACHE / "extension.parquet")
    flips = full[full.net1 * full.net5 < 0].game_id
    l["flip"] = l.game_id.isin(flips)
    bt = dict(
        c.sql(
            "select team_id,team from teams where conference_id=7 order by team"
        ).fetchall()
    )

    def group(g):
        n = len(g)
        k = int(g.won.sum())
        return [n, k, *[round(x, 6) if x is not None else None for x in wilson(k, n)]]

    comps = {}
    for key, part in [("All teams", l), ("Big Ten schools", l[l.school.isin(bt)])] + [
        (n, l[l.school == i]) for i, n in bt.items()
    ]:
        comps[key] = {}
        for year in ["All seasons", *range(2020, 2027)]:
            p = part if isinstance(year, str) else part[part.season == year]
            comps[key][year] = [
                group(x) + [int(x.flip.sum())]
                for x in (p, p[p.lead <= 3], p[p.lead.between(4, 6)], p[p.lead >= 7])
            ]
    # Two editorial examples. A compressed scoring staircase, no event or player IDs.
    games = []
    for gid in [401260511, 401721498]:
        r = z[z.game_id == gid].iloc[0]
        assert (r.s5, r.t5) == (60, 57) and r.reason == "7 eligible"
        steps = [[0, int(r.s3), int(r.t3)]]
        for (
            sec,
            h,
            a,
        ) in c.sql(f"""select 600-clock_minutes::int*60-clock_seconds::int,home_score,away_score
                    from play_by_play where game_id={gid} and period_number=4 order by game_play_number""").fetchall():
            if steps[-1][1:] == [h, a]:
                continue
            if steps[-1][0] == sec:
                steps.pop()
            steps.append([sec, h, a])
        assert steps[-1][1:] == [r.hs, r.aws]
        games.append(
            dict(
                name=r.hn,
                opponent=r.an,
                steps=steps,
                day=r.game_date.strftime("%b %d, %Y"),
            )
        )
    metrics = json.loads((OUT / "extension.json").read_text())
    data = {
        "benchmark": json.loads((OUT / "benchmark.json").read_text()),
        "windows": json.loads((OUT / "windows.json").read_text()),
        "extension": {
            fold: {key: rec["relative"] for key, rec in metrics[fold].items()}
            for fold in (
                "test",
                "three",
                "forward2023",
                "forward2024",
                "forward2025",
                "forward2026",
            )
        },
        "support": overlap(z),
        "games": games,
        "schools": comps,
        "models": json.loads((OUT / "metrics.json").read_text()),
        "draws": np.load(CACHE / "reps.npy").round(8).tolist(),
        "groups": pd.read_csv(OUT / "three.csv").round(7).to_dict("records"),
        "calibration": pd.read_csv(OUT / "calibration.csv").round(6).to_dict("records"),
    }
    (ROOT / "site" / "data.js").write_text(
        "const STUDY = "
        + json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
    print(
        "Teams",
        list(comps),
        "Illinois",
        comps["Illinois"]["All seasons"],
        "all",
        comps["All teams"]["All seasons"],
    )


if __name__ == "__main__":
    build()
