"""Exploratory extension. All model inputs stop at the inclusive 5:00 timestamp."""

import numpy as np
import pandas as pd
from scipy.special import expit
from core import CACHE, OUT, db, save
from model import blocks, dataset, fit, interval, leaders, paired, wilson, xdata, SEED

FIELD = "('JumpShot','Three Point Jump Shot','LayUpShot','TipShot','DunkShot')"


def features(c):
    # Infer a directional signal only for a restricted set of events.
    # Compute unanswered points from successive score differences, including free throws.
    return c.sql(f"""
      with p as (
        select game_id,game_play_number i,period_number q,home_score h,away_score a,
          type_text ev,clock_minutes::int*60+clock_seconds::int sec,
          case when team_id=home_team_id then 1 when team_id=away_team_id then -1 else 0 end side
        from play_by_play where season>=2020 and
            (period_number=3 or (period_number=4 and clock_minutes::int*60+clock_seconds::int>=300))),
      s as (select *,h-lag(h) over w dh,a-lag(a) over w da from p window w as (partition by game_id order by i)),
      d as (select *, case
        when ev in ('Offensive Rebound','Defensive Rebound','Steal') then side
        when ev='Lost Ball Turnover' then -side
        when ev in {FIELD} and (dh-da)*side in (2,3) then -side
        else 0 end hint
        from s where q=4),
      f as (select game_id,max(i) filter(dh>0) ih,max(i) filter(da>0) ia,
             max(i) filter(ev not in ('Substitution','ShortTimeOut','RegularTimeOut','OfficialTVTimeOut')) last_i
        from d group by game_id)
      select game_id,
          sum(case when i>coalesce(ia,0) then dh else 0 end -
              case when i>coalesce(ih,0) then da else 0 end)::int run,
          max(ev) filter(i=last_i) as "action",max(sec) filter(i=last_i) last_clock,
          coalesce(max(hint) filter(i=last_i and sec between 300 and 330),0)::int ball
       from d join f using(game_id) group by game_id
       order by game_id
    """).df()


def diagnostic(c, z):
    # This is intentionally isolated from the model data. No row selection for fitting or testing.
    later = c.sql(f"""select game_id,arg_min(case when team_id=home_team_id then 1
      when team_id=away_team_id then -1 else 0 end,game_play_number) future_actor
      from play_by_play where season>=2020 and period_number=4
       and clock_minutes::int*60+clock_seconds::int between 270 and 299
       and (type_text in {FIELD} or type_text='Lost Ball Turnover')
      group by game_id""").df()
    t = z.merge(later, how="left", validate="1:1")
    t["known"] = t.ball != 0
    t["comparable"] = t.known & t.future_actor.isin([1, -1])
    t["same"] = t.comparable & (t.ball == t.future_actor)
    t["event"] = np.where(t.known, t.action, "Unresolved")
    data = t.groupby(["season", "event"]).agg(
        n=("y", "size"),
        resolved=("known", "sum"),
        comparable=("comparable", "sum"),
        agreed=("same", "sum"),
    )
    data.to_csv(OUT / "control_check.csv")

    def tally(x):
        return [
            int(len(x)),
            int(x.known.sum()),
            int(x.comparable.sum()),
            int(x.same.sum()),
        ]

    return dict(all=tally(t), test=tally(t[t.season >= 2025]))


def matrix(t, extra):
    return np.column_stack(
        [xdata(t, "strength"), *[t[col].to_numpy(float) for col in extra]]
    )


def evaluate(tr, t, extras):
    X = matrix(tr, extras)
    b = fit(X, tr.y.to_numpy(float))
    y = t.y.to_numpy(float)
    v = matrix(t, extras) @ b
    return b, (expit(v) - y) ** 2, np.logaddexp(0, (1 - 2 * y) * v)


PAIRS = [
    ("rating", ["margin_venue"], []),
    ("net", [], ["net5"]),
    ("streak", [], ["run"]),
    ("control", [], ["ball"]),
    ("history_after_control", ["ball"], ["ball", "net5", "run"]),
    ("control_after_history", ["net5", "run"], ["ball", "net5", "run"]),
    *[(f"net{k}", [], [f"net{k}"]) for k in range(1, 5)],
]


def relative(t, e0, e1):
    """Resample paired week sums for the ratio. Recompute its denominator each time."""
    g = blocks(t)
    n = g.max() + 1
    take = np.random.default_rng(SEED + 1).integers(n, size=(5000, n))

    def total(e):
        return np.bincount(g, weights=e)[take].sum(axis=1)

    return [(e0 - e1).sum() / e0.sum(), *interval(total(e0 - e1) / total(e0))]


def compare(tr, t):
    memo = {}

    def score(cols):
        if cols == ["margin_venue"]:
            X = xdata(tr, "score")
            b = fit(X, tr.y.to_numpy(float))
            y = t.y.to_numpy(float)
            v = xdata(t, "score") @ b
            return b, (expit(v) - y) ** 2, np.logaddexp(0, (1 - 2 * y) * v)
        if tuple(cols) not in memo:
            memo[tuple(cols)] = evaluate(tr, t, cols)
        return memo[tuple(cols)]

    records = {}
    for key, base, ext in PAIRS:
        _, e0, l0 = score(base)
        b, e1, l1 = score(ext)
        records[key] = dict(
            n=len(t),
            base=e0.mean(),
            enhanced=e1.mean(),
            gain=paired(t, e0 - e1),
            relative=relative(t, e0, e1),
            log_gain=(l0 - l1).mean(),
            log_base=l0.mean(),
            log_enhanced=l1.mean(),
            coef=b.tolist(),
        )
    return records


def group(g):
    n = len(g)
    k = int(g.won.sum())
    return [int(n), k, *wilson(k, n)]


def describe(z):
    t = leaders(z)
    t = t[t.lead == 3].copy()
    for col in ["net1", "net2", "net3", "net4", "net5", "run", "ball"]:
        t[col] = t[col] * np.sign(t.m300)
    summary = {}
    for title, w in [("all", t), ("test", t[t.season >= 2025])]:
        d = {}
        for col in ["net1", "net2", "net3", "net4", "net5", "run", "ball"]:
            d[col] = [group(w[w[col] > 0]), group(w[w[col] == 0]), group(w[w[col] < 0])]
        d["rating"] = [
            group(w[w.strength >= 50]),
            group(w[w.strength.abs() < 50]),
            group(w[w.strength <= -50]),
        ]
        d["switch"] = {}
        for k in range(1, 6):
            v = w["net" + str(k)]
            d["switch"][str(k)] = [
                [
                    group(w[(np.sign(w.net5) == i) & (np.sign(v) == j)])
                    for j in [1, 0, -1]
                ]
                for i in [1, 0, -1]
            ]
        d["flip"] = {}
        for k in range(1, 6):
            signs = w.net5 * w["net" + str(k)]
            d["flip"][str(k)] = [
                group(w[signs < 0]),
                group(w[signs == 0]),
                group(w[signs > 0]),
            ]
        d["by_last_points"] = [
            int(len(p))
            for p in [
                w[(w.run * w.ball) < 0],
                w[(w.run * w.ball) > 0],
                w[(w.run * w.ball) == 0],
            ]
        ]
        summary[title] = d
    return summary


def bootstrap(tr):
    X = matrix(tr, ["ball"])
    y = tr.y.to_numpy(float)
    g = blocks(tr)
    n = max(g) + 1
    r = np.random.default_rng(SEED)
    B = np.array(
        [
            fit(X, y, np.bincount(r.integers(n, size=n), minlength=n)[g])
            for _ in range(1000)
        ]
    )
    b = fit(X, y)
    np.save(CACHE / "ball_draws.npy", B)

    def contrast(M):
        return expit(3 * M[..., 0] + M[..., 3]) - expit(3 * M[..., 0] - M[..., 3])

    return dict(
        coef=b.tolist(),
        control_gap=[contrast(b), *interval(contrast(B))],
        inferred_leader=expit(3 * b[0] + b[3]),
        inferred_opponent=expit(3 * b[0] - b[3]),
        coefficient_limits=interval(B),
    )


def run():
    c = db()
    z = dataset().query("prefix_ok and abs(m300)<=10").copy()
    f = features(c)
    z = z.merge(f, on="game_id", validate="1:1")
    assert len(z) == 15104 and (z.run.abs() <= ((z.s5 - z.s3) + (z.t5 - z.t3))).all()
    for k in range(1, 6):
        z["net" + str(k)] = z.m300 - z["m" + str(300 + 60 * k)]
    z.to_parquet(CACHE / "extension.parquet", index=False)
    z["rebound"] = z.action.isin(["Offensive Rebound", "Defensive Rebound", "Steal"])
    tr = z[z.season <= 2023]
    t = z[z.season >= 2025]
    folds = {
        "test": compare(tr, t),
        "three": compare(tr, t[t.m300.abs() == 3]),
        "resolved": compare(tr[tr.ball != 0], t[t.ball != 0]),
        "rebound_or_steal": compare(
            tr[(tr.ball != 0) & tr.rebound], t[(t.ball != 0) & t.rebound]
        ),
    }
    for yr in range(2023, 2027):
        folds["forward" + str(yr)] = compare(z[z.season < yr], z[z.season == yr])
    for yr in range(2024, 2027):
        folds["fixed" + str(yr)] = compare(tr, z[z.season == yr])
    save("extension", folds)
    save("windows", describe(z))
    three = z[z.m300.abs() == 3].copy()
    three["reversal"] = three.net1 * three.net5 < 0
    three["flat"] = three.net1 * three.net5 == 0
    three.groupby("season").agg(
        n=("y", "size"), opposite=("reversal", "sum"), one_or_both_flat=("flat", "sum")
    ).to_csv(OUT / "reversals.csv")
    save("control_model", bootstrap(tr))
    save("control_audit", diagnostic(c, z))
    print("All extension calculations completed.")


if __name__ == "__main__":
    run()
