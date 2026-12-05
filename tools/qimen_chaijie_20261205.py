# -*- coding: utf-8 -*-
"""奇门超神/接气/置闰判定定理与《遁甲演义》实例复现 · 2026-12-05

核心判定（由《遁甲演义·超神接气置闰诀》形式化）：
  取节气 S 前最近的上元符头 U-（甲/己日且支属子午卯酉），及 S 后最近的上元符头 U+。
    (a) S - U- ≤ 9  → 超神：以 U- 为上元，S 的三元为 U-起上/中/下；
    (b) U+ - S ≤ 4  → 接气/拆补：S 至 U+-1 为下元残局，U+ 起上元；
    (c) 其余（S-U-≥10 且 U+-S≥5）→ 芒种/大雪为置闰（仍以 U- 起上/中/下，
        下一上元符头 U-+15 的 5 日为“闰”，重复上局）；非芒种/大雪仍作接气。
  等价地：令 λ∈{上,中,下} 为 S 前最近甲/己日的支类，λ=上/中→超，λ=下→接；
  但“上元符头”是支属子午卯酉的甲/己日，每隔 15 日一次，不能用任意甲/己日替代。

输出：research/qimen_chaijie_20261205.json
"""
import json
import os
import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_chaijie_20261205.json")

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


def day_gz(y, m, d):
    x = sxtwl.fromSolar(y, m, d).getDayGZ()
    return G[x.tg] + B[x.dz]


def lunar_solar(y, m, d, leap=False):
    x = sxtwl.fromLunar(y, m, d, leap)
    sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
    return sy, sm, sd, day_gz(sy, sm, sd)


def is_shang_futou(gz):
    return gz[0] in "甲己" and B.index(gz[1]) in (0, 3, 6, 9)


def shang_futou_before(j):
    """最近的上元符头（含当日）：甲/己日且支子午卯酉；15日一次。"""
    for back in range(0, 16):
        jj = j - back
        y, m, d = jdn_to_ymd(jj)
        gz = day_gz(y, m, d)
        if is_shang_futou(gz):
            return jj, gz
    raise RuntimeError("no shang futou")


def shang_futou_after(j):
    for fwd in range(1, 16):
        jj = j + fwd
        y, m, d = jdn_to_ymd(jj)
        gz = day_gz(y, m, d)
        if is_shang_futou(gz):
            return jj, gz
    raise RuntimeError("no shang futou after")


# 原典明文节气日期覆盖：仅用于验证“定局算法”，隔离大统历/现代历算差
# (year, term) -> (lunar_month, lunar_day)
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
                        "solar": list(jdn_to_ymd(jj)), "overridden": (year, name) in OVERRIDES})
    # 同年同节气可能重复；保留覆盖者优先，去重
    best = {}
    for r in out:
        k = (r["name"], r["jdn"])
        best[k] = r
    return sorted(best.values(), key=lambda r: r["jdn"])


def term_for_jdn(js, j):
    prev = None
    for r in js:
        if r["jdn"] <= j:
            prev = r
        else:
            break
    return prev


def next_term(js, j):
    for r in js:
        if r["jdn"] > j:
            return r
    return None


def ju_of(term_name, yuan):
    if term_name in TERMS_YANG:
        dun = "阳"; trio = TERMS_YANG[term_name]
    else:
        dun = "阴"; trio = TERMS_YIN[term_name]
    idx = {"上": 0, "中": 1, "下": 2, "闰": 0}[yuan]
    return dun, trio[idx]


def group_term(js, U):
    """[U,U+15) 内的节气；若有两个取离 U+7 最近者。"""
    cand = [r for r in js if U <= r["jdn"] < U + 15]
    if not cand:
        return None, None
    if len(cand) == 1:
        return cand[0], (cand[0]["jdn"] - U) // 5
    cand.sort(key=lambda r: abs(r["jdn"] - (U + 7)))
    r = cand[0]
    return r, (r["jdn"] - U) // 5


def state(y, m, d, method="chaojie"):
    """按“上元符头组”定局。U 为含当日 D 的上元符头（每15日一次）。"""
    j = jdn(y, m, d)
    js = terms(y)
    U, gzU = shang_futou_before(j)
    q = (j - U) // 5
    S, p = group_term(js, U)
    rec = {"solar": [y, m, d], "jdn": j, "gz": day_gz(y, m, d),
           "U": U, "U_gz": gzU, "q": q, "method": method,
           "group_term": S["name"] if S else None, "p": p}
    if S is None:
        rec["error"] = "no_term_in_group"
        return rec
    prevS = next_term_prev(js, S["jdn"])
    dS = S["jdn"] - U

    # 闰元回看：上一组若是芒种/大雪置闰，本组前 5 日（且下一节气未到）为闰
    if method == "chaojie":
        Uprev = U - 15
        Sprev, pprev = group_term(js, Uprev)
        if Sprev is not None and Sprev["name"] in ("芒种", "大雪"):
            dprev = Sprev["jdn"] - Uprev
            runprev = (pprev == 2) or (pprev == 1 and dprev >= 8)
            if runprev and (j - U) < 5 and j < S["jdn"]:
                dun, ju = ju_of(Sprev["name"], "上")
                rec.update({"jie": Sprev["name"], "yuan": "闰", "dun": dun, "ju": ju,
                            "mode": "置闰(闰)", "run": True, "dS": dprev,
                            "prev_term": next_term_prev(js, Sprev["jdn"])["name"]
                            if next_term_prev(js, Sprev["jdn"]) else None})
                return rec
    if method == "chaibu":
        # 拆补：以本节气后第一个上元符头为上元；S..U0-1 为下残局
        S_cur = term_for_jdn(js, j)
        U0, _ = shang_futou_after(S_cur["jdn"] - 1)  # >= S_cur 的第一个上元符头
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

    # 超接
    if p <= 1:
        term, mode = S, "超神"
        yuan = ["上", "中", "下"][q] if q <= 2 else None
        run = (S["name"] in ("芒种", "大雪") and dS >= 8)
    else:
        # p=2：本组属上一节气；S 起为本节气下残局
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


def next_term_prev(js, j):
    prev = None
    for r in js:
        if r["jdn"] < j:
            prev = r
        else:
            break
    return prev


# ---- 《遁甲演义》超接引例 ----
CASES = [
    (1596, 1, 9, False, 2, "下", "万历二十四年正月初九立春；立春下局残局"),
    (1596, 1, 10, False, 2, "下", "借立春下局"),
    (1596, 1, 11, False, 2, "下", "借立春下局"),
    (1596, 1, 12, False, 8, "上", "己卯符头到，立春上局阳八"),
    (1596, 1, 17, False, 5, "中", "甲申，立春中局阳五"),
    (1596, 1, 22, False, 2, "下", "己丑，补立春下局阳二"),
    (1596, 1, 24, False, 3, "下", "辛卯雨水；雨水下局残局"),
    (1596, 1, 27, False, 9, "上", "甲午，雨水上局阳九"),
    (1596, 2, 2, False, 6, "中", "己亥，雨水中局阳六"),
    (1596, 2, 7, False, 3, "下", "甲辰，雨水下局阳三"),
    (1596, 2, 9, False, 4, "下", "丙午惊蛰；惊蛰下局残局"),
    (1596, 2, 12, False, 1, "上", "己酉，惊蛰上局阳一"),
    (1596, 2, 17, False, 7, "中", "甲寅，惊蛰中局阳七"),
    (1596, 2, 22, False, 4, "下", "己未，惊蛰下局阳四"),
    (1246, 4, 5, False, 4, "上", "淳祐六年立夏超用；立夏上局阳四"),
    (1246, 4, 10, False, 1, "中", "己巳，立夏中局阳一"),
    (1246, 4, 16, False, 7, "下", "甲戌，立夏下局阳七"),
    (1247, 2, 25, False, 4, "上", "淳祐七年清明接气；清明上局阳四"),
    (1346, 5, 1, False, 6, "上", "丙戌年芒种超用；芒种上局阳六"),
    (1346, 5, 6, False, 3, "中", "甲申，芒种中局阳三"),
    (1346, 5, 11, False, 9, "下", "己丑，芒种下局阳九"),
    (1346, 5, 16, False, 6, "闰", "甲午，芒种闰奇重复上局阳六"),
    (1346, 6, 2, False, 9, "上", "己酉，夏至上局阴九"),
    (1598, 1, 8, False, 9, "上", "万历二十六年雨水超用；雨水上局阳九"),
    (1598, 10, 27, False, 4, "上", "万历二十六年大雪超用；大雪上局阴四"),
    (1598, 11, 13, False, 4, "闰", "甲午，大雪闰奇重复上局阴四"),
    (1599, 5, 17, False, 8, "上", "万历二十七年小暑正授；小暑上局阴八"),
    (1601, 4, 27, False, 6, "上", "万历二十九年芒种超用；芒种上局阳六"),
    (1601, 5, 12, False, 6, "闰", "己酉，芒种闰奇重复上局阳六"),
]

rows = []
for (y, m, d, leap, eju, eyuan, note) in CASES:
    try:
        sy, sm, sd, gz = lunar_solar(y, m, d, leap)
    except Exception as e:
        rows.append({"input": [y, m, d, leap], "error": str(e), "note": note})
        continue
    st = state(sy, sm, sd, "chaojie")
    cb = state(sy, sm, sd, "chaibu")
    rows.append({
        "input_lunar": [y, m, d, leap], "solar": [sy, sm, sd], "gz": gz,
        "expected": {"ju": eju, "yuan": eyuan}, "note": note,
        "chaojie": st, "chaibu": cb,
        "match": (st.get("ju") == eju and st.get("yuan") == eyuan),
        "chaibu_match": (cb.get("ju") == eju and cb.get("yuan") == eyuan),
    })

n_match = sum(1 for r in rows if r.get("match"))
n_cb = sum(1 for r in rows if r.get("chaibu_match"))
n = len([r for r in rows if "chaojie" in r])

# ---- 2024-2043 拆补 vs 超接差异统计 ----
from collections import Counter, defaultdict
diff = Counter(); by_term = defaultdict(lambda: [0, 0]); by_lam = defaultdict(lambda: [0, 0])
samples = []
for y in range(2024, 2044):
    for m in range(1, 13):
        for d in range(1, 29):
            try:
                a = state(y, m, d, "chaojie"); b = state(y, m, d, "chaibu")
            except Exception:
                continue
            if "ju" not in a or "ju" not in b:
                continue
            key = (a["dun"] == b["dun"], (a["ju"] - b["ju"]) % 9)
            diff[key] += 1
            t = a.get("jie")
            if t:
                by_term[t][1] += 1
                if a["ju"] != b["ju"] or a["dun"] != b["dun"]:
                    by_term[t][0] += 1
            by_lam[a["mode"]][1] += 1
            if a["ju"] != b["ju"] or a["dun"] != b["dun"]:
                by_lam[a["mode"]][0] += 1
            if (a["ju"] != b["ju"] or a["dun"] != b["dun"]) and len(samples) < 8:
                samples.append({"date": [y, m, d], "gz": a["gz"],
                                "chaojie": {"jie": a.get("jie"), "yuan": a.get("yuan"), "ju": a.get("ju"), "dun": a.get("dun"), "mode": a.get("mode")},
                                "chaibu": {"jie": b.get("jie"), "yuan": b.get("yuan"), "ju": b.get("ju"), "dun": b.get("dun"), "mode": b.get("mode")}})

# ---- 定局差异向盘面传播：抽 20 个两法局数不同的日期，固定甲子时 ----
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


def plate(dun, ju, hour_gz):
    pos = layout(dun, ju)
    idx = 0
    for i in range(60):
        if i % 10 == "甲乙丙丁戊己庚辛壬癸".index(hour_gz[0]) and i % 12 == "子丑寅卯辰巳午未申酉戌亥".index(hour_gz[1]):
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


def compare_plate(a, b):
    diff_dgan = sum(1 for p in range(1, 10) if a["pos"].get(SEQ[0]) is None and False)
    # 地盘干按宫比较
    inv_a = {p: g for g, p in a["pos"].items()}
    inv_b = {p: g for g, p in b["pos"].items()}
    dgan = [p for p in range(1, 10) if inv_a.get(p) != inv_b.get(p)]
    ddoors = [p for p in range(1, 10) if a["doors"].get(p) != b["doors"].get(p)]
    return {
        "dgan_diff_n": len(dgan), "dgan_diff_palaces": dgan,
        "zf_diff": (a["H"] != b["H"] or a["zf_star"] != b["zf_star"]),
        "zs_diff": (a["Pf"] != b["Pf"] or a["zs_door"] != b["zs_door"]),
        "door_diff_n": len(ddoors), "door_diff_palaces": ddoors,
        "A": {"H": a["H"], "zf_star": a["zf_star"], "zs_door": a["zs_door"], "Pf": a["Pf"], "Sg": a["Sg"]},
        "B": {"H": b["H"], "zf_star": b["zf_star"], "zs_door": b["zs_door"], "Pf": b["Pf"], "Sg": b["Sg"]},
    }


plate_samples = []
for y in range(2024, 2044):
    for m in range(1, 13):
        for d in range(1, 29):
            try:
                a = state(y, m, d, "chaojie"); b = state(y, m, d, "chaibu")
            except Exception:
                continue
            if "ju" not in a or "ju" not in b:
                continue
            if a["ju"] == b["ju"] and a["dun"] == b["dun"]:
                continue
            if len(plate_samples) >= 20:
                break
            pa = plate(a["dun"], a["ju"], "甲子")
            pb = plate(b["dun"], b["ju"], "甲子")
            cmp = compare_plate(pa, pb)
            plate_samples.append({"date": [y, m, d], "gz": a["gz"],
                                  "A_chaojie": {"jie": a["jie"], "yuan": a["yuan"], "ju": a["ju"], "dun": a["dun"]},
                                  "B_chaibu": {"jie": b["jie"], "yuan": b["yuan"], "ju": b["ju"], "dun": b["dun"]},
                                  "compare": cmp})
        if len(plate_samples) >= 20:
            break
    if len(plate_samples) >= 20:
        break

plate_summary = {
    "n": len(plate_samples),
    "zf_diff": sum(1 for x in plate_samples if x["compare"]["zf_diff"]),
    "zs_diff": sum(1 for x in plate_samples if x["compare"]["zs_diff"]),
    "dgan_mean": round(sum(x["compare"]["dgan_diff_n"] for x in plate_samples) / len(plate_samples), 3) if plate_samples else None,
    "door_mean": round(sum(x["compare"]["door_diff_n"] for x in plate_samples) / len(plate_samples), 3) if plate_samples else None,
    "samples": plate_samples,
}


def star_layout(dun, ju, hour_gz):
    """天盘九星（八宫环，禽寄2）。"""
    p = plate(dun, ju, hour_gz)
    H = p["H"] if p["H"] != 5 else 2
    Sg = p["Sg"] if p["Sg"] != 5 else 2
    out = {}
    for pal in RING:
        k = (RIDX[H] + RIDX[pal] - RIDX[Sg]) % 8
        out[pal] = STAR9[RING[k]]
    return out


def god_layout(dun, ju, hour_gz):
    """八神：值符起于时干宫 Sg，阳顺阴逆。"""
    p = plate(dun, ju, hour_gz)
    Sg = p["Sg"] if p["Sg"] != 5 else 2
    gods = ["值符", "螣蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天"]
    dirn = 1 if dun == "阳" else -1
    return {pal: gods[((RIDX[pal] - RIDX[Sg]) * dirn) % 8] for pal in RING}


# 传播矩阵：局数改变 Δ 对星/门/神层的影响（全枚举 9局×8Δ×60时）
prop = {}
HOURS = [G[i % 10] + B[i % 12] for i in range(60)]
for dun in ("阳", "阴"):
    d = {"door_inv": 0, "star_inv": 0, "god_inv": 0, "n": 0,
         "by_delta": {}}
    for A in range(1, 10):
        for delta in range(1, 9):
            Bju = ((A - 1 + delta) % 9) + 1
            cnt = {"n": 0, "door_inv": 0, "star_inv": 0, "god_inv": 0}
            for hour in HOURS:
                pa = plate(dun, A, hour); pb = plate(dun, Bju, hour)
                da = door_layout(pa["zs_door"], pa["Pf"]) if pa["Pf"] != 5 else door_layout(pa["zs_door"], 2)
                db = door_layout(pb["zs_door"], pb["Pf"]) if pb["Pf"] != 5 else door_layout(pb["zs_door"], 2)
                sa = star_layout(dun, A, hour); sb = star_layout(dun, Bju, hour)
                ga = god_layout(dun, A, hour); gb = god_layout(dun, Bju, hour)
                cnt["n"] += 1
                cnt["door_inv"] += (da == db)
                cnt["star_inv"] += (sa == sb)
                cnt["god_inv"] += (ga == gb)
            d["n"] += cnt["n"]; d["door_inv"] += cnt["door_inv"]
            d["star_inv"] += cnt["star_inv"]; d["god_inv"] += cnt["god_inv"]
            d["by_delta"][str(delta)] = cnt
    prop[dun] = d

prop_summary = {
    "note": "同遁、同局数差Δ、同时辰；比较八门/天盘九星/八神布局是否恒等。地盘干与值符值使必变（局差Δ≠0）。",
    "yang": prop["阳"], "yin": prop["阴"],
}

payload = {
    "meta": {
        "date": "2026-12-05",
        "source": "《遁甲演义》卷一《超神接气置闰诀》及所附超接引例；通行二十四节气三元定局表。",
        "theorem": "取节气 S 前最近上元符头 U-（甲/己且支子午卯酉）与后最近上元符头 U+。S-U-≤9 为超神；U+-S≤4 为接气/拆补（S..U+-1 下残局，U+起上元）；中间区芒种/大雪为置闰（U-起上/中/下，U-+15 起 5 日闰），余为接气。",
        "note": "上元符头不是任意甲/己日，而是支属子午卯酉的甲/己日，每15日一次；这是判定定理的关键。",
        "scope": "日级定局；时家奇门另需时柱、值符值使、寄宫。拆补法按‘永远下残局’实现，与超接法并列比较。",
    },
    "validation": {
        "n": n, "match": n_match, "rate": round(n_match / n, 4) if n else None,
        "chaibu_match": n_cb, "chaibu_rate": round(n_cb / n, 4) if n else None,
        "rows": rows,
    },
    "diff_2024_2043": {
        "cells": sum(diff.values()),
        "different": sum(v for (same, d), v in diff.items() if not same or d != 0),
        "rate": round(sum(v for (same, d), v in diff.items() if not same or d != 0) / sum(diff.values()), 4),
        "by_delta": [{"same_dun": k[0], "delta_mod9": k[1], "n": v} for k, v in sorted(diff.items())],
        "by_term": [{"term": k, "n": v[1], "diff": v[0], "rate": round(v[0] / v[1], 3)} for k, v in sorted(by_term.items())],
        "by_mode": [{"mode": k, "n": v[1], "diff": v[0], "rate": round(v[0] / v[1], 3)} for k, v in sorted(by_lam.items())],
        "samples": samples,
    },
    "plate_propagation": plate_summary,
    "layer_propagation_matrix": prop_summary,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

print("validation", n_match, "/", n, "chaibu", n_cb, "/", n)
for r in rows:
    if not r.get("match"):
        print("MISS", r["input_lunar"], r["solar"], r["gz"], "exp", r["expected"],
              "got", r["chaojie"].get("jie"), r["chaojie"].get("yuan"), r["chaojie"].get("ju"),
              "mode", r["chaojie"].get("mode"), "note", r["note"])
print("diff", payload["diff_2024_2043"]["different"], "/", payload["diff_2024_2043"]["cells"],
      payload["diff_2024_2043"]["rate"])
print("by_mode", payload["diff_2024_2043"]["by_mode"])
print("wrote", OUT)
