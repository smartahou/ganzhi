# -*- coding: utf-8 -*-
"""H-SW-4ST-1960-2014 西南四站空间留出：一次性独立验证（2026-12-06）

协议：research/sw4st_protocol_FROZEN_20261206.json
SHA256 44eed067790df5517a203c32a6997a7a7729946225de39a31889c9f6857ccdca

只运行一次。不得因结果修改站点/窗口/变量/方向/模型/比较族。
"""
import csv
import hashlib
import json
import math
import os
import sys
from datetime import date, timedelta

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import wuyun_liuqi_climate_20261205 as W  # noqa: E402

PROTOCOL = os.path.join(ROOT, "research", "sw4st_protocol_FROZEN_20261206.json")
OUT = os.path.join(ROOT, "research", "sw4st_holdout_results_20261206.json")
LOG = os.path.join(ROOT, "research", "sw4st_reveal_log_20261206.json")

STATIONS = [
    {"id": "CHM00056294", "name": "CHENGDU", "elev": 508.0, "group": "low"},
    {"id": "CHM00057516", "name": "CHONGQING", "elev": 416.0, "group": "low"},
    {"id": "CHM00056778", "name": "KUNMING", "elev": 1892.0, "group": "high"},
    {"id": "CHM00057816", "name": "GUIYANG", "elev": 1223.0, "group": "high"},
]
YEARS = list(range(1960, 2015))
BRANCH = "子丑寅卯辰巳午未申酉戌亥"
STEM = "甲乙丙丁戊己庚辛壬癸"
TEMP_SCORE = {"少阴君火": 1, "少阳相火": 1, "太阴湿土": 0,
              "厥阴风木": 0, "阳明燥金": -1, "太阳寒水": -1}
PRCP_SCORE = {"太阴湿土": 1, "太阳寒水": 1, "阳明燥金": -1,
              "少阴君火": -1, "少阳相火": -1, "厥阴风木": 0}
RNG = np.random.RandomState(20261206)
N_PERM = 10000
N_BOOT = 10000
BLOCK = 5


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_station(sid):
    tavg, prcp, tmax, tmin = {}, {}, {}, {}
    path = os.path.join(ROOT, "data", sid + ".csv")
    with open(path, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            ds = x["DATE"]
            if ds < "1959-12-01" or ds > "2015-01-31":
                continue
            y, m, d = map(int, ds.split("-"))
            for col, out in (("TAVG", tavg), ("PRCP", prcp),
                             ("TMAX", tmax), ("TMIN", tmin)):
                if not x.get(col, "").strip():
                    continue
                attrs = x[col + "_ATTRIBUTES"].split(",")
                q = attrs[1].strip() if len(attrs) > 1 else ""
                if q:
                    continue
                out[(y, m, d)] = int(x[col]) / 10.0
    return {"tavg": tavg, "prcp": prcp, "tmax": tmax, "tmin": tmin}


def mean_seg(data, start, end):
    cur, vals, total = start, [], 0
    while cur < end:
        total += 1
        v = data.get((cur.year, cur.month, cur.day))
        if v is not None:
            vals.append(v)
        cur += timedelta(days=1)
    if not vals or total == 0 or len(vals) / total < 0.8:
        return None, len(vals), total
    return float(np.mean(vals)), len(vals), total


def term(y, idx):
    return W.term_date(y, idx)


def window_series(stations, kind, var):
    """返回 {station: [(year, value, coverage)]}，缺测为 None。"""
    out = {}
    for st in stations:
        data = st["data"][var]
        vals = []
        for y in YEARS:
            if kind == "summer":
                a, b = date(y, 6, 1), date(y, 9, 1)
            elif kind == "winter":
                a, b = term(y, 22), term(y, 2)
            elif kind == "upper":
                a, b = term(y - 1, 2), term(y, 14)
            elif kind == "lower":
                a, b = term(y, 14), term(y, 2)
            else:
                raise ValueError(kind)
            v, n, tot = mean_seg(data, a, b)
            vals.append({"year": y, "value": v, "n": n, "total": tot,
                         "coverage": n / tot if tot else None})
        out[st["id"]] = vals
    return out


def detrend_station(vals):
    pairs = [(r["year"], r["value"]) for r in vals if r["value"] is not None]
    if len(pairs) < 5:
        return {r["year"]: None for r in vals}
    x = np.array([p[0] for p in pairs], float)
    v = np.array([p[1] for p in pairs], float)
    b = np.polyfit(x, v, 1)
    res = {int(y): float(vv - np.polyval(b, y)) for y, vv in pairs}
    return {r["year"]: res.get(r["year"]) for r in vals}


def regional_series(station_anom):
    """station_anom: {sid: {year: residual}} -> list of yearly dict."""
    rows = []
    for y in YEARS:
        vals = [d[y] for d in station_anom.values() if d.get(y) is not None]
        rows.append({"year": y, "value": float(np.mean(vals)) if len(vals) >= 2 else None,
                     "n_stations": len(vals)})
    return rows


def ols_hac(x, y, L=3):
    X = np.column_stack([np.ones(len(x)), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    XtX_inv = np.linalg.inv(X.T @ X)
    S = (X * (e ** 2)[:, None]).T @ X
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        A = (X[l:] * (e[l:] * e[:-l])[:, None]).T @ X[:-l]
        S += w * (A + A.T)
    cov = XtX_inv @ S @ XtX_inv
    se = np.sqrt(np.diag(cov))
    t = beta[1] / se[1] if se[1] > 0 else 0.0
    p = 2 * stats.t.sf(abs(t), len(y) - 2)
    return {"beta": float(beta[1]), "se": float(se[1]), "t": float(t), "p": float(p),
            "n": int(len(y))}


def cluster_ols(X, y, groups):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    XtX_inv = np.linalg.inv(X.T @ X)
    meat = np.zeros((X.shape[1], X.shape[1]))
    ug = np.unique(groups)
    for g in ug:
        Xg = X[groups == g]
        eg = e[groups == g]
        s = Xg.T @ eg
        meat += np.outer(s, s)
    G, N, K = len(ug), len(y), X.shape[1]
    cov = XtX_inv @ meat @ XtX_inv * (G / (G - 1)) * ((N - 1) / (N - K))
    se = np.sqrt(np.diag(cov))
    return beta, se, cov


def block_indices(n, block=BLOCK):
    nb = int(math.ceil(n / block))
    starts = RNG.randint(0, n, nb)
    idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
    return idx


def boot_indicator(years, values, ind, n_boot=N_BOOT):
    """year-level 3-param OLS; block bootstrap of beta_ind."""
    y = np.array(values, float)
    t = np.array(years, float) - 1987.0
    d = np.array(ind, float)
    ok = ~np.isnan(y)
    y, t, d = y[ok], t[ok], d[ok]
    X = np.column_stack([np.ones(len(y)), t, d])
    obs = np.linalg.lstsq(X, y, rcond=None)[0][2]
    vals = []
    n = len(y)
    for _ in range(n_boot):
        idx = block_indices(n)
        Xb, yb = X[idx], y[idx]
        try:
            vals.append(float(np.linalg.lstsq(Xb, yb, rcond=None)[0][2]))
        except np.linalg.LinAlgError:
            pass
    vals = np.array(vals)
    return {"effect": float(obs), "ci95": [float(np.percentile(vals, 2.5)),
                                            float(np.percentile(vals, 97.5))],
            "ci90": [float(np.percentile(vals, 5)), float(np.percentile(vals, 95))]}


def perm_indicator(years, values, ind, n_perm=N_PERM):
    y = np.array(values, float)
    d = np.array(ind, float)
    yr = np.array(years, float)
    ok = ~np.isnan(y)
    y, d, yr = y[ok], d[ok], yr[ok]
    t = yr - 1987.0
    X = np.column_stack([np.ones(len(y)), t, d])
    obs = np.linalg.lstsq(X, y, rcond=None)[0][2]
    cnt = 0
    for _ in range(n_perm):
        dp = RNG.permutation(d)
        Xp = np.column_stack([np.ones(len(y)), t, dp])
        b = np.linalg.lstsq(Xp, y, rcond=None)[0][2]
        if abs(b) >= abs(obs) - 1e-12:
            cnt += 1
    return {"effect": float(obs), "p_perm": (cnt + 1) / (n_perm + 1),
            "n_perm": n_perm}


def loo_cv_year(years, values, design_fn):
    """按年留一：训练其它年，预测留出年；返回 RMSE。"""
    years = np.array(years, int)
    values = np.array(values, float)
    ok = ~np.isnan(values)
    years, values = years[ok], values[ok]
    errs = []
    for y in np.unique(years):
        test = years == y
        train = ~test
        if train.sum() < 5 or test.sum() == 0:
            continue
        Xtr = design_fn(years[train], values[train])
        Xte = design_fn(years[test], values[test])
        beta = np.linalg.lstsq(Xtr, values[train], rcond=None)[0]
        errs.extend((values[test] - Xte @ beta).tolist())
    return float(np.sqrt(np.mean(np.square(errs)))) if errs else None


def loo_cv_stacked(years, values, X):
    """按年留一的预计算设计矩阵版本；每年可含两个半年。"""
    years = np.array(years, int)
    values = np.array(values, float)
    errs = []
    for y in np.unique(years):
        test = years == y
        train = ~test
        if train.sum() < 5 or test.sum() == 0:
            continue
        beta = np.linalg.lstsq(X[train], values[train], rcond=None)[0]
        errs.extend((values[test] - X[test] @ beta).tolist())
    return float(np.sqrt(np.mean(np.square(errs)))) if errs else None


def aic_bic(y, X):
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ beta
    n, k = X.shape
    sse = float(np.sum(e ** 2))
    ll = n * math.log(sse / n) if sse > 0 else -1e9
    return {"aic": ll + 2 * k, "bic": ll + k * math.log(n), "k": k, "sse": sse}


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        val = min(1.0, (m - rank) * pvals[i])
        val = max(val, prev)
        adj[i] = val
        prev = val
    return adj


def label(effect, ci90, p_holm, expected, margin):
    lo, hi = ci90
    if expected > 0:
        if lo > 0 and p_holm < 0.05:
            return "supported"
        if hi < 0 and p_holm < 0.05:
            return "opposed"
    else:
        if hi < 0 and p_holm < 0.05:
            return "supported"
        if lo > 0 and p_holm < 0.05:
            return "opposed"
    if lo > -margin and hi < margin:
        return "equivalent"
    return "insufficient"


def main():
    protocol_hash = sha256_file(PROTOCOL)
    script_hash = sha256_file(os.path.abspath(__file__))
    stations = []
    for st in STATIONS:
        s = dict(st)
        s["data"] = load_station(st["id"])
        stations.append(s)

    # ---------- 窗口序列 ----------
    series = {}
    for var in ("tavg", "prcp"):
        for kind in ("summer", "winter", "upper", "lower"):
            raw = window_series(stations, kind, var)
            anom = {sid: detrend_station(v) for sid, v in raw.items()}
            series[(var, kind)] = {"raw": raw, "anom": anom}

    qc = {}
    for st in stations:
        sid = st["id"]
        qc[sid] = {}
        for var in ("tavg", "prcp"):
            for kind in ("summer", "winter", "upper", "lower"):
                vals = series[(var, kind)]["raw"][sid]
                valid = [r for r in vals if r["value"] is not None]
                qc[sid][f"{var}_{kind}"] = {
                    "valid_years": len(valid),
                    "mean_coverage": float(np.mean([r["coverage"] for r in valid])) if valid else None,
                }

    # ---------- 区域序列 ----------
    reg = {}
    for var in ("tavg", "prcp"):
        for kind in ("summer", "winter", "upper", "lower"):
            reg[(var, kind)] = regional_series(series[(var, kind)]["anom"])

    # ---------- 暴露 ----------
    gz = {y: W.gan_zhi(y) for y in YEARS}
    tianfu = [y for y in YEARS if gz[y] in ("戊子", "戊午", "戊寅", "戊申")]
    tianxing = [y for y in YEARS if gz[y] in ("戊辰", "戊戌")]
    wuyears = [y for y in YEARS if gz[y][0] == "戊"]
    bing = [y for y in YEARS if gz[y][0] == "丙"]

    # ---------- P02 ----------
    summer_rows = [r for r in reg[("tavg", "summer")] if r["value"] is not None]
    summer_years = [r["year"] for r in summer_rows]
    summer = [r["value"] for r in summer_rows]
    # P02a：天符 vs 非戊年；排除天刑/其它戊年，避免与 P02b 重复
    p02a_keep = [(y, v) for y, v in zip(summer_years, summer)
                 if (y in tianfu) or (y not in wuyears)]
    p02a_years = [p[0] for p in p02a_keep]
    p02a_vals = [p[1] for p in p02a_keep]
    p02a_ind = [1.0 if y in tianfu else 0.0 for y in p02a_years]
    p02a = {**perm_indicator(p02a_years, p02a_vals, p02a_ind),
            **boot_indicator(p02a_years, p02a_vals, p02a_ind)}
    p02a["reg_hac"] = ols_hac(np.array(p02a_ind, float), np.array(p02a_vals, float))
    p02a["n_tianfu"] = len(tianfu)
    p02a["n_nonwu"] = sum(1 for y in p02a_years if y not in wuyears)

    # 天符 vs 天刑：仅 5 个戊年，精确枚举 5 种“哪一年为天刑”
    wu_pairs = [(y, v) for y, v in zip(summer_years, summer) if y in wuyears and v is not None]
    wu_vals = [v for _, v in wu_pairs]
    tf_vals = [v for y, v in wu_pairs if y in tianfu]
    tx_vals = [v for y, v in wu_pairs if y in tianxing]
    p02b_effect = float(np.mean(tf_vals) - np.mean(tx_vals)) if tf_vals and tx_vals else None
    p02b_p = None
    if len(wu_vals) == 5 and p02b_effect is not None:
        obs_abs = abs(p02b_effect)
        cnt = 0
        for i in range(5):
            rest = [wu_vals[j] for j in range(5) if j != i]
            stat = abs(float(np.mean(rest) - wu_vals[i]))
            if stat >= obs_abs - 1e-12:
                cnt += 1
        p02b_p = cnt / 5.0

    # 站级一致性：P02a（天符 vs 非戊）与 P02b（天符 vs 天刑）
    p02_station_a, p02_station_b = {}, {}
    for st in stations:
        sid = st["id"]
        d = series[("tavg", "summer")]["anom"][sid]
        tf_s = [d[y] for y in tianfu if d.get(y) is not None]
        nonwu_s = [d[y] for y in YEARS if y not in wuyears and d.get(y) is not None]
        tx_s = [d[y] for y in tianxing if d.get(y) is not None]
        p02_station_a[sid] = {
            "tianfu_mean": float(np.mean(tf_s)) if tf_s else None,
            "nonwu_mean": float(np.mean(nonwu_s)) if nonwu_s else None,
            "diff": float(np.mean(tf_s) - np.mean(nonwu_s)) if tf_s and nonwu_s else None,
        }
        p02_station_b[sid] = {
            "tianfu_mean": float(np.mean(tf_s)) if tf_s else None,
            "tianxing_mean": float(np.mean(tx_s)) if tx_s else None,
            "diff": float(np.mean(tf_s) - np.mean(tx_s)) if tf_s and tx_s else None,
        }

    # P02 周期基准（探索，不入确认族）
    def design_harmonic(period):
        def f(years, values):
            y = np.asarray(years, float)
            t = y - 1987.0
            return np.column_stack([np.ones(len(y)), t,
                                    np.sin(2 * np.pi * y / period),
                                    np.cos(2 * np.pi * y / period)])
        return f

    def design_exposure(years, values):
        y = np.asarray(years, float)
        t = y - 1987.0
        d = np.array([1.0 if yy in tianfu else 0.0 for yy in years], float)
        return np.column_stack([np.ones(len(y)), t, d])

    p02_baseline = {
        "P02_tianfu": loo_cv_year(p02a_years, p02a_vals, design_exposure),
        "H5": loo_cv_year(p02a_years, p02a_vals, design_harmonic(5)),
        "H10": loo_cv_year(p02a_years, p02a_vals, design_harmonic(10)),
        "H60": loo_cv_year(p02a_years, p02a_vals, design_harmonic(60)),
        "note": "探索性；不进入 Holm 族，不用于挽救 P02。",
    }

    # ---------- P03 ----------
    winter_rows = [r for r in reg[("tavg", "winter")] if r["value"] is not None]
    winter_years = [r["year"] for r in winter_rows]
    winter = [r["value"] for r in winter_rows]
    ind_bing = [1.0 if y in bing else 0.0 for y in winter_years]
    p03 = {**perm_indicator(winter_years, winter, ind_bing),
           **boot_indicator(winter_years, winter, ind_bing)}
    p03["reg_hac"] = ols_hac(np.array(ind_bing, float), np.array(winter, float))
    p03_station = {}
    for st in stations:
        sid = st["id"]
        d = series[("tavg", "winter")]["anom"][sid]
        vals = [d[y] for y in bing if d.get(y) is not None]
        others = [d[y] for y in winter_years if y not in bing and d.get(y) is not None]
        p03_station[sid] = {
            "bing_mean": float(np.mean(vals)) if vals else None,
            "nonbing_mean": float(np.mean(others)) if others else None,
            "diff": float(np.mean(vals) - np.mean(others)) if vals and others else None,
        }

    # ---------- P07 ----------
    up = [r["value"] for r in reg[("tavg", "upper")]]
    lo = [r["value"] for r in reg[("tavg", "lower")]]
    up_years = [r["year"] for r in reg[("tavg", "upper")]]
    lo_years = [r["year"] for r in reg[("tavg", "lower")]]
    half_rows = []
    for y, u, l in zip(up_years, up, lo):
        if u is None or l is None:
            continue
        g = gz[y]
        sit = W.SITIAN[g[1]]
        zai = W.ZAIQUAN[sit]
        half_rows.append({"year": y, "gz": g, "sitian": sit, "zaiquan": zai,
                          "upper": u, "lower": l,
                          "S": TEMP_SCORE[sit], "Z": TEMP_SCORE[zai],
                          "pair": BRANCH.index(g[1]) % 6})

    hy = np.array([r["year"] for r in half_rows], int)
    hup = np.array([r["upper"] for r in half_rows], float)
    hlo = np.array([r["lower"] for r in half_rows], float)
    S = np.array([r["S"] for r in half_rows], float)
    Z = np.array([r["Z"] for r in half_rows], float)
    pair = np.array([r["pair"] for r in half_rows], int)
    n_year = len(hy)
    yy = np.concatenate([hy, hy])
    yv = np.concatenate([hup, hlo])
    lower = np.concatenate([np.zeros(n_year), np.ones(n_year)])
    Sx = np.concatenate([S, np.zeros(n_year)])
    Zx = np.concatenate([np.zeros(n_year), Z])
    A = np.concatenate([(S + Z) / 2, (S + Z) / 2])
    t = yy - 1987.0
    groups = yy

    designs = {
        "M0": np.column_stack([np.ones(len(yv)), t]),
        "M1": np.column_stack([np.ones(len(yv)), t, lower]),
        "M2": np.column_stack([np.ones(len(yv)), t, lower, Sx]),
        "M3": np.column_stack([np.ones(len(yv)), t, lower, Zx]),
        "M4": np.column_stack([np.ones(len(yv)), t, lower, Sx, Zx]),
        "M5": np.column_stack([np.ones(len(yv)), t, lower, A]),
    }
    p07_models = {}
    for name, X in designs.items():
        beta, se, cov = cluster_ols(X, yv, groups)
        p07_models[name] = {
            "beta": [float(b) for b in beta],
            "se": [float(s) for s in se],
            "aic_bic": aic_bic(yv, X),
            "loo_rmse": loo_cv_stacked(yy, yv, X),
        }
    # M4 系数（S 上/ Z 下）
    X4 = designs["M4"]
    b4, se4, _ = cluster_ols(X4, yv, groups)
    p07_coef = {
        "b_S_upper": {"beta": float(b4[3]), "se": float(se4[3]),
                      "t": float(b4[3] / se4[3]) if se4[3] > 0 else 0.0,
                      "p": float(2 * stats.t.sf(abs(b4[3] / se4[3]), n_year - 2)) if se4[3] > 0 else 1.0},
        "b_Z_lower": {"beta": float(b4[4]), "se": float(se4[4]),
                      "t": float(b4[4] / se4[4]) if se4[4] > 0 else 0.0,
                      "p": float(2 * stats.t.sf(abs(b4[4] / se4[4]), n_year - 2)) if se4[4] > 0 else 1.0},
    }

    # 6 个独立配置的精确旋转
    pair_vals = {}
    for pi in range(6):
        rows = [r for r in half_rows if r["pair"] == pi]
        if rows:
            pair_vals[pi] = (rows[0]["S"], rows[0]["Z"])
    rot = []
    D = hlo - hup
    for k in range(6):
        S_k = np.array([pair_vals[(pi + k) % 6][0] for pi in pair], float)
        Z_k = np.array([pair_vals[(pi + k) % 6][1] for pi in pair], float)
        Sxk = np.concatenate([S_k, np.zeros(n_year)])
        Zxk = np.concatenate([np.zeros(n_year), Z_k])
        Xk = np.column_stack([np.ones(len(yv)), t, lower, Sxk, Zxk])
        bk = np.linalg.lstsq(Xk, yv, rcond=None)[0]
        # D ~ (Z-S)
        xD = Z_k - S_k
        bD = float(np.dot(xD - xD.mean(), D - D.mean()) / np.dot(xD - xD.mean(), xD - xD.mean()))
        matches = int(np.sum(np.sign(D) == np.sign(xD)))
        rot.append({"k": k, "b_S": float(bk[3]), "b_Z": float(bk[4]),
                    "b_D": bD, "sign_matches": matches})

    def p_rot(key, obs):
        return float(sum(1 for r in rot if abs(r[key]) >= abs(obs) - 1e-12) / len(rot))

    p07_rotation = {
        "n_independent_configs": len(pair_vals),
        "configs": {str(k): {"S": v[0], "Z": v[1], "n_years": sum(1 for r in half_rows if r["pair"] == k)}
                    for k, v in pair_vals.items()},
        "min_two_sided_p": 1.0 / len(pair_vals),
        "min_p_note": "6 个独立配置，精确旋转最小双侧 p=1/6≈0.167；12 相位含重复，不得当独立检验。",
        "p_S": p_rot("b_S", b4[3]),
        "p_Z": p_rot("b_Z", b4[4]),
        "p_D": p_rot("b_D", rot[0]["b_D"]),
        "p_sign": float(sum(1 for r in rot if r["sign_matches"] >= rot[0]["sign_matches"]) / len(rot)),
        "observed": rot[0],
        "rotations": rot,
    }
    # bootstrap M4
    boot_S, boot_Z = [], []
    for _ in range(N_BOOT):
        idx = block_indices(n_year)
        # 按年重采样，两个半年一起进入
        sel = np.concatenate([idx, idx + n_year])
        Xb, yb = X4[sel], yv[sel]
        try:
            bb = np.linalg.lstsq(Xb, yb, rcond=None)[0]
            boot_S.append(float(bb[3]))
            boot_Z.append(float(bb[4]))
        except np.linalg.LinAlgError:
            pass
    p07_coef["b_S_upper"]["ci95"] = [float(np.percentile(boot_S, 2.5)), float(np.percentile(boot_S, 97.5))]
    p07_coef["b_S_upper"]["ci90"] = [float(np.percentile(boot_S, 5)), float(np.percentile(boot_S, 95))]
    p07_coef["b_Z_lower"]["ci95"] = [float(np.percentile(boot_Z, 2.5)), float(np.percentile(boot_Z, 97.5))]
    p07_coef["b_Z_lower"]["ci90"] = [float(np.percentile(boot_Z, 5)), float(np.percentile(boot_Z, 95))]

    # P07 降水（次要）
    up_p = [r["value"] for r in reg[("prcp", "upper")]]
    lo_p = [r["value"] for r in reg[("prcp", "lower")]]
    hp = []
    for y, u, l in zip(up_years, up_p, lo_p):
        if u is None or l is None:
            continue
        g = gz[y]
        sit = W.SITIAN[g[1]]
        zai = W.ZAIQUAN[sit]
        hp.append((u, l, PRCP_SCORE[sit], PRCP_SCORE[zai]))
    if len(hp) > 20:
        hup_p = np.array([x[0] for x in hp]); hlo_p = np.array([x[1] for x in hp])
        Sp = np.array([x[2] for x in hp]); Zp = np.array([x[3] for x in hp])
        npy = len(hp)
        yvp = np.concatenate([hup_p, hlo_p])
        Sxp = np.concatenate([Sp, np.zeros(npy)])
        Zxp = np.concatenate([np.zeros(npy), Zp])
        X4p = np.column_stack([np.ones(len(yvp)), np.tile(np.arange(npy), 2),
                               np.concatenate([np.zeros(npy), np.ones(npy)]), Sxp, Zxp])
        b4p = np.linalg.lstsq(X4p, yvp, rcond=None)[0]
        p07_precip = {"b_S_upper": float(b4p[3]), "b_Z_lower": float(b4p[4]),
                      "n_years": npy, "note": "次要终点；不进入 Holm 族。"}
    else:
        p07_precip = None

    # ---------- P10 ----------
    high = {st["id"]: (1.0 if st["group"] == "high" else 0.0) for st in stations}
    winter_anom = series[("tavg", "winter")]["anom"]
    panel_years = [y for y in YEARS
                   if all(winter_anom[st["id"]].get(y) is not None for st in stations)]
    Ymat = np.array([[winter_anom[st["id"]][y] for y in panel_years] for st in stations], float)
    Xmat = np.array([[high[st["id"]] * (1.0 if y in bing else 0.0) for y in panel_years]
                     for st in stations], float)
    # 双向去均值（平衡面板）
    Yd = Ymat - Ymat.mean(axis=1, keepdims=True) - Ymat.mean(axis=0, keepdims=True) + Ymat.mean()
    Xd = Xmat - Xmat.mean(axis=1, keepdims=True) - Xmat.mean(axis=0, keepdims=True) + Xmat.mean()
    beta10 = float(np.sum(Xd * Yd) / np.sum(Xd * Xd))
    e10 = Yd - beta10 * Xd
    score = np.sum(Xd * e10, axis=0)
    G = len(panel_years)
    se10 = float(np.sqrt(np.sum(score ** 2) / (np.sum(Xd ** 2) ** 2) * (G / (G - 1))))
    p10 = {"beta": beta10, "se": se10,
           "t": float(beta10 / se10) if se10 > 0 else None,
           "p": float(2 * stats.t.sf(abs(beta10 / se10), G - 1)) if se10 > 0 else None,
           "n_years": G, "n_obs": int(Ymat.size),
           "note": "探索性；海拔与纬度/距海共变；不进入 Holm 族。"}
    boots = []
    for _ in range(N_BOOT):
        idx = RNG.randint(0, G, G)
        yb = Ymat[:, idx]; xb = Xmat[:, idx]
        yd = yb - yb.mean(axis=1, keepdims=True) - yb.mean(axis=0, keepdims=True) + yb.mean()
        xd = xb - xb.mean(axis=1, keepdims=True) - xb.mean(axis=0, keepdims=True) + xb.mean()
        den = np.sum(xd * xd)
        if den > 1e-12:
            boots.append(float(np.sum(xd * yd) / den))
    p10["ci95"] = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    p10["ci90"] = [float(np.percentile(boots, 5)), float(np.percentile(boots, 95))]
    p10_station = {}
    for st in stations:
        sid = st["id"]
        d = winter_anom[sid]
        vals = [d[y] for y in bing if d.get(y) is not None]
        others = [d[y] for y in YEARS if y not in bing and d.get(y) is not None]
        p10_station[sid] = {"group": st["group"],
                            "bing_mean": float(np.mean(vals)) if vals else None,
                            "nonbing_mean": float(np.mean(others)) if others else None,
                            "diff": float(np.mean(vals) - np.mean(others)) if vals and others else None}

    # ---------- Holm ----------
    pvals = [p02a["p_perm"], p03["p_perm"], p07_rotation["p_S"], p07_rotation["p_Z"]]
    holm_adj = holm(pvals)
    p02a["p_holm"] = holm_adj[0]
    p03["p_holm"] = holm_adj[1]
    p07_rotation["p_S_holm"] = holm_adj[2]
    p07_rotation["p_Z_holm"] = holm_adj[3]

    # ---------- 判定 ----------
    p02a["label"] = label(p02a["effect"], p02a["ci90"], p02a["p_holm"], +1, 0.3)
    p03["label"] = label(p03["effect"], p03["ci90"], p03["p_holm"], -1, 0.3)
    p07_ok = (p07_coef["b_S_upper"]["beta"] > 0 and p07_coef["b_Z_lower"]["beta"] > 0
              and (p07_coef["b_S_upper"]["ci90"][0] > 0 or p07_coef["b_Z_lower"]["ci90"][0] > 0)
              and p07_models["M4"]["loo_rmse"] is not None
              and p07_models["M4"]["loo_rmse"] < p07_models["M5"]["loo_rmse"]
              and p07_models["M4"]["loo_rmse"] < p07_models["M1"]["loo_rmse"])
    p07_label = "directional_consistent_but_min_p_limits_confirmation" if p07_ok else "insufficient_or_not_supported"
    p10_label = "exploratory"
    p02b_label = "not_estimable_n_tianxing_1"

    # ---------- 结论回答 ----------
    conclusions = {
        "q1_beijing_replication": {
            "beijing_reference": "P02 天符-天刑 +0.35°C (p=0.536)；P03 冬季 -0.03°C (p≈0.868)；P07 大暑 β=0.172 (p=0.089, perm 0.333)。",
            "sw_p02a_effect": p02a["effect"],
            "sw_p03_effect": p03["effect"],
            "sw_p07_bS": p07_coef["b_S_upper"]["beta"],
            "sw_p07_bZ": p07_coef["b_Z_lower"]["beta"],
            "answer": "见各检验判定；负结果是否复制按方向与区间判断，不以站点显著性计数。"
        },
        "q2_traditional_increment": {
            "p07_loo": {k: v["loo_rmse"] for k, v in p07_models.items()},
            "p02_baseline_loo": p02_baseline,
            "answer": "P07 以 M4 vs M5/M1 的按年 LOO-CV 判断；P02 的周期基准为探索性。"
        },
        "q3_geographic_basis": {
            "text": "《素问·五常政大论》：地有高下，气有温凉，高者气寒，下者气热；王冰注限定中原地形。",
            "empirical": p10,
            "answer": "有独立原典依据，但本轮 P10 仅探索，不作确认。"
        },
        "q4_reproducible_conditional_effect": {
            "p07": p07_label,
            "p10": p10_label,
            "answer": "P07 受 6 配置最小 p=0.167 限制；P10 功效极低；不宣称可重复条件效应。"
        },
        "q5_decision": {
            "P02a": p02a["label"],
            "P02b_P06": p02b_label,
            "P03": p03["label"],
            "P07": p07_label,
            "P10": p10_label
        }
    }

    out = {
        "meta": {
            "date": "2026-12-06", "batch": "20261206_r3",
            "experiment_id": "H-SW-4ST-1960-2014",
            "protocol_sha256": protocol_hash,
            "commitment_protocol_sha256": "44eed067790df5517a203c32a6997a7a7729946225de39a31889c9f6857ccdca",
            "script": "tools/sw4st_holdout_20261206.py",
            "script_sha256": script_hash,
            "status": "ONE_SHOT_REVEALED",
            "note": "空间留出；四站共享年份暴露；不是四组独立年份。"
        },
        "qc": qc,
        "exposures": {"tianfu": tianfu, "tianxing": tianxing, "wuyears": wuyears, "bing": bing},
        "regional": {
            "tavg_summer": reg[("tavg", "summer")],
            "tavg_winter": reg[("tavg", "winter")],
            "tavg_upper": reg[("tavg", "upper")],
            "tavg_lower": reg[("tavg", "lower")],
            "prcp_upper": reg[("prcp", "upper")],
            "prcp_lower": reg[("prcp", "lower")],
        },
        "P02": {"a": p02a,
                "b": {"effect_tianfu_minus_tianxing": p02b_effect,
                       "n_tianfu": len(tf_vals), "n_tianxing": len(tx_vals),
                       "p_exact_5_assignments": p02b_p,
                       "label": p02b_label},
                "station_a_tianfu_vs_nonwu": p02_station_a,
                "station_b_tianfu_vs_tianxing": p02_station_b,
                "baseline_exploratory": p02_baseline},
        "P03": {"test": p03, "station": p03_station},
        "P07": {"n_years": n_year, "coef": p07_coef, "models": p07_models,
                "rotation": p07_rotation, "precip_secondary": p07_precip,
                "label": p07_label,
                "note": "有效配置仅 6 个；按年 LOO-CV 为主；不得用 12 相位重复或 0.05 阈值宣称显著。"},
        "P10": {"test": p10, "station": p10_station, "panel_years": panel_years,
                "label": p10_label},
        "holm_family": {"pvalues": pvals, "adjusted": holm_adj,
                        "tests": ["P02a", "P03", "P07_S", "P07_Z"]},
        "conclusions": conclusions,
        "caveats": [
            "西南四站与北京共享同一年运气暴露；空间留出不增加独立年份。",
            "天刑戊年窗口内仅 1 年（1988），P02b/P06 不可估计。",
            "站点迁移、观测方式变化、城市热岛未逐条校正。",
            "P10 海拔与纬度/距海共变，不能单独归因海拔。",
            "P07 只有 6 个独立配置，最小双侧 p=0.167；任何显著说法均不成立。",
            "P02 的周期基准为冻结后探索性分析，不进入确认族。"
        ]
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    with open(LOG, "w", encoding="utf-8") as f:
        json.dump({"date": "2026-12-06", "experiment": "H-SW-4ST-1960-2014",
                   "protocol_sha256": protocol_hash, "script_sha256": script_hash,
                   "runs": 1, "output": OUT,
                   "note": "首次也是唯一一次揭晓；技术错误只修实现不改方案。"},
                  f, ensure_ascii=False, indent=1)

    # 控制台摘要（ASCII 安全）
    print("protocol", protocol_hash[:16], "script", script_hash[:16])
    print("P02a", round(p02a["effect"], 3), p02a["ci95"], "p", round(p02a["p_perm"], 4), p02a["label"])
    print("P02b", p02b_effect, "n_tx", len(tx_vals), p02b_label)
    print("P03", round(p03["effect"], 3), p03["ci95"], "p", round(p03["p_perm"], 4), p03["label"])
    print("P07 bS", round(p07_coef["b_S_upper"]["beta"], 3), p07_coef["b_S_upper"]["ci95"],
          "bZ", round(p07_coef["b_Z_lower"]["beta"], 3), p07_coef["b_Z_lower"]["ci95"],
          "pS", p07_rotation["p_S"], "pZ", p07_rotation["p_Z"], p07_label)
    print("P07 LOO", {k: (round(v["loo_rmse"], 4) if v["loo_rmse"] else None) for k, v in p07_models.items()})
    print("P10", round(p10["beta"], 3), p10["ci95"], "n", p10["n_years"], p10_label)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
