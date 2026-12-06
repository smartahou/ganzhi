# -*- coding: utf-8 -*-
"""P02/P06 北京独立复算：戊年天符 vs 天刑 · 2026-12-06

数据：GHCN-Daily CHM00054511；1951–2023（2015–2023 已项目层面暴露，只作回顾性复算，不称留出）。
P02/P06：戊年天符（戊子/戊午/戊寅/戊申）夏季热指标 > 戊年天刑（戊辰/戊戌）。
重点核对 2018 戊戌 TMAX 缺口处理；TAVG 与 TMAX 分开。
输出：research/wuyun_p02_p06_recheck_20261206.json
"""
import csv
import json
import os
import sys
from collections import defaultdict
from datetime import date

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "CHM00054511.csv")
OUT = os.path.join(ROOT, "research", "wuyun_p02_p06_recheck_20261206.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import wuyun_liuqi_climate_20261205 as W  # noqa: E402


def load():
    vals = defaultdict(lambda: {"tavg": {}, "tmax": {}, "tmin": {}})
    with open(CSV, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            ds = x["DATE"]
            if ds < "1951-01-01" or ds > "2023-12-31":
                continue
            y, m, d = map(int, ds.split("-"))
            for col, key in (("TAVG", "tavg"), ("TMAX", "tmax"), ("TMIN", "tmin")):
                if not x[col].strip():
                    continue
                attrs = x[col + "_ATTRIBUTES"].split(",")
                q = attrs[1].strip() if len(attrs) > 1 else ""
                if q:
                    continue
                vals[y][key][(m, d)] = int(x[col]) / 10.0
    return vals


def summer_stats(d):
    out = {}
    for key in ("tavg", "tmax", "tmin"):
        xs = [v for (m, dd), v in d[key].items() if m in (6, 7, 8)]
        out[key + "_n"] = len(xs)
        out[key + "_mean"] = float(np.mean(xs)) if xs else None
        out[key + "_max35"] = sum(1 for v in xs if v >= 35) if key == "tmax" else None
        out[key + "_max30"] = sum(1 for v in xs if v >= 30) if key == "tmax" else None
    return out


def welch(a, b, expected_positive=True):
    a = [x for x in a if x is not None]; b = [x for x in b if x is not None]
    if len(a) < 2 or len(b) < 2:
        return {"n_a": len(a), "n_b": len(b), "diff": (np.mean(a) - np.mean(b)) if a and b else None,
                "p_one_sided": None, "p_two_sided": None, "ci95": None}
    diff = float(np.mean(a) - np.mean(b))
    se = float(np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b)))
    t = diff / se if se else 0.0
    df = (np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b)) ** 2 / (
        (np.var(a, ddof=1) / len(a)) ** 2 / (len(a) - 1) + (np.var(b, ddof=1) / len(b)) ** 2 / (len(b) - 1))
    p2 = 2 * stats.t.sf(abs(t), df)
    p1 = stats.t.sf(t, df) if expected_positive else stats.t.cdf(t, df)
    crit = stats.t.ppf(0.975, df)
    return {"n_a": len(a), "n_b": len(b), "diff": diff, "se": se, "t": float(t),
            "p_one_sided": float(p1), "p_two_sided": float(p2),
            "ci95": [diff - crit * se, diff + crit * se],
            "means": [float(np.mean(a)), float(np.mean(b))]}


def main():
    vals = load()
    years = sorted(vals)
    rows = {}
    for y in years:
        s = summer_stats(vals[y])
        gz = W.gan_zhi(y)
        rows[y] = {**s, "gz": gz, "gan": gz[0], "zhi": gz[1]}
    wu = {y: r for y, r in rows.items() if r["gan"] == "戊"}
    tianfu = [y for y in wu if wu[y]["gz"] in ("戊子", "戊午", "戊寅", "戊申")]
    tianxing = [y for y in wu if wu[y]["gz"] in ("戊辰", "戊戌")]
    # 2018 TMAX 缺口
    gap = {y: {"tmax_n": wu[y]["tmax_n"], "tavg_n": wu[y]["tavg_n"]} for y in tianxing}
    # 只用 TMAX 有效 >= 60 天的年份；JJA 92 天，60 天约 65%
    tmax_ok = [y for y in wu if wu[y]["tmax_n"] >= 60]
    tianfu_tmax = [y for y in tianfu if y in tmax_ok]
    tianxing_tmax = [y for y in tianxing if y in tmax_ok]
    # 去趋势：全 1951-2023 线性趋势残差
    def detrend(key):
        ys = [y for y in years if rows[y].get(key) is not None]
        x = np.array(ys, dtype=float); v = np.array([rows[y][key] for y in ys], dtype=float)
        b = np.polyfit(x, v, 1)
        res = v - np.polyval(b, x)
        return dict(zip(ys, res.tolist())), [float(b[0]), float(b[1])]
    det = {key: detrend(key) for key in ("tavg_mean", "tmax_mean", "tmax_max35")}
    def group(key, ys):
        return [rows[y][key] for y in ys]
    def group_det(key, ys):
        d = det[key][0]
        return [d[y] for y in ys if y in d]
    result = {
        "meta": {"date": "2026-12-06", "source": CSV,
                 "scope": "P02/P06 北京 1951-2023 独立复算；戊年天符 vs 天刑；2018 TMAX 缺口处理。",
                 "warning": "2015-2023 已项目层面暴露；本复算为回顾性，不是留出确认。"},
        "wu_years": {str(y): wu[y]["gz"] for y in sorted(wu)},
        "tianfu": tianfu, "tianxing": tianxing,
        "gap_2018": gap,
        "tmax_ok_years": tmax_ok,
        "tmax": {
            "tianfu_years": tianfu_tmax, "tianxing_years": tianxing_tmax,
            "mean_tmax": welch(group("tmax_mean", tianfu_tmax), group("tmax_mean", tianxing_tmax)),
            "mean_tavg": welch(group("tavg_mean", tianfu_tmax), group("tavg_mean", tianxing_tmax)),
            "max35": welch(group("tmax_max35", tianfu_tmax), group("tmax_max35", tianxing_tmax)),
            "detrend_tmax": welch(group_det("tmax_mean", tianfu_tmax), group_det("tmax_mean", tianxing_tmax)),
            "detrend_tavg": welch(group_det("tavg_mean", tianfu_tmax), group_det("tavg_mean", tianxing_tmax)),
            "detrend_max35": welch(group_det("tmax_max35", tianfu_tmax), group_det("tmax_max35", tianxing_tmax)),
        },
        "tavg_sensitivity_include_2018": {
            "tianfu_years": tianfu, "tianxing_years": tianxing,
            "mean_tavg": welch(group("tavg_mean", tianfu), group("tavg_mean", tianxing)),
            "detrend_tavg": welch(group_det("tavg_mean", tianfu), group_det("tavg_mean", tianxing)),
        },
        "group_values": {str(y): {"gz": rows[y]["gz"], "tavg_mean": rows[y]["tavg_mean"],
                                  "tmax_mean": rows[y]["tmax_mean"], "tmax_max35": rows[y]["tmax_max35"],
                                  "tavg_n": rows[y]["tavg_n"], "tmax_n": rows[y]["tmax_n"]}
                         for y in sorted(wu)},
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, default=str)
    print("wu", result["wu_years"])
    print("tianfu", tianfu, "tianxing", tianxing, "gap", gap)
    print("tmax groups", tianfu_tmax, tianxing_tmax)
    for k, v in result["tmax"].items():
        print("tmax", k, v)
    print("tavg sensitivity", result["tavg_sensitivity_include_2018"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
