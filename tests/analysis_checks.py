"""Independent assertions for the tables and all numeric story anchors."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
import json

import numpy as np
import pandas as pd
from core import OUT, ROOT, db, pregame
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
print("All analysis checks passed")
