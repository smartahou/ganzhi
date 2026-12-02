# -*- coding: utf-8 -*-
"""独立复算 2026-12-02：纳支合冲与三合状态。

独立约束：
- 不导入、不调用 codex-research/ 下任何复算程序；
- 不读取原有 64 卦表或三合表作为输入；
- 只从八卦纳支、冲合、三合组、六旬空亡的定义重新枚举；
- 所有断言基于本文件独立生成的数据。

输出：research/independent_recheck_20261202.json
"""

import json
import os
from collections import Counter, defaultdict
from itertools import combinations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "independent_recheck_20261202.json")

BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
B = {b: i for i, b in enumerate(BRANCHES)}

# 八卦：三爻自初向上；内三爻、外三爻纳支。此表据通行纳甲歌独立录入。
TRIGRAMS = {
    "乾": ("111", "子寅辰", "午申戌"),
    "兑": ("110", "巳卯丑", "亥酉未"),
    "离": ("101", "卯丑亥", "酉未巳"),
    "震": ("100", "子寅辰", "午申戌"),
    "巽": ("011", "丑亥酉", "未巳卯"),
    "坎": ("010", "寅辰午", "申戌子"),
    "艮": ("001", "辰午申", "戌子寅"),
    "坤": ("000", "未巳卯", "丑亥酉"),
}

HEX_NAMES = {
    "111111": "乾", "000000": "坤", "100010": "屯", "010001": "蒙",
    "111010": "需", "010111": "讼", "010000": "师", "000010": "比",
    "111011": "小畜", "110111": "履", "111000": "泰", "000111": "否",
    "101111": "同人", "111101": "大有", "001000": "谦", "000100": "豫",
    "100110": "随", "011001": "蛊", "110000": "临", "000011": "观",
    "100101": "噬嗑", "101001": "贲", "000001": "剥", "100000": "复",
    "100111": "无妄", "111001": "大畜", "100001": "颐", "011110": "大过",
    "010010": "坎", "101101": "离", "001110": "咸", "011100": "恒",
    "001111": "遁", "111100": "大壮", "000101": "晋", "101000": "明夷",
    "101011": "家人", "110101": "睽", "001010": "蹇", "010100": "解",
    "110001": "损", "100011": "益", "111110": "夬", "011111": "姤",
    "000110": "萃", "011000": "升", "010110": "困", "011010": "井",
    "101110": "革", "011101": "鼎", "100100": "震", "001001": "艮",
    "001011": "渐", "110100": "归妹", "101100": "丰", "001101": "旅",
    "011011": "巽", "110110": "兑", "010011": "涣", "110010": "节",
    "110011": "中孚", "001100": "小过", "101010": "既济", "010101": "未济",
}


def build_hexagrams():
    out = []
    for lower, (lbits, linner, _louter) in TRIGRAMS.items():
        for upper, (ubits, _uinner, uouter) in TRIGRAMS.items():
            bits = lbits + ubits
            nayin = linner + uouter
            assert bits in HEX_NAMES, "未知卦画 %s" % bits
            out.append({
                "name": HEX_NAMES[bits], "bits": bits,
                "lower": lower, "upper": upper, "nayin": nayin,
            })
    assert len(out) == 64
    assert len({h["bits"] for h in out}) == 64
    assert len({h["name"] for h in out}) == 64
    return out


HEXES = build_hexagrams()
BY_BITS = {h["bits"]: h for h in HEXES}


def pair_rel(a, b):
    ia, ib = B[a], B[b]
    if (ib - ia) % 12 == 6:
        return "冲"
    if (ia + ib) % 12 == 1:
        return "合"
    return None


def whole_class(h):
    rels = [pair_rel(h["nayin"][i], h["nayin"][i + 3]) for i in range(3)]
    if all(r == "冲" for r in rels):
        return "六冲"
    if all(r == "合" for r in rels):
        return "六合"
    return "其余"


def flip(h, positions):
    bits = list(h["bits"])
    for p in positions:
        assert 1 <= p <= 6
        bits[p - 1] = "1" if bits[p - 1] == "0" else "0"
    return BY_BITS["".join(bits)]


def recheck_nayin():
    counts = Counter(whole_class(h) for h in HEXES)
    assert counts == {"其余": 46, "六冲": 10, "六合": 8}, counts

    chong = sorted(h["name"] for h in HEXES if whole_class(h) == "六冲")
    he = sorted(h["name"] for h in HEXES if whole_class(h) == "六合")
    pure = sorted(TRIGRAMS.keys())
    assert chong == sorted(set(pure) | {"大壮", "无妄"}), chong
    assert he == sorted({"否", "泰", "豫", "复", "节", "困", "贲", "旅"}), he

    # 三对关系一致：全冲、全合或全非合冲。
    for h in HEXES:
        rels = [pair_rel(h["nayin"][i], h["nayin"][i + 3]) for i in range(3)]
        assert len(set(rels)) == 1, (h["name"], rels)

    # 任取一对即可判整盘；上下卦起支归约。
    start = {"乾": "子", "震": "子", "坎": "寅", "艮": "辰",
             "坤": "未", "巽": "丑", "离": "卯", "兑": "巳"}
    for h in HEXES:
        bl, bu = B[start[h["lower"]]], B[start[h["upper"]]]
        expect = "六冲" if bl == bu else ("六合" if (bl + bu) % 12 == 7 else "其余")
        assert whole_class(h) == expect, h["name"]
        for i in range(3):
            r = pair_rel(h["nayin"][i], h["nayin"][i + 3])
            single = ("六冲" if r == "冲" else "六合" if r == "合" else "其余")
            assert single == whole_class(h), (h["name"], i)

    # 无向一爻转移：64*6/2 = 192。
    edges = {}
    for h in HEXES:
        for p in range(1, 7):
            h2 = flip(h, [p])
            key = tuple(sorted([h["bits"], h2["bits"]]))
            edges.setdefault(key, set()).add(p)
    assert len(edges) == 192, len(edges)

    trans = []
    for key, positions in edges.items():
        a, b = BY_BITS[key[0]], BY_BITS[key[1]]
        ca, cb = whole_class(a), whole_class(b)
        if {ca, cb} == {"六冲", "六合"}:
            trans.append({
                "a": a["name"], "b": b["name"],
                "positions": sorted(positions),
            })
    assert len(trans) == 14, len(trans)
    assert sum(1 for t in trans if t["positions"] == [1]) == 7
    assert sum(1 for t in trans if t["positions"] == [4]) == 7
    assert all(t["positions"] in ([1], [4]) for t in trans)

    # 冲合互变图：18 个冲合卦节点（10 冲 + 8 合），14 条边。
    # 预期 3 个四节点环 + 2 条独立边 + 2 个孤立点。
    nodes = sorted(h["name"] for h in HEXES if whole_class(h) in ("六冲", "六合"))
    adj = {n: set() for n in nodes}
    for t in trans:
        adj[t["a"]].add(t["b"])
        adj[t["b"]].add(t["a"])
    seen = set()
    comps = []
    for n in nodes:
        if n in seen:
            continue
        stack = [n]
        seen.add(n)
        comp = []
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        comps.append(sorted(comp))
    sizes = sorted(len(c) for c in comps)
    assert len(nodes) == 18, len(nodes)
    assert sizes == [1, 1, 2, 2, 4, 4, 4], sizes
    cycles = [c for c in comps if len(c) == 4]
    pairs = [c for c in comps if len(c) == 2]
    isolated = [c[0] for c in comps if len(c) == 1]
    assert sorted(isolated) == ["乾", "巽"], isolated
    graph = {
        "nodes": len(nodes), "edges": len(trans),
        "cycles": cycles, "pairs": pairs, "isolated": isolated,
        "component_sizes": sizes,
    }

    # 度数分布：冲合互变图与全体一爻转移图。
    deg_all = Counter()
    deg_trans = Counter()
    names = {h["name"]: h for h in HEXES}
    for h in HEXES:
        deg_all[whole_class(h)] += 6  # 每卦 6 条有向单动
    for t in trans:
        deg_trans[t["a"]] += 1
        deg_trans[t["b"]] += 1

    # 至多 k 爻动的输出列数。
    columns = {}
    for k in range(4):
        table = defaultdict(list)
        for h in HEXES:
            labels = []
            for size in range(k + 1):
                for combo in combinations(range(1, 7), size):
                    labels.append(whole_class(flip(h, combo)))
            table[tuple(labels)].append(h["name"])
        columns[k] = {
            "classes": len(table),
            "groups": sorted((sorted(v) for v in table.values()), key=lambda x: (len(x), x)),
        }
    assert [columns[k]["classes"] for k in range(4)] == [3, 31, 59, 64]
    ambiguous = [g for g in columns[2]["groups"] if len(g) > 1]
    # 59 = 64 - 5：k=2 有四组不可区分，分别合并 2/2/2/3 卦。
    assert ambiguous == [["兑", "离"], ["睽", "革"], ["蒙", "蹇"], ["坎", "坤", "艮"]], ambiguous
    assert sum(len(g) - 1 for g in ambiguous) == 5

    # 坤、艮同动四五上给不同类别。
    assert whole_class(flip(names["坤"], [4, 5, 6])) == "六合"
    assert whole_class(flip(names["艮"], [4, 5, 6])) == "其余"

    # 冲、合、害的复合：害 = 冲∘合。
    def chong_map(x):
        return (x + 6) % 12

    def he_map(x):
        return (1 - x) % 12

    def hai_map(x):
        return (7 - x) % 12

    for x in range(12):
        assert hai_map(x) == chong_map(he_map(x)) == he_map(chong_map(x))

    return {
        "counts": dict(counts),
        "chong": chong,
        "he": he,
        "transitions_14": trans,
        "graph": graph,
        "transition_degrees": dict(sorted(deg_trans.items())),
        "columns": {str(k): {"classes": v["classes"],
                             "groups": v["groups"]} for k, v in columns.items()},
        "ambiguous_k2": ambiguous,
        "edge_total": len(edges),
    }


def triad_groups():
    return {r: sorted({r % 12, (r + 4) % 12, (r + 8) % 12}) for r in range(4)}


def recheck_triad_states():
    groups = triad_groups()
    group_name = {0: "水", 1: "金", 2: "火", 3: "木"}

    missing = []
    full = []
    for r, members in groups.items():
        full.append((r, tuple(members)))
        for m in members:
            missing.append((r, tuple(x for x in members if x != m)))
    assert len(missing) == 12 and len(full) == 4

    def completion(state):
        r, pair = state
        hits = [b for b in range(12) if set(pair) | {b} == set(groups[r])]
        assert len(hits) == 1, (state, hits)
        return hits[0]

    # 两支虚一：只问齐否 / 问局行 / 逐支试补。
    only_missing = [1, len({r for r, _ in missing}), len({completion(s) for s in missing})]
    assert only_missing == [1, 4, 12], only_missing

    # 含四种已齐状态：今齐否 / 试补结果 / 再问局行。
    states = [("缺", r, pair) for r, pair in missing] + [("齐", r, pair) for r, pair in full]
    assert len(states) == 16
    obs_ready = len({(s[0] == "齐") for s in states})
    obs_try = len({(completion((s[1], s[2])) if s[0] == "缺" else None) for s in states})
    obs_group = len({
        ((completion((s[1], s[2])) if s[0] == "缺" else None), s[1]) for s in states
    })
    assert [obs_ready, obs_try, obs_group] == [2, 13, 16], [obs_ready, obs_try, obs_group]

    return {
        "groups": {str(r): [BRANCHES[i] for i in v] for r, v in groups.items()},
        "group_names": group_name,
        "missing_states": [
            {"group": r, "pair": [BRANCHES[i] for i in pair],
             "completion": BRANCHES[completion((r, pair))]}
            for r, pair in missing
        ],
        "counts_missing_only": only_missing,
        "counts_with_full": [obs_ready, obs_try, obs_group],
    }


XUN = [
    ("甲子", {"戌", "亥"}),
    ("甲戌", {"申", "酉"}),
    ("甲申", {"午", "未"}),
    ("甲午", {"辰", "巳"}),
    ("甲辰", {"寅", "卯"}),
    ("甲寅", {"子", "丑"}),
]


def recheck_triad_xun():
    triads = []
    for x in range(12):
        for d in (4, 8):
            seq = tuple((x + i * d) % 12 for i in range(3))
            assert len(set(seq)) == 3
            assert len({s % 4 for s in seq}) == 1
            triads.append({"x": x, "d": d, "seq": seq, "group": seq[0] % 4})
    assert len(triads) == 24

    def sky_positions(seq, kong):
        return [i + 1 for i, b in enumerate(seq) if BRANCHES[b] in kong]

    def ground_positions(seq, d, kong):
        return [i + 1 for i, b in enumerate(seq) if BRANCHES[(b - d) % 12] in kong]

    patterns = []
    sky_counter = Counter()
    ground_counter = Counter()
    both = Counter()
    for t in triads:
        pat = []
        for _, kong in XUN:
            sky = sky_positions(t["seq"], kong)
            ground = ground_positions(t["seq"], t["d"], kong)
            assert len(sky) <= 1 and len(ground) <= 1, (t, kong, sky, ground)
            if sky:
                sky_counter[sky[0]] += 1
                assert ground == [sky[0] % 3 + 1], (t, kong, sky, ground)
            if ground:
                ground_counter[ground[0]] += 1
            if not sky and not ground:
                both["无空"] += 1
            else:
                both["一旬空一坐空"] += 1
            pat.append(sky[0] if sky else 0)
        patterns.append({"seq": t["seq"], "d": t["d"], "group": t["group"],
                         "pattern": tuple(pat)})

    assert sum(sky_counter.values()) == 72
    assert sum(ground_counter.values()) == 72
    assert dict(sky_counter) == {1: 24, 2: 24, 3: 24}
    assert dict(ground_counter) == {1: 24, 2: 24, 3: 24}
    assert dict(both) == {"无空": 72, "一旬空一坐空": 72}, both

    only_seen = len({tuple(1 if x else 0 for x in p["pattern"]) for p in patterns})
    position = len({p["pattern"] for p in patterns})
    with_group = len({(p["pattern"], p["group"]) for p in patterns})
    assert [only_seen, position, with_group] == [2, 12, 24], [
        only_seen, position, with_group]

    # 位置签名相同的成对三合：相差 1 的平移，局行不同。
    pairs = defaultdict(list)
    for p in patterns:
        pairs[p["pattern"]].append(p)
    assert all(len(v) == 2 for v in pairs.values())
    pair_rows = []
    for v in pairs.values():
        a, b = v
        assert (a["seq"][0] - b["seq"][0]) % 12 in (1, 11)
        assert a["group"] != b["group"]
        pair_rows.append({
            "a": [BRANCHES[i] for i in a["seq"]],
            "b": [BRANCHES[i] for i in b["seq"]],
            "a_group": a["group"], "b_group": b["group"],
            "pattern": list(a["pattern"]),
        })

    return {
        "triads": len(triads),
        "strict_triads": [
            {"seq": [BRANCHES[i] for i in t["seq"]], "d": t["d"],
             "group": t["group"]} for t in triads
        ],
        "empty_cells": {"none": 72, "one_sky_one_ground": 72},
        "sky_positions": dict(sky_counter),
        "ground_positions": dict(ground_counter),
        "counts": [only_seen, position, with_group],
        "pairs": pair_rows,
    }


def flip_bits(bits, positions):
    arr = list(bits)
    for p in positions:
        arr[p - 1] = "1" if arr[p - 1] == "0" else "0"
    return "".join(arr)


PALACES = {
    "乾": ("111111", "金"), "坎": ("010010", "水"),
    "艮": ("001001", "土"), "震": ("100100", "木"),
    "巽": ("011011", "木"), "离": ("101101", "火"),
    "坤": ("000000", "土"), "兑": ("110110", "金"),
}
PALACE_CHANGES = [[], [1], [1, 2], [1, 2, 3], [1, 2, 3, 4],
                  [1, 2, 3, 4, 5], [1, 2, 3, 5], [5]]
ELEMENT = {
    "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火",
    "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水",
}
WUXING = ["木", "火", "土", "金", "水"]


def palace_of(bits):
    hits = []
    for name, (base, _elem) in PALACES.items():
        for change in PALACE_CHANGES:
            if flip_bits(base, change) == bits:
                hits.append(name)
    assert len(hits) == 1, (bits, hits)
    return hits[0]


def recheck_z12():
    def chong(x):
        return (x + 6) % 12

    def he(x):
        return (1 - x) % 12

    def hai(x):
        return (7 - x) % 12

    for f in (chong, he, hai):
        assert len({f(x) for x in range(12)}) == 12
        for x in range(12):
            assert f(x) != x and f(f(x)) == x

    groups = [sorted({(r + 4 * i) % 12 for i in range(3)}) for r in range(4)]
    assert all(len(g) == 3 for g in groups)
    assert set().union(*map(set, groups)) == set(range(12))
    assert sum(len(g) for g in groups) == 12

    cardinal = {0: "水", 3: "木", 6: "火", 9: "金"}
    order = ["水", "金", "火", "木"]
    for r, g in enumerate(groups):
        hits = [x for x in g if x in cardinal]
        assert len(hits) == 1, (r, g, hits)
        assert cardinal[hits[0]] == order[r], (r, hits)

    # 12 地支冲∪合图：每支连冲、合两邻居，2-正则、12 边、3 个 C4。
    adj = {i: set() for i in range(12)}
    for i in range(12):
        adj[i].add(chong(i))
        adj[i].add(he(i))
    bedges = set()
    for i in range(12):
        for j in (chong(i), he(i)):
            bedges.add(tuple(sorted((i, j))))
    assert len(bedges) == 12
    assert all(len(adj[i]) == 2 for i in range(12))
    seen = set()
    bcomps = []
    for i in range(12):
        if i in seen:
            continue
        stack = [i]
        seen.add(i)
        comp = []
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        bcomps.append(sorted(comp))
    assert sorted(len(c) for c in bcomps) == [4, 4, 4], bcomps

    return {
        "chong_he_hai": "three involutive perfect matchings, 12/12 unique pairs",
        "triad_groups": [[BRANCHES[i] for i in g] for g in groups],
        "triad_group_names": order,
        "branch_graph": {
            "edges": len(bedges),
            "components": [[BRANCHES[i] for i in c] for c in bcomps],
            "regular_degree": 2,
        },
        "note": "冲/合/害是二元对合；三合是4个mod4三元陪集，不是每支唯一二元配对。"
                "12地支冲合图与18冲合卦互变图不是同一张图。",
    }


def recheck_p1():
    def relation(me, other):
        d = (WUXING.index(other) - WUXING.index(me)) % 5
        return {0: "兄弟", 1: "子孙", 2: "妻财", 3: "官鬼", 4: "父母"}[d]

    rows = []
    full = 0
    for h in HEXES:
        cols = []
        for me in WUXING:
            cols.append(tuple(relation(me, ELEMENT[b]) for b in h["nayin"]))
        distinct = len(set(cols))
        if distinct == 5:
            full += 1
        rows.append({"hex": h["name"], "distinct": distinct})
    return {
        "total": len(rows),
        "all_five_distinct": full,
        "rows": [r for r in rows if r["distinct"] < 5],
        "definition": "以用神五行为我；同我兄弟、我生子孙、我克妻财、克我官鬼、生我父母。不是宫六亲标签。",
    }


def recheck_p2():
    seasons = [("春", "木"), ("夏", "火"), ("六月", "土"), ("秋", "金"), ("冬", "水")]
    table = {}
    for name, master in seasons:
        m = WUXING.index(master)
        table[name] = {
            WUXING[m]: "旺", WUXING[(m + 1) % 5]: "相",
            WUXING[(m - 1) % 5]: "休", WUXING[(m - 2) % 5]: "囚",
            WUXING[(m + 2) % 5]: "死",
        }
        assert set(table[name].values()) == {"旺", "相", "休", "囚", "死"}
    by_element = {}
    for e in WUXING:
        by_element[e] = [table[s][e] for s, _ in seasons]
        assert len(set(by_element[e])) == 5, (e, by_element[e])
    return {"table": table, "by_element": by_element,
            "note": "状态按生克索引：主行旺、所生相、生主休、克主囚、主克死"}


def recheck_p3():
    dz = BY_BITS["111100"]
    xun = BY_BITS["011011"]
    assert dz["name"] == "大壮" and xun["name"] == "巽"
    moved = [1, 4, 5, 6]
    assert flip(dz, moved)["bits"] == xun["bits"]
    assert whole_class(dz) == "六冲" and whole_class(xun) == "六冲"
    assert palace_of(dz["bits"]) == "坤" and palace_of(xun["bits"]) == "巽"

    def hu(bits):
        b = [int(x) for x in bits]
        lower = "".join(str(b[i]) for i in (1, 2, 3))
        upper = "".join(str(b[i]) for i in (2, 3, 4))
        return BY_BITS[lower + upper]["name"]

    assert hu(dz["bits"]) == "夬" and hu(xun["bits"]) == "睽"
    local = []
    for i in moved:
        local.append({
            "line": i, "before": dz["nayin"][i - 1], "after": xun["nayin"][i - 1],
            "rel": pair_rel(dz["nayin"][i - 1], xun["nayin"][i - 1]) or "非合冲",
        })
    assert local[1] == {"line": 4, "before": "午", "after": "未", "rel": "合"}
    return {
        "hex": "大壮", "changed": "巽", "moving": moved,
        "whole": "六冲→六冲", "palace": "坤→巽", "hu": "夬→睽",
        "local": local,
        "note": "整体换宫、六冲化六冲；局部四爻午→未合。局部与整体可分离。",
    }


def main():
    nayin = recheck_nayin()
    triad_states = recheck_triad_states()
    triad_xun = recheck_triad_xun()
    z12 = recheck_z12()
    p1 = recheck_p1()
    p2 = recheck_p2()
    p3 = recheck_p3()

    assert z12["triad_group_names"] == ["水", "金", "火", "木"]
    assert p1["total"] == 64
    assert p3["whole"] == "六冲→六冲"

    result = {
        "generated_at": "2026-12-02",
        "scope": "独立枚举；未导入或调用原有复算程序，未读取其卦表/三合表。",
        "nayin": nayin,
        "triad_states": triad_states,
        "triad_xun": triad_xun,
        "z12": z12,
        "p1": p1,
        "p2": p2,
        "p3": p3,
        "assertions": {
            "64_hexagrams": True,
            "six_chong_10_six_he_8": True,
            "one_line_transitions_192": True,
            "chong_he_transitions_14": True,
            "columns_3_31_59_64": True,
            "triad_missing_only_1_4_12": True,
            "triad_with_full_2_13_16": True,
            "xun_2_12_24": True,
            "xun_empty_half": True,
            "z12_involutive": True,
            "p1_64_checked": True,
            "p2_five_states": True,
            "p3_dazhuang": True,
        },
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print("独立复算通过：64 卦 / 六冲10 六合8 / 一爻转移192 / 冲合互变14")
    print("输出列类数（至多0/1/2/3爻动）：3 / 31 / 59 / 64；k=2 不可区分组：兑/离、睽/革、蒙/蹇、坎/坤/艮")
    print("三合：两支虚一 1/4/12；含已齐 2/13/16")
    print("六旬：2/12/24；144 格中 72 无空、72 一旬空一坐空")
    print("A：冲/合/害 12/12 对合互逆；冲合害为二元配对，三合为4个mod4三元陪集；局行水/金/火/木=四正五行")
    print("E-P1：%d/64 卦五用神关系列全不同；E-P2 每五行五态全不同；E-P3 大壮之巽 六冲→六冲、坤→巽、夬→睽、四爻午→未合"
          % p1["all_five_distinct"])
    print("写入", OUT)


if __name__ == "__main__":
    main()
