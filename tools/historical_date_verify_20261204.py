# -*- coding: utf-8 -*-
"""
历史纪日核验模块 v0.2 · 2026-12-04

修正 v0.1 的七个问题：
  1. 无候选 -> insufficient（不再 conflict）；
  2. variant_pending 有实际分支（史源/纪日异文）；
  3. conflict 不再一律禁 B：B 内部复盘与 A 历史采用分开；
  4. 候选必须带 JDN，日干支相同但相差60日不判 consistent；
  5. 区分原始农历、独立史源、后世换算、人为输入；
  6. 现代口径不吻合只报 computation-vs-claim，不单独断言史料矛盾；
  7. A 类以主源/声明历法为准，不机械要求所有辅助换算一致。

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


def lunar_candidate(y, m, d, leap, claimed):
    day = sxtwl.fromLunar(y, m, d, leap)
    sy, sm, sd = int(day.getSolarYear()), int(day.getSolarMonth()), int(day.getSolarDay())
    return {
        "source": "原始农历→格里", "kind": "original_lunar",
        "calendar": "lunar", "date": [y, m, d, leap],
        "jdn": gregorian_to_jdn(sy, sm, sd),
        "solar_from_lunar": [sy, sm, sd],
        "gz": gz_text(day), "precision": "day",
        "matches_claim": gz_text(day) == claimed,
    }


def solar_greg_candidate(y, m, d, claimed):
    day = sxtwl.fromSolar(y, m, d)
    return {
        "source": "格里日期→干支", "kind": "solar_gregorian",
        "calendar": "gregorian", "date": [y, m, d],
        "jdn": gregorian_to_jdn(y, m, d),
        "gz": gz_text(day), "precision": "day",
        "matches_claim": gz_text(day) == claimed,
    }


def solar_julian_candidate(y, m, d, claimed):
    jdn = julian_to_jdn(y, m, d)
    gy, gm, gd = jdn_to_gregorian(jdn)
    gz = gz_text(sxtwl.fromSolar(gy, gm, gd))
    return {
        "source": "儒略日期→JDN→格里", "kind": "solar_julian",
        "calendar": "julian", "date": [y, m, d],
        "jdn": jdn, "gregorian_equiv": [gy, gm, gd],
        "gz": gz, "precision": "day",
        "matches_claim": gz == claimed,
    }


def extra_solar_candidate(y, m, d, claimed, label):
    day = sxtwl.fromSolar(y, m, d)
    return {
        "source": label, "kind": "human_or_alt_solar",
        "calendar": "gregorian", "date": [y, m, d],
        "jdn": gregorian_to_jdn(y, m, d),
        "gz": gz_text(day), "precision": "day",
        "matches_claim": gz_text(day) == claimed,
    }


def verify_case(case):
    claimed = case["claimed_gz"]
    context = case.get("calendar_context", "ambiguous")
    candidates = []
    if case.get("lunar"):
        ly, lm, ld, leap = case["lunar"]
        candidates.append(lunar_candidate(ly, lm, ld, leap, claimed))
    if case.get("solar") and context in ("ambiguous", "gregorian"):
        sy, sm, sd = case["solar"]
        candidates.append(solar_greg_candidate(sy, sm, sd, claimed))
    if case.get("solar") and context in ("ambiguous", "julian"):
        sy, sm, sd = case["solar"]
        candidates.append(solar_julian_candidate(sy, sm, sd, claimed))
    for alt in case.get("alt_solar", []):
        candidates.append(extra_solar_candidate(*alt[:3], claimed, alt[3]))

    # 主源：优先原始农历；否则声明为格里
    primary = None
    if case.get("lunar"):
        primary = next((c for c in candidates if c["kind"] == "original_lunar"), None)
    elif case.get("solar"):
        primary = next((c for c in candidates if c["kind"] == "solar_gregorian"), None)

    # JDN 容差：仅同日或 ±1 日可算同一绝对日
    def jdn_ok(c):
        return primary is not None and abs(c["jdn"] - primary["jdn"]) <= 1

    same_day_matches = [c for c in candidates if c["matches_claim"] and jdn_ok(c)]
    gz_only_matches = [c for c in candidates if c["matches_claim"] and not jdn_ok(c)]
    primary_match = bool(primary and primary["matches_claim"])

    # 史源异文
    variant = False
    source_conflicts = []
    if case.get("independent_gz") and case["independent_gz"] != claimed:
        variant = True
        source_conflicts.append({
            "source": case.get("independent_source", "独立史源"),
            "gz": case["independent_gz"],
            "note": case.get("independent_note", ""),
        })
    if gz_only_matches:
        variant = True
        source_conflicts.append({
            "source": "同干支但异JDN的候选",
            "gz": claimed,
            "note": "日干支相同但绝对日期相差>1日；不能当同一日。",
        })

    all_match = all(c["matches_claim"] for c in candidates) if candidates else False
    any_match = any(c["matches_claim"] for c in candidates)

    if not candidates:
        status = "insufficient"
        reason = "无可用日期候选"
    elif primary is None:
        status = "insufficient"
        reason = "无主源/声明历法"
    elif primary_match and all_match and not gz_only_matches:
        status = "consistent"
        reason = "主源与所有同日/声明候选相符"
    elif primary_match or any_match:
        status = "multi_caliber"
        reason = "至少一个候选相符，但主源/其他声明候选不符，或存在同干支异JDN候选"
    else:
        status = "conflict"
        reason = "所有同日候选均不符声明；只表示计算与声明冲突，不单独断言史料内部矛盾"

    # A：以主源/声明历法为准；有史源异文或主源不符则不准入
    a_allowed = primary_match and not variant
    # B：只要原典内部给出可复盘的盘式输入，即使纪日冲突也允许内部复盘
    b_allowed = bool(case.get("internal_plate_input", False)) and bool(claimed)
    # C 不启动
    c_allowed = False

    return {
        **case,
        "candidates": candidates,
        "primary_source": primary["source"] if primary else None,
        "primary_match": primary_match,
        "same_day_matches": [c["source"] for c in same_day_matches],
        "gz_only_matches": [c["source"] for c in gz_only_matches],
        "source_conflicts": source_conflicts,
        "variant_pending": variant,
        "date_status": status,
        "reason": reason,
        "admission": {
            "A_historical_adoption": a_allowed,
            "B_internal_reproduction": b_allowed,
            "C_effect": c_allowed,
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
        "internal_plate_input": True,
        "source_note": "《遁甲演义》拆补例；农历与格里同日丙子。",
    },
    {
        "id": "HX-1246-CY6",
        "label": "淳祐六年四月初五甲子",
        "lunar": (1246, 4, 5, False),
        "solar": (1246, 4, 29),
        "claimed_gz": "甲子",
        "calendar_context": "ambiguous",
        "internal_plate_input": True,
        "source_note": "《遁甲演义》超接例；农历四月初五=甲子；格里4/29为辛未，存在历法/转换差。",
    },
    {
        "id": "HX-1129-JY3",
        "label": "建炎三年十一月初四己卯（祈雪案）",
        "lunar": (1129, 11, 4, False),
        "solar": (1129, 12, 24),
        "claimed_gz": "己卯",
        "calendar_context": "ambiguous",
        "internal_plate_input": True,
        "independent_gz": "戊申",
        "independent_source": "《建炎以来系年要录》",
        "independent_note": "十一月乙巳朔，初四戊申；sxtwl 农历1129-11-04亦为戊申。",
        "source_note": "《六壬断案》祈雪案；案本己卯与独立史源戊申冲突。",
    },
    {
        "id": "HX-NODATE",
        "label": "无日期候选测试",
        "claimed_gz": "甲子",
        "calendar_context": "ambiguous",
        "internal_plate_input": False,
        "source_note": "测试 insufficient。",
    },
    {
        "id": "HX-60DAY",
        "label": "同干支异JDN测试（2026-02-04 与 2026-04-05）",
        "solar": (2026, 2, 4),
        "alt_solar": [(2026, 4, 5, "60日后候选")],
        "claimed_gz": "己酉",
        "calendar_context": "gregorian",
        "internal_plate_input": False,
        "source_note": "两日期日干支相同但相差60日；测试不得判 consistent。",
    },
]

ROWS = [verify_case(c) for c in CASES]

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "历史纪日核验 v0.2；候选带JDN；A/B/C 分准入；不判史实真伪。",
        "warning": "sxtwl 的历史农历/公历换算并非唯一真值；结果只用于研究分级，不作历史定论。",
    },
    "cases": ROWS,
    "categories": {
        "consistent": "主源同日候选与声明相符，且无同干支异日候选",
        "multi_caliber": "存在同日候选相符但主源不符，或仅有同干支异JDN候选",
        "insufficient": "无候选或主源缺失",
        "conflict": "所有同日候选均不符；只表示计算-声明冲突",
        "variant_pending": "独立史源/异文与主源不一致",
    },
    "conclusions": [
        "万历二十四年正月初九：主源农历与格里同日丙子，consistent；A/B 均可用。",
        "淳祐六年四月初五：农历四月初五=甲子，格里4/29在sxtwl为辛未；multi_caliber；A可按农历主源准入，B可用，须注口径。",
        "建炎三年十一月初四：案本己卯与农历/格里均不符；独立史源与sxtwl农历均为戊申；conflict + variant_pending；A 不准入，B 仍可作内部盘式复盘。",
        "同干支异JDN（60日）测试：不判 consistent；必须带JDN。",
        "无候选测试：insufficient，不再误报 conflict。",
        "A 类以主源/声明历法为准，不机械要求所有辅助换算一致；C 类不启动。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    for r in ROWS:
        print(r["id"], r["date_status"], "variant", r["variant_pending"],
              "A/B", r["admission"]["A_historical_adoption"],
              r["admission"]["B_internal_reproduction"],
              "primary", r["primary_source"])
        print("  ", [(c["source"], c["gz"], c["jdn"]) for c in r["candidates"]])
    print("wrote", OUT)
