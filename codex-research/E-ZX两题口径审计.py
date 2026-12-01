"""已见 Claude 首轮成绩后的规格复核，仅向标准输出写复算结果。"""

import json
import runpy
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


ROOT = Path(__file__).resolve().parent
support = runpy.run_path(str(ROOT / "v0.2历史候选复算.py"))
REGIONS = support["REGIONS"]
BLOCKS = tuple(range(1604, 1904, 60))
ADDITIVE = (5, 6, 10, 12, 15, 18, 20, 24, 25, 30)


def fit(x, y):
    def loss_and_grad(b):
        eta = x @ b
        loss = (np.logaddexp(0, eta) - y * eta).sum() + 0.0005 * (b @ b)
        return loss, x.T @ (expit(eta) - y) + 0.001 * b

    result = minimize(loss_and_grad, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-13, "gtol": 1e-9, "maxiter": 2000})
    assert result.success, result.message
    return result.x


def design(rows, features):
    return np.asarray([features(r, t) for r, t, _ in rows]), np.asarray([v for _, _, v in rows])


def scores(calibration, holdout, models):
    loss_vectors = {}
    for name, features in models.items():
        x, y = design(calibration, features)
        x_test, y_test = design(holdout, features)
        b = fit(x, y)
        eta = x_test @ b
        loss_vectors[name] = np.logaddexp(0, eta) - y_test * eta
    years = np.asarray([t for _, t, _ in holdout])
    base = next(iter(models))
    return {
        "calibration_n": len(calibration),
        "holdout_n": len(holdout),
        "holdout_logloss": {k: float(v.mean()) for k, v in loss_vectors.items()},
        "block_logloss_change_from_first_model": {
            name: [float((v - loss_vectors[base])[(years >= t) & (years < t + 60)].mean()) for t in BLOCKS]
            for name, v in loss_vectors.items() if name != base
        },
    }


def phase_features(counts, calibration):
    def angle(t):
        return 2 * np.pi * ((t - 1984) % 60) / 60

    def pair(t, k):
        a = k * angle(t)
        return [np.cos(a)] if k == 30 else [np.cos(a), np.sin(a)]

    def baseline(r, t):
        trend = (t - 1163) / 480
        burden = np.log1p(sum(counts[r, t - lag] for lag in range(2, 7)))
        return [1, *(r == v for v in REGIONS[1:]), trend, trend * trend, burden]

    def short(r, t):
        return baseline(r, t) + [v for k in ADDITIVE for v in pair(t, k)]

    x, y = design(calibration, short)
    b = fit(x, y)
    offset = len(baseline(*calibration[0][:2]))
    a5, a6 = b[offset:offset + 2], b[offset + 2:offset + 4]

    def coupling(t):
        return float((a5 @ pair(t, 5)) * (a6 @ pair(t, 6)))

    rms = float(np.sqrt(np.mean([coupling(t) ** 2 for _, t, _ in calibration])))
    assert rms > 0
    return {
        "baseline": baseline,
        "additive": short,
        "slow_60": lambda r, t: short(r, t) + pair(t, 1),
        "product": lambda r, t: short(r, t) + [coupling(t) / rms],
        "free_both": lambda r, t: short(r, t) + pair(t, 1) + pair(t, 11),
        "slow_57": lambda r, t: short(r, t) + [
            np.cos(2 * np.pi * (t - 1984) / 57), np.sin(2 * np.pi * (t - 1984) / 57)],
    }


def path_features(counts, calibration, climate):
    def dry(r, t):
        return tuple(int(climate[r, t - lag] <= -1) for lag in (3, 2, 1))

    def common(r, t):
        return [1, bool(counts[r, t - 1]), *(r == v for v in REGIONS[1:])]

    def baseline(r, t):
        return common(r, t) + list(dry(r, t))

    def reset(r, t):
        _, y, z = dry(r, t)
        return baseline(r, t) + [y * z]

    def residual(r, t):
        x, y, z = dry(r, t)
        return reset(r, t) + [x * z * (1 - y)]

    def saturated(r, t):
        x, y, z = dry(r, t)
        return baseline(r, t) + [x * y, x * z, y * z, x * y * z]

    x, y = design(calibration, saturated)
    early, gap, consecutive, triple = fit(x, y)[-4:]
    x, y = design(calibration, reset)
    gamma = fit(x, y)[-1]
    return {
        "independent": baseline,
        "reset_011_and_111": reset,
        "residual_gap": residual,
        "continuous": lambda r, t: common(r, t) + [climate[r, t - lag] for lag in (3, 2, 1)],
    }, {
        "Ic": float(consecutive), "Ig": float(gap), "older": float(early),
        "triple": float(triple), "unconstrained_reset_coefficient": float(gamma),
    }


def main():
    war = json.loads((ROOT.parent / "datasets/war/war.events.json").read_text(encoding="utf-8"))["events"]
    counts = support["war_year_counts"](war, (424, 1903))

    def rows(lo, hi, state=None):
        return [(r, t, int(bool(counts[r, t]))) for r in REGIONS for t in range(lo, hi + 1)
                if state is None or bool(counts[r, t - 1]) == state]

    phase = {}
    for state in (True, False):
        calibration = rows(424, 1603, state)
        phase[str(int(state))] = scores(calibration, rows(1604, 1903, state), phase_features(counts, calibration))
    mada = json.loads((ROOT / "E-ZX02-MADA2010输入.json").read_text(encoding="utf-8"))
    climate = {(r, row[0]): v for row in mada["yearly_values"] for r, v in zip(mada["regions"], row[1:])}
    calibration = rows(1304, 1603)
    features, coefs = path_features(counts, calibration, climate)
    path = scores(calibration, rows(1604, 1903), features)
    path["calibration_contrasts"] = coefs
    print(json.dumps({
        "scope": "已见Claude初轮后的规格敏感性。固定原矩形四区和入区口径。相位分前态；仍未编码据点岁龄和史源。非独立留出。",
        "block_start_years": BLOCKS,
        "phase_by_previous_record": phase,
        "path_with_registered_trigger": path,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
