# -*- coding: utf-8 -*-
"""五运六气—北京气候第二轮：时间序验证、90相位精确枚举、测量口径对照 · 2026-12-06

只使用 1960–2014 开发/探索数据；2015–2024 已由项目层面暴露，不当作留出。
新空间留出（西南4站）只登记，不在此脚本读取结果。

改进：
  1) blocked CV 之外增加 rolling-origin（训练只用测试年之前的数据）；
  2) 10 年相位中火/水有序放置恰好 10×9=90 种，精确枚举，不用 10000 随机抽样；
  3) TAVG 与 (TMAX+TMIN)/2 的测量口径对照；
  4) AR(1) 残差下的功效模拟；
  5) M0–M4 层次比较（B1、P_all、M_suiyun、M_joint、M_dynamic）。

输出：research/wuyun_liuqi_v2_20261206.json
"""
import csv
import json
import math
import os
import sys
from collections import Counter

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import wuyun_liuqi_climate_20261205 as W  # noqa: E402

OUT = os.path.join(ROOT, "research", "wuyun_liuqi_v2_20261206.json")
CSV = os.path.join(ROOT, "data", "CHM00054511.csv")


def load_daily():
    tavg, tmax, tmin, derived = {}, {}, {}, {}
    with open(CSV, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            ds = x["DATE"]
            if ds > "2014-12-31":
                continue
            y, m, d = map(int, ds.split("-"))
            def val(col):
                if not x[col].strip():
                    return None
                attrs = x[col + "_ATTRIBUTES"].split(",")
                q = attrs[1].strip() if len(attrs) > 1 else ""
                if q:
                    return None
                return int(x[col]) / 10.0
            a, b, c = val("TAVG"), val("TMAX"), val("TMIN")
            if a is not None:
                tavg[(y, m, d)] = a
            if b is not None:
                tmax[(y, m, d)] = b
            if c is not None:
                tmin[(y, m, d)] = c
            if b is not None and c is not None:
                derived[(y, m, d)] = (b + c) / 2.0
    return tavg, tmax, tmin, derived


def series_diff(a, b):
    pairs = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    if not pairs:
        return None
    x = np.array([p[0] for p in pairs]); y = np.array([p[1] for p in pairs])
    return {"n": len(pairs), "corr": float(np.corrcoef(x, y)[0, 1]),
            "mean_diff": float(np.mean(x - y)), "max_abs_diff": float(np.max(np.abs(x - y)))}


def rolling_cv(recs, outcome, model, start=1980, block=1):
    """训练只用测试期之前的数据；逐块向前。"""
    years = sorted({r["year"] for r in recs})
    Xfull, names = W.design(recs, model)
    y = np.array([r[outcome] for r in recs], dtype=float)
    idx_by_year = {yr: [i for i, r in enumerate(recs) if r["year"] == yr] for yr in years}
    errs = []
    for test_start in range(start, max(years) + 1, block):
        test_years = list(range(test_start, min(test_start + block, max(years) + 1)))
        train_idx = [i for i, r in enumerate(recs) if r["year"] < test_start]
        test_idx = [i for yr in test_years for i in idx_by_year.get(yr, [])]
        if not train_idx or not test_idx:
            continue
        beta, _ = W.fit_ols(Xfull[train_idx], y[train_idx])
        pred = Xfull[test_idx] @ beta
        errs.extend((y[test_idx] - pred).tolist())
    if not errs:
        return None
    e = np.array(errs)
    return {"rmse": float(np.sqrt(np.mean(e ** 2))), "mae": float(np.mean(np.abs(e))), "n": len(e)}


def exact_90(recs, outcome):
    """火/水在10个相位中的有序放置 10*9=90 种；精确枚举。"""
    y = np.array([r[outcome] for r in recs], dtype=float)
    years = np.array([r["year"] for r in recs], dtype=float)
    t = years - years.mean()
    phase = np.array([(r["year"] - 1984) % 10 for r in recs])
    rows = []
    for f in range(10):
        for w in range(10):
            if f == w:
                continue
            fire = (phase == f).astype(float)
            water = (phase == w).astype(float)
            X = np.column_stack([np.ones(len(y)), t, fire, water])
            beta, e = W.fit_ols(X, y)
            rows.append({"fire_phase": f, "water_phase": w,
                         "fire": float(beta[2]), "water": float(beta[3]),
                         "rmse": float(np.sqrt(np.mean(e ** 2)))})
    obs = next(x for x in rows if x["fire_phase"] == 4 and x["water_phase"] == 2)
    def p_rank(key):
        vals = [abs(x[key]) for x in rows]
        return sum(v >= abs(obs[key]) - 1e-12 for v in vals) / len(vals)
    joint = sum(1 for x in rows if abs(x["fire"]) >= abs(obs["fire"]) - 1e-12
                and abs(x["water"]) >= abs(obs["water"]) - 1e-12) / len(rows)
    return {"n_configs": len(rows), "observed": obs,
            "p_fire": p_rank("fire"), "p_water": p_rank("water"), "p_joint": joint,
            "min_p": 1 / len(rows), "rows": rows}


def ar_power(recs, outcome, effect, n_sim=1000, seed=0):
    rng = np.random.RandomState(seed)
    X, names = W.design(recs, "B1")
    y = np.array([r[outcome] for r in recs], dtype=float)
    beta, e = W.fit_ols(X, y)
    phi = float(np.corrcoef(e[1:], e[:-1])[0, 1]) if len(e) > 2 else 0.0
    phi = max(0.0, min(0.9, phi))
    sd = float(np.std(e, ddof=X.shape[1]))
    fire = np.array([r["fire_excess"] for r in recs], dtype=float)
    water = np.array([r["water_excess"] for r in recs], dtype=float)
    Xm, nm = W.design(recs, "M_suiyun")
    out = {}
    for key, sign in (("fire", 1), ("water", -1)):
        cnt = 0
        for _ in range(n_sim):
            noise = np.zeros(len(y))
            eps = rng.normal(0, sd * math.sqrt(1 - phi ** 2), len(y))
            noise[0] = rng.normal(0, sd)
            for i in range(1, len(y)):
                noise[i] = phi * noise[i - 1] + eps[i]
            ysim = X @ beta + sign * effect * (fire if key == "fire" else water) + noise
            b, ee = W.fit_ols(Xm, ysim)
            cov = W.hac_cov(Xm, ee)
            se = np.sqrt(np.diag(cov))
            i = nm.index("fire_excess" if key == "fire" else "water_excess")
            tval = b[i] / se[i] if se[i] > 0 else 0
            p = 2 * stats.t.sf(abs(tval), len(y) - Xm.shape[1])
            cnt += p < 0.05
        out[key] = {"effect": effect, "power": cnt / n_sim}
    return {"outcome": outcome, "phi": phi, "sd": sd, **out}


def main():
    tavg, tmax, tmin, derived = load_daily()
    recs_tavg = W.build_records(tavg)
    recs_derived = W.build_records(derived)
    summer_t = [r for r in recs_tavg if r["summer"] is not None]
    winter_t = [r for r in recs_tavg if r["winter"] is not None]
    summer_d = [r for r in recs_derived if r["summer"] is not None and r["year"] <= 2012]
    winter_d = [r for r in recs_derived if r["winter"] is not None and r["year"] <= 2012]

    measure = {
        "summer": series_diff([r["summer"] for r in summer_d],
                              [next((x["summer"] for x in summer_t if x["year"] == r["year"]), None) for r in summer_d]),
        "winter": series_diff([r["winter"] for r in winter_d],
                              [next((x["winter"] for x in winter_t if x["year"] == r["year"]), None) for r in winter_d]),
        "note": "TAVG vs (TMAX+TMIN)/2；仅 1960–2012（TMAX/TMIN 完整段）。",
    }
    eff_derived = {"summer": W.fit_effect(summer_d, "summer"), "winter": W.fit_effect(winter_d, "winter")}

    models = {"M0_B1": "B1", "M1_P_all": "P_all", "M2_suiyun": "M_suiyun",
              "M3_joint": "M_joint", "M4_dynamic": "M_dynamic"}
    comp = {}
    for outcome, rs in (("summer", summer_t), ("winter", winter_t)):
        comp[outcome] = {}
        for name, m in models.items():
            comp[outcome][name] = {
                "blocked5": W.blocked_cv(rs, outcome, m),
                "rolling1": rolling_cv(rs, outcome, m, start=1980, block=1),
                "rolling5": rolling_cv(rs, outcome, m, start=1980, block=5),
                "aic_bic": W.aic_bic(rs, outcome, m),
            }

    exact = {
        "summer": exact_90(summer_t, "summer"),
        "winter": exact_90(winter_t, "winter"),
    }
    power_ar = []
    for eff in (0.3, 0.5, 1.0):
        power_ar.append(ar_power(summer_t, "summer", eff, n_sim=500))
        power_ar.append(ar_power(winter_t, "winter", eff, n_sim=500))

    out = {
        "meta": {"date": "2026-12-06",
                 "scope": "北京TAVG 1960–2014开发；rolling-origin；90相位精确枚举；TAVG vs (TMAX+TMIN)/2；AR(1)功效。",
                 "holdout": "2015–2024 已项目层面暴露，不作留出；西南4站空间留出未读；2026–2035前瞻未生成。",
                 "warning": "开发/探索结果，不是独立确认；M4 条件模型原典依据待考。"},
        "measurement": measure,
        "derived_effect": eff_derived,
        "model_comparison": comp,
        "exact_90": exact,
        "ar_power": power_ar,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("measure", measure)
    print("derived effects", {k: {kk: v.get(kk) for kk in ("fire_excess", "water_excess")} for k, v in eff_derived.items()})
    for outcome in ("summer", "winter"):
        print(outcome, {k: {"blocked": round(v["blocked5"]["rmse"], 3),
                            "roll1": (round(v["rolling1"]["rmse"], 3) if v["rolling1"] else None),
                            "roll5": (round(v["rolling5"]["rmse"], 3) if v["rolling5"] else None),
                            "k": v["aic_bic"]["k"]} for k, v in comp[outcome].items()})
        print("exact90", outcome, {k: v for k, v in exact[outcome].items() if k != "rows"})
    print("ar power", power_ar)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
