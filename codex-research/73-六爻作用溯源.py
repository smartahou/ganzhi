"""复核《卜筮正宗》第四问连续卦例的组合来源和可判作用。"""

import json
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sixyao as yao


TRINES = {frozenset(t): el for t, el in (("亥卯未", "木"), ("寅午戌", "火"), ("巳酉丑", "金"), ("申子辰", "水"))}
DAYS = tuple(yao.STEMS[i % 10] + yao.BRANCHES[i % 12] for i in range(60))
SOURCE = (
    ("Z01", "卯", "丁巳", "离", "坤", "两村争水", "世应"),
    ("Z02", "巳", "丁酉", "乾", "需", "递呈补缺", "世"),
    ("Z03", "寅", "丙辰", "乾", "小畜", "选期", "世"),
    ("Z04", "卯", "丁亥", "萃", "革", "辨复", "世"),
    ("Z05", "丑", "己卯", "乾", "贲", "父急病", "父母"),
    ("Z06", "丑", "戊午", "离", "明夷", "妹病", "兄弟"),
    ("Z07", "未", "戊申", "睽", "鼎", "子归", "子孙"),
    ("Z08", "巳", "丙申", "大畜", "乾", "父归", "父母"),
    ("Z09", "丑", "戊辰", "井", "中孚", "防参劾", "世应"),
    ("Z10", "寅", "戊午", "颐", "天雷无妄", "造葬", "世"),
    ("Z11", "巳", "甲辰", "鼎", "睽", "何日雨止", "父母"),
    ("Z12", "酉", "辛卯", "恒", "蛊", "妻会否", "妻财"),
    ("W01", "寅", "丙申", "艮", "颐", "升迁", "世"),
    ("Z04异文", "辰", "丁亥", "萃", "革", "辨复", "世"),
)


def clash(a, b):
    return (yao.B[a] - yao.B[b]) % 12 == 6


def effect(a, b):
    return ("比", "生", "克", "受克", "受生")[(yao.WUXING.index(b) - yao.WUXING.index(a)) % 5]


def adjusted_day(day, delta):
    return DAYS[(DAYS.index(day) + delta) % 60]


def build(base, change, month, day):
    ben, bian = yao.resolve(base), yao.resolve(change)
    moving = [n for n, (x, y) in enumerate(zip(ben["bits"], bian["bits"]), 1) if x != y]
    chart = yao.line_rows(base, change, moving)
    empty = yao.xun_kong(day)
    wang = yao.wangshuai(month)
    tokens = []
    for row in chart["rows"]:
        pos, branch = row["pos"], row["branch"]
        status = "明动" if row["moving"] else "静"
        if status == "静" and clash(day[1], branch):
            status = "旺相暗动候选" if wang[row["element"]] in ("旺", "相") else "日冲静爻"
        tokens.append(("本", pos, branch, status))
        if row["changed"]:
            tokens.append(("变", pos, row["changed"]["branch"], "本位变化"))
    tokens += [("月", 0, month, "外部"), ("日", 0, day[1], "外部")]
    return chart, tokens, empty


def patterns(tokens, empty, month):
    out = []
    for parts in combinations(tokens, 3):
        branch_set = frozenset(p[2] for p in parts)
        if branch_set not in TRINES:
            continue
        bench = [p[1] for p in parts if p[:1] == ("本",) and p[3] == "明动"]
        var = [p[1] for p in parts if p[0] == "变"]
        local_endpoint = any(set(bench) == {start, start + 2} and len(var) == 1
                             and var[0] in bench for start in (1, 4))
        distinct_lines = len({p[1] for p in parts}) == 3
        signals = {
            "三本明动": len(bench) == 3,
            "同一经卦两端加本位变": local_endpoint,
            "含暗动候选": any(p[3] == "旺相暗动候选" for p in parts),
            "含静爻": any(p[3] in ("静", "日冲静爻") for p in parts),
            "含日月": any(p[0] in ("月", "日") for p in parts),
            "持有至少一明动": bool(bench),
            "非外部的空破": [p[:3] for p in parts if p[0] in ("本", "变") and
                          (p[2] in empty or clash(p[2], month))],
            "变爻是否与本爻同位复用": bool(var) and not distinct_lines and all(p[0] in ("本", "变") for p in parts),
        }
        out.append({"局": TRINES[branch_set], "来源": parts, "条件": signals})
    return out


def report(item):
    cid, month, day, base, change, query, target = item
    chart, tokens, empty = build(base, change, month, day)
    if target == "世应":
        targets = [r for r in chart["rows"] if r["shi"] or r["ying"]]
    elif target == "世":
        targets = [r for r in chart["rows"] if r["shi"]]
    else:
        targets = [r for r in chart["rows"] if r["relative"] == target]
    if cid in ("Z06", "Z12"):
        extra = (lambda r: r["relative"] == "父母") if cid == "Z06" else (lambda r: r["shi"] or r["ying"])
        targets += [r for r in chart["rows"] if extra(r) and r not in targets]
    fallback = {}
    if not targets:
        element = chart["palace_element"]
        fallback["同六亲日月"] = [t[:3] for t in tokens if t[0] in ("月", "日") and yao.relative(element, t[2]) == target]
        palace = chart["palace"]
        fallback["宫首同六亲位置"] = [[r["pos"], r["branch"]] for r in yao.line_rows(palace)["rows"]
                                     if yao.relative(element, r["branch"]) == target]
    results = []
    for dest in targets:
        channels = [(kind, pos, branch, effect(yao.ELEMENT_OF_BRANCH[branch], dest["element"]))
                    for kind, pos, branch, active in tokens if kind in ("月", "日") or
                    (kind == "本" and active in ("明动", "旺相暗动候选") and pos != dest["pos"]) or
                    (kind == "变" and pos == dest["pos"])]
        results.append({"位": dest["pos"], "支": dest["branch"], "角色": dest["relative"],
                        "类型关系未做终局裁决": channels})
    return {"号": cid, "输入": [month, day, base, change, query], "所问取用候选": results, "后备取用": fallback,
            "动源": [t for t in tokens if t[0] == "变" or t[3] in ("明动", "旺相暗动候选")],
            "结构证书": patterns(tokens, empty, month)}


def calendars():
    # For 丑月戊午: the next 甲子 is 6 days later, the recorded 乙丑 is 7 days later.
    assert adjusted_day("戊午", 6) == "甲子" and adjusted_day("戊午", 7) == "乙丑"
    z06 = [{"日差": i, "日": adjusted_day("戊午", i),
            "局丑旬空": "丑" in yao.xun_kong(adjusted_day("戊午", i)),
            "值局丑": adjusted_day("戊午", i)[1] == "丑"} for i in range(8)]
    # Mark both possibilities for all legal dates of 未月戊申; the source gives no year.
    z07 = [i for i in range(60) if adjusted_day("戊申", i)[1] in "子丑" and i <= 18]
    return {"Z06": z06, "Z07按支候选": [[i, adjusted_day("戊申", i)] for i in z07],
            "Z11": [[i, adjusted_day("甲辰", i), "卯" in yao.xun_kong(adjusted_day("甲辰", i))] for i in (9, 10, 11)]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"卜筮正宗第四问及对读例": [report(item) for item in SOURCE],
                      "应期日期分布": calendars()}, ensure_ascii=False, indent=2))
