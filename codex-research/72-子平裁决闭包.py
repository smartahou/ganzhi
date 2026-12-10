"""以原典局部裁决为约束，检验刑冲会合的类型优先级及稳定解释。"""

import json
import sys
from collections import Counter
from datetime import date, timedelta
from itertools import combinations, permutations, product
from pathlib import Path

import sxtwl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ganzhi import BRANCHES as B, STEMS as G, day_ganzhi_by_jdn, gregorian_to_jdn


TRINES = ("申子辰", "亥卯未", "寅午戌", "巳酉丑")
HALVES = tuple(frozenset(pair) for a, b, c in TRINES for pair in (a + b, b + c))
COMPATIBLE = {frozenset((b, B[(1 - i) % 12])) for i, b in enumerate(B)}
OPPOSITE = {frozenset((b, B[(i + 6) % 12])) for i, b in enumerate(B)}
TYPE_ORDER = (("会", "合"), ("合", "冲"), ("冲", "会"))


def relations(chars, half):
    values = []
    for a, b in combinations(range(len(chars)), 2):
        signs = frozenset((chars[a], chars[b]))
        for family, allowed in (("合", COMPATIBLE), ("冲", OPPOSITE), ("会", HALVES if half else ())):
            if signs in allowed:
                values.append((family, (a, b)))
    for triple in combinations(range(len(chars)), 3):
        if any({chars[pos] for pos in triple} == set(trine) for trine in TRINES):
            values.append(("会", triple))
    return tuple(values)


def same_slots(a, b):
    return not set(a[1]).isdisjoint(b[1])


def stable(edges, attacks):
    """For each subset S, compute the rules that survive attacks from S."""
    blockers = [sum(1 << a for a, victim in attacks if victim == b) for b in range(len(edges))]
    return [bits for bits in range(1 << len(edges)) if bits ==
            sum(1 << b for b, mask in enumerate(blockers) if not mask & bits)]


def attack_table(edges, order=TYPE_ORDER):
    return [(a, b) for a, b in permutations(range(len(edges)), 2)
            if (edges[a][0], edges[b][0]) in order and same_slots(edges[a], edges[b])]


def labeled_states(edges, states):
    return [[[kind, ["年月日時运"[i] for i in slots]] for j, (kind, slots) in enumerate(edges) if bits & (1 << j)]
            for bits in states]


def queue(edges):
    """Irreversible position allocation, preserving all possible selection orders."""
    outcomes = set()

    def visit(selected, available):
        if not available:
            outcomes.add(selected)
        for idx in available:
            visit(selected | (1 << idx), [j for j in available if not same_slots(edges[idx], edges[j])])

    visit(0, list(range(len(edges))))
    return sorted(outcomes)


def core_search(characters, half):
    counts = Counter()
    simplest = None
    for char in characters:
        edges = relations(char, half)
        if not {"合", "冲", "会"} <= {e[0] for e in edges}:
            continue
        attacks = attack_table(edges)
        solutions = stable(edges, attacks)
        counts["存在三类"] += 1
        counts["稳定解数" + str(len(solutions))] += 1
        if not solutions:
            key = (len(edges), len(set(char)), char)
            if simplest is None or key < simplest[0]:
                simplest = key, char, edges, attacks
    if simplest is None:
        return dict(counts), None
    _, char, edges, attacks = simplest
    parent = {"支位": "".join(char), "规则": labeled_states(edges, [(1 << len(edges)) - 1])[0],
              "作用撤销有向边（零起序号）": attacks, "无反馈占位的所有终局": labeled_states(edges, queue(edges)),
              "逐条删边后的稳定解": [{"删除": edge, "稳定解": labeled_states(edges, stable(edges,
                   [e for e in attacks if e != edge]))} for edge in attacks],
              "逐条反向后的稳定解": [{"反向": edge, "稳定解": labeled_states(edges, stable(edges,
                   [e for e in attacks if e != edge] + [tuple(reversed(edge))]))} for edge in attacks]}
    return dict(counts), parent


def safe_dates_for(target):
    for offset in range((date(1931, 1, 1) - date(1901, 1, 1)).days):
        dt = date(1901, 1, 1) + timedelta(days=offset)
        raw = sxtwl.fromSolar(dt.year, dt.month, dt.day)
        if raw.hasJieQi() and raw.getJieQi() % 2 == 1:
            continue
        yp, mp, dp = raw.getYearGZ(), raw.getMonthGZ(), raw.getDayGZ()
        if B[yp.dz] + B[mp.dz] + B[dp.dz] != target[:3]:
            continue
        hs = (2 * dp.tg + B.index(target[3])) % 10
        day = G[dp.tg] + B[dp.dz]
        assert day_ganzhi_by_jdn(gregorian_to_jdn(dt.year, dt.month, dt.day))[0] == day
        return {"公历": dt.isoformat(), "四柱": [G[yp.tg] + B[yp.dz], G[mp.tg] + B[mp.dz],
                                               day, G[hs] + target[3]]}
    return None


def source_chain():
    # Xu Le-wu prints 丙子 甲午 甲戌 戊辰. Keep his focal chain separate from other nominal matches.
    char = "子午戌辰"
    all_edges = relations(char, True)
    edges = tuple(e for e in all_edges if e != ("会", (0, 3)))
    assert len(edges) == 3
    pivot = next(i for i, (kind, _) in enumerate(edges) if kind == "会")
    old = next(i for i, (kind, slots) in enumerate(edges) if kind == "冲" and 0 in slots)
    rescuer = next(i for i, (kind, slots) in enumerate(edges) if kind == "冲" and 3 in slots)
    result = stable(edges, [(rescuer, pivot), (pivot, old)])
    reversed_results = {"会一概优先": [(pivot, old), (pivot, rescuer)],
                        "冲一概优先": [(old, pivot), (rescuer, pivot)]}
    short = relations(char[:3], True)
    assert short == edges[:2]
    assert result == [(1 << old) + (1 << rescuer)]
    return {"原典栏": ["丙子", "甲午", "甲戌", "戊辰"],
            "候选": labeled_states(edges, [(1 << len(edges)) - 1])[0],
            "原文未裁决的额外半会": ["年子", "时辰"],
            "仅前3柱时（裁决的消融）": labeled_states(short, stable(short, [(pivot, old)])),
            "加入辰位后": labeled_states(edges, result),
            "统一类型优先级": {key: {
                "去辰": labeled_states(short, stable(short, [(a, b) for a, b in attacks if max(a, b) < 2])),
                "有辰": labeled_states(edges, stable(edges, attacks))} for key, attacks in reversed_results.items()}}


def main():
    full, no_full_cycle = core_search(product(B, repeat=4), False)
    half, cycle = core_search(product(B, repeat=4), True)
    assert no_full_cycle is None and cycle is not None
    calendar = safe_dates_for(cycle["支位"])
    assert calendar
    cycle["实际历日见证"] = calendar
    print(json.dumps({"源约束": source_chain(), "四位只准全三合": full, "四位加允许半会": half,
                      "最简无稳定解": cycle}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
