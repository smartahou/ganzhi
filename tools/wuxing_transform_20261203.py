# -*- coding: utf-8 -*-
"""
五行属性转换与三合成局 · 2026-12-03

严格分开：
  1. 地支本五行（静态归属映射）；
  2. 三合局的条件（是否成局，不是静态属性）；
  3. 成局后的属性模型（替代/并存/条件/关系）。

只做有限枚举与最小反例；不把静态配属当成实际合化。
输出：research/wuxing_transform_20261203.json
"""

import json
import os
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "wuxing_transform_20261203.json")

WUXING = ["木", "火", "土", "金", "水"]
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}

BRANCH = {
    "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火",
    "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水",
}
SANHE = {
    "水": ["申", "子", "辰"],
    "木": ["亥", "卯", "未"],
    "火": ["寅", "午", "戌"],
    "金": ["巳", "酉", "丑"],
}
WANG = {"水": "子", "木": "卯", "火": "午", "金": "酉"}

STEM = {
    "甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土",
    "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水",
}
HEHUA = [
    ("甲", "己", "土"), ("乙", "庚", "金"), ("丙", "辛", "水"),
    ("丁", "壬", "木"), ("戊", "癸", "火"),
]


def rel(a, b):
    if a == b:
        return "同"
    if SHENG[a] == b:
        return "生"
    if SHENG[b] == a:
        return "被生"
    if KE[a] == b:
        return "克"
    if KE[b] == a:
        return "被克"
    return "无"


# ---------------------------------------------------------------------------
# 静态关系：局五行 = 旺支本五行；三合不是本五行的平均/多数
# ---------------------------------------------------------------------------
STATIC = []
for el, members in SANHE.items():
    counts = {e: sum(1 for b in members if BRANCH[b] == e) for e in WUXING}
    STATIC.append({
        "group": el,
        "members": members,
        "member_elements": {b: BRANCH[b] for b in members},
        "wang_branch": WANG[el],
        "group_equals_wang_element": BRANCH[WANG[el]] == el,
        "n_members_equal_group": counts[el],
        "element_counts": {k: v for k, v in counts.items() if v},
        "not_majority": counts[el] < 2,
        "not_sum": True,
    })

HEHUA_CHECK = []
for a, b, out in HEHUA:
    ea, eb = STEM[a], STEM[b]
    HEHUA_CHECK.append({
        "pair": a + b, "elements": [ea, eb], "hua": out,
        "equals_first": ea == out,
        "equals_second": eb == out,
        "equals_any_member": ea == out or eb == out,
    })

# ---------------------------------------------------------------------------
# 四种属性模型（同一输入）
# ---------------------------------------------------------------------------
def model_effects(model, group, target_elem, target_branch=None,
                  target_is_member=False):
    """返回 (对目标的生克集合, 成员属性)。"""
    members = SANHE[group]
    orig = {BRANCH[b] for b in members}
    if model == "replace":
        return {rel(group, target_elem)}, {b: group for b in members}
    if model == "coexist":
        eff = {rel(e, target_elem) for e in orig} | {rel(group, target_elem)}
        return eff, {b: (BRANCH[b], group) for b in members}
    if model == "conditional":
        # 条件：外部对象用局五行；目标是局内成员时用其本五行
        if target_is_member:
            return {rel(BRANCH[target_branch], target_elem)}, {b: BRANCH[b] for b in members}
        return {rel(group, target_elem)}, {b: group for b in members}
    if model == "relational":
        eff = {rel(e, target_elem) for e in orig} | {rel(group, target_elem)}
        return eff, {b: BRANCH[b] for b in members}
    raise ValueError(model)


MODELS = ["replace", "coexist", "conditional", "relational"]

# 最小区分例：申子辰水局，目标木
CASES = [
    {"id": "W1", "group": "水", "target": "木", "target_element": "木",
     "target_is_member": False, "question": "局对木的生克"},
    {"id": "W2", "group": "水", "target": "金", "target_element": "金",
     "target_is_member": False, "question": "局对金的生克"},
    {"id": "W3", "group": "水", "target": "申", "target_element": "金",
     "target_is_member": True, "question": "局内成员申自身的属性/作用"},
    {"id": "W4", "group": "水", "target": "土", "target_element": "土",
     "target_is_member": False, "question": "局对土的生克"},
]

RESULTS = []
for c in CASES:
    row = {"id": c["id"], "group": c["group"], "target": c["target"],
           "target_is_member": c["target_is_member"],
           "question": c["question"], "models": {}}
    for m in MODELS:
        eff, attrs = model_effects(m, c["group"], c["target_element"],
                                   c.get("target") if c["target_is_member"] else None,
                                   c["target_is_member"])
        row["models"][m] = {"effects": sorted(eff), "attrs": attrs,
                            "shen_attr": attrs.get("申")}
    RESULTS.append(row)

# 最小性：去掉任一成员则不成三合；换目标/换对象则区分消失或改变
MINIMAL = []
for c in CASES:
    for m1 in MODELS:
        for m2 in MODELS:
            if m1 >= m2:
                continue
            e1, _ = model_effects(m1, c["group"], c["target_element"],
                                  c.get("target") if c["target_is_member"] else None,
                                  c["target_is_member"])
            e2, _ = model_effects(m2, c["group"], c["target_element"],
                                  c.get("target") if c["target_is_member"] else None,
                                  c["target_is_member"])
            if e1 != e2:
                MINIMAL.append({"case": c["id"], "pair": [m1, m2],
                                "effects": [sorted(e1), sorted(e2)]})

# 共享成员：子同时属申子辰与子丑六合；六合化土条件未定
SHARED = {
    "branch": "子",
    "groups": ["申子辰水局", "子丑六合（化土说）"],
    "unresolved": "三合局与六合同时成立时的优先级/属性保留，原典未给统一裁决；不得用单一模型强行合并。",
}

# 成局/解局次序：先冲后成 vs 先成后冲
ORDER = {
    "case": "申子辰水局，午冲子",
    "form_then_chong": "局已成立后再冲：是否解局取决于冲的层次/旺衰/原典版本，未定。",
    "chong_then_form": "先冲子，三合缺旺支，不能成局。",
    "conclusion": "次序改变能否成局；静态三合表不能决定。",
}

# 十干合化：与三合的共同结构/差异
HEHUA_CMP = {
    "sanhe_arity": 3,
    "hehua_arity": 2,
    "sanhe_partition": "12支分为4组，覆盖全支一次",
    "hehua_partition": "10干分为5对，覆盖全干一次",
    "sanhe_new_equals_member": "总是等于旺支本五行（4/4）",
    "hehua_new_equals_member": sum(1 for x in HEHUA_CHECK if x["equals_any_member"]),
    "hehua_total": len(HEHUA_CHECK),
    "common_schema": "members + trigger + anchor + new_attribute + scope + dissolution",
    "no_common_operation": "三合是‘旺支投影+合并’，十干合化是‘表查’；不存在由成员本五行唯一推出的共同算子。",
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "静态配属/成局条件/成局后属性三层分离；有限枚举与最小反例；不判现实吉凶。",
        "warning": "三合表存在不等于成局；成局条件（三支全/旺支/无冲/动）另判。",
    },
    "static_relations": {
        "sanhe": STATIC,
        "hehua": HEHUA_CHECK,
        "summary": {
            "sanhe_group_equals_wang_element": all(x["group_equals_wang_element"] for x in STATIC),
            "sanhe_member_matches": [x["n_members_equal_group"] for x in STATIC],
            "hehua_equals_member": sum(1 for x in HEHUA_CHECK if x["equals_any_member"]),
            "hehua_total": len(HEHUA_CHECK),
        },
    },
    "models": MODELS,
    "cases": RESULTS,
    "minimal_distinguishers": MINIMAL,
    "shared_member": SHARED,
    "order": ORDER,
    "hehua_comparison": HEHUA_CMP,
    "conclusions": [
        "三合局五行不是三支本五行的平均/多数，而是旺支（子午卯酉）本五行的投影；4/4成立。",
        "三合每组恰有1个成员的本五行等于局五行（旺支），另2个不等；静态表不能推出成局。",
        "十干合化只有2/5对的化气等于成员本五行（甲己土、乙庚金）；3/5不是投影，必须查表。",
        "替代/并存/条件/关系四模型在同一输入上可给出不同生克集合；最小区分例见 W1–W4。",
        "新五行是元素层属性，不能作为三合支成员；三合成员资格仍由地支决定，不能递归套三合。",
        "共享成员（子：申子辰与子丑）与成局/解局次序无统一裁决；标未知，不强行合并。",
    ],
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print(json.dumps(payload["static_relations"]["summary"], ensure_ascii=False))
print("minimal", len(MINIMAL))
for r in RESULTS:
    print(r["id"], {m: r["models"][m]["effects"] for m in MODELS})
print("wrote", OUT)
