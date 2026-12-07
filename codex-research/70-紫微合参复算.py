"""Audit the information preserved by natal, auxiliary and annual Ziwei coordinates."""

import itertools
import json
from collections import Counter
from pathlib import Path

BRANCH = "子丑寅卯辰巳午未申酉戌亥"
STEM = "甲乙丙丁戊己庚辛壬癸"
STAR_OFFSETS = {
    "紫微系": {"紫微": 0, "天机": -1, "太阳": -3, "武曲": -4, "天同": -5, "廉贞": -8},
    "天府系": {"天府": 0, "太阴": 1, "贪狼": 2, "巨门": 3, "天相": 4,
             "天梁": 5, "七杀": 6, "破军": 10},
}
SMALL_LIMIT = {b: BRANCH.index(start) for group, start in
               (("寅午戌", "辰"), ("申子辰", "戌"), ("巳酉丑", "未"), ("亥卯未", "丑")) for b in group}


def natal(month_offset, hour):
    m, h = month_offset, hour
    return {"命": (2 + m - h) % 12, "身": (2 + m + h) % 12,
            "左辅": (4 + m) % 12, "右弼": (10 - m) % 12,
            "文昌": (10 - h) % 12, "文曲": (4 + h) % 12}


def annual(n, month_offset, hour, birth_branch, r, direction):
    year = (BRANCH.index(birth_branch) + r) % 12
    doun = (year - month_offset + hour) % 12
    assert doun == (year + 2 - n["命"]) % 12
    return {"太岁": year, "斗君": doun, "小限": (SMALL_LIMIT[birth_branch] + direction * r) % 12}


def clamp(n):
    palace = n["命"]
    return {n["左辅"], n["右弼"]} == {(palace - 1) % 12, (palace + 1) % 12}


def display(symbols):
    return {name: BRANCH[palace] for name, palace in symbols.items()}


def natal_first_water2(solar, month, hour):
    # Both civil date anchors refer to lunar day 1 and 甲子 year (HKO 1984).
    m, h = month - 1, BRANCH.index(hour)
    n = natal(m, h)
    taken_from_yin = (n["命"] - 2) % 12
    palace_stem = STEM[(2 + taken_from_yin) % 10]  # 甲己年起丙寅
    assert palace_stem + BRANCH[n["命"]] == "丁丑"  # 涧下水
    ziwei = BRANCH.index("丑")  # 水二局初一
    tianfu = (4 - ziwei) % 12
    stars = {**{s: (ziwei + offset) % 12 for s, offset in STAR_OFFSETS["紫微系"].items()},
             **{s: (tianfu + offset) % 12 for s, offset in STAR_OFFSETS["天府系"].items()}}
    return {"public_calendar_slot": solar, "lunar_month": month, "hour": hour,
            "palace_stem_branch": "丁丑", "局": "水二局", "星宫": display(n),
            "十四主星": display(stars), "左右夹命": clamp(n),
            "male_small_limit_and_doun": [display(annual(n, m, h, "子", r, 1)) for r in range(12)]}


def run():
    positions = Counter()
    decision_positions = set()
    clamp_rows = []
    checked = 0
    annual_classes = {}
    for m, h in itertools.product(range(12), repeat=2):
        chart = natal(m, h)
        pair = (chart["命"], chart["身"])
        positions[pair] += 1
        decision_positions.add((*pair, clamp(chart)))
        shift = natal((m + 6) % 12, (h + 6) % 12)
        assert pair == (shift["命"], shift["身"])
        assert all((shift[s] - chart[s]) % 12 == 6 for s in ("左辅", "右弼", "文昌", "文曲"))
        if clamp(chart):
            clamp_rows.append({"month": m + 1, "hour": BRANCH[h], **display(chart),
                               "昌曲同守命": chart["文昌"] == chart["文曲"] == chart["命"]})
        for birth, direction in itertools.product(BRANCH, (1, -1)):
            for r in range(12):
                frame = annual(chart, m, h, birth, r, direction)
                other = annual(shift, (m + 6) % 12, (h + 6) % 12, birth, r, direction)
                assert frame == other
                residual = (SMALL_LIMIT[birth] - BRANCH.index(birth) + chart["命"] - 2) % 12
                assert (frame["小限"] == frame["斗君"]) == ((residual + (direction - 1) * r) % 12 == 0)
                checked += 1
                key = f"{'男顺' if direction == 1 else '女逆'} {'同宫' if frame['小限']==frame['斗君'] else '分宫'}"
                annual_classes[key] = annual_classes.get(key, 0) + 1
    assert len(positions) == 72 and set(positions.values()) == {2}
    assert len(decision_positions) == 76
    assert annual_classes["男顺 同宫"] == 1728 and annual_classes["女逆 同宫"] == 1728
    assert len(clamp_rows) == 4
    assert [(row["month"], row["hour"]) for row in clamp_rows if row["昌曲同守命"]] == [(9, "酉")]
    spring = natal_first_water2("1984-04-01 卯", 3, "卯")
    autumn = natal_first_water2("1984-09-25 酉", 9, "酉")
    assert spring["十四主星"] == autumn["十四主星"]
    assert spring["male_small_limit_and_doun"] == autumn["male_small_limit_and_doun"]
    assert not spring["左右夹命"] and autumn["左右夹命"]
    return {"verified_birth_month_hour_pairs": sum(positions.values()),
            "distinct_ming_shen_pairs": len(positions), "fiber_size": 2,
            "distinct_ming_shen_clamp_classes": len(decision_positions),
            "annual_states": checked, "annual_classes": annual_classes,
            "clamp_rows": clamp_rows, "legal_examples": [spring, autumn]}


if __name__ == "__main__":
    Path(__file__).with_name("70-紫微合参结果.json").write_text(
        json.dumps(run(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
