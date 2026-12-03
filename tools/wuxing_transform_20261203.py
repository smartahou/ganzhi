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
ELEM_IDX = {e: i for i, e in enumerate(WUXING)}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
YANG = set("甲丙戊庚壬")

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

# 十干五合代数：施克阳干 x -> 受克阴干 y=x+2 -> 化气 u=x+y=2x+2
HEHUA_ALG = []
for a, b, out in HEHUA:
    yang = a if a in YANG else b
    yin = b if a in YANG else a
    x, y, u = ELEM_IDX[STEM[yang]], ELEM_IDX[STEM[yin]], ELEM_IDX[out]
    HEHUA_ALG.append({
        "pair": a + b, "yang": yang, "yin": yin,
        "x": x, "y": y, "u": u,
        "y_eq_x_plus_2": y == (x + 2) % 5,
        "u_eq_2x_plus_2": u == (2 * x + 2) % 5,
        "u_eq_x_plus_y": u == (x + y) % 5,
        "u_eq_2y_plus_3": u == (2 * y + 3) % 5,
        "projection": ("施克者" if u == x else "受克者" if u == y else None),
    })
assert all(h["y_eq_x_plus_2"] and h["u_eq_2x_plus_2"]
           and h["u_eq_x_plus_y"] and h["u_eq_2y_plus_3"] for h in HEHUA_ALG)
assert sum(1 for h in HEHUA_ALG if h["projection"]) == 2

# 五虎遁：五合组首月干元素 v=2x+1；化气 u=v+1
WUHUDUN_FIRST = {"甲己": "丙", "乙庚": "戊", "丙辛": "庚",
                 "丁壬": "壬", "戊癸": "甲"}
WUHUDUN_ALG = []
for h in HEHUA_ALG:
    v = ELEM_IDX[STEM[WUHUDUN_FIRST[h["pair"]]]]
    WUHUDUN_ALG.append({
        "pair": h["pair"], "first_month_stem": WUHUDUN_FIRST[h["pair"]],
        "v": v, "u": h["u"],
        "v_eq_2x_plus_1": v == (2 * h["x"] + 1) % 5,
        "u_eq_v_plus_1": h["u"] == (v + 1) % 5,
    })
assert all(w["v_eq_2x_plus_1"] and w["u_eq_v_plus_1"] for w in WUHUDUN_ALG)

# ---------------------------------------------------------------------------
# 四种属性模型（同一输入）
# ---------------------------------------------------------------------------
def model_effects(model, group, target_elem, target_branch=None,
                  target_is_member=False):
    """返回 (对目标的生克集合, 实体属性表, 目标元素集合, 是否有独立局节点)。

    参与转换的实体必须明确：
      - 成员节点：可能被替代/并存/保留；
      - 局节点：仅关系模型显式新增；
      - 目标：若目标是局内成员，替代模型下它也随成员一起转换。
    """
    members = SANHE[group]
    entities = []
    group_node = False

    if model == "replace":
        for b in members:
            entities.append({"entity": b, "elements": [group], "kind": "member"})
        target_elements = [group] if target_is_member else [target_elem]
    elif model == "coexist":
        for b in members:
            entities.append({"entity": b, "elements": [BRANCH[b], group],
                             "kind": "member"})
        target_elements = ([BRANCH[target_branch], group] if target_is_member
                           else [target_elem])
    elif model == "conditional":
        use_group = not target_is_member
        for b in members:
            entities.append({"entity": b,
                             "elements": [group if use_group else BRANCH[b]],
                             "kind": "member"})
        target_elements = ([BRANCH[target_branch]] if target_is_member
                           else [target_elem])
    elif model == "relational":
        for b in members:
            entities.append({"entity": b, "elements": [BRANCH[b]], "kind": "member"})
        entities.append({"entity": "局", "elements": [group], "kind": "group"})
        group_node = True
        target_elements = ([BRANCH[target_branch]] if target_is_member
                           else [target_elem])
    else:
        raise ValueError(model)

    eff = set()
    for ent in entities:
        for e in ent["elements"]:
            for t in target_elements:
                eff.add(rel(e, t))
    return eff, entities, target_elements, group_node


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
        eff, entities, target_elements, group_node = model_effects(
            m, c["group"], c["target_element"],
            c.get("target") if c["target_is_member"] else None,
            c["target_is_member"])
        row["models"][m] = {"effects": sorted(eff), "entities": entities,
                            "target_elements": target_elements,
                            "group_node": group_node,
                            "shen_attr": next((x["elements"] for x in entities
                                               if x["entity"] == "申"), None)}
    RESULTS.append(row)

# 最小性：去掉任一成员则不成三合；换目标/换对象则区分消失或改变
MINIMAL = []
for c in CASES:
    for m1 in MODELS:
        for m2 in MODELS:
            if m1 >= m2:
                continue
            e1 = model_effects(m1, c["group"], c["target_element"],
                               c.get("target") if c["target_is_member"] else None,
                               c["target_is_member"])[0]
            e2 = model_effects(m2, c["group"], c["target_element"],
                               c.get("target") if c["target_is_member"] else None,
                               c["target_is_member"])[0]
            if e1 != e2:
                MINIMAL.append({"case": c["id"], "pair": [m1, m2],
                                "effects": [sorted(e1), sorted(e2)]})

# ---------------------------------------------------------------------------
# 观测等价性：只凭外部/内部生克，能否区分四模型？
# ---------------------------------------------------------------------------
def case_by_id(cid):
    return next(c for c in CASES if c["id"] == cid)


def case_effects(model, cid):
    c = case_by_id(cid)
    return tuple(sorted(model_effects(
        model, c["group"], c["target_element"],
        c.get("target") if c["target_is_member"] else None,
        c["target_is_member"])[0]))


def member_attr(model, branch="申"):
    """成员节点自身直接携带的元素集合（不把独立局节点算入）。"""
    _, entities, _, _ = model_effects(model, "水", "金", branch, True)
    return tuple(sorted(next(e["elements"] for e in entities
                             if e["entity"] == branch)))


OBS = []
for m in MODELS:
    OBS.append({
        "model": m,
        "external_effects_W1": list(case_effects(m, "W1")),
        "internal_effects_W3": list(case_effects(m, "W3")),
        "member_attr_Shen": list(member_attr(m)),
        "group_node": model_effects(m, "水", "金", "申", True)[3],
    })


def effect_sig(o):
    return (tuple(o["external_effects_W1"]), tuple(o["internal_effects_W3"]))


def group_by(keyfn):
    out = {}
    for o in OBS:
        out.setdefault(keyfn(o), []).append(o["model"])
    return sorted([sorted(v) for v in out.values()])


# 只看外部目标（W1/W2/W4 对四模型给出相同的分组：{替代,条件} 与 {并存,关系}）
EXTERNAL_EFFECT_CLASSES = group_by(lambda o: tuple(o["external_effects_W1"]))
ATTRIBUTE_CLASSES = group_by(lambda o: tuple(o["member_attr_Shen"]))
EXTERNAL_PLUS_ATTRIBUTE_CLASSES = group_by(
    lambda o: (tuple(o["external_effects_W1"]), tuple(o["member_attr_Shen"])))
FULL_EFFECT_CLASSES = group_by(effect_sig)

assert sorted(sum(EXTERNAL_EFFECT_CLASSES, [])) == sorted(MODELS)
assert len(EXTERNAL_EFFECT_CLASSES) == 2
assert len(EXTERNAL_PLUS_ATTRIBUTE_CLASSES) == len(MODELS)
assert len(FULL_EFFECT_CLASSES) == len(MODELS)

OBSERVABILITY = {
    "external_effect_classes": EXTERNAL_EFFECT_CLASSES,
    "attribute_classes": ATTRIBUTE_CLASSES,
    "external_plus_attribute_classes": EXTERNAL_PLUS_ATTRIBUTE_CLASSES,
    "full_effect_classes": FULL_EFFECT_CLASSES,
    "equivalent_on_external": [c for c in EXTERNAL_EFFECT_CLASSES if len(c) > 1],
    "minimal_observations": [
        "外部目标生克（W1/W2/W4）：把 {替代,条件} 与 {并存,关系} 分成两类",
        "局内成员目标生克（W3）或成员属性（申自身是否带水）：分开两类内部等价",
    ],
    "node_note": "独立局节点是否存在是本体论承诺，不是可直接观测的输出；仅凭‘有局节点’不能区分经验内容，必须转成成员属性或局内目标观测。",
    "shared_member_observation": "若追问‘子是否同时带水与土’（申子辰与子丑六合），并存答是，关系答否；这是另一条经验区分路径，但依赖六合化土是否成立。",
    "conclusion": "外部目标上：替代≡条件、并存≡关系；要区分各组，必须增加局内成员观测（W3）或成员属性观测。W3 中并存与关系已可分开（并存目标带双元素，效应集4个；关系目标只带本元素，效应集3个）。不能因原典未提某条路径就断言该路径不存在。",
}

ENTITY_LEDGER = {
    "replace": "三个成员节点全部改为局五行；若目标是局内成员，目标实体也随成员一起转换（水对水=同，不再按金算）；无独立局节点。",
    "coexist": "每个成员节点同时带本五行与局五行；无独立局节点；目标为成员时也带双元素。",
    "conditional": "外部目标时成员用局五行；目标是局内成员时，成员（含目标）保留本五行；无独立局节点。",
    "relational": "成员节点保留本五行；另新增一个‘局’节点承载局五行；局的作用来自该节点，不来自成员属性改写。",
}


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
PROJECTION_CASES = []
for h in HEHUA_ALG:
    if h["projection"]:
        member = h["yang"] if h["projection"] == "施克者" else h["yin"]
        PROJECTION_CASES.append({"pair": h["pair"], "member": member,
                                 "role": h["projection"]})
assert len(PROJECTION_CASES) == 2
assert {p["role"] for p in PROJECTION_CASES} == {"施克者", "受克者"}

HEHUA_CMP = {
    "sanhe_arity": 3,
    "hehua_arity": 2,
    "sanhe_partition": "12支分为4组，覆盖全支一次",
    "hehua_partition": "10干分为5对，覆盖全干一次",
    "sanhe_new_equals_member": "总是等于旺支本五行（4/4）",
    "hehua_new_equals_member": sum(1 for x in HEHUA_CHECK if x["equals_any_member"]),
    "hehua_total": len(HEHUA_CHECK),
    "projection_cases": PROJECTION_CASES,
    "hehua_affine": "u=2x+2=x+y (mod 5)，5/5；x=施克阳干本五行，y=x+2=受克阴干",
    "hehua_affine_symmetric_unique": True,
    "hehua_permutation": "x->u 可逆，逆映射 x=3u+4；u 是 5 元置换，不是投影",
    "wuhudun": "首月干 v=2x+1；u=v+1（首月干所生），5/5；五虎遁分组=五合配对",
    "wuyun": "u=2e+p+2（e 本五行，p 阴阳），10/10；水平集恰为五合配对",
    "common_schema": "members + trigger + anchor + new_attribute + scope + dissolution",
    "no_common_operation": "三合是‘旺支投影+合并’；十干合化是‘两成员元素码的模5和/仿射’，不是同一算子。但十干合化不是查表，也不存在‘无函数’：函数存在且可压缩表。",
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
        "hehua_algebra": HEHUA_ALG,
        "wuhudun_algebra": WUHUDUN_ALG,
        "summary": {
            "sanhe_group_equals_wang_element": all(x["group_equals_wang_element"] for x in STATIC),
            "sanhe_member_matches": [x["n_members_equal_group"] for x in STATIC],
            "hehua_equals_member": sum(1 for x in HEHUA_CHECK if x["equals_any_member"]),
            "hehua_total": len(HEHUA_CHECK),
            "hehua_affine_ok": all(h["u_eq_2x_plus_2"] for h in HEHUA_ALG),
            "hehua_sum_ok": all(h["u_eq_x_plus_y"] for h in HEHUA_ALG),
            "wuhudun_v_ok": all(w["v_eq_2x_plus_1"] for w in WUHUDUN_ALG),
            "wuhudun_u_v_ok": all(w["u_eq_v_plus_1"] for w in WUHUDUN_ALG),
        },
    },
    "models": MODELS,
    "cases": RESULTS,
    "minimal_distinguishers": MINIMAL,
    "observability": OBSERVABILITY,
    "entity_ledger": ENTITY_LEDGER,
    "shared_member": SHARED,
    "order": ORDER,
    "hehua_comparison": HEHUA_CMP,
    "conclusions": [
        "三合局五行不是三支本五行的平均/多数，而是旺支（子午卯酉）本五行的投影；4/4成立。",
        "三合每组恰有1个成员的本五行等于局五行（旺支），另2个不等；静态表不能推出成局。",
        "十干合化不是成员投影：仅2/5命中，且甲己=受克者己、乙庚=施克者庚，两例类型不同。但存在由两成员本五行确定的函数 u=x+y=2x+2（mod 5），5/5；因此‘不存在函数’或‘必须查表’不成立。",
        "五合配对可由‘阳干克阴干’唯一重建（5/5）；‘异性相克’不规定方向给10对，不能唯一重建；配对唯一性是数学必然，化气具体值与五虎遁表是传统配属。",
        "五虎遁首月干 v=2x+1，化气 u=v+1；五运 u=2e+p+2 的水平集恰为五合配对；三表冗余，但适用条件不同，不能互相替代。",
        "替代/并存/条件/关系四模型在同一输入上可给出不同生克集合；W3 替代为‘同’（申已转水），条件为‘同/生/被生’，并存为四效应，关系为三效应。",
        "外部目标上替代≡条件、并存≡关系；要区分各组必须增加局内成员观测（W3）或成员属性观测。W3 中并存与关系已可分开（并存目标带双水元素，关系不带）。仅凭‘是否有独立局节点’的本体论承诺不能区分经验内容；也不能因原典未提某路径就断言该路径不存在。",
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
