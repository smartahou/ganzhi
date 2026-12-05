# -*- coding: utf-8 -*-
"""五运六气—北京气温 60年/73年 初步实验（2026-12-05）。

声明：这是对《素问》运气七篇的一种现代气象操作化，不是原典本身就等同于“某地全年平均气温升高”。
原典条件更细（司天/在泉、天符/天刑、主客气），下表先做宏观检验，结论仅作为现代操作化的参考，不代表对原典的验证或证伪。

数据：NOAA GHCN-Daily 北京 CHM00054511 (1945-)。https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/CHM00054511.csv
输出：research/five_element_climate_20261205.json
"""
import csv
import io
import json
import math
import os
import statistics
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = r"C:\Users\Public\beijing_ghcnd_daily.csv"  # 如未下载，先跑下载命令
OUT = os.path.join(ROOT, "research", "five_element_climate_20261205.json")

# 天干按年份末位：甲子=4 ... 癸酉=3
TG_BY_LAST = {4: "甲", 5: "乙", 6: "丙", 7: "丁", 8: "戊", 9: "己", 0: "庚", 1: "辛", 2: "壬", 3: "癸"}
TIAN_CRIMINAL_WU = {"戊辰", "戊戌"}  # 上見太陽，天刑運，火化減半，非太過（卷20岁火太过注）

def load(path):
    d = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            ymd = row["DATE"]
            y = int(ymd[:4]); mo = int(ymd[5:7]); da = int(ymd[8:10])
            def num(k):
                v = row.get(k, "")
                if v in ("", None): return None
                try: return float(v)
                except ValueError: return None
            tmax, tmin = num("TMAX"), num("TMIN")
            tavg = row.get("TAVG")
            tavg = num("TAVG") if num("TAVG") is not None else ((tmax + tmin) / 2 if tmax is not None and tmin is not None else None)
            d[y][(mo, da)] = {"tmax": tmax, "tmin": tmin, "tavg": tavg}
    return d


def yearly(d, y):
    m = d[y]
    if not m: return None
    vals = [v["tavg"] for v in m.values() if v["tavg"] is not None]
    if len(vals) < 330: return None
    s = [v["tavg"] for (mo, da), v in m.items() if v["tavg"] is not None and mo in (6, 7, 8)]
    heat = sum(1 for v in m.values() if v["tmax"] is not None and v["tmax"] >= 35)
    hot30 = sum(1 for v in m.values() if v["tmax"] is not None and v["tmax"] >= 30)
    cold = sum(1 for v in m.values() if v["tmin"] is not None and v["tmin"] <= -5)
    return {"n": len(vals), "tavg": statistics.mean(vals), "summer": statistics.mean(s) if s else None,
            "heat35": heat, "hot30": hot30, "cold5": cold}


def perm_test(a, b, n=20000, seed=20261205):
    """Two-sided permutation p for difference of means."""
    import random
    random.seed(seed)
    obs = statistics.mean(a) - statistics.mean(b)
    pool = a + b; na = len(a)
    cnt = 0
    for _ in range(n):
        random.shuffle(pool)
        d = statistics.mean(pool[:na]) - statistics.mean(pool[na:])
        if abs(d) >= abs(obs):
            cnt += 1
    return obs, cnt / n


def detrend(pairs):
    """pairs: [(year, value)] -> residual list after OLS on year."""
    if len(pairs) < 3: return [v for _, v in pairs]
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx = statistics.mean(xs); my = statistics.mean(ys)
    den = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in pairs) / den if den else 0.0
    inter = my - slope * mx
    return [y - (inter + slope * x) for x, y in pairs]


def main():
    if not os.path.exists(CSV):
        print("missing CSV", CSV); return
    d = load(CSV)
    years = sorted(d)
    print("year range", years[0], years[-1])
    rows = {}
    for y in years:
        tg = TG_BY_LAST[y % 10]
        r = yearly(d, y)
        if r:
            r["year"] = y; r["tg"] = tg; rows[y] = r
    BRANCH = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

    def gz(y):
        return TG_BY_LAST[y % 10] + BRANCH[(y - 4) % 12]

    results = {}
    # 两个窗口：1951-2023（可用全部），1961-2020（60年，一甲子）
    for lo, hi in [(1951, 2023), (1961, 2020)]:
        sub = {y: r for y, r in rows.items() if lo <= y <= hi}
        win = {}
        print("=== window", lo, hi, "n", len(sub))
        wu = [r for y, r in sub.items() if r["tg"] == "戊"]
        nonwu = [r for y, r in sub.items() if r["tg"] != "戊"]
        bing = [r for y, r in sub.items() if r["tg"] == "丙"]
        nonbing = [r for y, r in sub.items() if r["tg"] != "丙"]
        print("戊年", [gz(r["year"]) for r in wu])
        print("丙年", [gz(r["year"]) for r in bing])
        def metric(r, kind):
            return r["tavg"] if kind == "annual" else r["summer"]

        resmaps = {}
        for kind in ("annual", "summer"):
            pairs = [(y, metric(r, kind)) for y, r in sub.items() if metric(r, kind) is not None]
            res = detrend(pairs)
            resmaps[kind] = {y: v for (y, _), v in zip(pairs, res)}
        for label, A, B in [("戊 vs 非戊 annual", wu, nonwu), ("丙 vs 非丙 annual", bing, nonbing),
                            ("戊 vs 非戊 summer", wu, nonwu), ("丙 vs 非丙 summer", bing, nonbing)]:
            kind = "annual" if "annual" in label else "summer"
            aa = [metric(r, kind) for r in A if metric(r, kind) is not None]
            bb = [metric(r, kind) for r in B if metric(r, kind) is not None]
            entry = {"label": label, "nA": len(aa), "nB": len(bb)}
            if aa and bb:
                entry.update({"meanA": round(statistics.mean(aa), 2), "meanB": round(statistics.mean(bb), 2),
                              "raw_obs": round(statistics.mean(aa) - statistics.mean(bb), 3)})
                obs, p = perm_test(aa, bb)
                aa_d = [resmaps[kind][r["year"]] for r in A if metric(r, kind) is not None]
                bb_d = [resmaps[kind][r["year"]] for r in B if metric(r, kind) is not None]
                obsd, pd = perm_test(aa_d, bb_d)
                entry.update({"raw_p": round(p, 4), "detrend_obs": round(obsd, 3), "detrend_p": round(pd, 4)})
                print(label, "raw obs", round(obs, 3), "raw p", round(p, 4), "detrend obs",
                      round(obsd, 3), "detrend p", round(pd, 4), "nA", len(aa), "nB", len(bb),
                      "meanA", round(statistics.mean(aa), 2), "meanB", round(statistics.mean(bb), 2))
            else:
                entry.update({"meanA": None, "meanB": None, "raw_obs": None, "raw_p": None,
                              "detrend_obs": None, "detrend_p": None})
            win[label] = entry
        # 戊年内部：天符 vs 天刑（summer）；天刑=戊辰/戊戌，火化減半，非太過（卷20岁火太过注）
        tianfu = [r for r in wu if gz(r["year"]) not in ("戊辰", "戊戌")]
        tianxing = [r for r in wu if gz(r["year"]) in ("戊辰", "戊戌")]
        aa = [r["summer"] for r in tianfu if r["summer"] is not None]
        bb = [r["summer"] for r in tianxing if r["summer"] is not None]
        print("戊 summer 天符", [gz(r["year"]) for r in tianfu], "天刑", [gz(r["year"]) for r in tianxing])
        entry = {"nA": len(aa), "nB": len(bb)}
        if aa and bb:
            entry.update({"meanA": round(statistics.mean(aa), 2), "meanB": round(statistics.mean(bb), 2),
                          "raw_obs": round(statistics.mean(aa) - statistics.mean(bb), 3)})
            obs, p = perm_test(aa, bb)
            aa_d = [resmaps["summer"][r["year"]] for r in tianfu if r["summer"] is not None]
            bb_d = [resmaps["summer"][r["year"]] for r in tianxing if r["summer"] is not None]
            obsd, pd = perm_test(aa_d, bb_d)
            entry.update({"raw_p": round(p, 4), "detrend_obs": round(obsd, 3), "detrend_p": round(pd, 4)})
            print("戊夏 天符vs天刑 raw obs", round(obs, 3), "raw p", round(p, 4), "meanA",
                  round(statistics.mean(aa), 2), "meanB", round(statistics.mean(bb), 2),
                  "detrend obs", round(obsd, 3), "detrend p", round(pd, 4))
        else:
            entry.update({"raw_obs": None, "raw_p": None, "detrend_obs": None, "detrend_p": None})
        win["戊夏 天符vs天刑"] = entry
        results[f"{lo}-{hi}"] = win
    print("done")
    out = {"date": "2026-12-05", "source": "NOAA GHCN-Daily CHM00054511 Beijing",
           "units": "TAVG/mean in 0.1 C; temperature from GHCN-Daily TAVG (or (TMAX+TMIN)/2)",
           "windows": results}
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
