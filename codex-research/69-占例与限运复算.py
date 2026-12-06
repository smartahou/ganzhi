"""Independently replay chart mechanics for selected public primary-source records."""

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import sixyao

BRANCHES = sixyao.BRANCHES
DAYS = [sixyao.STEMS[index % 10] + BRANCHES[index % 12] for index in range(60)]


def xun_clocks(day, branch, include_origin):
    assert branch in sixyao.xun_kong(day)
    index = DAYS.index(day)
    leave = 10 - index % 10
    fill = (BRANCHES.index(branch) - index) % 12
    clash = (fill + 6) % 12
    milestones = {"出旬": leave, "填实": fill,
                  "旬内冲空": clash if int(not include_origin) <= clash < leave else None}
    return {name: None if delta is None else {"偏移": delta, "干支": DAYS[(index + delta) % 60]}
            for name, delta in milestones.items()}


def lines(base, final):
    first = sixyao.resolve(base)["bits"]
    second = sixyao.resolve(final)["bits"]
    changed = [i for i, (a, b) in enumerate(zip(first, second), 1) if a != b]
    return sixyao.line_rows(base, final, changed)["rows"]


def replay():
    gain = lines("风雷益", "风雷益")
    relief = lines("泽地萃", "水地比")
    own = lines("坤为地", "水地比")
    ailing_mother = lines("坤为地", "山地剥")
    office = lines("水地比", "水山蹇")
    inverted = lines("泽雷随", "天地否")
    reversed_question = lines("水山蹇", "水山蹇")
    assert {(row["pos"], row["branch"]) for row in office if row["moving"]} == {(3, "卯")}
    assert {(row["pos"], row["branch"]) for row in own if row["moving"]} == {(5, "亥")}
    assert {(row["pos"], row["branch"]) for row in relief if row["moving"]} == {(4, "亥")}
    assert (relief[2]["relative"], relief[2]["branch"]) == ("妻财", "卯")

    return {
        "冲空与出旬": [
            {"case": "巳月戊戌风雷益", "use": next(x for x in gain if x["shi"]),
             "clocks_including_origin": xun_clocks("戊戌", "辰", True),
             "future_only": xun_clocks("戊戌", "辰", False),
             "book_report_days": 0},
            {"case": "午月癸丑占妻病", "use": relief[2], "auxiliary": "动子孙亥合寅",
             "clocks": xun_clocks("癸丑", "卯", True), "book_report_days": 1},
        ],
        "占彼应此": [
            {"case": "戊寅身病坤之比", "lines": own, "reported": ["自病愈", "妻九月卒"]},
            {"case": "丁亥母病坤之剥", "lines": ailing_mother,
             "reported": ["八月子惊风", "复占后书称子卯日卒；先占只说八月防之"]},
            {"case": "己未小厮病", "lines": office,
             "reported": "书称其主人七月被论革职；小厮病结果未录"},
            {"case": "乙丑求财及问岳父", "first": inverted, "second": reversed_question,
             "reported": "作者交叉解释，两问的原赋值分开保存；不评事前命中"},
        ],
    }


def zw():
    starts = {branch: BRANCHES.index(initial)
              for group, initial in (("寅午戌", "辰"), ("申子辰", "戌"), ("巳酉丑", "未"), ("亥卯未", "丑"))
              for branch in group}
    rows = []
    for b, birth in enumerate(BRANCHES):
        for sex, sign in (("男顺", 1), ("女逆", -1)):
            for r in range(12):
                limit = (starts[birth] + sign * r) % 12
                year = (b + r) % 12
                offset = (limit - year) % 12
                rows.append({"year_birth": birth, "direction": sex, "virtual_age": r + 1,
                             "small_limit": BRANCHES[limit], "year_branch": BRANCHES[year],
                             "offset": offset, "same": offset == 0, "opposite": offset == 6,
                             "trine": offset in (4, 8), "six_union": (limit + year) % 12 == 1})
    groups = {sex: [r for r in rows if r["direction"] == sex] for sex in ("男顺", "女逆")}
    counts = {sex: {event: sum(r[event] for r in rs)
                    for event in ("same", "opposite", "trine", "six_union")}
              for sex, rs in groups.items()}
    assert counts == {
        "男顺": {"same": 0, "opposite": 48, "trine": 0, "six_union": 0},
        "女逆": {"same": 24, "opposite": 24, "trine": 48, "six_union": 0},
    }
    zi_year_same = [r["year_birth"] for r in rows if r["year_branch"] == "子" and r["same"]]
    assert set(zi_year_same) == {"巳", "亥"}
    return {"n": len(rows), "counts": counts,
            "zi_year_same_palace_birth_branches": zi_year_same,
            "by_signed_offset": {sex: dict(Counter(r["offset"] for r in rs)) for sex, rs in groups.items()},
            "rows": rows}


if __name__ == "__main__":
    output = {"sixyao_source_cases": replay(), "ziwei_relative_phase": zw()}
    (HERE / "69-占例与限运结果.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
