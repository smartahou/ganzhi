# -*- coding: utf-8 -*-
"""P07 六年周期审计与交互竞争模型（2026-12-06，批次 r3）

输入：research/wuyun_p07_scope_20261206.json（北京 1960–2014，大暑/立秋边界行）
输出：research/wuyun_p07_sixyear_audit_20261206.json

核心：
1) 司天/在泉配属只有 6 个独立配置；12 相位旋转每个配置重复两次。
2) 旧 12 相位 perm_betas 的去重核查；最小可达双侧 p=2/12=1/6≈0.167。
3) 半年级交互模型 M0–M5：区分司天仅前半/在泉仅后半/分别作用/年度共同周期。
4) 6 配置精确旋转，不再把重复相位当独立检验。
"""
import json
import math
import os
import sys

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import wuyun_liuqi_climate_20261205 as W  # noqa: E402

SRC = os.path.join(ROOT, "research", "wuyun_p07_scope_20261206.json")
OUT = os.path.join(ROOT, "research", "wuyun_p07_sixyear_audit_20261206.json")
BRANCH = "子丑寅卯辰巳午未申酉戌亥"
TEMP_SCORE = {"少阴君火": 1, "少阳相火": 1, "太阴湿土": 0,
              "厥阴风木": 0, "阳明燥金": -1, "太阳寒水": -1}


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
    return beta, np.sqrt(np.diag(cov)), cov


def aic_bic(y, X):
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ beta
    n, k = X.shape
    sse = float(np.sum(e ** 2))
    ll = n * math.log(sse / n) if sse > 0 else -1e9
    return {"aic": ll + 2 * k, "bic": ll + k * math.log(n), "k": k, "sse": sse}


def loo_stacked(years, values, X):
    errs = []
    for y in np.unique(years):
        test = years == y
        train = ~test
        if train.sum() < 5:
            continue
        beta = np.linalg.lstsq(X[train], values[train], rcond=None)[0]
        errs.extend((values[test] - X[test] @ beta).tolist())
    return float(np.sqrt(np.mean(np.square(errs)))) if errs else None


def detrend(rows, key):
    pairs = [(r["year"], r[key]) for r in rows if r.get(key) is not None]
    x = np.array([p[0] for p in pairs], float)
    v = np.array([p[1] for p in pairs], float)
    b = np.polyfit(x, v, 1)
    return {int(y): float(vv - np.polyval(b, y)) for y, vv in pairs}, b


def audit_boundary(rows):
    # 仅保留上下半年都有的年
    rows = [r for r in rows if r.get("temp_upper") is not None and r.get("temp_lower") is not None]
    up, bup = detrend(rows, "temp_upper")
    lo, blo = detrend(rows, "temp_lower")
    rows = [r for r in rows if r["year"] in up and r["year"] in lo]
    years = np.array([r["year"] for r in rows], int)
    u = np.array([up[r["year"]] for r in rows], float)
    l = np.array([lo[r["year"]] for r in rows], float)
    S = np.array([TEMP_SCORE[r["sitian"]] for r in rows], float)
    Z = np.array([TEMP_SCORE[r["zaiquan"]] for r in rows], float)
    pair = np.array([BRANCH.index(r["gz"][1]) % 6 for r in rows], int)
    n = len(rows)
    yy = np.concatenate([years, years])
    yv = np.concatenate([u, l])
    lower = np.concatenate([np.zeros(n), np.ones(n)])
    Sx = np.concatenate([S, np.zeros(n)])
    Zx = np.concatenate([np.zeros(n), Z])
    A = np.concatenate([(S + Z) / 2, (S + Z) / 2])
    t = yy - 1987.0
    designs = {
        "M0": np.column_stack([np.ones(len(yv)), t]),
        "M1": np.column_stack([np.ones(len(yv)), t, lower]),
        "M2": np.column_stack([np.ones(len(yv)), t, lower, Sx]),
        "M3": np.column_stack([np.ones(len(yv)), t, lower, Zx]),
        "M4": np.column_stack([np.ones(len(yv)), t, lower, Sx, Zx]),
        "M5": np.column_stack([np.ones(len(yv)), t, lower, A]),
    }
    models = {}
    for name, X in designs.items():
        beta, se, _ = cluster_ols(X, yv, yy)
        models[name] = {"beta": [float(x) for x in beta],
                        "se": [float(x) for x in se],
                        "aic_bic": aic_bic(yv, X),
                        "loo_rmse": loo_stacked(yy, yv, X)}
    X4 = designs["M4"]
    b4, se4, _ = cluster_ols(X4, yv, yy)
    coef = {
        "b_S_upper": {"beta": float(b4[3]), "se": float(se4[3]),
                      "p": float(2 * stats.t.sf(abs(b4[3] / se4[3]), n - 2)) if se4[3] > 0 else 1.0},
        "b_Z_lower": {"beta": float(b4[4]), "se": float(se4[4]),
                      "p": float(2 * stats.t.sf(abs(b4[4] / se4[4]), n - 2)) if se4[4] > 0 else 1.0},
    }
    # 6 配置表
    configs = {}
    for pi in range(6):
        sub = [r for r, p in zip(rows, pair) if p == pi]
        if sub:
            configs[str(pi)] = {"sitian": sub[0]["sitian"], "zaiquan": sub[0]["zaiquan"],
                                "S": TEMP_SCORE[sub[0]["sitian"]],
                                "Z": TEMP_SCORE[sub[0]["zaiquan"]],
                                "n_years": len(sub)}
    # 6 旋转
    D = l - u
    rot = []
    for k in range(6):
        S_k = np.array([configs[str((p + k) % 6)]["S"] for p in pair], float)
        Z_k = np.array([configs[str((p + k) % 6)]["Z"] for p in pair], float)
        Xk = np.column_stack([np.ones(len(yv)), t, lower,
                              np.concatenate([S_k, np.zeros(n)]),
                              np.concatenate([np.zeros(n), Z_k])])
        bk = np.linalg.lstsq(Xk, yv, rcond=None)[0]
        xD = Z_k - S_k
        bD = float(np.dot(xD - xD.mean(), D - D.mean()) / np.dot(xD - xD.mean(), xD - xD.mean()))
        matches = int(np.sum(np.sign(D) == np.sign(xD)))
        rot.append({"k": k, "b_S": float(bk[3]), "b_Z": float(bk[4]),
                    "b_D": bD, "sign_matches": matches})
    obs = rot[0]
    p_S = sum(1 for r in rot if abs(r["b_S"]) >= abs(obs["b_S"]) - 1e-12) / 6
    p_Z = sum(1 for r in rot if abs(r["b_Z"]) >= abs(obs["b_Z"]) - 1e-12) / 6
    p_D = sum(1 for r in rot if abs(r["b_D"]) >= abs(obs["b_D"]) - 1e-12) / 6
    p_sign = sum(1 for r in rot if r["sign_matches"] >= obs["sign_matches"]) / 6
    # 模型选择与四类解释
    loo = {k: v["loo_rmse"] for k, v in models.items()}
    best = min(loo, key=loo.get)
    interp = {
        "司天仅前半": "M2 最优且 b_S>0、b_Z≈0",
        "在泉仅后半": "M3 最优且 b_Z>0、b_S≈0",
        "分别作用": "M4 最优且 b_S>0、b_Z>0",
        "纯年度周期": "M5 不劣于 M4，或 M0/M1 最优",
    }
    if best in ("M0", "M1"):
        verdict = "无时间分工证据：最简单模型最优"
    elif best == "M2":
        verdict = "候选：司天仅前半（仍需独立复现）"
    elif best == "M3":
        verdict = "候选：在泉仅后半（仍需独立复现）"
    elif best == "M4":
        verdict = "候选：分别作用（仍需独立复现）"
    else:
        verdict = "候选：纯年度周期"
    return {"n_years": n, "configs": configs, "n_independent_configs": 6,
            "min_two_sided_p": 1 / 6,
            "coef": coef, "models": models, "best_model": best,
            "rotation": {"observed": obs, "rotations": rot,
                         "p_S": p_S, "p_Z": p_Z, "p_D": p_D, "p_sign": p_sign},
            "interpretations": interp, "verdict": verdict,
            "detrend_slopes": {"upper": float(bup[0]), "lower": float(blo[0])},
            "note": "半年级 n=2×年数，但条件配置只有 6 个；名义样本量高估信息量。"}


def audit_prior_12(rows, test):
    betas = test.get("perm_betas") if test else None
    if not betas:
        return None
    rounded = [round(float(b), 10) for b in betas]
    uniq = sorted(set(rounded))
    counts = {str(u): rounded.count(u) for u in uniq}
    return {"n_phases": len(betas), "n_distinct": len(uniq),
            "distinct_betas": uniq, "multiplicity": counts,
            "min_p_12": 2 / 12, "min_p_6": 1 / 6,
            "conclusion": "12 相位中每个配置重复两次；独立配置 6 个；最小双侧 p=1/6≈0.167，不能达到 0.05。"}


def main():
    data = json.load(open(SRC, encoding="utf-8"))
    out = {"meta": {"date": "2026-12-06", "batch": "20261206_r3",
                    "source": "research/wuyun_p07_scope_20261206.json",
                    "scope": "北京 1960–2014 开发集；大暑主检、立秋敏感性；不读 2015+。",
                    "warning": "这是回顾性开发集审计，不是独立确认；6 配置限制功效。"},
           "prior_12phase": {}, "boundaries": {}}
    for b in ("大暑", "立秋"):
        rows = data["boundaries"][b]["rows"]
        test = data["boundaries"][b]["test"].get("temp")
        out["prior_12phase"][b] = audit_prior_12(rows, test)
        out["boundaries"][b] = audit_boundary(rows)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    for b, v in out["boundaries"].items():
        print(b, "best", v["best_model"],
              "loo", {k: round(x, 4) for k, x in [(k, vv["loo_rmse"]) for k, vv in v["models"].items()]})
        print("  coef", {k: round(x["beta"], 3) for k, x in v["coef"].items()},
              "pS", v["rotation"]["p_S"], "pZ", v["rotation"]["p_Z"])
        print("  prior12", out["prior_12phase"][b])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
