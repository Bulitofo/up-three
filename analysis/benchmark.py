"""Express the scoring contrast in margin units and score constrained alternatives."""

import json
import numpy as np
from scipy.special import expit
from core import CACHE, OUT, save
from model import dataset, xdata, fit, paired, interval
from possession import relative


def weighted(z, w):
    X = xdata(z)
    X[:, 0] += w * X[:, 3] / 12
    return X[:, :3]


def run():
    z = dataset().query("prefix_ok and abs(m300)<=10")
    tr = z[z.season <= 2023]
    test = z[z.season >= 2025]
    B = np.load(CACHE / "reps.npy")
    b = np.array(json.loads((OUT / "metrics.json").read_text())["coefficients"]["path"])
    assert np.all(B[:, 0] > 0)
    report = {}
    for k, multiplier, label in [(3, 12, "swing"), (2, 2, "ratings")]:
        report[label] = [
            multiplier * b[k] / b[0],
            *interval(multiplier * B[:, k] / B[:, 0]),
        ]
    for label, t in [("test", test), ("three", test[test.m300.abs() == 3])]:

        def error(w):
            coefs = fit(weighted(tr, w), tr.y.to_numpy(float))
            p = expit(weighted(t, w) @ coefs)
            return (p - t.y.to_numpy(float)) ** 2

        base = error(0)
        rows = []
        for w in [-1, -0.5, 0, 0.5, 1, 2]:
            loss = error(w)
            rows.append(
                dict(
                    weight=w,
                    n=len(t),
                    brier=loss.mean(),
                    gain=paired(t, base - loss),
                    relative=relative(t, base, loss),
                )
            )
        report[label] = rows
    save("benchmark", report)


if __name__ == "__main__":
    run()
