"""《增删卜易》飞伏选择、属位证据与有限日程的最小状态。"""

import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sixyao as yao


DAYS = tuple(yao.STEMS[i % 10] + yao.BRANCHES[i % 12] for i in range(60))
EMPTY = tuple(yao.xun_kong(day) for day in DAYS)
ELEMENT = yao.ELEMENT_OF_BRANCH
MASK = {
    "伏空": 1, "飞空": 2, "值伏": 4, "冲飞": 8,
    "日生伏": 16, "日克飞": 32, "日冲伏": 64, "日克伏": 128,
}


def relation(source, target):
    distance = (yao.WUXING.index(ELEMENT[target]) - yao.WUXING.index(ELEMENT[source])) % 5
    return ("比", "生", "克", "受克", "受生")[distance]


def clash(a, b):
    return (yao.B[a] - yao.B[b]) % 12 == 6


def apply_day(hidden, flying, phase):
    day = DAYS[phase][1]
    checks = (
        hidden in EMPTY[phase], flying in EMPTY[phase], hidden == day,
        clash(day, flying), relation(day, hidden) == "生", relation(day, flying) == "克",
        clash(day, hidden), relation(day, hidden) == "克",
    )
    return sum(weight for yes, weight in zip(checks, MASK.values()) if yes)


def findings(mask):
    return [name for name, weight in MASK.items() if mask & weight]


def role_sources(base, role, month, day, changed=None):
    ben = yao.resolve(base)
    bian = yao.resolve(changed) if changed else ben
    moving = [i for i, (a, b) in enumerate(zip(ben["bits"], bian["bits"]), 1) if a != b]
    plate = yao.line_rows(base, changed, moving)
    palace = yao.PALACE_BASE[plate["palace"]][0]
    root = yao.line_rows(yao.BY_BITS[palace]["name"])["rows"]
    natural = []
    for primary, ancestor in zip(plate["rows"], root):
        if ancestor["relative"] == role:
            natural.append({"pos": primary["pos"], "hidden": ancestor["branch"],
                            "flying": primary["branch"]})
    visible = [r["pos"] for r in plate["rows"] if r["relative"] == role]
    moving_sources = [{"pos": r["pos"], "branch": r["changed"]["branch"]}
                      for r in plate["rows"] if r["changed"] and r["changed"]["relative"] == role]
    calendar = {slot: b for slot, b in (("月", month), ("日", day[1]))
                if yao.relative(plate["palace_element"], b) == role}
    return {
        "宫": plate["palace"], "本盘六支": "".join(row["branch"] for row in plate["rows"]),
        "明动": moving, "本卦同亲位": visible, "同亲变爻": moving_sources, "日月同亲": calendar,
        "动爻本变对": [[r["pos"], r["branch"], r["changed"]["branch"],
                       relation(r["changed"]["branch"], r["branch"])]
                      for r in plate["rows"] if r["changed"]],
        "宫首同亲槽位": natural,
        "章首取用层": "本卦" if visible else "日月" if calendar else "查伏神",
    }


def pair_domain():
    witnesses = {}
    for bits, info in sorted(yao.BY_BITS.items()):
        roots = yao.PALACE_INFO[bits]
        base = info["full"]
        rows = yao.line_rows(base)["rows"]
        missing = {"父母", "兄弟", "子孙", "妻财", "官鬼"} - {r["relative"] for r in rows}
        for role in sorted(missing):
            for pair in role_sources(base, role, "子", "甲子")["宫首同亲槽位"]:
                key = pair["hidden"], pair["flying"]
                witnesses.setdefault(key, {"卦": info["name"], "所问六亲": role, **pair,
                                            "宫": roots["palace"]})
    return witnesses


def joint(mask):
    return mask & (MASK["冲飞"] | MASK["日生伏"]) == MASK["冲飞"] | MASK["日生伏"]


def first_day(trace, condition):
    return next((i for i, mask in enumerate(trace) if condition(mask)), None)


def competition(trace):
    clash_seen = False
    prior_clash = False
    outputs = {}
    conditions = ("冲飞且生伏同日", "冲飞当日或以后且生伏", "仅冲飞翌日且生伏")
    for offset, mask in enumerate(trace):
        strike = bool(mask & MASK["冲飞"])
        boost = bool(mask & MASK["日生伏"])
        clash_seen |= strike
        for key, yes in zip(conditions, (joint(mask), clash_seen and boost, prior_clash and boost)):
            if yes:
                outputs.setdefault(key, offset)
        prior_clash = strike
    return {key: outputs.get(key) for key in conditions}


def enumerate_states(pairs):
    traces = {}
    collision = {}
    same_element = {}
    simultaneous = []
    agreement = Counter()
    competitive_witness = {}
    for h, f in pairs:
        opposite_f = yao.BRANCHES[(yao.B[f] + 6) % 12]
        if relation(opposite_f, h) == "生":
            simultaneous.append({"伏": h, "飞": f, "唯一值日支": opposite_f, **pairs[h, f]})
        ring = tuple(apply_day(h, f, phase) for phase in range(60))
        assert sum(map(joint, ring)) == (5 if relation(opposite_f, h) == "生" else 0)
        for phase, day in enumerate(DAYS):
            trace = ring[phase:] + ring[:phase]
            traces[h, f, phase] = trace
            twelve_days = competition(trace[:12])
            same, lasting, next_day = twelve_days.values()
            key = ("三者同解" if same == lasting == next_day else
                   "同日=持续" if same == lasting else "持续=翌日" if lasting == next_day else
                   "同日=翌日" if same == next_day else "三者各异")
            agreement[key] += 1
            competitive_witness.setdefault(key, {**pairs[h, f], "起算日": day, **twelve_days})
            if (h, f, trace[0]) in same_element:
                old_phase, old_trace = same_element[h, f, trace[0]]
                if trace[1:] != old_trace[1:] and not collision:
                    offset = next(i for i in range(1, 60) if trace[i] != old_trace[i])
                    collision = {**pairs[h, f], "起算日A": DAYS[old_phase], "起算日B": day,
                                 "当日共同输出": findings(trace[0]), "首次分歧日差": offset,
                                 "输出A": findings(old_trace[offset]), "输出B": findings(trace[offset])}
            else:
                same_element[h, f, trace[0]] = phase, trace
    sizes = {n: len({trace[:n] for trace in traces.values()}) for n in (1, 2, 6, 12, 24, 60)}
    joint_states = len({tuple(map(joint, trace)) for trace in traces.values()})
    assert joint_states == 13 and collision and "三者各异" not in agreement
    return {"合法伏飞支对": len(pairs), "恒月抽象起相": len(traces),
            "可同日冲飞生伏的支对": simultaneous, "日程输出长度到等价类数": sizes,
            "仅观测同日双作用的最小类数": joint_states,
            "同盘同当日读出而后日分歧": collision,
            "十二日时钟竞争计数": dict(agreement), "时钟竞争见证": competitive_witness}


def source_case(case_id, base, month, day, role, changed=None):
    sources = role_sources(base, role, month, day, changed)
    result = {"条目": case_id, "本卦": base, "之卦": changed, "月支": month,
              "日": day, "所问六亲": role, "取用": sources}
    if sources["章首取用层"] != "查伏神":
        return result
    assert len(sources["宫首同亲槽位"]) == 1, case_id
    pair, = sources["宫首同亲槽位"]
    h, f = pair["hidden"], pair["flying"]
    start = DAYS.index(day)
    trace = [apply_day(h, f, (start + offset) % 60) for offset in range(12)]
    result["关系"] = {"飞对伏": relation(f, h), "月对伏": relation(month, h),
                    "月对飞": relation(month, f), "伏的月旺衰简表": yao.wangshuai(month)[ELEMENT[h]]}
    result["时钟（起卦日为0）"] = {
        "首次出旬": 10 - start % 10,
        "首次伏不空": first_day(trace, lambda flags: not flags & MASK["伏空"]),
        "首次值伏": first_day(trace, lambda flags: flags & MASK["值伏"]),
        **competition(trace),
    }
    result["每日证据"] = {DAYS[(start + offset) % 60]: findings(mask) for offset, mask in enumerate(trace)}
    return result


def main():
    sources = [source_case(*case) for case in (
        ("飞伏章·领文书", "贲", "卯", "壬辰", "父母"),
        ("飞伏章·逃仆", "蹇", "辰", "丁巳", "妻财"),
        ("飞伏章·占子病", "升", "酉", "丙辰", "子孙"),
        ("飞伏章·父病首卦", "复", "卯", "丙辰", "父母"),
        ("飞伏章·父病再卦", "损", "卯", "丙辰", "父母"),
        ("飞伏章·父病次子卦", "渐", "卯", "丙辰", "父母", "巽"),
        ("飞伏章·困之兑占官", "困", "子", "戊寅", "官鬼", "兑"),
    )]
    assert sources[0]["取用"]["宫首同亲槽位"] == [{"pos": 2, "hidden": "午", "flying": "丑"}]
    assert sources[1]["每日证据"]["甲子"] == ["冲飞", "日生伏", "日克飞"]
    assert sources[2]["时钟（起卦日为0）"]["首次值伏"] == 2
    assert sources[6]["取用"]["同亲变爻"] == [{"pos": 1, "branch": "巳"}]
    case_months = [role_sources("泰", "父母", month, "丙申") for month in yao.BRANCHES]
    pair, = case_months[0]["宫首同亲槽位"]
    assert pair == {"pos": 2, "hidden": "巳", "flying": "寅"}
    tai = {"输入": ["日丙申", "六爻静", "自初爻起纳子寅辰丑亥酉", "问文书", "月建未载"],
           "本卦": "泰", "伏飞": pair, "显式三刑支齐备": set(("申", pair["flying"], pair["hidden"])) == set("寅巳申"),
           "起日证据": findings(apply_day("巳", "寅", DAYS.index("丙申"))),
           "构成月日代用的可能月": [d["日月同亲"]["月"] for d in case_months if "月" in d["日月同亲"]]}
    dun = yao.line_rows("遁")
    struck = [row["pos"] for row in dun["rows"] if clash("子", row["branch"])]
    assert struck == [2, 4] and dun["shi"] == 2
    lawsuit = {"输入": ["丑月", "壬子日", "天山遁静卦", "占讼"], "世位": dun["shi"],
               "野鹤日冲槽位": struck, "照旧注两午皆不冲": [],
               "读出限制": "原例结果只涉及世位。四位之冲来自作者写明的通则，而非另一个实录端点。"}
    result = {"有限域": enumerate_states(pair_domain()), "原典输入重建": sources,
              "黄金策注·占文书": tai, "黄金策注·两午占讼": lawsuit}
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
