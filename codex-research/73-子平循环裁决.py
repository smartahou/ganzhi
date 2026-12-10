"""复核384个最小三关系循环，分开解释、排他与实际更新。"""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import permutations
from pathlib import Path
from runpy import run_path


OLD = run_path(str(Path(__file__).with_name("72-子平裁决闭包.py")))
B = OLD["B"]
CYCLE = (("会", "合"), ("合", "冲"), ("冲", "会"))
POSITIONS = "年月日时"


def all_cores():
    result = set()
    for half in OLD["HALVES"]:
        for shared in half:
            at = B.index(shared)
            result.update(permutations((*half, B[(1 - at) % 12], B[(at + 6) % 12])))
    assert len(result) == 384
    return sorted(result)


def civil_witnesses(cores):
    """One real calendar date per branch configuration, away from disputed boundaries."""
    wanted = {}
    for core in cores:
        wanted.setdefault(core[:3], []).append(core[3])
    found = {}
    first, last = date(2000, 1, 1), date(2013, 1, 1)
    stems = OLD["G"]
    for offset in range((last - first).days):
        dt = first + timedelta(days=offset)
        day = OLD["sxtwl"].fromSolar(dt.year, dt.month, dt.day)
        if day.hasJieQi() and day.getJieQi() % 2 == 1:
            continue
        year, month, civil_day = day.getYearGZ(), day.getMonthGZ(), day.getDayGZ()
        key = tuple(B[x.dz] for x in (year, month, civil_day))
        if key not in wanted:
            continue
        day_name = stems[civil_day.tg] + B[civil_day.dz]
        jdn = OLD["gregorian_to_jdn"](dt.year, dt.month, dt.day)
        assert OLD["day_ganzhi_by_jdn"](jdn)[0] == day_name
        prefix = [stems[x.tg] + B[x.dz] for x in (year, month)] + [day_name]
        for branch in wanted.pop(key):
            hour_index = B.index(branch)
            hour_stem = stems[(2 * civil_day.tg + hour_index) % 10]
            found["".join(key) + branch] = {
                "民用时刻": "{}T{:02d}:30+08:00".format(dt.isoformat(), 2 * hour_index),
                "四柱": prefix + [hour_stem + branch],
            }
        if not wanted:
            break
    assert not wanted and len(found) == len(cores)
    return found


def same_scope_rank(edges, first, second):
    a, b = edges[first], edges[second]
    pair = a[0], b[0]
    if pair in CYCLE:
        return (first, second)
    return (second, first)


def exclusive_policy(edges, signal, tie):
    attacks = []
    for a, b in ((0, 1), (0, 2), (1, 2)):
        sa, sb = signal(edges[a]), signal(edges[b])
        if sa != sb:
            attacks.append((a, b) if sa > sb else (b, a))
        elif tie == "双向":
            attacks.extend(((a, b), (b, a)))
        else:
            attacks.append(same_scope_rank(edges, a, b))
    return attacks


def settle(edges, attacks, start):
    lookup = [{x for x, victim in attacks if victim == i} for i in range(len(edges))]
    seen = []
    s = start
    while s not in seen:
        seen.append(s)
        s = sum(1 << i for i, contenders in enumerate(lookup)
                if not any(s & (1 << rival) for rival in contenders))
    return len(seen) - seen.index(s)


def reachable_by_single_update(edges, attacks):
    """All possible terminal decisions when only one inconsistent relation is updated."""
    blockers = [{a for a, b in attacks if b == i} for i in range(len(edges))]
    start = frozenset(range(len(edges)))
    pending = [start]
    seen, terminal = {start}, set()
    while pending:
        current = pending.pop()
        warranted = frozenset(i for i, rivals in enumerate(blockers) if not current.intersection(rivals))
        changes = current.symmetric_difference(warranted)
        if not changes:
            terminal.add(current)
        for i in changes:
            child = current.symmetric_difference((i,))
            if child not in seen:
                seen.add(child)
                pending.append(child)
    return terminal


def audit():
    stats = {key: Counter() for key in ("同类原循环", "接月优先", "近位优先同距沿类型", "近位优先同距并列", "只准相邻半会")}
    examples = {key: {} for key in stats}
    cores = all_cores()
    witnesses = civil_witnesses(cores)
    for chars in cores:
        edges = OLD["relations"](chars, True)
        assert len(edges) == 3 and {p[0] for p in edges} == {"合", "会", "冲"}
        original = OLD["attack_table"](edges)
        flags = {
            "同类原循环": (edges, original),
            "接月优先": (edges, exclusive_policy(edges, lambda e: 1 in e[1], "沿类型")),
            "近位优先同距沿类型": (edges, exclusive_policy(edges, lambda e: -abs(e[1][0] - e[1][1]), "沿类型")),
            "近位优先同距并列": (edges, exclusive_policy(edges, lambda e: -abs(e[1][0] - e[1][1]), "双向")),
        }
        filtered = tuple(e for e in edges if e[0] != "会" or abs(e[1][0] - e[1][1]) == 1)
        flags["只准相邻半会"] = filtered, OLD["attack_table"](filtered)
        for key, (candidates, attacks) in flags.items():
            fixed = OLD["stable"](candidates, attacks)
            stats[key]["稳定解数 " + str(len(fixed))] += 1
            period = max(settle(candidates, attacks, k) for k in range(1 << len(candidates)))
            if period > 1:
                stats[key]["存在同步非定态循环"] += 1
            reachable = reachable_by_single_update(candidates, attacks)
            assert len(reachable) == len(fixed)
            examples[key].setdefault(str(len(fixed)), {"年月至时四支": "".join(chars),
                "关系": [[r[0], "".join(POSITIONS[i] for i in r[1])] for r in candidates],
                "撤销边编号从零起": attacks, "最长同步周期": period,
                "从全开逐条异步可达的全部稳定结果": [sorted(s) for s in sorted(reachable, key=sorted)]})
    return {"计数": {key: dict(val) for key, val in stats.items()}, "最小字序见证": examples,
            "全部配置的历日见证": witnesses}


def roles(a, b):
    distance = abs(a - b)
    return [POSITIONS[a] + POSITIONS[b], distance, 1 in (a, b)]


def textual_cases():
    return [
        {"四柱": ["丁酉", "壬寅", "辛巳", "丙申"], "会": roles(0, 2), "冲": roles(1, 3), "合": roles(2, 3),
         "名义半会含中支": True, "原断是否认可年日会成局": False, "徐注月令冲是否有效": False},
        {"四柱": ["辛未", "丙申", "丁亥", "壬寅"], "会": roles(0, 2), "冲": roles(1, 3), "合": roles(2, 3),
         "名义半会含中支": False, "原断是否认可年日会成局": False, "徐注月令一支是否仍可施克": True},
    ]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"384循环输入的竞争模型": audit(), "位置消融的原典对照": textual_cases()},
                     ensure_ascii=False, indent=2))
