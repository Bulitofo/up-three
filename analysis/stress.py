"""Additional stress tests after unblinding. Do not use to tune the reported model."""

import numpy as np
import pandas as pd
from core import CACHE, db, save
from model import SEED, assess, blocks, dataset, fit, interval, paired, xdata
from scipy.special import expit


def stress():
    z = dataset().query("prefix_ok and abs(m300)<=10").copy()
    a = z[z.season <= 2023]
    t = z[z.season >= 2025]
    rng = np.random.default_rng(SEED + 9)
    g = blocks(a)
    gt = blocks(t)
    X = [xdata(a, k) for k in ["score", "strength", "path"]]
    T = [xdata(t, k) for k in ["score", "strength", "path"]]
    y = a.y.to_numpy(float)
    yt = t.y.to_numpy(float)

    def weights(g):
        n = g.max() + 1
        return np.bincount(rng.integers(n, size=n), minlength=n)[g]

    vals = []
    for i in range(1000):
        w = weights(g)
        u = weights(gt)
        scores = [
            np.average((yt - expit(V @ fit(U, y, w))) ** 2, weights=u)
            for U, V in zip(X, T)
        ]
        vals.append(-np.diff(scores))
    vals = np.array(vals)
    # Strict before-stamp alternate definition, matching all sites and retaining the main QA for comparison.
    c = db()
    m = c.sql("""select game_id,arg_max(home_score-away_score,game_play_number) before_stamp
    from play_by_play where season>=2020 and (period_number=3 or
    (period_number=4 and 60*clock_minutes::int+clock_seconds::int>300)) group by 1""").df()
    alt = z.merge(m, validate="1:1")
    changed = (alt.m300 != alt.before_stamp).sum()
    alt.m300 = alt.before_stamp
    alt = alt[alt.m300.abs() <= 10]
    coefs, stamp = assess(alt)
    # Exact three-point and no-future-results gates.
    strict = c.sql("""with ev as (
      select game_id,game_play_number i,period_number q,clock_minutes::int*60+clock_seconds::int sec,
      home_score h,away_score a,home_team_id ph,away_team_id pa from play_by_play
      where season>=2020 and (period_number=3 or (period_number=4 and clock_minutes::int>=5))),
      step as (select *,lag(sec) over w prev,lag(q) over w pq,h-lag(h) over w dh,a-lag(a) over w da
      from ev window w as (partition by game_id order by i))
      select game_id,arg_max(h-a,i) m300,arg_max(h-a,i) filter(q=3) m600,
      min(ph) hh,min(pa) aa from step group by game_id having count(*) filter(q=3)>=25
      and count(*) filter(q=4)>=12 and min(sec) filter(q=3)<=45 and min(sec) filter(q=4)<=345
      and max(sec) filter(q=4)>=555 and count(*) filter(sec not between 0 and 600 or (pq=q and prev<sec)
       or pq>q or dh not between 0 and 3 or da not between 0 and 3 or (dh>0 and da>0)
       or sec is null or h is null or a is null)=0""").df()
    strict = strict.merge(pd.read_parquet(CACHE / "ratings.parquet")).query(
        "hh==h and aa==a and abs(m300)<=10"
    )
    matches = set(strict.game_id) == set(z.game_id)
    joined = strict.merge(z, on="game_id")
    assert (
        matches
        and all(joined.m300_x == joined.m300_y)
        and all(joined.m600_x == joined.m600_y)
    )
    # Report only the frozen three-point subset. No refitting on it.
    exact = t[t.m300.abs() == 3]
    ty = exact.y.to_numpy(float)
    loss = [
        (ty - expit(xdata(exact, k) @ fit(M, y))) ** 2
        for k, M in zip(["score", "strength", "path"], X)
    ]
    save(
        "stress",
        dict(
            joint_bootstrap=dict(
                B=1000, intervals_in_order_elo_then_movement=interval(vals)
            ),
            strictly_before_5=dict(
                changed=int(changed),
                n=stamp["test"]["n"],
                gain=stamp["test"]["brier_gain"],
            ),
            prefix_only_reproduced=matches,
            exact_three=dict(
                n=len(exact),
                elo=paired(exact, loss[0] - loss[1]),
                movement=paired(exact, loss[1] - loss[2]),
            ),
        ),
    )


if __name__ == "__main__":
    stress()
