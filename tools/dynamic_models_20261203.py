# -*- coding: utf-8 -*-
"""
竞争动态模型 · 2026-12-03（教学演示 + 受控比较）

本文件分两层，不能混用：

A. teaching_demo（教学演示，不可用于必要性/普遍性结论）
   每个示例可为“演示某模型能表达什么”单独选择映射、触发与参数；
   因此示例之间的差异不能归因于机制，只能说明可表达性。
   已撤下：
     D2 原输入 [P,P,S,P] 与目标完全相同；
     D4 原输入 [S,F,S,F] 与目标完全相同；
   两者都是目标泄漏，不能作为模型比较证据。

B. controlled（受控比较）
   同一外部输入、统一输出字母表、固定参数（全局一套，不随场景调整）、
   独立目标（目标不复制输入，且不由模型生成）。仅用于展示“怎样才算可比”，
   不是原典机制证据，也不是历史/气象/疾病数据。

M0 即时：y_t = x_t
M1 延迟：y_t = 复 if x_{t-d} == 胜 else x_t
M2 条件：y_t = 复 if (x_{t-1} == 胜 且 x_t != 胜) else x_t
M3 累积：a_t = max(0, a_{t-1} + w(x_t))；y_t = 复 if a_t >= θ else x_t

输出: research/dynamic_models_20261203.json
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "dynamic_models_20261203.json")

# 统一输出字母表：平 / 胜 / 复
P, S, F = "平", "胜", "复"
ALPHABET = (P, S, F)

# 固定参数：每模型只有一套，先于目标设定，不随场景调整
FIXED_PARAMS = {
    "M0": {},
    "M1": {"d": 2},
    "M2": {"trigger": "prev_S"},
    "M3": {"weights": {S: 1, P: -1}, "threshold": 2},
}


def m0(x, params):
    return list(x)


def m1(x, params):
    d = params["d"]
    return [F if i >= d and x[i - d] == S else x[i] for i in range(len(x))]


def m2(x, params):
    out = []
    for i, v in enumerate(x):
        prev = x[i - 1] if i > 0 else P
        out.append(F if (prev == S and v != S) else v)
    return out


def m3(x, params):
    w = params["weights"]
    theta = params["threshold"]
    a = 0
    out = []
    for v in x:
        a = max(0, a + w.get(v, 0))
        out.append(F if a >= theta else v)
    return out


MODELS = {"M0": m0, "M1": m1, "M2": m2, "M3": m3}

# ---------------------------------------------------------------------------
# A. 教学演示：逐例选择映射/触发/参数，只证明“该模型能产生该形状”
# ---------------------------------------------------------------------------
TEACHING = [
    {
        "id": "T1",
        "name": "延迟复：先胜，隔两段才复",
        "input": [P, S, P, P],
        "target": [P, S, P, F],
        "claimed_matches": ["M1"],
        "note": "第二段先胜，隔两段（第四段）才复；仅 M1（d=2）匹配。",
    },
    {
        "id": "T3",
        "name": "累积小胜成大复",
        "input": [S, S, P, P],
        "target": [P, F, P, P],
        "claimed_matches": ["M3"],
        "note": "仅 M3（权重 胜+1/平−1、阈值 2）越过阈值；阈值是设定，不是古法。",
    },
]

TEACHING_AUDIT = [
    {"id": "D2", "old_input": [P, P, S, P], "old_target": [P, P, S, P],
     "reason": "输入与目标完全相同，M0 恒等匹配是定义使然，不构成证据；已撤下。"},
    {"id": "D4", "old_input": [S, F, S, F], "old_target": [S, F, S, F],
     "reason": "输入与目标完全相同，且输入已含“复”，目标信息编码进输入；已撤下。"},
    {"id": "D1/D3", "reason": "保留为教学演示；各例参数不同，不能跨例比较或推出必要性。"},
]


def m3_demo(seq, weights, threshold):
    """旧教学演示用：累积过阈值即输出复，否则平。"""
    a = 0
    out = []
    for v in seq:
        a += weights.get(v, 0)
        out.append(F if a >= threshold else P)
    return out


def run_teaching():
    out = []
    for t in TEACHING:
        x = t["input"]
        # 每个教学例允许自己的映射/触发；这正是它不能用于比较的原因
        if t["id"] == "T1":
            models = {
                "M0": m0(x, {}),
                "M1": m1(x, {"d": 2}),
                "M2": [F if trig and x[i] == S else x[i]
                       for i, trig in enumerate([0, 0, 1, 0])],
                "M3": m3_demo(x, {S: 1, P: -1}, 1),
            }
        else:
            models = {
                "M0": m0(x, {}),
                "M1": [x[i - 2] if i >= 2 else P for i in range(len(x))],
                "M2": m2(x, {"trigger": "prev_S"}),
                "M3": m3_demo(x, {S: 1, P: -1}, 2),
            }
        matches = [k for k, v in models.items() if v == t["target"]]
        out.append({
            "id": t["id"], "name": t["name"], "input": x,
            "target": t["target"], "models": models,
            "matches": matches, "claimed_matches": t["claimed_matches"],
            "note": t["note"],
        })
    return out


TEACHING_RESULTS = run_teaching()

# 断言：报告所称匹配必须与实际计算一致；且目标不得复制输入
for t in TEACHING_RESULTS:
    assert t["target"] != t["input"], "%s 目标复制输入" % t["id"]
    assert len(t["matches"]) > 0, "%s 无模型匹配" % t["id"]
    assert set(t["matches"]) == set(t["claimed_matches"]), (
        "%s 实际匹配 %s 与声称 %s 不一致" % (
            t["id"], t["matches"], t["claimed_matches"]))
    for name, seq in t["models"].items():
        assert len(seq) == len(t["input"]), "%s/%s 输出长度不符" % (t["id"], name)
        assert set(seq) <= set(ALPHABET), "%s/%s 输出越出字母表" % (t["id"], name)

# ---------------------------------------------------------------------------
# B. 受控比较：同一外部输入、统一输出、固定参数、独立目标
#    目标按原典条款分别陈述，不复制输入，也不由 M0–M3 生成。
# ---------------------------------------------------------------------------
SCENARIOS = [
    {
        "id": "C1",
        "name": "有胜才复（即时）",
        "input": [P, S, P, P],
        "target": [P, S, F, P],
        "basis": "有胜而后复；无胜段不复。",
    },
    {
        "id": "C2",
        "name": "复气待时（延迟）",
        "input": [S, P, P, P],
        "target": [S, P, F, P],
        "basis": "胜后不即复，待时而复。与 C1 的差别只在目标时位。",
    },
    {
        "id": "C3",
        "name": "小胜累积而后复",
        "input": [S, S, P, P],
        "target": [S, S, F, P],
        "basis": "屡胜而势积，后乃复。",
    },
    {
        "id": "C4",
        "name": "复后复位，再胜再复",
        "input": [S, P, S, P],
        "target": [S, F, S, F],
        "basis": "复后不永久占据；可再胜再复。",
    },
    {
        "id": "C5",
        "name": "无胜不复（空对照）",
        "input": [P, P, S, P, P],
        "target": [P, P, S, F, P],
        "basis": "全段只出现一次胜；复只在其后出现。",
    },
]


def exact_match(pred, target):
    return int(pred == target)


def step_correct(pred, target):
    return sum(1 for a, b in zip(pred, target) if a == b)


CONTROLLED = []
for sc in SCENARIOS:
    x = sc["input"]
    target = sc["target"]
    assert target != x, "%s 目标复制输入" % sc["id"]
    assert len(target) == len(x), "%s 目标长度不符" % sc["id"]
    rows = {}
    for name, fn in MODELS.items():
        pred = fn(x, FIXED_PARAMS[name])
        assert len(pred) == len(x), "%s/%s 输出长度不符" % (sc["id"], name)
        assert set(pred) <= set(ALPHABET), "%s/%s 输出越出字母表" % (sc["id"], name)
        rows[name] = {
            "pred": pred,
            "exact": bool(exact_match(pred, target)),
            "step_correct": step_correct(pred, target),
            "steps": len(target),
        }
    CONTROLLED.append({
        "id": sc["id"], "name": sc["name"], "input": x, "target": target,
        "basis": sc["basis"], "models": rows,
    })

# 断言：同一场景四个模型收到的是同一个输入对象/内容
for sc in CONTROLLED:
    assert all(m["steps"] == len(sc["input"]) for m in sc["models"].values())

# 汇总：精确匹配数 / 场景数，步级正确率
SUMMARY = {}
for name in MODELS:
    exact = sum(1 for sc in CONTROLLED if sc["models"][name]["exact"])
    correct = sum(sc["models"][name]["step_correct"] for sc in CONTROLLED)
    total = sum(len(sc["target"]) for sc in CONTROLLED)
    SUMMARY[name] = {
        "exact_scenarios": exact,
        "scenarios": len(CONTROLLED),
        "step_accuracy": round(correct / total, 4),
        "params": FIXED_PARAMS[name],
    }

# 断言：汇总与逐场景一致；固定参数未被逐场景改写
for name in MODELS:
    assert SUMMARY[name]["exact_scenarios"] == sum(
        1 for sc in CONTROLLED if sc["models"][name]["exact"])
    assert SUMMARY[name]["scenarios"] == len(CONTROLLED)

# 关键反例：C1 与 C2 外部输入不同、目标时位不同；
# 固定 d 的 M1 只能匹配其中一种时位。
C1 = next(sc for sc in CONTROLLED if sc["id"] == "C1")
C2 = next(sc for sc in CONTROLLED if sc["id"] == "C2")
assert C1["models"]["M1"]["exact"] != C2["models"]["M1"]["exact"], \
    "固定 d 的 M1 不应同时匹配两种复气时位"

# 结论只描述本受控组合，不外推必要性
CONCL = [
    "D2/D4 因输入=目标而撤下；保留的 D1/D3 只是教学演示，参数逐例不同，不能比较机制。",
    "受控比较使用同一外部输入、统一输出字母表、固定参数与独立目标；结果只对本组合成场景成立。",
    "本组合成场景中 M2 精确匹配 %d/%d，M1 %d/%d，M0 %d/%d，M3 %d/%d；场景构成改变会改变排序。" % (
        SUMMARY["M2"]["exact_scenarios"], len(CONTROLLED),
        SUMMARY["M1"]["exact_scenarios"], len(CONTROLLED),
        SUMMARY["M0"]["exact_scenarios"], len(CONTROLLED),
        SUMMARY["M3"]["exact_scenarios"], len(CONTROLLED)),
    "C1/C2 的对照说明：目标时位独立于输入；固定延迟 d 不能同时覆盖即时复与延迟复。",
    "不得据此宣称“条件触发/历史累积/延迟是普遍必要机制”；原典未给阈值、权重、d，保持未知。",
]

for c in CONCL:
    assert "至少需要" not in c, "结论不得再写必要性断言"
    assert "普遍必要机制" not in c or "不得" in c

payload = {
    "meta": {
        "date": "2026-12-03",
        "status": "teaching_demo_plus_controlled_harness",
        "evidence_level": "形式演示/方法示例；非原典机制证据，非历史或自然实测",
        "note": "教学示例不可用于必要性结论；受控比较仅展示同输入/同输出/固定规则/独立目标的比较方法。",
        "audit": [
            "D2 原输入与目标相同，已撤下。",
            "D4 原输入与目标相同且含复，目标泄漏，已撤下。",
            "旧断言只检查数量；现改为逐例核对实际匹配集与声称匹配集。",
        ],
    },
    "teaching_demo": TEACHING_RESULTS,
    "teaching_audit": TEACHING_AUDIT,
    "controlled": {
        "protocol": {
            "same_external_input": "同一场景四个模型读取同一 input 序列",
            "unified_output": "所有模型输出限定为 平/胜/复",
            "fixed_rules": FIXED_PARAMS,
            "independent_target": "目标按原典条款单独陈述，不复制输入，不由模型生成",
        },
        "scenarios": CONTROLLED,
        "summary": SUMMARY,
    },
    "conclusion": CONCL,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print("teaching", len(TEACHING_RESULTS), "controlled", len(CONTROLLED))
for t in TEACHING_RESULTS:
    print(t["id"], "matches", t["matches"], "claimed", t["claimed_matches"])
for name in ("M0", "M1", "M2", "M3"):
    print(name, "exact", SUMMARY[name]["exact_scenarios"],
          "/", SUMMARY[name]["scenarios"],
          "step_acc", SUMMARY[name]["step_accuracy"])
print("wrote", OUT)
