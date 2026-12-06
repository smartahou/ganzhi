# -*- coding: utf-8 -*-
"""P02/P06 快速核验：戊年天符 vs 天刑，北京 1951-2023 TMAX。"""
import csv, io, json, os
import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "CHM00054511.csv")
OUT = os.path.join(ROOT, "research", "wuyun_tianfu_tianxing_20261216.json")
G = list("甲乙丙丁戊己庚辛壬癸")
B = list("子丑寅卯辰巳午未申酉戌亥")


def gz(y):
    i = (y - 1984) % 60
    return G[i % 10] + B[i % 12]


def load():
    tmax, tavg = {}, {}
    with io.open(CSV, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            ds = x["DATE"]
            if ds < "1951-01-01" or ds > "2023-12-31":
                continue
            y, m, d = map(int, ds.split("-"))
            for col, store in (("TMAX", tmax), ("TAVG", tavg)):
                if not x[col].strip():
                    continue
                attrs = x[col + "_ATTRIBUTES"].split(",")
                q = attrs[1].strip() if len(attrs) > 1 else ""
                if q:
                    continue
                store[(y, m, d)] = int(x[col]) / 10.0
    return tmax, tavg


def summer_stats(data, y):
    vals = [v for (yy, m, d), v in data.items() if yy == y and m in (6, 7, 8)]
    if len(vals) < 80:
        return None, None
    return float(np.mean(vals)), int(sum(1 for v in vals if v >= 35.0))


def main():
    tmax, _ = load()
    rows = []
    for y in range(1951, 2024):
        g = gz(y)
        if g[0] != "戊":
            continue
        mean, hot = summer_stats(tmax, y)
        if mean is None:
            continue
        subtype = "tianfu" if g in ("戊子", "戊午", "戊寅", "戊申") else ("tianxing" if g in ("戊辰", "戊戌") else "other")
        rows.append({"year": y, "gz": g, "subtype": subtype, "summer_tmax_mean": mean, "hot35_days": hot})
    a = [r["summer_tmax_mean"] for r in rows if r["subtype"] == "tianfu"]
    b = [r["summer_tmax_mean"] for r in rows if r["subtype"] == "tianxing"]
    ah = [r["hot35_days"] for r in rows if r["subtype"] == "tianfu"]
    bh = [r["hot35_days"] for r in rows if r["subtype"] == "tianxing"]
    # detrend all summers
    years = np.array([r["year"] for r in rows]); vals = np.array([r["summer_tmax_mean"] for r in rows])
    slope, intercept = np.polyfit(years, vals, 1)
    resid = vals - (slope * years + intercept)
    # explicit residual groups
    ar = [resid[i] for i, r in enumerate(rows) if r["subtype"] == "tianfu"]
    br = [resid[i] for i, r in enumerate(rows) if r["subtype"] == "tianxing"]
    out = {
        "meta": {"date": "2026-12-16", "station": "CHM00054511", "window": "1951-2023", "metric": "JJA mean TMAX / hot35 days", "excluded_years": [2018], "coverage_note": "2018年夏季TMAX仅2个有效日，按>=80%覆盖率规则剔除；故天刑仅1958/1988两年。"},
        "rows": rows,
        "tianfu_n": len(a), "tianxing_n": len(b),
        "tianfu_mean": float(np.mean(a)), "tianxing_mean": float(np.mean(b)),
        "diff_tianfu_minus_tianxing": float(np.mean(a) - np.mean(b)),
        "welch_p_two_sided": float(stats.ttest_ind(a, b, equal_var=False).pvalue),
        "detrended_diff_tianfu_minus_tianxing": float(np.mean(ar) - np.mean(br)),
        "detrended_welch_p_two_sided": float(stats.ttest_ind(ar, br, equal_var=False).pvalue),
        "hot35_tianfu_mean": float(np.mean(ah)), "hot35_tianxing_mean": float(np.mean(bh)),
        "hot35_diff": float(np.mean(ah) - np.mean(bh)),
        "hot35_welch_p_two_sided": float(stats.ttest_ind(ah, bh, equal_var=False).pvalue),
    }
    io.open(OUT, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1))
    print("rows", [(r["year"], r["gz"], r["subtype"]) for r in rows])


if __name__ == "__main__":
    main()
