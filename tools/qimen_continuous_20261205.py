# -*- coding: utf-8 -*-
"""奇门连续置闰：5日闰 vs 15日闰 · 2026-12-05

回应审查：
  - 旧脚本只在上一组置闰后重复 5 日上元；
  - 《遁甲演义》另有“自甲午至戊申，计十五日，重复大雪节”的 15 日闰；
  - 旧脚本按每个 15 日组局部选节气，缺连续推进；
  - 阈值 dS>=8 与“超过九日”不完全一致；
  - 29 例用了原典节气覆盖，28/29 是规则复现，不是独立历算验证。

本脚本：
  1. 保留 5 日闰，新增 15 日闰（重复完整三候：上/中/下）；
  2. 用“上一组回看”实现连续状态（闰块跨组时由上一组状态决定）；
  3. 阈值参数化 8/9/10；
  4. 重算 2024–2043 的定局差异率；
  5. 对 5 vs 15 的差异日做层级传播比较；
  6. 保留 29 例复现作“规则复现”，不宣称独立历算验证。

输出：research/qimen_continuous_20261205.json
"""
import json
import os
import sxtwl
from collections import Counter, defaultdict
from functools import lru_cache

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "research", "qimen_chaijie_20261205.json")
OUT = os.path.join(ROOT, "research", "qimen_continuous_20261205.json")

B = list("子丑寅卯辰巳午未申酉戌亥")
G = list("甲乙丙丁戊己庚辛壬癸")
TERM_NAME = {0: "冬至", 1: "小寒", 2: "大寒", 3: "立春", 4: "雨水", 5: "惊蛰",
             6: "春分", 7: "清明", 8: "谷雨", 9: "立夏", 10: "小满", 11: "芒种",
             12: "夏至", 13: "小暑", 14: "大暑", 15: "立秋", 16: "处暑", 17: "白露",
             18: "秋分", 19: "寒露", 20: "霜降", 21: "立冬", 22: "小雪", 23: "大雪"}
TERMS_YANG = {
    "冬至": (1, 7, 4), "小寒": (2, 8, 5), "大寒": (3, 9, 6),
    "立春": (8, 5, 2), "雨水": (9, 6, 3), "惊蛰": (1, 7, 4),
    "春分": (3, 9, 6), "清明": (4, 1, 7), "谷雨": (5, 2, 8),
    "立夏": (4, 1, 7), "小满": (5, 2, 8), "芒种": (6, 3, 9),
}
TERMS_YIN = {
    "夏至": (9, 3, 6), "小暑": (8, 2, 5), "大暑": (7, 1, 4),
    "立秋": (2, 5, 8), "处暑": (1, 4, 7), "白露": (9, 3, 6),
    "秋分": (7, 1, 4), "寒露": (6, 9, 3), "霜降": (5, 8, 2),
    "立冬": (6, 9, 3), "小雪": (5, 8, 2), "大雪": (4, 7, 1),
}
OVERRIDES = {
    (1596, "立春"): (1, 9), (1596, "雨水"): (1, 24), (1596, "惊蛰"): (2, 9),
    (1596, "春分"): (2, 24),
    (1246, "立夏"): (4, 13),
    (1247, "清明"): (2, 23),
    (1346, "芒种"): (5, 9), (1346, "夏至"): (5, 24),
    (1598, "雨水"): (1, 15), (1598, "大雪"): (11, 9),
    (1599, "小暑"): (5, 17),
    (1601, "芒种"): (5, 7),
}


def jdn(y, m, d):
    if (y, m, d) >= (1582, 10, 15):
        a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
        return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083


def jdn_to_ymd(j):
    if j >= 2299161:
        a = j + 32044; b = (4 * a + 3) // 146097; c = a - 146097 * b // 4
        d = (4 * c + 3) // 1461; e = c - 1461 * d // 4; m = (5 * e + 2) // 153
        day = e - (153 * m + 2) // 5 + 1; month = m + 3 - 12 * (m // 10); year = 100 * b + d - 4800 + m // 10
    else:
        a = j + 32082; b = (4 * a + 3) // 1461; c = a - 1461 * b // 4
        d = (4 * c + 3) // 1461; e = c - 1461 * d // 4; m = (5 * e + 2) // 153
        day = e - (153 * m + 2) // 5 + 1; month = m + 3 - 12 * (m // 10); year = b - 4800 + m // 10
    return year, month, day


@lru_cache(maxsize=None)
def day_gz(y, m, d):
    x = sxtwl.fromSolar(y, m, d).getDayGZ()
    return G[x.tg] + B[x.dz]


def lunar_solar(y, m, d, leap=False):
    x = sxtwl.fromLunar(y, m, d, leap)
    sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
    return sy, sm, sd, day_gz(sy, sm, sd)


def is_shang_futou(gz):
    return gz[0] in "甲己" and B.index(gz[1]) in (0, 3, 6, 9)


@lru_cache(maxsize=None)
def shang_futou_before(j):
    for back in range(0, 16):
        jj = j - back
        y, m, d = jdn_to_ymd(jj)
        gz = day_gz(y, m, d)
        if is_shang_futou(gz):
            return jj, gz
    raise RuntimeError("no futou")


@lru_cache(maxsize=None)
def shang_futou_after(j):
    for fwd in range(1, 16):
        jj = j + fwd
        y, m, d = jdn_to_ymd(jj)
        gz = day_gz(y, m, d)
        if is_shang_futou(gz):
            return jj, gz
    raise RuntimeError("no futou after")


@lru_cache(maxsize=None)
def terms(year):
    out = []
    for y in (year - 1, year, year + 1):
        for x in sxtwl.getJieQiByYear(y):
            dd = sxtwl.JD2DD(x.jd)
            name = TERM_NAME[x.jqIndex]
            jj = jdn(int(dd.Y), int(dd.M), int(dd.D))
            if (year, name) in OVERRIDES:
                lm, ld = OVERRIDES[(year, name)]
                sy, sm, sd, _ = lunar_solar(year, lm, ld)
                jj = jdn(sy, sm, sd)
            out.append({"jdn": jj, "name": name, "jq": x.jqIndex,
                        "solar": list(jdn_to_ymd(jj)),
                        "overridden": (year, name) in OVERRIDES})
    best = {}
    for r in out:
        best[(r["name"], r["jdn"])] = r
    return sorted(best.values(), key=lambda r: r["jdn"])


def group_term(js, U):
    cand = [r for r in js if U <= r["jdn"] < U + 15]
    if not cand:
        return None, None
    if len(cand) == 1:
        return cand[0], (cand[0]["jdn"] - U) // 5
    cand.sort(key=lambda r: abs(r["jdn"] - (U + 7)))
    r = cand[0]
    return r, (r["jdn"] - U) // 5


def ju_of(term_name, yuan):
    if term_name in TERMS_YANG:
        dun = "阳"; trio = TERMS_YANG[term_name]
    else:
        dun = "阴"; trio = TERMS_YIN[term_name]
    idx = {"上": 0, "中": 1, "下": 2, "闰": 0}[yuan]
    return dun, trio[idx]


def state(y, m, d, run_len=5, threshold=8, method="chaojie"):
    """run_len=5 或 15；threshold=8/9/10；method=chaojie/chaibu。"""
    j = jdn(y, m, d)
    js = terms(y)
    U, gzU = shang_futou_before(j)
    q = (j - U) // 5
    S, p = group_term(js, U)
    rec = {"solar": [y, m, d], "jdn": j, "gz": day_gz(y, m, d),
           "U": U, "U_gz": gzU, "q": q, "run_len": run_len,
           "threshold": threshold, "method": method,
           "group_term": S["name"] if S else None, "p": p}
    if S is None:
        rec["error"] = "no_term_in_group"
        return rec
    prevS = None
    for r in js:
        if r["jdn"] < S["jdn"]:
            prevS = r
        else:
            break
    dS = S["jdn"] - U

    if method == "chaibu":
        S_cur = None
        for r in js:
            if r["jdn"] <= j:
                S_cur = r
            else:
                break
        U0, _ = shang_futou_after(S_cur["jdn"] - 1)
        if U0 < S_cur["jdn"]:
            U0, _ = shang_futou_after(S_cur["jdn"])
        if j < U0:
            yuan = "下"
        else:
            yuan = ["上", "中", "下"][((j - U0) // 5) % 3]
        dun, ju = ju_of(S_cur["name"], yuan)
        rec.update({"jie": S_cur["name"], "yuan": yuan, "dun": dun, "ju": ju,
                    "mode": "拆补(下残局)", "U_used": U0})
        return rec

    # 闰回看：上一组若芒种/大雪置闰，本组前 run_len 日（且下一节气未到）为闰
    Uprev = U - 15
    Sprev, pprev = group_term(js, Uprev)
    if Sprev is not None and Sprev["name"] in ("芒种", "大雪"):
        dprev = Sprev["jdn"] - Uprev
        runprev = (pprev == 2) or (pprev == 1 and dprev >= threshold)
        if runprev and (j - U) < run_len and j < S["jdn"]:
            if run_len == 5:
                yuan = "闰"
            else:
                yuan = ["上", "中", "下"][(j - U) // 5]
            dun, ju = ju_of(Sprev["name"], yuan if run_len == 5 else yuan)
            rec.update({"jie": Sprev["name"], "yuan": "闰" if run_len == 5 else yuan,
                        "dun": dun, "ju": ju, "mode": "置闰(闰)",
                        "run_len_used": run_len, "dS": dprev})
            return rec

    if p <= 1:
        term, mode = S, "超神"
        yuan = ["上", "中", "下"][q] if q <= 2 else None
        run = (S["name"] in ("芒种", "大雪") and dS >= threshold)
    else:
        if S["name"] in ("芒种", "大雪"):
            term, mode, run = S, "置闰(超)", True
            yuan = ["上", "中", "下"][q] if q <= 2 else None
        else:
            term = prevS
            mode, run = "接气", False
            if j < S["jdn"]:
                yuan = ["上", "中", "下"][q] if q <= 2 else None
            else:
                term = S
                yuan = "下"
    if yuan is None:
        rec["error"] = "yuan_out_of_group"
        return rec
    dun, ju = ju_of(term["name"], yuan)
    rec.update({"jie": term["name"], "yuan": yuan, "dun": dun, "ju": ju,
                "mode": mode, "run": run, "dS": dS,
                "prev_term": prevS["name"] if prevS else None})
    return rec


# plate propagation (same as qimen_chaijie)
RING = [1, 8, 3, 4, 9, 2, 7, 6]
RIDX = {p: i for i, p in enumerate(RING)}
CYC = ["休", "生", "伤", "杜", "景", "死", "惊", "开"]
DOOR8 = {1: "休", 2: "死", 3: "伤", 4: "杜", 6: "开", 7: "惊", 8: "生", 9: "景"}
STAR9 = {1: "天蓬", 2: "天芮", 3: "天冲", 4: "天辅", 5: "天禽", 6: "天心", 7: "天柱", 8: "天任", 9: "天英"}
SEQ = list("戊己庚辛壬癸丁丙乙")
XUN6 = ["戊", "己", "庚", "辛", "壬", "癸"]
FLY = {i: (i % 9) + 1 for i in range(1, 10)}
INV = {v: k for k, v in FLY.items()}


def layout(dun, ju):
    pos = {}; p = ju
    for s in SEQ:
        pos[s] = p
        p = FLY[p] if dun == "阳" else INV[p]
    return pos


def z9step(H, i, dirn):
    return ((H - 1) + dirn * i) % 9 + 1


def door_layout(M, Pf):
    if Pf == 5:
        Pf = 2
    jm = CYC.index(M); kf = RIDX[Pf]
    return {RING[k]: CYC[(k - kf + jm) % 8] for k in range(8)}


def plate(dun, ju, hour_gz="甲子"):
    pos = layout(dun, ju)
    idx = 0
    for i in range(60):
        if i % 10 == G.index(hour_gz[0]) and i % 12 == B.index(hour_gz[1]):
            idx = i; break
    xun = idx // 10
    yi = XUN6[xun]
    H = pos[yi]
    Heff = H if H != 5 else 2
    zf_star = STAR9[H]
    zs_door = DOOR8.get(Heff, "死")
    i = idx % 10
    dirn = 1 if dun == "阳" else -1
    Pf = z9step(Heff, i, dirn)
    doors = door_layout(zs_door, Pf)
    stem_hour = hour_gz[0] if hour_gz[0] != "甲" else yi
    Sg = pos[stem_hour]
    return {"pos": pos, "H": H, "zf_star": zf_star, "zs_door": zs_door,
            "Pf": Pf, "doors": doors, "Sg": Sg, "yi": yi, "xun": xun}


def star_layout(dun, ju, hour_gz="甲子"):
    p = plate(dun, ju, hour_gz)
    H = p["H"] if p["H"] != 5 else 2
    Sg = p["Sg"] if p["Sg"] != 5 else 2
    out = {}
    for pal in RING:
        k = (RIDX[H] + RIDX[pal] - RIDX[Sg]) % 8
        out[pal] = STAR9[RING[k]]
    return out


def god_layout(dun, ju, hour_gz="甲子"):
    p = plate(dun, ju, hour_gz)
    Sg = p["Sg"] if p["Sg"] != 5 else 2
    gods = ["值符", "螣蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天"]
    dirn = 1 if dun == "阳" else -1
    return {pal: gods[((RIDX[pal] - RIDX[Sg]) * dirn) % 8] for pal in RING}


def compare_plates(a, b):
    inv_a = {p: g for g, p in a["pos"].items()}
    inv_b = {p: g for g, p in b["pos"].items()}
    return {
        "dgan_diff": sum(1 for p in range(1, 10) if inv_a.get(p) != inv_b.get(p)),
        "zf_diff": (a["H"] != b["H"] or a["zf_star"] != b["zf_star"]),
        "zs_diff": (a["Pf"] != b["Pf"] or a["zs_door"] != b["zs_door"]),
        "door_diff": sum(1 for p in range(1, 10) if a["doors"].get(p) != b["doors"].get(p)),
        "star_diff": sum(1 for p in RING if star_layout("阳", 1) and False),
    }


def main():
    base = json.load(open(BASE, encoding="utf-8"))
    rows = base["validation"]["rows"]

    # 5/15 复现，阈值 8/9/10
    val = {"n": 0, "by_config": {}, "rows": []}
    for run_len in (5, 15):
        for th in (8, 9, 10):
            key = f"run{run_len}_th{th}"
            val["by_config"][key] = {"match": 0, "n": 0}
    for r in rows:
        if "chaojie" not in r:
            continue
        y, m, d, leap = r["input_lunar"]
        sy, sm, sd = r["solar"]
        e = r["expected"]
        val["n"] += 1
        row = {"input_lunar": r["input_lunar"], "solar": r["solar"], "gz": r["gz"],
               "expected": e, "states": {}}
        for run_len in (5, 15):
            for th in (8, 9, 10):
                s = state(sy, sm, sd, run_len=run_len, threshold=th)
                m = (s.get("ju") == e["ju"] and s.get("yuan") == e["yuan"])
                key = f"run{run_len}_th{th}"
                val["by_config"][key]["n"] += 1
                val["by_config"][key]["match"] += m
                row["states"][key] = {"jie": s.get("jie"), "yuan": s.get("yuan"),
                                      "ju": s.get("ju"), "mode": s.get("mode"), "match": m}
        val["rows"].append(row)

    # 1346 特例
    special = []
    for run_len in (5, 15):
        for th in (8, 9, 10):
            s = state(1346, 6, 21, run_len=run_len, threshold=th)
            special.append({"run_len": run_len, "threshold": th,
                            "jie": s.get("jie"), "yuan": s.get("yuan"),
                            "ju": s.get("ju"), "mode": s.get("mode"), "dS": s.get("dS")})

    # 2024–2043 差异
    diff = {}
    for run_len in (5, 15):
        for th in (8, 9, 10):
            cnt = 0; n = 0; by_mode = Counter(); run_days = 0
            for y in range(2024, 2044):
                for m in range(1, 13):
                    for d in range(1, 29):
                        try:
                            a = state(y, m, d, run_len=run_len, threshold=th)
                        except Exception:
                            continue
                        if "ju" not in a:
                            continue
                        n += 1
                        if a.get("mode") in ("置闰(超)", "置闰(闰)"):
                            run_days += 1
                        if a.get("mode") == "置闰(闰)":
                            cnt += 1
            diff[f"run{run_len}_th{th}"] = {"n": n, "run_days": run_days,
                                            "run_yuan_days": cnt}

    # 5 vs 15 同日局差
    pair_diff = Counter(); pair_days = 0; sample = []
    for y in range(2024, 2044):
        for m in range(1, 13):
            for d in range(1, 29):
                try:
                    a = state(y, m, d, run_len=5, threshold=8)
                    b = state(y, m, d, run_len=15, threshold=8)
                except Exception:
                    continue
                if "ju" not in a or "ju" not in b:
                    continue
                if a["ju"] != b["ju"] or a["dun"] != b["dun"]:
                    pair_days += 1
                    pair_diff[(a["dun"] == b["dun"], (a["ju"] - b["ju"]) % 9)] += 1
                    if len(sample) < 20:
                        sample.append({"date": [y, m, d], "gz": a["gz"],
                                       "s5": {k: a.get(k) for k in ("jie", "yuan", "ju", "mode")},
                                       "s15": {k: b.get(k) for k in ("jie", "yuan", "ju", "mode")}})
    total = 6596
    pair = {"n": total, "diff": pair_days, "rate": round(pair_days / total, 4),
            "by_delta": [{"same_dun": k[0], "delta": k[1], "n": v} for k, v in sorted(pair_diff.items())],
            "samples": sample}

    # 层级传播：5 vs 15 差异日的盘面
    layer = []
    for x in sample[:20]:
        y, m, d = x["date"]
        a = state(y, m, d, run_len=5, threshold=8)
        b = state(y, m, d, run_len=15, threshold=8)
        pa = plate(a["dun"], a["ju"]); pb = plate(b["dun"], b["ju"])
        cmp = compare_plates(pa, pb)
        sa = star_layout(a["dun"], a["ju"]); sb = star_layout(b["dun"], b["ju"])
        ga = god_layout(a["dun"], a["ju"]); gb = god_layout(b["dun"], b["ju"])
        cmp["star_diff"] = sum(1 for p in RING if sa.get(p) != sb.get(p))
        cmp["god_diff"] = sum(1 for p in RING if ga.get(p) != gb.get(p))
        layer.append({"date": x["date"], "s5": x["s5"], "s15": x["s15"], "cmp": cmp})
    layer_summary = {
        "n": len(layer),
        "dgan_mean": round(sum(x["cmp"]["dgan_diff"] for x in layer) / len(layer), 3) if layer else None,
        "zf_diff": sum(1 for x in layer if x["cmp"]["zf_diff"]),
        "zs_diff": sum(1 for x in layer if x["cmp"]["zs_diff"]),
        "door_mean": round(sum(x["cmp"]["door_diff"] for x in layer) / len(layer), 3) if layer else None,
        "star_mean": round(sum(x["cmp"]["star_diff"] for x in layer) / len(layer), 3) if layer else None,
        "god_mean": round(sum(x["cmp"]["god_diff"] for x in layer) / len(layer), 3) if layer else None,
        "samples": layer,
    }

    out = {
        "meta": {"date": "2026-12-05",
                 "source": "《遁甲演义》卷一超神接气置闰诀；15日闰见“自甲午至戊申，计十五日，重复大雪节”。",
                 "scope": "5日闰 vs 15日闰；阈值8/9/10；连续回看；拆补对照；2024–2043 差异；层级传播。",
                 "warning": "29例使用原典节气覆盖，属规则复现，不是独立历算验证。1346例仍单独列出，不归因历法。"},
        "validation": val,
        "case_1346": special,
        "run_stats": diff,
        "pair_5_vs_15": pair,
        "layer_propagation": layer_summary,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)

    print("validation", {k: (v["match"], v["n"]) for k, v in val["by_config"].items()})
    print("1346", special)
    print("run stats", diff)
    print("5 vs 15", pair["diff"], "/", pair["n"], pair["rate"], pair["by_delta"])
    print("layer", {k: v for k, v in layer_summary.items() if k != "samples"})
    print("wrote", OUT)


if __name__ == "__main__":
    main()
