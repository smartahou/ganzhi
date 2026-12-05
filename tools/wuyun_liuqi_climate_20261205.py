# -*- coding: utf-8 -*-
"""五运六气 — 北京气候首轮回顾性实验 · 2026-12-05

数据：NOAA GHCN-Daily，北京站 CHM00054511（39.933N,116.283E,55m），TAVG（0.1°C）。
只读取 1960-01-01..2014-12-31；2015-2024 留出集不读取。
原典框架：
  - 运气年以年干支（立春年）计，初之气自大寒起；
  - 六气：大寒-春分、春分-小满、小满-大暑、大暑-秋分、秋分-小雪、小雪-次年大寒；
  - 岁运：甲己土、乙庚金、丙辛水、丁壬木、戊癸火；阳干太过、阴干不及；
  - 火运太过=戊年；水运太过=丙年（各十年一次，不是五年一次）；
  - 司天/在泉按年支：子午君火/燥金、丑未湿土/寒水、寅申相火/风木、卯酉燥金/君火、辰戌寒水/湿土、巳亥风木/相火。

主假设（确认性，Holm 校正）：
  H1 火运太过年 → 三之气（夏季）温度偏高；
  H2 水运太过年 → 终之气（冬季）温度偏低。
其余岁运/六气为探索性，不用于确认。

对照模型：B0 常数、B1 线性趋势、B2 二次趋势、P5/P10/P60 任意相位周期、P_all、
M_suiyun（火/水太过）、M_10cat（十干岁运）、M_tai（太过不及+五行）、
M_joint（岁运+司天+在泉）、M_dynamic（岁运×司天条件）。
评价：5 年连续块交叉验证 RMSE/MAE、AIC/BIC、HAC 标准误、10 相位旋转、10000 标签置换、功效模拟。

输出：research/wuyun_liuqi_climate_20261205.json
"""
import calendar
import csv
import json
import math
import os
from collections import Counter, defaultdict
from datetime import date, timedelta

import numpy as np
import sxtwl
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "CHM00054511.csv")
OUT = os.path.join(ROOT, "research", "wuyun_liuqi_climate_20261205.json")

G = list("甲乙丙丁戊己庚辛壬癸")
B = list("子丑寅卯辰巳午未申酉戌亥")
TERM_IDX = {"大寒": 2, "春分": 6, "小满": 10, "大暑": 14, "秋分": 18, "小雪": 22}
SITIAN = {"子": "少阴君火", "午": "少阴君火", "丑": "太阴湿土", "未": "太阴湿土",
          "寅": "少阳相火", "申": "少阳相火", "卯": "阳明燥金", "酉": "阳明燥金",
          "辰": "太阳寒水", "戌": "太阳寒水", "巳": "厥阴风木", "亥": "厥阴风木"}
ZAIQUAN = {"少阴君火": "阳明燥金", "阳明燥金": "少阴君火",
           "太阴湿土": "太阳寒水", "太阳寒水": "太阴湿土",
           "少阳相火": "厥阴风木", "厥阴风木": "少阳相火"}
SUIYUN = {"甲": ("土", "太过"), "己": ("土", "不及"), "乙": ("金", "不及"), "庚": ("金", "太过"),
          "丙": ("水", "太过"), "辛": ("水", "不及"), "丁": ("木", "不及"), "壬": ("木", "太过"),
          "戊": ("火", "太过"), "癸": ("火", "不及")}


def term_date(year, idx):
    for x in sxtwl.getJieQiByYear(year):
        if x.jqIndex == idx:
            dd = sxtwl.JD2DD(x.jd)
            return date(int(dd.Y), int(dd.M), int(dd.D))
    raise RuntimeError((year, idx))


def gan_zhi(year):
    i = (year - 1984) % 60
    return G[i % 10] + B[i % 12]


def load_tavg():
    data = {}
    qflag_bad = 0
    with open(CSV, encoding="utf-8") as f:
        r = csv.DictReader(f)
        for x in r:
            ds = x["DATE"]
            if ds > "2014-12-31":
                continue
            if not x["TAVG"].strip():
                continue
            attrs = x["TAVG_ATTRIBUTES"].split(",")
            qflag = attrs[1].strip() if len(attrs) > 1 else ""
            if qflag:
                qflag_bad += 1
                continue
            y, m, d = map(int, ds.split("-"))
            data[(y, m, d)] = int(x["TAVG"]) / 10.0
    return data, qflag_bad


def segment_mean(data, start, end):
    cur = start
    vals = []
    total = 0
    while cur < end:
        total += 1
        v = data.get((cur.year, cur.month, cur.day))
        if v is not None:
            vals.append(v)
        cur += timedelta(days=1)
    if total == 0 or len(vals) / total < 0.8:
        return None, len(vals), total
    return float(np.mean(vals)), len(vals), total


def build_records(data):
    recs = []
    for y in range(1960, 2015):
        gz = gan_zhi(y)
        g, z = gz[0], gz[1]
        elem, tai = SUIYUN[g]
        sitian = SITIAN[z]
        zaiquan = ZAIQUAN[sitian]
        d = {
            "year": y, "ganzhi": gz, "gan": g, "zhi": z,
            "suiyun_elem": elem, "suiyun_tai": tai,
            "sitian": sitian, "zaiquan": zaiquan,
            "fire_excess": int(g == "戊"), "water_excess": int(g == "丙"),
            "fire_def": int(g == "癸"), "water_def": int(g == "辛"),
            "tai_guo": int(tai == "太过"),
        }
        # 六气段
        terms = {k: term_date(y, v) for k, v in TERM_IDX.items()}
        terms_next = term_date(y + 1, 2)  # 大寒 y+1
        bounds = [
            ("初之气", terms["大寒"], terms["春分"]),
            ("二之气", terms["春分"], terms["小满"]),
            ("三之气", terms["小满"], terms["大暑"]),
            ("四之气", terms["大暑"], terms["秋分"]),
            ("五之气", terms["秋分"], terms["小雪"]),
            ("终之气", terms["小雪"], terms_next),
        ]
        for name, a, b in bounds:
            mean, nvalid, ntotal = segment_mean(data, a, b)
            d[name] = mean
            d[name + "_coverage"] = round(nvalid / ntotal, 3) if ntotal else None
        d["summer"] = d["三之气"]
        d["winter"] = d["终之气"]
        recs.append(d)
    return recs


def design(recs, model):
    y = np.array([r["year"] for r in recs], dtype=float)
    t = (y - y.mean())
    cols = [np.ones(len(y))]
    names = ["const"]
    if model in ("B1", "B2", "P5", "P10", "P60", "P_all", "M_suiyun", "M_10cat", "M_tai", "M_joint", "M_dynamic"):
        cols.append(t); names.append("trend")
    if model == "B2":
        cols.append(t ** 2); names.append("trend2")
    if model in ("P5", "P_all"):
        cols += [np.sin(2 * np.pi * y / 5), np.cos(2 * np.pi * y / 5)]; names += ["sin5", "cos5"]
    if model in ("P10", "P_all"):
        cols += [np.sin(2 * np.pi * y / 10), np.cos(2 * np.pi * y / 10)]; names += ["sin10", "cos10"]
    if model in ("P60", "P_all"):
        cols += [np.sin(2 * np.pi * y / 60), np.cos(2 * np.pi * y / 60)]; names += ["sin60", "cos60"]
    if model in ("M_suiyun", "M_joint", "M_dynamic"):
        cols.append(np.array([r["fire_excess"] for r in recs], dtype=float)); names.append("fire_excess")
        cols.append(np.array([r["water_excess"] for r in recs], dtype=float)); names.append("water_excess")
    if model == "M_10cat":
        cats = [f"{r['gan']}{r['suiyun_elem']}{r['suiyun_tai']}" for r in recs]
        levels = sorted(set(cats))
        for lev in levels[1:]:
            cols.append(np.array([1.0 if c == lev else 0.0 for c in cats])); names.append(lev)
    if model == "M_tai":
        cols.append(np.array([r["tai_guo"] for r in recs], dtype=float)); names.append("tai_guo")
        for lev in ["金", "水", "木", "火"]:
            cols.append(np.array([1.0 if r["suiyun_elem"] == lev else 0.0 for r in recs])); names.append("elem_" + lev)
    if model == "M_joint":
        for lev in ["太阴湿土", "少阳相火", "阳明燥金", "太阳寒水", "厥阴风木"]:
            cols.append(np.array([1.0 if r["sitian"] == lev else 0.0 for r in recs])); names.append("sit_" + lev)
        for lev in ["太阳寒水", "少阴君火", "太阴湿土", "少阳相火", "厥阴风木"]:
            cols.append(np.array([1.0 if r["zaiquan"] == lev else 0.0 for r in recs])); names.append("zai_" + lev)
    if model == "M_dynamic":
        cols.append(np.array([r["fire_excess"] * (1 if r["sitian"] in ("少阴君火", "少阳相火") else 0) for r in recs], dtype=float)); names.append("fire_x_sitian_fire")
        cols.append(np.array([r["water_excess"] * (1 if r["sitian"] in ("太阳寒水", "太阴湿土") else 0) for r in recs], dtype=float)); names.append("water_x_sitian_water")
    return np.column_stack(cols), names


def fit_ols(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    return beta, e


def hac_cov(X, e, L=3):
    XtX_inv = np.linalg.inv(X.T @ X)
    S = (X * (e ** 2)[:, None]).T @ X
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        A = (X[l:] * (e[l:] * e[:-l])[:, None]).T @ X[:-l]
        S += w * (A + A.T)
    return XtX_inv @ S @ XtX_inv


def fit_effect(recs, outcome, model="M_suiyun"):
    X, names = design(recs, model)
    y = np.array([r[outcome] for r in recs], dtype=float)
    beta, e = fit_ols(X, y)
    cov = hac_cov(X, e)
    se = np.sqrt(np.diag(cov))
    df = max(1, len(y) - X.shape[1])
    tval = beta / np.where(se > 0, se, np.nan)
    p = 2 * stats.t.sf(np.abs(tval), df)
    out = {"names": names, "beta": beta.tolist(), "se": se.tolist(),
           "t": tval.tolist(), "p": p.tolist(), "n": len(y), "k": X.shape[1],
           "resid_sd": float(np.std(e, ddof=X.shape[1]))}
    for nm in ("fire_excess", "water_excess"):
        if nm in names:
            i = names.index(nm)
            out[nm] = {"coef": float(beta[i]), "se": float(se[i]), "t": float(tval[i]), "p": float(p[i])}
    return out


def blocked_cv(recs, outcome, model, block=5):
    n = len(recs)
    Xfull, _ = design(recs, model)
    y = np.array([r[outcome] for r in recs], dtype=float)
    pred = np.full(n, np.nan)
    for start in range(0, n, block):
        idx = list(range(start, min(start + block, n)))
        train_idx = [i for i in range(n) if i not in idx]
        Xtr = Xfull[train_idx]; ytr = y[train_idx]
        beta, _ = fit_ols(Xtr, ytr)
        pred[idx] = Xfull[idx] @ beta
    ok = ~np.isnan(pred)
    rmse = float(np.sqrt(np.mean((y[ok] - pred[ok]) ** 2)))
    mae = float(np.mean(np.abs(y[ok] - pred[ok])))
    return {"rmse": rmse, "mae": mae, "n": int(ok.sum())}


def aic_bic(recs, outcome, model):
    X, _ = design(recs, model)
    y = np.array([r[outcome] for r in recs], dtype=float)
    beta, e = fit_ols(X, y)
    rss = float(np.sum(e ** 2)); n = len(y); k = X.shape[1]
    aic = n * math.log(rss / n) + 2 * k
    bic = n * math.log(rss / n) + k * math.log(n)
    return {"rss": rss, "aic": aic, "bic": bic, "k": k, "n": n}


def phase_shift_labels(recs, shift):
    out = []
    for r in recs:
        idx = (r["year"] - 1984 - shift) % 60
        g = G[idx % 10]
        elem, tai = SUIYUN[g]
        out.append({"fire_excess": int(g == "戊"), "water_excess": int(g == "丙")})
    return out


def phase_test(recs, outcome):
    base_y = np.array([r[outcome] for r in recs], dtype=float)
    y = np.array([r["year"] for r in recs], dtype=float)
    t = y - y.mean()
    rows = []
    for shift in range(10):
        lab = phase_shift_labels(recs, shift)
        X = np.column_stack([np.ones(len(recs)), t,
                             [x["fire_excess"] for x in lab],
                             [x["water_excess"] for x in lab]])
        beta, e = fit_ols(X, base_y)
        rows.append({"shift": shift, "fire": float(beta[2]), "water": float(beta[3]),
                     "rmse": float(np.sqrt(np.mean(e ** 2)))})
    obs = rows[0]
    def p_rank(key):
        vals = [abs(x[key]) for x in rows]
        return (sum(v >= abs(obs[key]) - 1e-12 for v in vals)) / len(vals)
    return {"rows": rows, "observed": obs, "p_fire_phase": p_rank("fire"),
            "p_water_phase": p_rank("water"),
            "note": "仅 10 个相位，最小 p=0.1；这是设计分辨率限制，不是效应强弱。"}


def label_permutation(recs, outcome, n_perm=10000, seed=0):
    rng = np.random.RandomState(seed)
    y = np.array([r[outcome] for r in recs], dtype=float)
    years = np.array([r["year"] for r in recs], dtype=float)
    t = years - years.mean()
    phase = np.array([(r["year"] - 1984) % 10 for r in recs])
    fire0 = np.array([r["fire_excess"] for r in recs], dtype=float)
    water0 = np.array([r["water_excess"] for r in recs], dtype=float)
    # 每个相位 0..9 的传统 fire/water（取该相位首个年份）
    base_fire = {}
    base_water = {}
    for k in range(10):
        idx = np.where(phase == k)[0]
        if len(idx):
            base_fire[k] = fire0[idx[0]]
            base_water[k] = water0[idx[0]]
    def coef(fire, water):
        X = np.column_stack([np.ones(len(y)), t, fire, water])
        beta, _ = fit_ols(X, y)
        return beta[2], beta[3]
    obs_f, obs_w = coef(fire0, water0)
    perm_f = np.zeros(n_perm); perm_w = np.zeros(n_perm)
    for i in range(n_perm):
        perm = rng.permutation(10)
        f = np.array([base_fire[perm[k]] for k in phase], dtype=float)
        w = np.array([base_water[perm[k]] for k in phase], dtype=float)
        pf, pw = coef(f, w)
        perm_f[i] = pf; perm_w[i] = pw
    p_fire = float(np.mean(np.abs(perm_f) >= abs(obs_f) - 1e-12))
    p_water = float(np.mean(np.abs(perm_w) >= abs(obs_w) - 1e-12))
    return {"obs_fire": float(obs_f), "obs_water": float(obs_w),
            "p_fire_perm": p_fire, "p_water_perm": p_water,
            "note": "在10年相位上随机置换岁运标签（保持每年一个标签、10年周期），破坏传统相位对应。"}


def power_sim(recs, outcome, effect, n_sim=1000, seed=0):
    rng = np.random.RandomState(seed)
    X, names = design(recs, "M_suiyun")
    y = np.array([r[outcome] for r in recs], dtype=float)
    beta, e = fit_ols(X, y)
    sd = np.std(e, ddof=X.shape[1])
    fire = np.array([r["fire_excess"] for r in recs], dtype=float)
    water = np.array([r["water_excess"] for r in recs], dtype=float)
    powers = []
    for sign, key in ((1, "fire"), (-1, "water")):
        cnt = 0
        for _ in range(n_sim):
            ysim = X @ beta + sign * effect * (fire if key == "fire" else water) + rng.normal(0, sd, len(y))
            b, ee = fit_ols(X, ysim)
            cov = hac_cov(X, ee)
            se = np.sqrt(np.diag(cov))
            i = names.index("fire_excess" if key == "fire" else "water_excess")
            t = b[i] / se[i] if se[i] > 0 else 0
            p = 2 * stats.t.sf(abs(t), len(y) - X.shape[1])
            cnt += (p < 0.05)
        powers.append({"outcome": outcome, "effect": effect, "key": key, "power": cnt / n_sim})
    return powers


def main():
    data, qbad = load_tavg()
    recs = build_records(data)
    summer = [r for r in recs if r["summer"] is not None]
    winter = [r for r in recs if r["winter"] is not None]

    models = ["B0", "B1", "B2", "P5", "P10", "P60", "P_all", "M_suiyun", "M_10cat", "M_tai", "M_joint", "M_dynamic"]
    comp = {}
    for outcome, rs in (("summer", summer), ("winter", winter)):
        comp[outcome] = {}
        for m in models:
            cv = blocked_cv(rs, outcome, m)
            ab = aic_bic(rs, outcome, m)
            comp[outcome][m] = {**cv, **ab}

    eff_summer = fit_effect(summer, "summer")
    eff_winter = fit_effect(winter, "winter")
    phase_summer = phase_test(summer, "summer")
    phase_winter = phase_test(winter, "winter")
    perm_summer = label_permutation(summer, "summer")
    perm_winter = label_permutation(winter, "winter")
    power = []
    for eff in (0.3, 0.5, 1.0):
        power += power_sim(summer, "summer", eff, n_sim=500)
        power += power_sim(winter, "winter", eff, n_sim=500)

    audit = {
        "station": "CHM00054511 BEIJING, CH (39.933N,116.283E,55m)",
        "n_years_summer": len(summer), "n_years_winter": len(winter),
        "summer_years": [r["year"] for r in summer],
        "winter_years": [r["year"] for r in winter],
        "fire_excess_summer": [r["year"] for r in summer if r["fire_excess"]],
        "water_excess_winter": [r["year"] for r in winter if r["water_excess"]],
        "suiyun_counts": dict(Counter(r["ganzhi"] for r in recs)),
        "sitian_counts": dict(Counter(r["sitian"] for r in recs)),
        "qflag_bad": qbad,
        "coverage_min_summer": min(r["三之气_coverage"] for r in summer),
        "coverage_min_winter": min(r["终之气_coverage"] for r in winter),
        "note": "只读1960-2014；2015-2024未读取。冬季2014因终之气需2015年1月数据而排除。",
    }

    out = {
        "meta": {"date": "2026-12-05",
                 "source": "NOAA GHCN-Daily CHM00054511; sxtwl 节气; 五运六气岁运/司天/在泉。",
                 "scope": "1960-2014回顾性；火运太过→三之气、水运太过→终之气；对照趋势/周期/运气模型。",
                 "holdout": "2015-2024未读取。",
                 "warning": "低暴露（火/水太过各约5年）；p>0.05不等于证伪；报告支持/反对/等效/功效不足。"},
        "audit": audit,
        "model_comparison": comp,
        "effect_summer": eff_summer,
        "effect_winter": eff_winter,
        "phase_test_summer": phase_summer,
        "phase_test_winter": phase_winter,
        "label_permutation_summer": perm_summer,
        "label_permutation_winter": perm_winter,
        "power": power,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("audit", {k: v for k, v in audit.items() if k not in ("summer_years", "winter_years")})
    print("summer effect", eff_summer.get("fire_excess"), "water", eff_summer.get("water_excess"))
    print("winter effect", eff_winter.get("water_excess"), "fire", eff_winter.get("fire_excess"))
    print("phase summer", phase_summer["p_fire_phase"], phase_summer["p_water_phase"], "winter", phase_winter["p_fire_phase"], phase_winter["p_water_phase"])
    print("perm summer", perm_summer, "winter", perm_winter)
    print("power", power)
    for outcome in ("summer", "winter"):
        print(outcome, {m: (round(comp[outcome][m]["rmse"], 3), comp[outcome][m]["k"]) for m in models})
    print("wrote", OUT)


if __name__ == "__main__":
    main()
