# -*- coding: utf-8 -*-
"""五运六气 2027–2035 v2 前瞻预测评分脚本（冻结版，2026-12-06）

协议：research/wuyun_v2_scoring_protocol_20261206.json
预测：research/wuyun_predictions_2027_2035_v2_20261206.json
SHA256 9fd55a81d248d9a1f69ca607668de7e5938a550aed11031fc627e867b46d61b1

用法：
  python tools/wuyun_v2_score_20261206.py --year 2027
  python tools/wuyun_v2_score_20261206.py --all
  python tools/wuyun_v2_score_20261206.py --demo 2015 2024   # 仅测试管线，不评 v2

规则：缺测/覆盖不足/变量不可得 -> unscorable；不改预测；不换站点。
"""
import argparse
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

CSV = os.path.join(ROOT, "data", "CHM00054511.csv")
PRED = os.path.join(ROOT, "research", "wuyun_predictions_2027_2035_v2_20261206.json")
PROTO = os.path.join(ROOT, "research", "wuyun_v2_scoring_protocol_20261206_v2.json")
OUT = os.path.join(ROOT, "research", "wuyun_v2_scores_20261206_v2.json")
DEMO_OUT = os.path.join(ROOT, "research", "wuyun_v2_scoring_demo_20261206_v2.json")
RNG = np.random.RandomState(20261206)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_daily():
    tavg, tmax, prcp = {}, {}, {}
    with open(CSV, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            ds = x["DATE"]
            y, m, d = map(int, ds.split("-"))
            for col, out in (("TAVG", tavg), ("TMAX", tmax), ("PRCP", prcp)):
                if not x.get(col, "").strip():
                    continue
                attrs = x[col + "_ATTRIBUTES"].split(",")
                q = attrs[1].strip() if len(attrs) > 1 else ""
                if q:
                    continue
                out[(y, m, d)] = int(x[col]) / 10.0
    return {"tavg": tavg, "tmax": tmax, "prcp": prcp}


def mean_seg(data, start, end):
    cur, vals, total = start, [], 0
    while cur < end:
        total += 1
        v = data.get((cur.year, cur.month, cur.day))
        if v is not None:
            vals.append(v)
        cur += timedelta(days=1)
    if total == 0 or len(vals) / total < 0.8:
        return None, len(vals), total
    return float(np.mean(vals)), len(vals), total


def window_value(daily, var, kind, y):
    data = daily[var]
    if kind == "summer":
        a, b = date(y, 6, 1), date(y, 9, 1)
    elif kind == "upper":
        a, b = W.term_date(y - 1, 2), W.term_date(y, 14)
    elif kind == "lower":
        a, b = W.term_date(y, 14), W.term_date(y, 2)
    elif kind == "winter":
        a, b = W.term_date(y, 22), W.term_date(y, 2)
    else:
        raise ValueError(kind)
    return mean_seg(data, a, b)


def window_audit():
    """P03/终之气窗口审计：term_date(y,2) 已是下一公历年的大寒，不再加 1。"""
    return {
        "P03_2031": {"start": str(W.term_date(2031, 22)), "end": str(W.term_date(2031, 2)),
                     "note": "end=大寒2032；term_date(y,2) 已是下一公历年，不再用 term_date(y+1,2)。"},
        "P03_2024_example": {"start": str(W.term_date(2024, 22)), "end": str(W.term_date(2024, 2)),
                             "note": "示例：2024 终之气=2024-11-22 至 2025-01-20，不是 2026-01。"},
        "P07_2031_upper": {"start": str(W.term_date(2030, 2)), "end": str(W.term_date(2031, 14))},
        "P07_2031_lower": {"start": str(W.term_date(2031, 14)), "end": str(W.term_date(2031, 2))}
    }


def baseline_trend(daily, var, kind, target, lo=1991, hi=2020):
    xs, ys = [], []
    for y in range(lo, hi + 1):
        v, n, t = window_value(daily, var, kind, y)
        if v is not None:
            xs.append(y)
            ys.append(v)
    if len(xs) < 25:
        return None
    b = np.polyfit(xs, ys, 1)
    return float(np.polyval(b, target)), float(np.mean(ys)), len(xs)


def score_direction(pred, anomaly, tie):
    if anomaly is None or pred is None:
        return None
    if abs(anomaly) <= tie:
        return 0.5
    sign = 1 if anomaly > 0 else -1
    want = {"warmer": 1, "colder": -1, "wetter": 1, "drier": -1, "windier": 1}
    if pred not in want:
        return None
    return 1.0 if sign == want[pred] else 0.0


def binom_p(hits):
    """精确二项：只对非平局命中做 sign test；0.5 平局单列，不折成半次整数。"""
    vals = [h for h in hits if h is not None and h != 0.5]
    if not vals:
        return None
    k = int(round(sum(vals)))
    n = len(vals)
    return float(stats.binomtest(k, n, 0.5).pvalue)


def cluster_ci(pairs, n_boot=10000):
    """年份聚类 bootstrap：pairs=[(year, hit), ...]；同一年多个预测不拆成独立样本。"""
    vals = [(y, h) for y, h in pairs if h is not None]
    if not vals:
        return None
    years = sorted(set(y for y, _ in vals))
    boots = []
    for _ in range(n_boot):
        sampled = [years[i] for i in RNG.randint(0, len(years), len(years))]
        hs = [h for y, h in vals if y in sampled]
        if hs:
            boots.append(float(np.mean(hs)))
    return [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]


def score_year(daily, pred_year):
    y = pred_year["year"]
    out = {"year": y, "gz": pred_year["gz"], "predictions": []}
    # 温度：上下半年
    for half in ("upper", "lower"):
        key = "upper_direction" if half == "upper" else "lower_direction"
        pred = pred_year.get("p07", {}).get(key)
        if pred is None:
            continue
        v, n, tot = window_value(daily, "tavg", half, y)
        base = baseline_trend(daily, "tavg", half, y)
        if v is None or base is None:
            out["predictions"].append({"target": f"p07_{half}", "pred": pred,
                                       "status": "unscorable_missing_data",
                                       "coverage": n / tot if tot else None})
            continue
        trend_base, fixed_base, nbase = base
        anom = v - trend_base
        anom_fixed = v - fixed_base
        hit = score_direction(pred, anom, 0.05)
        out["predictions"].append({"target": f"p07_{half}", "pred": pred,
                                   "value": v, "baseline_trend": trend_base,
                                   "baseline_fixed": fixed_base,
                                   "anomaly_trend": anom, "anomaly_fixed": anom_fixed,
                                   "hit_primary": hit,
                                   "hit_secondary": score_direction(pred, anom_fixed, 0.05),
                                   "confidence": pred_year.get("p07", {}).get("confidence"),
                                   "coverage": n / tot if tot else None,
                                   "status": "scored" if hit is not None else "unscorable"})
    # 降水：上下半年
    for half in ("upper", "lower"):
        # 从 p07 方向推断降水；v2 的 p07 方向字段混合温度/降水/风
        pred = pred_year.get("p07", {}).get("upper_direction" if half == "upper" else "lower_direction")
        if pred not in ("wetter", "drier"):
            continue
        v, n, tot = window_value(daily, "prcp", half, y)
        base = baseline_trend(daily, "prcp", half, y)
        if v is None or base is None:
            out["predictions"].append({"target": f"p07_{half}", "pred": pred,
                                       "status": "unscorable_missing_data",
                                       "coverage": n / tot if tot else None})
            continue
        trend_base, fixed_base, nbase = base
        anom = v - fixed_base
        out["predictions"].append({"target": f"p07_{half}", "pred": pred,
                                   "value": v, "baseline_fixed": fixed_base,
                                   "anomaly_fixed": anom,
                                   "hit_primary": score_direction(pred, anom, 0.01),
                                   "hit_secondary": score_direction(pred, v - trend_base, 0.01),
                                   "confidence": pred_year.get("p07", {}).get("confidence"),
                                   "coverage": n / tot if tot else None,
                                   "status": "scored"})
    # 风：GHCN 无风；若未来提供 ERA5 CSV 再评
    for half in ("upper", "lower"):
        pred = pred_year.get("p07", {}).get("upper_direction" if half == "upper" else "lower_direction")
        if pred != "windier":
            continue
        out["predictions"].append({"target": f"p07_{half}", "pred": pred,
                                   "status": "unscorable_missing_variable",
                                   "note": "GHCN CHM00054511 无风速；需 ERA5，且提取脚本须在 2027 前冻结。"})
    # P02 2028
    if pred_year.get("p02"):
        v, n, tot = window_value(daily, "tavg", "summer", y)
        base = baseline_trend(daily, "tavg", "summer", y)
        if v is None or base is None:
            out["predictions"].append({"target": "P02_summer", "pred": "summer_heat_above_baseline",
                                       "status": "unscorable_missing_data"})
        else:
            trend_base, fixed_base, nbase = base
            anom = v - trend_base
            out["predictions"].append({"target": "P02_summer", "pred": "summer_heat_above_baseline",
                                       "value": v, "baseline_trend": trend_base,
                                       "anomaly_trend": anom,
                                       "hit_primary": 1.0 if anom > 0.05 else (0.5 if abs(anom) <= 0.05 else 0.0),
                                       "confidence": pred_year["p02"].get("confidence"),
                                       "status": "scored"})
    # P03 reverse 2031
    if pred_year.get("p03_reverse"):
        v, n, tot = window_value(daily, "tavg", "winter", y)
        base = baseline_trend(daily, "tavg", "winter", y)
        if v is None or base is None:
            out["predictions"].append({"target": "P03_reverse_winter", "pred": "winter_cold_below_baseline",
                                       "status": "unscorable_missing_data"})
        else:
            trend_base, fixed_base, nbase = base
            anom = v - trend_base
            out["predictions"].append({"target": "P03_reverse_winter", "pred": "winter_cold_below_baseline",
                                       "value": v, "baseline_trend": trend_base,
                                       "anomaly_trend": anom,
                                       "hit_primary": 1.0 if anom > 0.05 else (0.5 if abs(anom) <= 0.05 else 0.0),
                                       "confidence": pred_year["p03_reverse"].get("confidence"),
                                       "status": "scored"})
    return out


def aggregate(results):
    def collect(prefix_pred):
        hits = []
        for r in results:
            for p in r["predictions"]:
                if p.get("status") != "scored":
                    continue
                if p["target"].startswith("p07_") and p["pred"] in prefix_pred:
                    hits.append(p["hit_primary"])
        return hits

    def collect(pred_filter):
        out = []
        for r in results:
            for p in r["predictions"]:
                if p.get("status") == "scored" and pred_filter(p):
                    out.append((r["year"], p["hit_primary"], p.get("confidence")))
        return out

    temp = collect(lambda p: p["target"].startswith("p07_") and p["pred"] in ("warmer", "colder"))
    prcp = collect(lambda p: p["target"].startswith("p07_") and p["pred"] in ("wetter", "drier"))
    wind = collect(lambda p: p["target"].startswith("p07_") and p["pred"] == "windier")
    p02 = collect(lambda p: p["target"] == "P02_summer")
    p03 = collect(lambda p: p["target"] == "P03_reverse_winter")

    def summarize(pairs):
        vals = [(y, h, c) for y, h, c in pairs if h is not None]
        if not vals:
            return {"n": 0, "hit_rate": None}
        hits = [h for _, h, _ in vals]
        eff = [h for h in hits if h != 0.5]
        pmap = {"low": 0.5, "medium": 0.6, "high": 0.7}
        brier = float(np.mean([(pmap.get(c, 0.5) - h) ** 2 for _, h, c in vals]))
        brier05 = float(np.mean([(0.5 - h) ** 2 for _, h, _ in vals]))
        return {"n": len(vals), "n_years": len(set(y for y, _, _ in vals)),
                "n_ties": len(hits) - len(eff),
                "n_eff": len(eff),
                "hit_rate_all": float(np.mean(hits)),
                "hit_rate_eff": float(np.mean(eff)) if eff else None,
                "ci95_year_cluster": cluster_ci([(y, h) for y, h, _ in vals]),
                "binom_p_eff": binom_p(hits),
                "brier_researcher_mapping": brier,
                "brier_p05": brier05,
                "hits": [float(h) for h in hits],
                "note": "二项 p 仅基于非平局且假设可交换；年份聚类 CI 为主。Brier 的 0.5/0.6 是研究者约定，不是传统理论概率。"}

    return {"temperature": summarize(temp), "precipitation": summarize(prcp),
            "wind": summarize(wind), "P02_2028": summarize(p02),
            "P03_2031": summarize(p03),
            "note": "单事件 p 值无意义；只作描述。温度为主终点；九年不是 iid 伯努利。"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--demo", nargs=2, type=int)
    args = ap.parse_args()
    daily = load_daily()
    preds = json.load(open(PRED, encoding="utf-8"))["predictions"]
    if args.demo:
        lo, hi = args.demo
        results = []
        for y in range(lo, hi + 1):
            # demo 用同一年 v2 的结构作占位，只测管线，不评真实承诺
            py = next((p for p in preds if p["year"] == y), None)
            if py is None:
                py = {"year": y, "gz": W.gan_zhi(y), "p07": {"upper_direction": "warmer",
                                                            "lower_direction": "colder",
                                                            "confidence": "low"}}
            results.append(score_year(daily, py))
        out = {"meta": {"date": "2026-12-06", "mode": "demo_pipeline_only",
                        "years": [lo, hi], "note": "仅测试窗口/基线/评分管线；不评 v2 承诺。",
                        "predictions_sha256": sha256_file(PRED),
                        "window_audit": window_audit(),
                        "protocol_sha256": sha256_file(PROTO)},
               "results": results, "aggregate": aggregate(results)}
        with open(DEMO_OUT, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1, default=str)
        print("demo wrote", DEMO_OUT)
        print("aggregate", out["aggregate"])
        return
    if args.year:
        py = next((p for p in preds if p["year"] == args.year), None)
        if py is None:
            raise SystemExit(f"no v2 prediction for {args.year}")
        results = [score_year(daily, py)]
    else:
        results = [score_year(daily, p) for p in preds]
    out = {"meta": {"date": "2026-12-06", "mode": "official_v2",
                    "predictions": PRED, "predictions_sha256": sha256_file(PRED),
                    "protocol": PROTO, "protocol_sha256": sha256_file(PROTO),
                    "window_audit": window_audit(),
                    "script": os.path.abspath(__file__), "script_sha256": sha256_file(os.path.abspath(__file__)),
                    "station": "CHM00054511", "note": "未修改预测；缺测记 unscorable。"},
           "results": results, "aggregate": aggregate(results)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("wrote", OUT)
    print("aggregate", out["aggregate"])


if __name__ == "__main__":
    main()
