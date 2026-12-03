# -*- coding: utf-8 -*-
"""
状态记忆与可合并性 · 2026-12-03

在五运六气 10 个稳态段上：
  - 确定性状态充分性：同一观测是否指向同一后继状态
  - 观测可合并性：同一观测是否指向同一后继观测（Kemeny-Snell 型）
  - 随机过程强可合并性：转移概率行和条件（最小 2 隐状态例）

只做形式分析；不赋吉凶、不拟合历史参数。
输出: research/state_memory_20261203.json
"""

import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "state_memory_20261203.json")

# 10 个稳态段（同起点/同终点模型）
STATES = [(1, 1), (1, 2), (2, 2), (2, 3), (3, 3),
          (3, 4), (4, 4), (4, 5), (5, 5), (5, 6)]
NEXT = {s: STATES[i + 1] for i, s in enumerate(STATES[:-1])}
NEXT[STATES[-1]] = None

OBS = {
    "annual": lambda s: "Y",                 # 年度标签（同一年的所有段）
    "yun_step_i": lambda s: s[0],
    "qi_step_j": lambda s: s[1],
    "lag": lambda s: s[1] - s[0],
    "pair": lambda s: s,
}


def state_sufficient(fn):
    """同一观测是否指向同一后继状态。"""
    groups = defaultdict(list)
    for s in STATES:
        groups[fn(s)].append(s)
    conflicts = []
    for g, xs in groups.items():
        nxt = {NEXT[x] for x in xs}
        if len(nxt) > 1:
            conflicts.append({"obs": str(g), "states": [list(x) for x in xs],
                              "next": [list(x) if x else None for x in nxt]})
    return len(conflicts) == 0, conflicts


def obs_mergeable(fn):
    """同一观测是否指向同一后继观测（忽略终态）。"""
    groups = defaultdict(list)
    for s in STATES:
        if NEXT[s] is not None:
            groups[fn(s)].append(s)
    conflicts = []
    for g, xs in groups.items():
        nxt_obs = {fn(NEXT[x]) for x in xs}
        if len(nxt_obs) > 1:
            conflicts.append({"obs": str(g), "states": [list(x) for x in xs],
                              "next_obs": [str(x) for x in nxt_obs]})
    return len(conflicts) == 0, conflicts


TABLE = {}
for name, fn in OBS.items():
    ss, ss_c = state_sufficient(fn)
    om, om_c = obs_mergeable(fn)
    TABLE[name] = {
        "state_sufficient": ss,
        "obs_mergeable": om,
        "state_conflicts": ss_c,
        "obs_conflicts": om_c,
    }

# 最小反例（手选，便于报告）
MINIMAL = [
    {"observable": "annual", "a": [1, 1], "b": [2, 2],
     "same_obs": "同一年度标签", "next_a": [1, 2], "next_b": [2, 3],
     "lesson": "年度标签可合并（后继年度仍同），但不能定段；需 i,j"},
    {"observable": "yun_step_i=1", "a": [1, 1], "b": [1, 2],
     "same_obs": "同运步 1", "next_a": [1, 2], "next_b": [2, 2],
     "lesson": "同运步、不同气步，后继运步不同"},
    {"observable": "qi_step_j=2", "a": [1, 2], "b": [2, 2],
     "same_obs": "同气步 2", "next_a": [2, 2], "next_b": [2, 3],
     "lesson": "同气步、不同运步，后继气步不同"},
    {"observable": "lag=0", "a": [1, 1], "b": [2, 2],
     "same_obs": "lag=0", "next_a": [1, 2], "next_b": [2, 3],
     "lesson": "lag 足以预测下一 lag（都为1），不足以预测下一 (i,j)"},
    {"observable": "lag=1", "a": [1, 2], "b": [2, 3],
     "same_obs": "lag=1", "next_a": [2, 2], "next_b": [3, 3],
     "lesson": "lag=1 的下一 lag 都为0，但下一段对仍不同"},
    {"observable": "pair", "a": [1, 1], "b": [1, 1],
     "same_obs": "完整 (i,j)", "next_a": [1, 2], "next_b": [1, 2],
     "lesson": "(i,j) 是确定性充分状态"},
]

# 随机过程强可合并性：两个隐状态同观测 O，转移分布不同
STOCH = {
    "states": ["A", "B"],
    "observation": {"A": "O", "B": "O"},
    "transition_non_lumpable": {
        "A": {"O": 0.8, "P": 0.2},
        "B": {"O": 0.2, "P": 0.8},
    },
    "transition_lumpable": {
        "A": {"O": 0.5, "P": 0.5},
        "B": {"O": 0.5, "P": 0.5},
    },
    "lesson": "确定性同观测不足以保证随机过程可合并；强可合并需同观测状态的转移概率行和相等。",
}


def rows_equal(mat):
    rows = list(mat.values())
    keys = sorted({k for r in rows for k in r})
    return all(rows[0].get(k, 0) == r.get(k, 0) for r in rows for k in keys)


# 断言：预期结果
assert TABLE["annual"]["obs_mergeable"] is True
assert TABLE["annual"]["state_sufficient"] is False
assert TABLE["lag"]["obs_mergeable"] is True
assert TABLE["lag"]["state_sufficient"] is False
assert TABLE["pair"]["state_sufficient"] is True
assert TABLE["pair"]["obs_mergeable"] is True
assert TABLE["yun_step_i"]["state_sufficient"] is False
assert TABLE["qi_step_j"]["state_sufficient"] is False
assert rows_equal(STOCH["transition_lumpable"]) is True
assert rows_equal(STOCH["transition_non_lumpable"]) is False

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "五运六气 10 稳态段的确定性充分性与观测可合并性",
        "note": "形式分析；不赋吉凶；不拟合历史参数。",
    },
    "states": [list(s) for s in STATES],
    "transition": {str(k): (list(v) if v else None) for k, v in NEXT.items()},
    "table": TABLE,
    "minimal": MINIMAL,
    "stochastic": STOCH,
    "consequences": [
        "年度标签 (u,Q) 可合并但不能定段：同一年 10 段共享同一 (u,Q)。",
        "lag 是下一 lag 的充分统计量（0/1 交替），但不是下一 (i,j) 的充分统计量。",
        "(i,j) 是确定性充分状态；若要预测实际日期，还需交司历表。",
        "随机过程不能只用‘同观测→同后继观测’判定；需转移概率行和条件。",
    ],
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print("states", len(STATES))
for k, v in TABLE.items():
    print(k, "state_sufficient", v["state_sufficient"],
          "obs_mergeable", v["obs_mergeable"],
          "conflicts", len(v["state_conflicts"]), len(v["obs_conflicts"]))
print("stochastic lumpable", rows_equal(STOCH["transition_lumpable"]),
      "non", rows_equal(STOCH["transition_non_lumpable"]))
print("wrote", OUT)
