"""One frozen prediction per game. Resample complete calendar weeks, paired across models."""

import math

import numpy as np
import pandas as pd
from core import CACHE, OUT, db, pregame, save
from scipy.special import expit
from scipy.stats import norm

SEED = 270113


def dataset():
    return (
        pd.read_parquet(CACHE / "ratings.parquet")
        .merge(pd.read_parquet(CACHE / "snap.parquet"), validate="1:1")
        .sort_values(["game_date", "game_id"])
        .reset_index(drop=True)
    )


def xdata(z, kind="path", window=600):
    m = z.m300.to_numpy(float)
    g = z.gap.to_numpy(float) / 100
    v = z.venue.to_numpy(float)
    d = m - z["m" + str(window)].to_numpy(float)
    parts = [m, v]
    if kind != "score":
        parts.append(g)
    if "flex" in kind:
        parts.extend([m * abs(m) / 10, g * abs(g), v * abs(m) / 10, g * abs(m) / 10])
    if "path" in kind:
        parts.append(d)
    if kind == "flexpath":
        parts.extend([d * abs(d) / 10, d * abs(m) / 10, d * abs(g)])
    return np.column_stack(parts)


def fit(X, y, w=None):
    # Damped Newton updates, tiny fixed quadratic penalty. No intercept: swapping sides negates logits.
    if w is None:
        w = np.ones(len(y))
    b = np.zeros(X.shape[1])
    I = np.eye(len(b)) * 0.01
    for _ in range(35):
        p = expit(X @ b)
        step = np.linalg.solve(
            X.T @ ((w * p * (1 - p))[:, None] * X) + I, X.T @ (w * (p - y)) + I @ b
        )
        b -= step
        if np.max(abs(step)) < 1e-9:
            break
    assert np.max(abs(step)) < 1e-6
    return b


def predict(z, b, kind="path", window=600):
    return expit(xdata(z, kind, window) @ b)


def blocks(z):
    return pd.factorize(z.game_date.dt.to_period("W"))[0]


def boots(z, B=1000):
    X = xdata(z)
    y = z.y.to_numpy(float)
    rng = np.random.default_rng(SEED)
    g = blocks(z)
    n = max(g) + 1
    return np.array(
        [
            fit(X, y, np.bincount(rng.integers(n, size=n), minlength=n)[g])
            for _ in range(B)
        ]
    )


def interval(a):
    return np.quantile(a, [0.025, 0.975], axis=0).tolist()


def paired(z, d, B=5000):
    # Resample week sums and denominators together.
    r = np.random.default_rng(SEED + 1)
    g = blocks(z)
    n = max(g) + 1
    take = r.integers(n, size=(B, n))
    return [
        float(d.mean()),
        *interval(
            np.bincount(g, weights=d)[take].sum(axis=1)
            / np.bincount(g)[take].sum(axis=1)
        ),
    ]


def performance(y, p):
    return dict(
        brier=np.mean((y - p) ** 2),
        log_loss=np.mean(np.logaddexp(0, (1 - 2 * y) * np.log(p / (1 - p)))),
        accuracy=np.mean((p > 0.5) == y),
        mean_prediction=p.mean(),
        observed=y.mean(),
    )


def assess(z, rich=False):
    train = z.query("season<=2023")
    test = z.query("season>=2025")
    kinds = ["score", "strength", "path"] + (["flex", "flexpath"] if rich else [])
    coefs = {k: fit(xdata(train, k), train.y.to_numpy(float)) for k in kinds}
    out = {}
    for key, t in [
        ("check24", z.query("season==2024")),
        ("test", test),
        ("test25", test[test.season == 2025]),
        ("test26", test[test.season == 2026]),
    ]:
        y = t.y.to_numpy(float)
        probs = {k: predict(t, coefs[k], k) for k in kinds}
        if rich:
            probs.update(
                {"even": np.full(len(y), 0.5), "pre_only": t.pregame.to_numpy()}
            )
        metrics = {k: performance(y, p) for k, p in probs.items()}
        comparisons = [("score", "strength"), ("strength", "path")] + (
            [("flex", "flexpath")] if rich else []
        )
        diffs = {
            b: paired(t, (y - probs[a]) ** 2 - (y - probs[b]) ** 2)
            for a, b in comparisons
        }
        out[key] = dict(n=len(t), metrics=metrics, brier_gain=diffs)
    return {k: v.tolist() for k, v in coefs.items()}, out


def wilson(k, n):
    if n == 0:
        return [None, None]
    w = norm.ppf(0.975)
    p = k / n
    return [
        (p + w * w / (2 * n) + s * w * math.sqrt((p * (1 - p) + w * w / (4 * n)) / n))
        / (1 + w * w / n)
        for s in (-1, 1)
    ]


def leaders(z):
    a = z[z.m300 != 0].copy()
    sign = np.sign(a.m300)
    a["lead"] = a.m300.abs()
    a["change"] = a.lead - a.m600 * sign
    a["won"] = np.where(sign > 0, a.y, 1 - a.y)
    a["strength"] = a.gap * sign
    a["site"] = sign * a.venue
    a["school"] = np.where(sign > 0, a.h, a.a)
    return a


def run():
    allgames = dataset()
    ok = allgames[allgames.prefix_ok].copy()
    z = ok[ok.m300.abs() <= 10].copy()
    train = z[z.season <= 2023]
    test = z[z.season >= 2025]
    b, report = assess(z, True)
    save("metrics", dict(coefficients=b, **report))
    print(b, report["test"], flush=True)
    reps = boots(train)
    np.save(CACHE / "reps.npy", reps)
    p = predict(test, b["path"])
    cal = []
    for i in range(10):
        mask = np.floor(p * 10) == i
        n = mask.sum()
        k = test.y.to_numpy()[mask].sum()
        cal.append([i / 10, int(n), p[mask].mean(), k / n, *wilson(k, n)])
    pd.DataFrame(
        cal, columns=["lower", "games", "forecast", "actual", "lo", "hi"]
    ).to_csv(OUT / "calibration.csv", index=False)
    scenarios = {}
    for name, gap, change in [
        ("move_up", 0, 6),
        ("slip", 0, -6),
        ("higher", 100, 0),
        ("lower", -100, 0),
    ]:
        x = np.array([3, 0, gap / 100, change])
        scenarios[name] = [expit(x @ b["path"]), *interval(expit(reps @ x))]
    for name, axis in [
        ("path_gap", np.array([0, 0, 0, 6])),
        ("strength_gap", np.array([0, 0, 1, 0])),
    ]:

        def diff(B):
            return expit(3 * B[..., 0] + B @ axis) - expit(3 * B[..., 0] - B @ axis)

        scenarios[name] = [diff(np.array(b["path"])), *interval(diff(reps))]
    save("contrasts", dict(estimates=scenarios, coefficient_intervals=interval(reps)))
    print(scenarios)
    groups = []
    for subset, t in [("all", z), ("test", test)]:
        l = leaders(t)
        l = l[l.lead == 3]
        for col, vals in [
            ("change", [-np.inf, -2, 1, np.inf]),
            ("strength", [-np.inf, -50, 49.9999, np.inf]),
        ]:
            for label, part in l.groupby(pd.cut(l[col], vals), observed=True):
                won = part.won.sum()
                n = len(part)
                groups.append(
                    [
                        subset,
                        col,
                        str(label),
                        n,
                        won,
                        won / n,
                        *wilson(won, n),
                        part.strength.mean(),
                        part.site.mean(),
                    ]
                )
    pd.DataFrame(
        groups,
        columns=[
            "split",
            "axis",
            "band",
            "n",
            "wins",
            "rate",
            "lo",
            "hi",
            "mean_rating_gap",
            "mean_site",
        ],
    ).to_csv(OUT / "three.csv", index=False)
    # Stress tests use the same chronological cut. Same test predictions are never used for tuning.
    sensitivity = []

    def add(name, t, w=600, k="strength", m="path"):
        u = t[t.season <= 2023]
        v = t[t.season >= 2025]
        y = v.y.to_numpy(float)
        p = []
        for model in (k, m):
            coef = fit(xdata(u, model, w), u.y.to_numpy(float))
            p.append(predict(v, coef, model, w))
        sensitivity.append(
            [
                name,
                len(u),
                len(v),
                *paired(v, (p[0] - y) ** 2 - (p[1] - y) ** 2),
                performance(y, p[0])["log_loss"] - performance(y, p[1])["log_loss"],
            ]
        )

    add("main", z)
    add("nearer score (within 5)", z[z.m300.abs() <= 5])
    add("wider score (within 15)", ok[ok.m300.abs() <= 15])
    add("last two minutes of movement", z, 420)
    add("nonlinear terms", z, 600, "flex", "flexpath")
    add("exclude pandemic season 2021", z[z.season != 2021])
    add("full late-feed QA including final score", z[z.reason == "7 eligible"])
    add("conference games only", z[z.conf == True])
    add("nonneutral only", z[z.venue == 1])
    add("exclude early season", z[~z.game_date.dt.month.isin([11, 12])])
    c = db()
    bt = c.sql(
        "select team_id,team from teams where conference_id=7 order by team"
    ).df()
    add(
        "at least one current Big Ten member",
        z[z.h.isin(bt.team_id) | z.a.isin(bt.team_id)],
    )
    for k, r in [(16, 0.5), (32, 0.85)]:
        alt = pregame(c, k, r)
        add(
            f"K={k} retention={r}",
            z.drop(columns="gap").merge(alt[["game_id", "gap"]], validate="1:1"),
        )
    pd.DataFrame(
        sensitivity,
        columns=[
            "check",
            "training",
            "test",
            "gain",
            "lower",
            "upper",
            "log_loss_gain",
        ],
    ).to_csv(OUT / "sensitivity.csv", index=False)
    # Selection audit and observed trajectory contrasts.
    allgames["close_final"] = abs(allgames.hs - allgames.aws) <= 5
    allgames["abs_elo"] = abs(allgames.gap)
    allgames.groupby(["season", "prefix_ok"]).agg(
        n=("y", "size"),
        home_win=("y", "mean"),
        mean_gap=("abs_elo", "mean"),
        within_five_final=("close_final", "mean"),
    ).to_csv(OUT / "selection.csv")
    z.groupby("season").agg(
        games=("y", "size"),
        three=("m300", lambda x: sum(abs(x) == 3)),
        tied=("m300", lambda x: sum(x == 0)),
    ).to_csv(OUT / "cohort.csv")


if __name__ == "__main__":
    run()
