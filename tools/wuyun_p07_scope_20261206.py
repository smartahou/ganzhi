# -*- coding: utf-8 -*-
"""P07 岁半司天/在泉：开发集条件检验 · 2026-12-06

P07：岁半之前天气（司天）主之，岁半之后地气（在泉）主之。
时间边界：主检验用大暑（三之气末/四之气初）分岁半；立秋作敏感性。
不用公历 1-6/7-12 月。

操作化（候选，不是唯一原典读法）：
  T 对比 = 上半年均温 - 下半年均温；score = 司天温度分 - 在泉温度分
    火司天/在泉=+1，水=-1，土/金/木=0。
  P 对比 = 上半年日均降水 - 下半年日均降水；score = 司天降水分 - 在泉降水分
    土/水=+1，金/火=-1，木=0。
  检验：detrended contrast ~ score；HAC lag3；12 相位旋转。
数据：北京 GHCN 1960–2014 开发集（不读 2015–2024）。
输出：research/wuyun_p07_scope_20261206.json
"""
import csv
import json
import os
import sys
from datetime import date, timedelta

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "CHM00054511.csv")
OUT = os.path.join(ROOT, "research", "wuyun_p07_scope_20261206.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import wuyun_liuqi_climate_20261205 as W  # noqa: E402

TEMP_SCORE = {"少阴君火": 1, "少阳相火": 1, "太阳寒水": -1, "太阴湿土": 0, "阳明燥金": 0, "厥阴风木": 0}
PRECIP_SCORE = {"太阴湿土": 1, "太阳寒水": 1, "阳明燥金": -1, "少阴君火": -1, "少阳相火": -1, "厥阴风木": 0}
TERM = {"大寒": 2, "春分": 6, "小满": 10, "大暑": 14, "秋分": 18, "小雪": 22, "立秋": 15}


def load_daily():
    tavg, prcp = {}, {}
    with open(CSV, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            ds = x["DATE"]
            if ds < "1960-01-01" or ds > "2014-12-31":
                continue
            y, m, d = map(int, ds.split("-"))
            for col, out in (("TAVG", tavg), ("PRCP", prcp)):
                if not x[col].strip():
                    continue
                attrs = x[col + "_ATTRIBUTES"].split(",")
                q = attrs[1].strip() if len(attrs) > 1 else ""
                if q:
                    continue
                out[(y, m, d)] = int(x[col]) / 10.0
    return tavg, prcp


def mean_seg(data, start, end):
    cur = start; vals = []; total = 0
    while cur < end:
        total += 1
        v = data.get((cur.year, cur.month, cur.day))
        if v is not None:
            vals.append(v)
        cur += timedelta(days=1)
    return (float(np.mean(vals)) if vals and len(vals) / total >= 0.8 else None,
            len(vals), total)


def term(y, name):
    return W.term_date(y, TERM[name])


def detrend(years, vals):
    pairs = [(y, v) for y, v in zip(years, vals) if v is not None]
    if len(pairs) < 5:
        return {}
    x = np.array([p[0] for p in pairs], dtype=float)
    v = np.array([p[1] for p in pairs], dtype=float)
    b = np.polyfit(x, v, 1)
    return {y: vv - np.polyval(b, y) for (y, vv) in pairs}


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
    t = beta[1] / se[1] if se[1] > 0 else 0
    p = 2 * stats.t.sf(abs(t), len(y) - 2)
    return {"beta0": float(beta[0]), "beta1": float(beta[1]), "se1": float(se[1]),
            "t": float(t), "p": float(p), "n": len(y),
            "r2": float(1 - np.sum(e ** 2) / np.sum((y - np.mean(y)) ** 2))}


def build(tavg, prcp, boundary):
    rows = []
    for y in range(1960, 2015):
        gz = W.gan_zhi(y); z = gz[1]
        sit = W.SITIAN[z]; zai = W.ZAIQUAN[sit]
        # sxtwl 年表把“大寒”列在上一年的表中：y 年初大寒用 term_date(y-1,2)，
        # y 年末大寒用 term_date(y,2)；不能用 y+1。
        top = W.term_date(y - 1, 2)
        mid = term(y, boundary)
        end = W.term_date(y, 2)
        tu, nu, nu_tot = mean_seg(tavg, top, mid)
        tl, nl, nl_tot = mean_seg(tavg, mid, end)
        pu, npu, npu_tot = mean_seg(prcp, top, mid)
        pl, npl, npl_tot = mean_seg(prcp, mid, end)
        rows.append({"year": y, "gz": gz, "sitian": sit, "zaiquan": zai,
                     "temp_upper": tu, "temp_lower": tl, "prcp_upper": pu, "prcp_lower": pl,
                     "temp_score": TEMP_SCORE[sit] - TEMP_SCORE[zai],
                     "prcp_score": PRECIP_SCORE[sit] - PRECIP_SCORE[zai],
                     "coverage": [nu / nu_tot if nu_tot else None, nl / nl_tot if nl_tot else None,
                                  npu / npu_tot if npu_tot else None, npl / npl_tot if npl_tot else None]})
    return rows


def test(rows, boundary):
    years = [r["year"] for r in rows]
    def contrast(key_up, key_low):
        return [r[key_up] - r[key_low] if r[key_up] is not None and r[key_low] is not None else None for r in rows]
    temp_c = contrast("temp_upper", "temp_lower")
    prcp_c = contrast("prcp_upper", "prcp_lower")
    temp_d = detrend(years, temp_c); prcp_d = detrend(years, prcp_c)
    out = {"boundary": boundary, "n": len(rows)}
    for name, d, score_key in (("temp", temp_d, "temp_score"), ("prcp", prcp_d, "prcp_score")):
        pairs = [(r["year"], d[r["year"]], r[score_key]) for r in rows
                 if r["year"] in d and r[score_key] is not None]
        if len(pairs) < 10:
            out[name] = None; continue
        x = np.array([p[2] for p in pairs], dtype=float)
        y = np.array([p[1] for p in pairs], dtype=float)
        reg = ols_hac(x, y)
        # 12 相位旋转：年支标签移位
        scores = np.array([r[score_key] for r in rows], dtype=float)
        # 按 12 年周期构造旋转后的 score：year -> (year - 1984 - k) % 12 取原年支
        obs = reg["beta1"]
        perm = []
        for k in range(12):
            # 用原年支序按 12 年循环平移
            base = {((r["year"] - 1984) % 12): r[score_key] for r in rows}
            xs = np.array([base[(yy - 1984 - k) % 12] for yy in years], dtype=float)
            yy = np.array([d.get(yy, np.nan) for yy in years], dtype=float)
            ok = ~np.isnan(yy)
            if ok.sum() > 10:
                b = np.polyfit(xs[ok], yy[ok], 1)[0]
                perm.append(float(b))
        p_perm = sum(1 for b in perm if abs(b) >= abs(obs) - 1e-12) / len(perm) if perm else None
        out[name] = {**reg, "p_perm12": p_perm, "perm_betas": perm}
    return out


def main():
    tavg, prcp = load_daily()
    out = {"meta": {"date": "2026-12-06",
                    "scope": "P07 开发集 1960–2014；大暑主检/立秋敏感性；温度+降水；12相位旋转。",
                    "warning": "操作化 score 是候选，不是唯一原典读法；不读 2015–2024。"},
           "boundaries": {}}
    for boundary in ("大暑", "立秋"):
        rows = build(tavg, prcp, boundary)
        out["boundaries"][boundary] = {"rows": rows, "test": test(rows, boundary)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    for b, v in out["boundaries"].items():
        print(b, {k: v["test"].get(k) for k in ("temp", "prcp")})
    print("wrote", OUT)


if __name__ == "__main__":
    main()
