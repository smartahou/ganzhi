# -*- coding: utf-8 -*-
"""
历史纪日核验模块 v0.1 · 2026-12-04

输入：农历/公历（格里/儒略）/史载日干支；输出五类：
  consistent / multi_caliber / insufficient / conflict / variant_pending

复用 sxtwl 的农历与日干支；儒略历用 JDN 转格里后查日干支。
不把现代天文历当唯一真值；只报告口径与冲突。
输出：research/historical_date_verify_20261204.json
"""

import json
import os

import sxtwl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "historical_date_verify_20261204.json")

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")


def gz_text(day):
    gz = day.getDayGZ()
    return STEMS[gz.tg] + BRANCHES[gz.dz]


def lunar_gz(y, m, d, leap=False):
    return gz_text(sxtwl.fromLunar(y, m, d, leap))


def solar_greg_gz(y, m, d):
    return gz_text(sxtwl.fromSolar(y, m, d))


def gregorian_to_jdn(y, m, d):
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045


def julian_to_jdn(y, m, d):
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - 32083


def jdn_to_gregorian(j):
    a = j + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + m // 10
    return year, month, day


def solar_julian_gz(y, m, d):
    jdn = julian_to_jdn(y, m, d)
    gy, gm, gd = jdn_to_gregorian(jdn)
    return solar_greg_gz(gy, gm, gd), (gy, gm, gd)


def verify_case(case):
    claimed = case["claimed_gz"]
    context = case.get("calendar_context", "ambiguous")
    candidates = {}
    if case.get("lunar"):
        ly, lm, ld, leap = case["lunar"]
        try:
            candidates["lunar"] = lunar_gz(ly, lm, ld, leap)
        except Exception as e:
            candidates["lunar"] = f"ERROR:{e}"
    if case.get("solar"):
        sy, sm, sd = case["solar"]
        if context in ("ambiguous", "gregorian"):
            try:
                candidates["solar_gregorian"] = solar_greg_gz(sy, sm, sd)
            except Exception as e:
                candidates["solar_gregorian"] = f"ERROR:{e}"
        if context in ("ambiguous", "julian"):
            try:
                jgz, gdate = solar_julian_gz(sy, sm, sd)
                candidates["solar_julian_to_greg"] = jgz
                candidates["solar_julian_greg_date"] = gdate
            except Exception as e:
                candidates["solar_julian_to_greg"] = f"ERROR:{e}"

    str_candidates = {k: v for k, v in candidates.items() if isinstance(v, str)}
    matches = [k for k, v in str_candidates.items() if v == claimed]
    errors = [k for k, v in str_candidates.items() if v.startswith("ERROR")]
    if errors and not matches:
        status = "insufficient"
    elif matches and len(matches) == len(str_candidates):
        status = "consistent"
    elif matches:
        status = "multi_caliber"
    else:
        status = "conflict"
    return {
        **case,
        "candidates": candidates,
        "matches": matches,
        "status": status,
        "use": {
            "B_internal_reproduction": status in ("consistent", "multi_caliber"),
            "A_historical_adoption": status == "consistent",
            "C_effect": False,
        },
    }


CASES = [
    {
        "id": "HX-1596-WL24",
        "label": "万历二十四年正月初九丙子",
        "lunar": (1596, 1, 9, False),
        "solar": (1596, 2, 6),
        "claimed_gz": "丙子",
        "calendar_context": "gregorian",
        "source_note": "《遁甲演义》拆补例；农历与公历同日丙子。",
    },
    {
        "id": "HX-1246-CY6",
        "label": "淳祐六年四月初五甲子",
        "lunar": (1246, 4, 5, False),
        "solar": (1246, 4, 29),
        "claimed_gz": "甲子",
        "calendar_context": "ambiguous",
        "source_note": "《遁甲演义》超接例；农历四月初五=甲子；公历4/29在sxtwl口径为辛未，存在历法/转换口径差。",
    },
    {
        "id": "HX-1129-JY3",
        "label": "建炎三年十一月初四己卯（祈雪案）",
        "lunar": (1129, 11, 4, False),
        "solar": (1129, 12, 24),
        "claimed_gz": "己卯",
        "calendar_context": "ambiguous",
        "historical_alternative": "《建炎以来系年要录》初四戊申；sxtwl 农历1129-11-04=戊申，与史载替代日一致。",
        "source_note": "《六壬断案》祈雪案；与《建炎以来系年要录》及寿星历表冲突，内部纪日不可靠。",
    },
]

ROWS = [verify_case(c) for c in CASES]

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "历史纪日核验 v0.1；sxtwl 农历/日干支 + JDN 儒略转换；不判史实真伪，只报口径/冲突。",
        "warning": "sxtwl 的历史农历/公历换算并非唯一真值；结果只用于研究分级，不作历史定论。",
    },
    "cases": ROWS,
    "categories": {
        "consistent": "所有可用口径一致且与史载相符",
        "multi_caliber": "至少一个口径相符、至少一个不符；可能存在历法/转换差",
        "insufficient": "缺少可用历法/日期/干支数据",
        "conflict": "所有可用口径都不符；内部纪日冲突或史载有误",
        "variant_pending": "存在异文/转录待核（本批未列）",
    },
    "conclusions": [
        "万历二十四年正月初九：农历与公历均丙子，consistent；可用于B类原典复现。",
        "淳祐六年四月初五：农历四月初五=甲子；公历4/29在sxtwl为辛未；属 multi_caliber（历法/转换口径差），不能直接判史载错误。",
        "建炎三年十一月初四：农历、公历均不符己卯；属 conflict；sxtwl 农历=戊申，与《建炎以来系年要录》初四戊申的替代纪日一致，说明案本‘己卯’不可靠。祈雪案只能作内部盘式复现，不可作可靠历史纪日/预测命中样本。",
        "工具输出必须绑定历法口径；同一“月日”在不同历法下可能不同日干支。",
        "A类历史采用研究只取 consistent；B类可用 consistent/multi_caliber 并注明口径；C类不启动。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    for r in ROWS:
        print(r["id"], r["label"], "->", r["status"])
        print("  ", r["candidates"], "matches", r["matches"])
    print("wrote", OUT)
