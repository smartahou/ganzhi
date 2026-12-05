# -*- coding: utf-8 -*-
"""宋代神在日统计 v2：实际/原定/取消分离 + 聚类自助 + 效应量 · 2026-12-05

回应审查：
  - 不把实际日、原定日、取消记录混为独立样本；
  - 1006 原定/改期作配对；1032 两条、1188 四月两条作同月/同仪式聚类；
  - 主分析只用“实际举行”的主日；多日行事只取主日，另做“全部日期”敏感性；
  - 聚类自助与聚类置换，控制同仪式/同年/同月相关；
  - 报告 RD/RR/OR 及 95% 区间，不只 p 值；
  - 直接标准化事项类型/季节/史源构成；
  - 纪日冲突与星命月边界做 b 敏感性（b 只依赖干支，月界不影响）；
  - 明确 a 列不可复算。

输出：research/historical_stats_v2_20261205.json
"""
import json
import math
import os
import random
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(ROOT, "research", "tang_song_zeri_corpus_20261205.json")
OUT = os.path.join(ROOT, "research", "historical_stats_v2_20261205.json")
SHENZAI_35 = set("""甲子 乙丑 丁卯 戊辰 辛未 壬申 癸酉 甲戌 丁丑 己卯 庚辰 壬午 甲申 乙酉 丙戌 丁亥 己丑 辛卯 甲午 乙未 丙申 丁酉 乙巳 丙午 丁未 戊申 己酉 庚戌 乙卯 丙辰 丁巳 戊午 己未 辛酉 癸亥""".split())


def comb(n, k):
    if k < 0 or k > n:
        return 0
    return math.factorial(n) // (math.factorial(k) * math.factorial(n - k))


def fisher_exact(a, b, c, d):
    n = a + b + c + d
    r1, c1 = a + b, a + c
    def p(x):
        return comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
    obs = p(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    return sum(p(x) for x in range(lo, hi + 1) if p(x) <= obs + 1e-15)


def source_type(s):
    if "宋会要" in s:
        return "会要"
    if "宋史" in s:
        return "宋史"
    if "长编" in s:
        return "长编"
    if "玉海" in s:
        return "玉海"
    return "其他"


def season_of(month):
    if month in (1, 2, 3):
        return "春"
    if month in (4, 5, 6):
        return "夏"
    if month in (7, 8, 9):
        return "秋"
    return "冬"


def event_actual(e):
    """返回实际举行主日；1006 用 extra actual，其他用主日。"""
    if e["kind"] == "planned_actual":
        for x in e.get("extra_dates", []):
            if x.get("role") == "actual":
                c = x["conversion"]
                return {"gz": x["gz"], "lunar_day": x["lunar_day"], "solar": c.get("solar"),
                        "jdn": c.get("jdn"), "role": "actual_extra"}
        return None
    if e["kind"] == "cancelled":
        return None
    return {"gz": e["claimed_gz"], "lunar_day": e["lunar_day"],
            "solar": e["conversion"].get("solar"), "jdn": e["jdn"], "role": "primary"}


def event_planned(e):
    if e["kind"] in ("planned_actual", "cancelled"):
        return {"gz": e["claimed_gz"], "lunar_day": e["lunar_day"],
                "solar": e["conversion"].get("solar"), "jdn": e["jdn"], "role": "planned"}
    return None


CLUSTER_RITUAL = {
    "SONG-1006-0112": "C1006",
    "SONG-1032-1111": "C1032", "SONG-1032-1106": "C1032",
    "SONG-1188-0420": "C1188-04", "SONG-1188-0426": "C1188-04",
    "SONG-1017-0109": "C1017", "SONG-1056-0911": "C1056",
    "SONG-1188-MT": "C1188-MT",
}


def cluster_id(e, mode="ritual"):
    if mode == "ritual":
        return CLUSTER_RITUAL.get(e["id"], e["id"])
    if mode == "year":
        return str(e["year"])
    if mode == "type_year":
        return e["event_type"] + "|" + str(e["year"])
    return e["id"]


def make_rows(events, include_cancelled=False, use_extra_actual=False):
    rows = []
    for e in events:
        if e["kind"] == "cancelled" and not include_cancelled:
            continue
        a = event_actual(e)
        if a is None:
            continue
        rows.append({
            "id": e["id"], "year": e["year"], "period": e["period"],
            "event_type": e["event_type"], "source_type": source_type(e["source"]),
            "lunar_month": e["lunar_month"], "season": season_of(e["lunar_month"]),
            "xingming_month": e.get("xingming_month_calc"),
            "xingming_season": season_of(e.get("xingming_month_calc") or e["lunar_month"]),
            "gz": a["gz"], "b": a["gz"] in SHENZAI_35,
            "role": a["role"], "gz_match": e.get("gz_match"),
            "cluster_ritual": cluster_id(e, "ritual"),
            "cluster_year": cluster_id(e, "year"),
            "cluster_type_year": cluster_id(e, "type_year"),
        })
    return rows


def rates(rows):
    out = {}
    for per in ("北宋", "南宋"):
        rs = [r for r in rows if r["period"] == per]
        n = len(rs); k = sum(1 for r in rs if r["b"])
        out[per] = {"n": n, "b": k, "rate": k / n if n else None}
    n1 = out["北宋"]["n"]; k1 = out["北宋"]["b"]
    n2 = out["南宋"]["n"]; k2 = out["南宋"]["b"]
    rd = (k1 / n1 - k2 / n2) if n1 and n2 else None
    rr = (k1 / n1) / (k2 / n2) if n1 and n2 and k2 else None
    orv = (k1 * (n2 - k2)) / ((n1 - k1) * k2) if (n1 - k1) * k2 else None
    out["effect"] = {
        "rd": rd, "rr": rr, "or": orv,
        "fisher_p": fisher_exact(k1, n1 - k1, k2, n2 - k2) if n1 and n2 else None,
    }
    return out


def cluster_bootstrap(rows, ckey, n_boot=10000, seed=0):
    rng = random.Random(seed)
    byc = defaultdict(list)
    for r in rows:
        byc[r[ckey]].append(r)
    clusters = list(byc.values())
    reps = []
    for _ in range(n_boot):
        # 分层：按时期分别重采样聚类
        samp = []
        for per in ("北宋", "南宋"):
            cs = [c for c in clusters if c[0]["period"] == per]
            if not cs:
                continue
            pick = [rng.choice(cs) for _ in range(len(cs))]
            for c in pick:
                samp.extend(c)
        rr = rates(samp)["effect"]
        if rr["rd"] is not None:
            reps.append(rr)
    def ci(key):
        vals = sorted(x[key] for x in reps if x[key] is not None)
        if len(vals) < 100:
            return None
        return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)]
    return {"n_clusters": len(clusters), "n_boot": len(reps),
            "rd_ci": ci("rd"), "rr_ci": ci("rr"), "or_ci": ci("or")}


def cluster_permutation(rows, ckey, n_perm=20000, seed=0):
    rng = random.Random(seed)
    byc = defaultdict(list)
    for r in rows:
        byc[r[ckey]].append(r)
    clusters = list(byc.values())
    obs = rates(rows)["effect"]["rd"]
    cnt = 0
    for _ in range(n_perm):
        perm = []
        labels = [c[0]["period"] for c in clusters]
        rng.shuffle(labels)
        for lab, c in zip(labels, clusters):
            for r in c:
                perm.append({**r, "period": lab})
        rd = rates(perm)["effect"]["rd"]
        if rd is not None and abs(rd) >= abs(obs) - 1e-12:
            cnt += 1
    return {"n_clusters": len(clusters), "n_perm": n_perm,
            "p": round((cnt + 1) / (n_perm + 1), 6), "observed_rd": round(obs, 4)}


def standardize(rows, strata_key):
    strata = defaultdict(lambda: {"北宋": [0, 0], "南宋": [0, 0]})
    for r in rows:
        s = r[strata_key]
        strata[s][r["period"]][1] += 1
        if r["b"]:
            strata[s][r["period"]][0] += 1
    pooled = {s: v["北宋"][1] + v["南宋"][1] for s, v in strata.items()}
    total = sum(pooled.values())
    used = [s for s in strata if strata[s]["北宋"][1] and strata[s]["南宋"][1]]
    wsum = sum(pooled[s] for s in used)
    if not wsum:
        return {"strata": len(strata), "used": 0}
    def std(per):
        return sum(pooled[s] * (strata[s][per][0] / strata[s][per][1]) for s in used) / wsum
    r1, r2 = std("北宋"), std("南宋")
    return {"strata": len(strata), "used": len(used),
            "weights_used": {s: pooled[s] for s in used},
            "std_rates": {"北宋": round(r1, 4), "南宋": round(r2, 4)},
            "std_rd": round(r1 - r2, 4),
            "raw_table": {s: strata[s] for s in strata}}


def main():
    payload = json.load(open(CORPUS, encoding="utf-8"))
    events = payload["song_events"]
    actual = make_rows(events, include_cancelled=False)
    actual_all_dates = []
    for e in events:
        if e["kind"] == "planned_actual":
            a = event_actual(e)
            if a:
                actual_all_dates.append({**a, "event": e})
        else:
            actual_all_dates.append({**event_actual(e), "event": e} if event_actual(e) else None)
    # 全部日期（含多日行事额外日）
    actual_multi = []
    for e in events:
        if e["kind"] == "cancelled":
            continue
        a = event_actual(e)
        if a:
            actual_multi.append({**a, "event": e})
        for x in e.get("extra_dates", []):
            if x.get("role") == "extra":
                c = x["conversion"]
                actual_multi.append({"gz": x["gz"], "lunar_day": x["lunar_day"],
                                     "solar": c.get("solar"), "jdn": c.get("jdn"),
                                     "role": "extra", "event": e})
    planned = []
    for e in events:
        p = event_planned(e)
        if p:
            planned.append({**p, "event": e})

    def raw_primary_rows(evs):
        rows = []
        for e in evs:
            rows.append({
                "id": e["id"], "year": e["year"], "period": e["period"],
                "event_type": e["event_type"], "source_type": source_type(e["source"]),
                "lunar_month": e["lunar_month"], "season": season_of(e["lunar_month"]),
                "xingming_month": e.get("xingming_month_calc"),
                "xingming_season": season_of(e.get("xingming_month_calc") or e["lunar_month"]),
                "gz": e["claimed_gz"], "b": e["claimed_gz"] in SHENZAI_35,
                "role": "raw_primary", "gz_match": e.get("gz_match"),
                "cluster_ritual": cluster_id(e, "ritual"),
                "cluster_year": cluster_id(e, "year"),
                "cluster_type_year": cluster_id(e, "type_year"),
            })
        return rows

    scenarios = {}
    scenarios["S0_raw_all_primary"] = raw_primary_rows(events)
    scenarios["S1_actual_only"] = actual
    scenarios["S2_actual_exclude_1032_dup"] = [r for r in actual if r["id"] != "SONG-1032-1111"]
    scenarios["S3_actual_exclude_1188_apr"] = [r for r in actual if r["id"] not in ("SONG-1188-0420", "SONG-1188-0426")]
    scenarios["S4_actual_exclude_1006_pair"] = [r for r in actual if r["id"] != "SONG-1006-0112"]
    scenarios["S5_actual_all_multidates"] = []
    for x in actual_multi:
        e = x["event"]
        scenarios["S5_actual_all_multidates"].append({
            "id": e["id"], "year": e["year"], "period": e["period"],
            "event_type": e["event_type"], "source_type": source_type(e["source"]),
            "lunar_month": e["lunar_month"], "season": season_of(e["lunar_month"]),
            "xingming_month": e.get("xingming_month_calc"),
            "xingming_season": season_of(e.get("xingming_month_calc") or e["lunar_month"]),
            "gz": x["gz"], "b": x["gz"] in SHENZAI_35, "role": x["role"],
            "cluster_ritual": cluster_id(e, "ritual"), "cluster_year": cluster_id(e, "year"),
            "cluster_type_year": cluster_id(e, "type_year"),
        })

    out = {"meta": {"date": "2026-12-05", "source": CORPUS,
                    "scope": "实际/原定/取消分离；聚类自助；效应量；标准化；敏感性",
                    "note": "b 只依赖日干支；a 列不可复算。"},
           "counts": {"events": len(events),
                      "actual_primary": len(actual),
                      "planned": len(planned),
                      "cancelled": sum(1 for e in events if e["kind"] == "cancelled")},
           "scenarios": {}}
    for name, rows in scenarios.items():
        r = rates(rows)
        r["cluster_bootstrap_ritual"] = cluster_bootstrap(rows, "cluster_ritual")
        r["cluster_permutation_ritual"] = cluster_permutation(rows, "cluster_ritual")
        r["cluster_bootstrap_year"] = cluster_bootstrap(rows, "cluster_year")
        r["cluster_permutation_year"] = cluster_permutation(rows, "cluster_year")
        r["standardize_event_type"] = standardize(rows, "event_type")
        r["standardize_season"] = standardize(rows, "season")
        r["standardize_source"] = standardize(rows, "source_type")
        out["scenarios"][name] = r

    # 原定/取消单独表（不作率推断）
    out["planned_and_cancelled"] = {
        "planned_records": [{"id": x["event"]["id"], "gz": x["gz"], "b": x["gz"] in SHENZAI_35,
                             "role": x["role"], "kind": x["event"]["kind"]} for x in planned],
        "cancelled": [{"id": e["id"], "gz": e["claimed_gz"],
                       "b": e["claimed_gz"] in SHENZAI_35,
                       "kind": e["kind"], "event": e["event"]}
                      for e in events if e["kind"] == "cancelled"],
    }

    # 配对/聚类说明
    out["clusters"] = {
        "C1006": ["SONG-1006-0112（原定乙卯12 / 实际辛酉18；b均真；黄黑道均黑；重折→征冲）"],
        "C1032": ["SONG-1032-1111（己卯11）", "SONG-1032-1106（甲戌6）"],
        "C1188-04": ["SONG-1188-0420（丙戌20 祔高宗）", "SONG-1188-0426（壬辰26 拟荐飨权停）"],
        "C1017": ["SONG-1017-0109（己酉9 主日；庚戌10、辛亥11 为同日行事）"],
        "C1056": ["SONG-1056-0911（庚寅11 主日；辛卯12 为同日行事）"],
        "C1188-MT": ["SONG-1188-MT（辛丑8 明堂）"],
    }

    # 纪日冲突敏感性：b(claimed) vs b(sxtwl gz)
    conflicts = []
    for e in events:
        if e.get("gz_match") is False:
            conflicts.append({"id": e["id"], "claimed_gz": e["claimed_gz"],
                              "claimed_b": e["claimed_gz"] in SHENZAI_35,
                              "sxtwl_gz": e.get("gz_calc"),
                              "sxtwl_b": e.get("gz_calc") in SHENZAI_35,
                              "b_unchanged": (e["claimed_gz"] in SHENZAI_35) == (e.get("gz_calc") in SHENZAI_35),
                              "note": e.get("gz_conflict_note")})
    out["gz_conflict_sensitivity"] = conflicts

    # 星命月边界：b 不依赖月，列出边界事件
    out["xingming_boundary"] = [{"id": e["id"], "paper": e["paper"]["xingming_month"],
                                 "calc": e.get("xingming_month_calc"),
                                 "b": e.get("shenzai_b_calc"),
                                 "note": "b只依赖日干支，月界不影响b"} for e in events
                                if e.get("xingming_match") is False]

    # 史源构成
    comp = {}
    for per in ("北宋", "南宋"):
        rs = [r for r in actual if r["period"] == per]
        comp[per] = dict(Counter(r["source_type"] for r in rs))
    out["source_composition"] = comp

    # 事件类型构成
    out["type_composition"] = {per: dict(Counter(r["event_type"] for r in actual if r["period"] == per))
                               for per in ("北宋", "南宋")}

    # 表五与明堂重叠检查
    mt_ids = {e["id"] for e in events if "明堂" in e["event"]}
    table_ids = {e["id"] for e in events if "明堂" not in e["event"]}
    out["overlap"] = {"mingtang_ids": sorted(mt_ids), "n_table": len(table_ids),
                      "intersection": sorted(mt_ids & table_ids)}

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)

    print("counts", out["counts"])
    for name in ("S0_raw_all_primary", "S1_actual_only", "S2_actual_exclude_1032_dup",
                 "S3_actual_exclude_1188_apr", "S4_actual_exclude_1006_pair", "S5_actual_all_multidates"):
        r = out["scenarios"][name]
        print("\n", name, "北宋", r["北宋"], "南宋", r["南宋"])
        print(" effect", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r["effect"].items()})
        print(" boot ritual", r["cluster_bootstrap_ritual"]["rd_ci"], "perm ritual", r["cluster_permutation_ritual"]["p"],
              "perm year", r["cluster_permutation_year"]["p"])
        print(" std type", r["standardize_event_type"].get("std_rd"),
              "std season", r["standardize_season"].get("std_rd"),
              "std source", r["standardize_source"].get("std_rd"))
    print("\nplanned", out["planned_and_cancelled"])
    print("conflicts", out["gz_conflict_sensitivity"])
    print("source comp", out["source_composition"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
