# -*- coding: utf-8 -*-
"""奇门定局核心（从 qimen_chaijie_20261205.py 抽出的可复用函数）。

仅含历法/符头/节气/超接定局，不含任何顶层执行；供案例复核与 v2 置闰实验导入。
"""
import sxtwl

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
    for back in range(0, 16):
        jj = j - back
        y, m, d = jdn_to_ymd(jj)
        if is_shang_futou(day_gz(y, m, d)):
            return jj, day_gz(y, m, d)
    raise RuntimeError("no shang futou")


def shang_futou_after(j):
    for fwd in range(1, 16):
        jj = j + fwd
        y, m, d = jdn_to_ymd(jj)
        if is_shang_futou(day_gz(y, m, d)):
            return jj, day_gz(y, m, d)
    raise RuntimeError("no shang futou after")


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
    cand = [r for r in js if U <= r["jdn"] < U + 15]
    if not cand:
        return None, None
    if len(cand) == 1:
        return cand[0], (cand[0]["jdn"] - U) // 5
    cand.sort(key=lambda r: abs(r["jdn"] - (U + 7)))
    r = cand[0]
    return r, (r["jdn"] - U) // 5


def next_term_prev(js, j):
    prev = None
    for r in js:
        if r["jdn"] < j:
            prev = r
        else:
            break
    return prev


def state(y, m, d, method="chaojie"):
    """现行超接/拆补定局（保留 5 日闰原样，供对照）。"""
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
        S_cur = term_for_jdn(js, j)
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

    if p <= 1:
        term, mode = S, "超神"
        yuan = ["上", "中", "下"][q] if q <= 2 else None
        run = (S["name"] in ("芒种", "大雪") and dS >= 8)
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
