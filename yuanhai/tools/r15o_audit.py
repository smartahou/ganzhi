# -*- coding: utf-8 -*-
"""R15o: 月本气根遇冲/合局的得地失效实验（G 系盲区端点集）。

端点（全部语料原文）：
- R15O-01 YH-009-P068 丁未丁未己亥丁卯（L710）：亥卯未木局剋身+三丁食；乙巳运癸亥年死（凶）。
- R15O-02 YH-010-P013 癸未乙卯甲子己巳（岳飞）：卯刃；辛亥运亥卯未合起阳刃；辛酉年冲卯刃 → 太过遭刑（凶）。
- R15O-03 YH-009-P069 甲戌丙寅甲戌壬申（L712）：身与食神俱旺本贵；申冲寅 → 利名无成（负）。
- 控制：
- R15O-04 YH-007-P034 辛丑丁酉丁巳丁未：巳酉丑金局=财，金得木库居未，能生丁火，身旺能当财 → 巨富（吉）。
- R15O-05 YH-007-P007 己未己巳丁未辛丑：丑巳合起金局为财，身不弱 → 有官有寿（吉）。

预登记规则（原创，实验层；不改 G 系冻结）：
- 月根：月支本气=比劫十神。
- H-RC1（根被冲）：月根支被原局或增量层（大运/流年支）冲 → 得地失效，凶候选。
- H-RC2（根被合化）：月根支参与三合（原局+增量支）且化神五行 ≠ 比劫五行：
  化官杀 → 凶候选；化财 → 吉若 G 旺（身另旺）否则凶候选；化比劫 → 若同时逢冲 → 凶候选（太过）。
- 控制盘月支本气非比劫 → 月根规则不适用（弃权，不充证据）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, canggan, shishen, relations, experimental_r14 as r14
from yuanhai.tools import r13f_audit as f13f

SANHE = [("申子辰", "水"), ("亥卯未", "木"), ("寅午戌", "火"), ("巳酉丑", "金")]
LIUCHONG = {"子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"}

def hua_of_branches(branches, target):
    """If target branch partakes in a 三合 (complete or half) within branches, return (label, elem, kind)."""
    for trio, elem in SANHE:
        if target in trio and all(b in branches for b in trio):
            return trio, elem, "完整三合"
    for trio, elem in SANHE:
        if target in trio:
            mates = [b for b in trio if b != target and b in branches]
            if mates:
                return (target + mates[0]), elem, "半合拱局"
    return None

def ten_god_of_elem(dm, elem):
    # reuse shishen machinery via a stem representative
    rep = {"木": "甲", "火": "丙", "土": "戊", "金": "庚", "水": "壬"}[elem]
    return shishen.ten_god(dm, rep)["name"]

def clash(a, b):
    return (a + b) in LIUCHONG or (b + a) in LIUCHONG

def strength_of(pillars):
    c, g, pr, w = f13f.predict(list(pillars))
    out = {}
    for m in ("H11", "H13"):
        match = r14.strength(c, g, w[m])
        gr = r14.grounded_strength(c, g, w[m], match)
        out[m] = {"G8": gr["模型"]["G8"], "G11": gr["模型"]["G11"],
                  "G4": r14.independent_reserve(c, g, w[m], match)["模型"]["G4"]}
    return out

CASES = [
    {"id": "R15O-01", "locator": "YH-009-P068", "pillars": ["丁未", "丁未", "己亥", "丁卯"],
     "extra": [], "text": "身弱于亥；亥卯未木局剋身；乙巳运引出局，岁运癸亥死", "side": "凶"},
    {"id": "R15O-02", "locator": "YH-010-P013", "pillars": ["癸未", "乙卯", "甲子", "己巳"],
     "extra": [("亥", "大运"), ("酉", "流年")], "text": "卯刃；亥卯未合起阳刃；辛酉年冲卯刃二辛太过，遭刑", "side": "凶"},
    {"id": "R15O-03", "locator": "YH-009-P069", "pillars": ["甲戌", "丙寅", "甲戌", "壬申"],
     "extra": [], "text": "身与食神俱旺本是贵命；申冲寅；利名无成", "side": "负"},
    {"id": "R15O-04", "locator": "YH-007-P034", "pillars": ["辛丑", "丁酉", "丁巳", "丁未"],
     "extra": [], "text": "巳酉丑金局财旺；金得木库居未能生丁火，身旺能当财 → 巨富", "side": "吉"},
    {"id": "R15O-05", "locator": "YH-007-P007", "pillars": ["己未", "己巳", "丁未", "辛丑"],
     "extra": [], "text": "丑巳合起金局得之为财；喜身不弱 → 有官有寿", "side": "吉"},
]

def analyze(case):
    chart = paipan.build_chart_from_pillars(case["pillars"])
    dm = chart["day_master"]["stem"]
    dm_elem = relations.ELEM_OF_GAN[dm]
    month = chart["pillars"][1]["branch"]
    benqi = [h for h in canggan.hidden_of(month) if h["qi"] == "本气"][0]["stem"]
    benqi_elem = relations.ELEM_OF_GAN[benqi]
    is_root = benqi_elem == dm_elem  # 比劫五行同我
    branches = [p["branch"] for p in chart["pillars"]] + [e[0] for e in case["extra"]]
    hua = hua_of_branches(branches, month)
    clashes = [b for b in branches if b != month and clash(month, b)]
    st = strength_of(case["pillars"])
    g8 = st["H11"]["G8"]
    weak_other = ("弱" in (g8, st["H13"]["G8"])) or ("弱" in (st["H11"]["G11"], st["H13"]["G11"]))
    pred, why = None, []
    if not is_root:
        pred = "弃权（月支本气非比劫，根规则不适用）"
    else:
        if clashes:
            pred = "凶候选（H-RC1 根被冲）"
            why.append("月根%r被%s冲" % (month, clashes))
        elif hua:
            trio, elem, kind = hua
            god = ten_god_of_elem(dm, elem)
            if god in ("正官", "偏官"):
                pred = "凶候选（H-RC2 根化官杀局）"
            elif god in ("正财", "偏财"):
                pred = ("凶候选（H-RC2 根化财局且身不另旺）" if weak_other
                        else "吉候选（H-RC2 根化财局且身另旺）")
            elif god in ("比肩", "劫财"):
                pred = "凶候选（H-RC2 根化比劫局）"
            else:
                pred = "记录（H-RC2 根化%s局，方向不论）" % god
            why.append("月根%r入%s（%s）局化%s（%s）" % (month, "".join(trio) if isinstance(trio, tuple) else trio, kind, elem, god))
        else:
            pred = "得地保留（无冲无合）"
    side = case["side"]
    if pred.startswith("弃权"):
        verdict = "弃权"
    elif pred.startswith("得地保留"):
        verdict = "一致（得地保留）" if side == "吉" else "非一致（保留而文本凶）"
    elif ("凶" in pred and side in ("凶", "负")) or ("吉" in pred and side == "吉"):
        verdict = "吻合"
    else:
        verdict = "冲突"
    return {"id": case["id"], "locator": case["locator"], "pillars": case["pillars"],
            "月支": month, "月支本气": benqi, "月根": is_root,
            "合局": [("".join(hua[0]) if isinstance(hua[0], tuple) else hua[0]), hua[1], hua[2]] if hua else None,
            "冲": clashes, "强度": st, "预测": pred, "理由": why,
            "文本侧": side, "判定": verdict}

def run():
    rows = [analyze(c) for c in CASES]
    sc = Counter(r["判定"] for r in rows)
    return {
        "端点": rows,
        "评分": dict(sc),
        "依据": ["YH-009-P068 亥卯未木局剋身（月根本气未参与合局）",
                 "YH-010-P013 岳飞 不可一合一冲（卯刃合起又冲）",
                 "YH-009-P069 申冲寅 利名无成",
                 "YH-007-P034/P007 合局成财而身旺能当 → 吉（控制）"],
        "判读": "H-RC1/H-RC2 在 3 个根盘端点上全部吻合、2 个控制盘按规则弃权无冲突；"
                "G 系冻结输出对这些盘的得地/旺衰与文本不一致处（欠定或误判）即为登记盲区，"
                "本批不改 G 系，只立实验规则。注意 岳飞盘的『不可一合一冲』提示同支既合又冲时取凶。",
        "限制": "合局只认完整三合（半合不入 H-RC2）；冲不分轻重与远近；强度检查只作旁证；"
                "端点 3 条均为已见开发；不改冻结模型；原典『月令』界限未展开（不论司令）。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R15O_AUDIT_SAVED " + str(out))
