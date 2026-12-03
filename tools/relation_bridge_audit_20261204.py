# -*- coding: utf-8 -*-
"""
关系层桥理论独立审查 · 2026-12-04

审查 Claude 的 H-关系层：
  “全部关系词可归约为 {生克五关系} × {旺衰标量} × {方向符号} + 体用贴标，没有第七种独立关系。”
方法：最小反例。只做结构反例，不判吉凶。
输出：research/relation_bridge_audit_20261204.json
"""

import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "relation_bridge_audit_20261204.json")

B = list("子丑寅卯辰巳午未申酉戌亥")
BI = {b: i for i, b in enumerate(B)}
ELEM = {"子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火",
        "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}

LIUHE = {b: B[(1 - BI[b]) % 12] for b in B}
SANHE = {}
for g in [("申", "子", "辰"), ("亥", "卯", "未"), ("寅", "午", "戌"), ("巳", "酉", "丑")]:
    for b in g:
        SANHE[b] = g
XING = {"子": "卯", "卯": "子", "寅": "巳", "巳": "申", "申": "寅",
        "丑": "戌", "戌": "未", "未": "丑", "辰": "辰", "午": "午", "酉": "酉", "亥": "亥"}
HAI = {"子": "未", "未": "子", "丑": "午", "午": "丑", "寅": "巳", "巳": "寅",
       "卯": "辰", "辰": "卯", "申": "亥", "亥": "申", "酉": "戌", "戌": "酉"}

# 1. 同五行、不同关系 profile
def profile(b):
    return {
        "element": ELEM[b],
        "liuhe": LIUHE[b],
        "sanhe_group": SANHE[b],
        "xing": XING[b],
        "hai": HAI[b],
        "chong": B[(BI[b] + 6) % 12],
    }


PROFILES = {b: profile(b) for b in B}
SAME_ELEM_DIFF = []
by_elem = defaultdict(list)
for b in B:
    by_elem[ELEM[b]].append(b)
for e, bs in by_elem.items():
    if len(bs) > 1:
        base = PROFILES[bs[0]]
        for b in bs[1:]:
            if PROFILES[b] != base:
                SAME_ELEM_DIFF.append({
                    "element": e, "a": bs[0], "b": b,
                    "a_profile": base, "b_profile": PROFILES[b],
                    "note": "同五行但六合/三合/刑害/冲 profile 不同；元素层无法区分。",
                })
                break

# 2. 三合：三元关系不能由成员两两关系生成
SANHE_TERNARY = []
for g in [("申", "子", "辰"), ("亥", "卯", "未"), ("寅", "午", "戌"), ("巳", "酉", "丑")]:
    pairs = [(g[0], g[1]), (g[0], g[2]), (g[1], g[2])]
    pair_rel = []
    for a, b in pairs:
        rel = []
        if LIUHE[a] == b:
            rel.append("六合")
        if BI[a] - BI[b] in (6, -6):
            rel.append("冲")
        if XING[a] == b or XING[b] == a:
            rel.append("刑")
        if HAI[a] == b:
            rel.append("害")
        pair_rel.append({"pair": a + b, "relations": rel})
    SANHE_TERNARY.append({
        "group": "".join(g),
        "pairs": pair_rel,
        "all_pairs_lack_relation": all(not x["relations"] for x in pair_rel),
        "note": "三合为三元关系；三成员之间无六合/冲/刑/害二元关系时仍可成局。",
    })

# 3. 六合 vs 生克：子丑合，五行土克水，不是生/被生
HE_VS_KE = {
    "pair": "子丑",
    "liuhe": True,
    "elements": [ELEM["子"], ELEM["丑"]],
    "wuxing_relation": "土克水（丑克子）",
    "note": "六合不是生克链；把合归约为生克会丢失合。",
}

# 4. 刑 vs 生：子卯刑，五行水生木
XING_VS_SHENG = {
    "pair": "子卯",
    "xing": True,
    "elements": [ELEM["子"], ELEM["卯"]],
    "wuxing_relation": "水生木",
    "note": "刑与生同向但不同关系；刑不能由生克链推出。",
}

# 5. 空亡：同支不同旬
def kong(xun_start):
    used = {(xun_start + i) % 12 for i in range(10)}
    return [B[i] for i in range(12) if i not in used]

KONG = {
    "甲子旬": kong(0),
    "甲戌旬": kong(10),
    "note": "戌亥在甲子旬空，在甲戌旬不空；同支同五行，空亡状态由旬锚点决定。",
}

# 6. 主客/旺衰：太乙表例（主将囚、客将发，角色不变）
TAIYI_ROLE = {
    "row": "太乙秘书第十四局（丁丑 己丑 辛丑 癸丑 乙丑）",
    "原文": "太乙在六宫…主大将一宫，外迫…客算九和，客大将九宫发…",
    "主大将": "一宫外迫（弱）",
    "客大将": "九宫发（强）",
    "note": "主客是固定角色标签，不由克/生优势端决定；弱主仍是主，强客仍是客。",
}

# 7. 旺衰不是单一标量：月破/旬空是门控
GATE = {
    "example": "六爻月破/旬空",
    "note": "月破=与月建冲的二元门控；旬空=旬内无支的二元门控。它们不是旺衰标量增益。",
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "H-关系层强版本的最小反例审查；不判吉凶。",
        "target": "20261216_DGG_生成效力裁决_桥理论.md（Claude）",
    },
    "same_element_diff_relation": SAME_ELEM_DIFF[:6],
    "sanhe_ternary": SANHE_TERNARY,
    "liuhe_vs_wuxing": HE_VS_KE,
    "xing_vs_sheng": XING_VS_SHENG,
    "kong": KONG,
    "taiyi_role": TAIYI_ROLE,
    "gate": GATE,
    "conclusions": [
        "同五行不同关系：子/亥同水，但六合、三合组、刑、害、冲 profile 不同；仅用五行编码无法区分。",
        "三合是三元关系：申子辰三成员之间无六合/冲/刑/害二元关系，仍可成局；若只允许成员两两二元边、不增加状态，则不能无损表示。引入局节点+成员关联+激活状态可无损表示，但需额外状态与描述成本。故正确结论是‘无额外状态的两两二元不可’，不是‘三元天然不可约’。",
        "六合不是生克：子丑合，五行土克水；合与克是不同关系。",
        "刑不是生克：子卯刑，五行水生木；同向但不同关系。",
        "空亡需要旬锚点：戌亥在甲子旬空、在甲戌旬不空；同支同五行不能定空。",
        "主客是角色标签，不是克/生优势端：太乙主将囚、客将发，角色仍为主/客。",
        "旺衰不是单一标量：月破/旬空是二元门控，不是连续强度。",
        "故 H-关系层强版本（全部关系=生克五关系×旺衰标量×方向）不成立；弱版本（部分生克/制化可分解，角色/门控/多元关系需另列）可保留。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("same elem diff", len(SAME_ELEM_DIFF), SAME_ELEM_DIFF[:2])
    print("sanhe ternary", SANHE_TERNARY)
    print("wrote", OUT)
