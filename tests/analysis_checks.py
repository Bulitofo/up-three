"""Independent assertions for the tables and all numeric story anchors."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
import json

import numpy as np
import pandas as pd
from core import CACHE, OUT, ROOT, db, pregame
from possession import features
from model import dataset, leaders, xdata
from scipy.special import expit

z = dataset()
s = pd.read_csv(OUT / "seasons.csv")
assert s.schedule.sum() == 114705 and s.usable.sum() == 114588
assert s.events.sum() == 19190743 and s.pbp_key_excess.sum() == 0
assert s.team_rows.sum() == 120032 and s.player_rows.sum() == 1686837
assert len(z) == 38147 and z.prefix_ok.sum() == 32735
z = z.query("prefix_ok and abs(m300)<=10")
assert (
    z.game_id.is_unique
    and (z.m300 == z.s5 - z.t5).all()
    and (z.m600 == z.s3 - z.t3).all()
)
assert len(z) == 15104 and (z.m300 == 0).sum() == 804
counts = [(z.season <= 2023).sum(), (z.season == 2024).sum(), (z.season >= 2025).sum()]
assert counts == [8090, 2504, 4510]
t = z[z.season >= 2025]
assert (t.m300.abs() == 3).sum() == 490
assert (
    z[z.season <= 2023].game_date.max()
    < z[z.season == 2024].game_date.min()
    < t.game_date.min()
)
# Change all test outcomes in a copy of the schedule. Pregame features at earlier dates cannot move.
c = db()
original = pregame(c)
c.execute(
    "create temp table altered as select * replace(if(season>=2025,1-y,y) as y) from clean; create or replace view clean as from altered"
)
changed = pregame(c)
assert np.allclose(
    original.gap[
        original.game_date <= original.loc[original.season >= 2025, "game_date"].min()
    ],
    changed.gap[
        changed.game_date <= original.loc[original.season >= 2025, "game_date"].min()
    ],
)
assert not np.allclose(original.gap, changed.gap)
m = json.loads((OUT / "metrics.json").read_text())
for k, b in m["coefficients"].items():
    X = xdata(t, k)
    p = expit(X @ b)
    assert np.allclose(p + expit(-X @ b), 1)
    assert abs(np.mean((p - t.y) ** 2) - m["test"]["metrics"][k]["brier"]) < 1e-10
assert m["test"]["brier_gain"]["strength"][1] > 0
assert m["test"]["brier_gain"]["path"][1] < 0 < m["test"]["brier_gain"]["path"][2]
assert json.loads((OUT / "stress.json").read_text())["prefix_only_reproduced"]
s = leaders(z)
three = s[s.lead == 3]
assert len(three) == 1575 and three.won.sum() == 1127
for group, n, w in [
    (three[three.change >= 2], 652, 462),
    (three[three.change <= -2], 518, 369),
    (three[three.strength >= 50], 602, 481),
    (three[three.strength <= -50], 461, 281),
]:
    assert (len(group), group.won.sum()) == (n, w)
assert (
    len(s[s.school == 356]) == 35
    and s[(s.school == 356) & (s.lead <= 3)].won.sum() == 8
)
j = json.loads(
    (ROOT / "site/data.js").read_text().split(" = ", 1)[1].strip().rstrip(";")
)
assert len(j["schools"]) == 20 and len(j["draws"]) == 1000
for g in j["games"]:
    assert [row for row in g["steps"] if row[0] <= 300][-1][1:] == [60, 57]
for group in j["schools"].values():
    for i in range(4):
        assert group["All seasons"][i][0] == sum(
            group[str(k)][i][0] for k in range(2020, 2027)
        )
assert (pd.read_csv(OUT / "sensitivity.csv").eval("lower<0 and upper>0")).all()


# Future actions cannot change either new model input.
ext = pd.read_parquet(CACHE / "extension.parquet")
c = db()
c.execute("""create temp table first_part as
select * from play_by_play where season>=2020 and
(period_number=3 or (period_number=4 and clock_minutes::int*60+clock_seconds::int>=300));
create or replace view play_by_play as from first_part""")
before = features(c).set_index("game_id").loc[ext.game_id]
for col in ["run", "ball"]:
    assert np.array_equal(ext[col], before[col])
assert not (ext.ball.ne(0) & ~ext.last_clock.between(300, 330)).any()
assert json.loads((OUT / "control_audit.json").read_text())["test"] == [
    4510,
    3409,
    3255,
    3091,
]
for game, expected in zip(j["games"], [[60, 54], [57, 57]]):
    assert [r for r in game["steps"] if r[0] <= 240][-1][1:] == expected
for name, N, reverse in [("all", 1575, 316), ("test", 490, 93)]:
    data = j["windows"][name]
    assert data["flip"]["1"][0][0] == reverse
    for k, cells in data["switch"].items():
        mtx = np.array([[r[:2] for r in row] for row in cells])
        assert (mtx.sum(axis=1) == np.array(data["net5"])[:, :2]).all()
        assert (mtx.sum(axis=0) == np.array(data["net" + k])[:, :2]).all()
        assert list(mtx[0, 2] + mtx[2, 0]) == data["flip"][k][0][:2]
        assert sum(r[0] for r in data["flip"][k]) == N
for v in [-1, 0, 1]:
    for m0, e, d in [(3, 0, 6), (3, 0, -6), (10, -150, 8), (1, 150, -8)]:
        tr = s[s.season <= 2023]
        actual = (
            (tr.site == v)
            & ((tr.lead - m0).abs() <= 1)
            & ((tr.strength - e).abs() <= 50)
            & ((tr.change - d).abs() <= 2)
        ).sum()
        assert j["support"][str(v)][m0 - 1][(e + 150) // 25][d + 8] == actual
assert np.isclose(
    j["benchmark"]["test"][2]["brier"], m["test"]["metrics"]["strength"]["brier"]
)
assert round(j["benchmark"]["swing"][0], 2) == 0.04
assert np.allclose(
    j["benchmark"]["swing"][1:],
    np.quantile(
        12 * np.array(j["draws"])[:, 3] / np.array(j["draws"])[:, 0], [0.025, 0.975]
    ),
    atol=0.00001,
)
for name in ["test", "three"]:
    assert all(
        v[1] < 0 < v[2]
        for k, v in j["extension"][name].items()
        if k in ("net", "net1", "net2", "net3", "net4", "control", "streak")
    )
    assert (
        j["benchmark"][name][4]["relative"][1]
        < 0
        < j["benchmark"][name][4]["relative"][2]
    )
assert all(
    j["extension"]["forward" + str(y)]["rating"][1] > 0 for y in range(2023, 2027)
)
print("All analysis checks passed")
