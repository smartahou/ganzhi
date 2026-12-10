"""从合法本变卦查合局替换、作用并存、回头克与真实历日转移。"""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import combinations, product
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sixyao as yao


TRINES = {frozenset(triple): element for triple, element in (
    ("亥卯未", "木"), ("寅午戌", "火"), ("巳酉丑", "金"), ("申子辰", "水"))}
DAY = tuple(yao.STEMS[i % 10] + yao.BRANCHES[i % 12] for i in range(60))


def effect(a, b):
    return (yao.WUXING.index(b) - yao.WUXING.index(a)) % 5


def clash(a, b):
    return (yao.B[a] - yao.B[b]) % 12 == 6


def plate(before, after):
    pos = [i for i, (a, b) in enumerate(zip(before["bits"], after["bits"]), 1) if a != b]
    return yao.line_rows(before["full"], after["full"], pos)


def candidates(chart):
    rows = chart["rows"]
    for members in combinations([r for r in rows if r["moving"]], 3):
        group = TRINES.get(frozenset(r["branch"] for r in members))
        if group is None:
            continue
        indices = {r["pos"] for r in members}
        for subject in (r for r in rows if r["pos"] not in indices):
            for actor in members:
                if effect(actor["element"], subject["element"]) == 2 and effect(group, subject["element"]) == 1:
                    yield members, group, actor, subject


def statuses(members, subject, month, day):
    empty = yao.xun_kong(day)
    raw = [r["branch"] for r in members]
    strong_return = [r["pos"] for r in members if effect(r["changed"]["element"], r["element"]) == 2]
    conditions = {
        "三成员均不旬空": not any(b in empty for b in raw),
        "三成员均不月破": not any(clash(month, b) for b in raw),
        "三成员均未被日冲": not any(clash(day[1], b) for b in raw),
        "三成员均无本位回头克": not strong_return,
        "所问目标有月旺相": yao.wangshuai(month)[subject["element"]] in ("旺", "相"),
    }
    return conditions


def real_witness(members, subject):
    """Use actual dates and avoid civil days containing the chosen month transition."""
    import sxtwl

    for offset in range(366):
        dt = date(2024, 1, 1) + timedelta(days=offset)
        raw = sxtwl.fromSolar(dt.year, dt.month, dt.day)
        if raw.hasJieQi() and raw.getJieQi() % 2 == 1:
            continue
        dg = raw.getDayGZ()
        dp = yao.STEMS[dg.tg] + yao.BRANCHES[dg.dz]
        mb = yao.BRANCHES[raw.getMonthGZ().dz]
        cond = statuses(members, subject, mb, dp)
        if all(cond.values()):
            return {"公历": dt.isoformat(), "日柱": dp, "节月": mb, "控制条件": cond}
    return None


def cross_context_counts():
    totals = Counter()
    cases = {}
    min_keys = {}
    all_flags = {}
    self_query = {}
    self_counts = Counter()
    for before, after in product(yao.BY_BITS.values(), repeat=2):
        board = plate(before, after)
        for members, group, actor, target in candidates(board):
            tag = actor["branch"] + "→" + group
            totals[tag] += 1
            info = {"本卦": before["full"], "变卦": after["full"],
                    "动位": [r["pos"] for r in board["rows"] if r["moving"]],
                    "组合本支和位置": [[r["branch"], r["pos"]] for r in members],
                    "原克者": [actor["branch"], actor["pos"]], "目标": [target["branch"], target["pos"]]}
            sort_key = (len(info["动位"]), int(target["moving"]), before["bits"], after["bits"], target["pos"])
            if tag not in min_keys or sort_key < min_keys[tag]:
                cases[tag] = info
                min_keys[tag] = sort_key
            if target["shi"]:
                self_counts[tag] += 1
            if (tag not in all_flags or (target["shi"] and tag not in self_query)) and len(info["动位"]) == 3:
                if any(effect(r["changed"]["element"], r["element"]) == 2 for r in members):
                    continue
                date_info = real_witness(members, target)
                if date_info:
                    row = {**info, **date_info, "只占用": "原克止", "改由合局作用": "原克止且局生目标",
                           "合局与原克并存": "局生且原克仍在"}
                    all_flags.setdefault(tag, row)
                    if target["shi"]:
                        self_query.setdefault(tag, row)
    expected = {branch + "→" + element for group, element in TRINES.items() for branch in group
                if effect(yao.ELEMENT_OF_BRANCH[branch], element) == 1}
    assert set(totals) <= expected
    return {"代数可行族": sorted(expected), "完全合法本变卦中的族和证据数": dict(totals), "最简形式见证": cases,
            "恰三动且有历日共同支持的见证": all_flags, "自动取世时的族和数量": dict(self_counts),
            "自动取世且通过五个控制条件的恰三动见证": self_query}


def dark_handoff():
    # 黄金策注：酉月乙巳，萃之否；亥可暗动，卯仍待后期调用。
    board = plate(yao.resolve("萃"), yao.resolve("否"))
    roles = {r["pos"]: (r["branch"], r["moving"], r["shi"]) for r in board["rows"]}
    assert roles[2] == ("巳", False, True) and roles[6] == ("未", True, False)
    assert roles[3][0] == "卯" and roles[4][0] == "亥"
    start = DAY.index("乙巳")
    result = {"卦": "萃之否", "月日": "酉月乙巳", "三位卯（静）": ["起占月破", "作者待卯月调用"],
              "四位亥（静）": ["日冲", "得酉月金生", "原断作暗动"], "上位未": "明动",
              "起占首日支读出": DAY[start], "模型分歧": {
                  "名义三支即成局": "起占即合", "只准三明动": "此案不成", "静卯待阶段许可": "起占待时，卯月可补",
              }}
    return result


def lawful_day_transitions():
    import sxtwl

    start = date(2024, 1, 1)
    days = []
    for i in range(378):
        dt = start + timedelta(days=i)
        raw = sxtwl.fromSolar(dt.year, dt.month, dt.day)
        g = raw.getDayGZ()
        days.append((dt, yao.BRANCHES[raw.getMonthGZ().dz], yao.STEMS[g.tg] + yao.BRANCHES[g.dz]))
    assert all(DAY[(DAY.index(a[2]) + 1) % 60] == b[2] for a, b in zip(days, days[1:]))
    chart = plate(yao.resolve("鼎"), yao.resolve("泰"))
    selected = [(ms, s) for ms, _, _, s in candidates(chart) if s["shi"]]
    ((members, target),) = selected
    raw = [tuple(statuses(members, target, month, day).values()) for _, month, day in days]
    joint = [(all(checks),) for checks in raw]
    distinct = {size: {"五门读出": len({tuple(raw[i:i + size]) for i in range(366)}),
                       "仅报当日全过关": len({tuple(joint[i:i + size]) for i in range(366)})}
                for size in (1, 2, 6, 12)}
    witness = None
    same_today = {}
    discrepancies = 0
    for i in range(366):
        _, month, _ = days[i]
        future_month, future_day = days[i + 1][1:]
        if month != future_month and raw[i + 1] != tuple(statuses(members, target, month, future_day).values()):
            discrepancies += 1
        if raw[i] in same_today:
            j = same_today[raw[i]]
            if (raw[i + 1] != raw[j + 1] and days[j][1] == month
                    and days[i + 1][1] != days[j + 1][1] and witness is None):
                witness = [{"日历": days[k][0].isoformat(), "节月": days[k][1], "日柱": days[k][2],
                            "当前": raw[k], "次日": raw[k + 1], "次日节月": days[k + 1][1]} for k in (j, i)]
        else:
            same_today[raw[i]] = i
    return {"输入": "2024公历366日，鼎之泰，自占取世；沿寿星历民用日级月支，不解换节小时",
            "未来可区分类数": distinct, "次日换月并使固定月正确性失效的次数": discrepancies,
            "同当前且下一步跨节分歧": witness}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"转向定理": cross_context_counts(), "原典暗动与后候补位": dark_handoff(),
                      "真实民用日推进": lawful_day_transitions()}, ensure_ascii=False, indent=2))
