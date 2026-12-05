# -*- coding: utf-8 -*-
"""六壬九宗门 v0.3：涉害顺数（保留 v1 冻结结果，不覆盖）。

v0.3 只改涉害计数方向：从所临地盘顺行归本家（前行），沿途计克；
并把“是否计起点、是否计地支本气、己寄未/午”显式化为配置，避免隐式选择。
其余八门仍调用 liuren_nine_20261203（v1）。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import liuren_foundations_20261203 as L0
import liuren_nine_20261203 as LN

B = L0.BRANCHES
BIDX = L0.BIDX
STEM_ELEM = L0.STEM_ELEM
BR_ELEM = L0.BRANCH_ELEM
MENG = set("寅申巳亥")
ZHONG = set("子午夘酉")


def ke(a, b):
    return (L0.ELEM_IDX[b] - L0.ELEM_IDX[a]) % 5 == 2


def jigan_map(ji_at="未"):
    m = {i: [] for i in range(12)}
    pairs = [("甲", "寅"), ("乙", "辰"), ("丙", "巳"), ("丁", "未"),
             ("戊", "巳"), ("己", ji_at), ("庚", "申"), ("辛", "戌"),
             ("壬", "亥"), ("癸", "丑")]
    for s, b in pairs:
        m[BIDX[b]].append(STEM_ELEM[L0.STEMS.index(s)])
    return m


def depth_v03(upper, d, ji_map, include_start=True, count_branch_elem=True, forward=True):
    """从 upper 所临地盘顺行（或逆行）归本家，沿途计克 upper 者。"""
    up_elem = BR_ELEM[BIDX[upper]]
    home = BIDX[upper]
    p = (home - d) % 12
    q = p
    cnt = 0
    first = True
    steps = 0
    while True:
        if q == home:
            break
        if (not first) or include_start:
            if count_branch_elem and ke(BR_ELEM[q], up_elem):
                cnt += 1
            for e in ji_map[q]:
                if ke(e, up_elem):
                    cnt += 1
        first = False
        q = (q + (1 if forward else -1)) % 12
        steps += 1
        if steps > 13:
            break
    return cnt, p


def shehai_v03(pool, n, d, config):
    ji_map = config["ji_map"]
    rows = []
    for x in pool:
        dep, p = depth_v03(x["upper"], d, ji_map,
                           include_start=config["include_start"],
                           count_branch_elem=config["count_branch_elem"],
                           forward=config["forward"])
        rank = 0 if B[p] in MENG else (1 if B[p] in ZHONG else 2)
        rows.append({"upper": x["upper"], "depth": dep, "p": B[p], "rank": rank})
    max_depth = max(r["depth"] for r in rows)
    cand = [r for r in rows if r["depth"] == max_depth]
    min_rank = min(r["rank"] for r in cand)
    cand2 = [r for r in cand if r["rank"] == min_rank]
    if len(cand2) == 1:
        return cand2[0]["upper"], {"rows": rows, "tie": "depth_only", "config": config["name"]}
    anchor = LN.lessons(n, d)[2]["upper"] if LN.day_parity(n) == 1 else LN.lessons(n, d)[0]["upper"]
    names = {r["upper"] for r in cand2}
    if anchor in names:
        return anchor, {"rows": rows, "tie": "rule_anchor", "config": config["name"]}
    return cand2[0]["upper"], {"rows": rows, "tie": "forced_first", "config": config["name"]}


def make_configs():
    cfgs = []
    for forward in (True, False):
        for inc in (True, False):
            for cbe in (True, False):
                for ji_at in ("未", "午"):
                    cfgs.append({
                        "name": "forward=%s,include_start=%s,branch_elem=%s,ji=%s" % (forward, inc, cbe, ji_at),
                        "forward": forward, "include_start": inc, "count_branch_elem": cbe,
                        "ji_at": ji_at, "ji_map": jigan_map(ji_at),
                    })
    return cfgs


def classify_with(config, n, d):
    old = LN.shehai
    LN.shehai = lambda pool, nn, dd: shehai_v03(pool, nn, dd, config)
    try:
        return LN.classify_nine(n, d)
    finally:
        LN.shehai = old
