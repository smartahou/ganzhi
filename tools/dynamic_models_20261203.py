# -*- coding: utf-8 -*-
"""
竞争动态模型 · 2026-12-03

四个候选数学模型（仅形式比较，不拟合历史参数）：
  M0 即时：y_t = f(x_t)
  M1 延迟：y_t = f(x_{t-d})
  M2 条件：y_t = f(x_t) if trigger_t else y_{t-1}
  M3 历史：y_t = g(a_t), a_t = a_{t-1} + w(x_t)

对应原典问题：胜复、承制、郁发、失期。
不把示例参数当作古人真实规则；不赋吉凶。
输出: research/dynamic_models_20261203.json
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "dynamic_models_20261203.json")

# 形式状态：平 / 胜 / 复 / 郁 / 发
P, S, F, Y, B = "平", "胜", "复", "郁", "发"

# 形式模型（示例参数固定，仅说明可表达性）
def m0(seq, **_):
    return list(seq)


def m1(seq, d=2, mapfn=None, **_):
    out = []
    for i in range(len(seq)):
        v = seq[i - d] if i >= d else P
        out.append(mapfn(v) if mapfn else v)
    return out


def m2(seq, trigger, mapfn=None, **_):
    out = []
    last = P
    for x, t in zip(seq, trigger):
        v = mapfn(x) if mapfn else x
        last = v if t else last
        out.append(last)
    return out


def m3(seq, weights=None, threshold=2, **_):
    if weights is None:
        weights = {S: 1, F: -2, Y: 1, B: 2, P: 0}
    a = 0
    out = []
    for x in seq:
        a += weights.get(x, 0)
        out.append(F if a >= threshold else P)
    return out


# 目标模式（示例序列，不是史料）
TARGETS = [
    {
        "id": "D1",
        "name": "延迟复：先胜，隔两段才复",
        "input": [S, P, P, P],
        "target": [P, P, F, P],  # 延迟出现的复
        "models": {
            "M0": m0([S, P, P, P]),
            "M1": m1([S, P, P, P], d=2,
                     mapfn=lambda x: F if x == S else x),
            "M2": m2([S, P, P, P], [0, 0, 1, 0],
                     mapfn=lambda x: F if x == S else x),
            "M3": m3([S, P, P, P], threshold=1),
        },
        "lesson": "M0 不能在当前平段产生先前胜的延迟效应；M1 能延迟，但需要固定 d。",
    },
    {
        "id": "D2",
        "name": "无胜不报复",
        "input": [P, P, S, P],
        "target": [P, P, S, P],
        "models": {
            "M0": m0([P, P, S, P]),
            "M1": m1([P, P, S, P], d=2),
            "M2": m2([P, P, S, P], [0, 0, 1, 0]),
            "M3": m3([P, P, S, P], threshold=1),
        },
        "lesson": "M1 会在后段复制先前的胜；若原典要求‘有胜才复’，固定延迟不够。",
    },
    {
        "id": "D3",
        "name": "累积小胜成大复",
        "input": [S, S, P, P],
        "target": [P, F, P, P],
        "models": {
            "M0": m0([S, S, P, P]),
            "M1": m1([S, S, P, P], d=2),
            "M2": m2([S, S, P, P], [0, 1, 0, 0]),
            "M3": m3([S, S, P, P], weights={S: 1, P: -1, F: 0, Y: 0, B: 0},
                     threshold=2),
        },
        "lesson": "M0/M1/M2 没有累积器；M3 用两次小胜越过阈值，但阈值是设定，不是古法。",
    },
    {
        "id": "D4",
        "name": "复后能再胜再复",
        "input": [S, F, S, F],
        "target": [S, F, S, F],
        "models": {
            "M0": m0([S, F, S, F]),
            "M1": m1([S, F, S, F], d=1),
            "M2": m2([S, F, S, F], [1, 1, 1, 1]),
            "M3": m3([S, F, S, F], threshold=1),
        },
        "lesson": "重复胜复可由 M0/M2 表达；M1 需固定延迟；M3 需正确重置累积器。",
    },
]

# 清楚标出各模型的可表达范围
MODEL_TABLE = [
    {"id": "M0", "name": "即时", "state": "当前 x_t",
     "can": "当前态直接决定输出；无记忆",
     "cannot": "延迟复、累积复、无当前胜的复",
     "text": "不足以表达胜复/承制的时序"},
    {"id": "M1", "name": "延迟", "state": "x_{t-d}（d 步历史）",
     "can": "固定滞后的复/承",
     "cannot": "无胜的复、累积小胜、变长滞后",
     "text": "可对应‘复气待时’，但 d 须原文明定；不可拟合"},
    {"id": "M2", "name": "条件触发", "state": "当前态 + 触发位 + 上一输出",
     "can": "有胜才复、亢而后承",
     "cannot": "多次小胜累积、无明示触发",
     "text": "最接近‘有胜才复/亢而后害’的明文条件"},
    {"id": "M3", "name": "历史累积", "state": "累积器 a_t + 阈值",
     "can": "郁极而发、累积后复",
     "cannot": "没有‘有胜’门控时会过生成",
     "text": "可对应郁发/胜复的累积面，但阈值/权重无古法，不得冒充"},
]

# 原典问题与必要信息
TEXT_MAP = [
    {"problem": "胜复", "input": "先胜/后复、胜气强弱、时间窗",
     "trigger": "有胜才复；衰则止；复后可再胜",
     "object": "所胜之气/所复之气", "model": "M2 或 M3（有胜门控）",
     "not": "M0 即时；M1 固定延迟若无胜门控"},
    {"problem": "承制", "input": "亢、承、候象、时位",
     "trigger": "亢而后害，下承制其甚",
     "object": "被承之气/承者", "model": "M2（条件触发）",
     "not": "M0 无亢/承条件"},
    {"problem": "郁发", "input": "郁积、发时、候象",
     "trigger": "郁极而发",
     "object": "郁气/发气", "model": "M3（累积+触发）",
     "not": "M0/M1 无累积"},
    {"problem": "失期", "input": "应至时刻、实际候象、观察窗",
     "trigger": "应至实至/未至/先至",
     "object": "气/候", "model": "观察分类，不是状态转移模型",
     "not": "用排盘补实际天气"},
]

# 反例：每个模型至少一个失败模式
COUNTERS = [
    {"model": "M0", "target": "D1", "why": "当前段为平，M0 输出平；无法产生延迟的复"},
    {"model": "M1", "target": "D2", "why": "延迟复制会把无胜的平段误报为胜/复"},
    {"model": "M2", "target": "D3", "why": "没有单一触发位；两次小胜无法累积"},
    {"model": "M3", "target": "D2", "why": "若阈值/权重设定不当，无胜也可累积过阈值"},
]

# 断言：示例输出与目标的关系只作展示，不宣称拟合
assert len(TARGETS) == 4
assert len(MODEL_TABLE) == 4
assert len(COUNTERS) == 4

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "即时/延迟/条件/历史累积四类候选动态模型的形式比较",
        "note": "示例参数仅说明可表达性，不是古人真实参数；不赋吉凶；不预测疾病/灾害。",
    },
    "targets": TARGETS,
    "models": MODEL_TABLE,
    "text_map": TEXT_MAP,
    "counterexamples": COUNTERS,
    "conclusion": [
        "没有单一模型能同时覆盖胜复、承制、郁发、失期：至少需要条件触发、历史累积、延迟三维。",
        "M0 只适合当前态直接映射；不能表达‘先胜后复’。",
        "M1 能表达固定延迟，但需要原文明定 d，且不能替代‘有胜才复’。",
        "M2 最接近明文条件，但不能累积多次小胜。",
        "M3 能累积，但阈值/权重无古法；只能作候选，不得当真实规则。",
        "失期是观察分类，不是状态转移；不能用模型补实际候象。",
    ],
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print("targets", len(TARGETS), "models", len(MODEL_TABLE), "text_map", len(TEXT_MAP))
for t in TARGETS:
    t["matches"] = {k: (v == t["target"]) for k, v in t["models"].items()}
    print(t["id"], t["name"], "target", t["target"],
          "matches", [k for k, v in t["matches"].items() if v])
print("wrote", OUT)
