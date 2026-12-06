# -*- coding: utf-8 -*-
"""PDPS：相位-强度路径动力学（2026-12-07，批次 r9）

修正 C5 静态代数的中介悖论：
  R(a,b)=b−a mod5 在路径上 telescoping，插中介不改变端点关系。
  因此把‘关系标签’与‘作用算子’分离：
    - 相位层：p∈Z5，按 δ 平移（可交换、路径无关）；
    - 强度层：s←s·w_i(p)，w_i 依赖当前相位 → 算子不可交换；
    - 激活层：节点可被空亡/权限关闭，路径删除；
    - 多路径：给出结果集合；分歧=宜忌并存/未知。

只做可执行模型与可检验推论，不宣称古人使用。
"""
import json
import os
from itertools import permutations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "pdps_20261207.json")

P = 5


def op(state, delta, weight):
    p, s = state
    p2 = (p + delta) % P
    s2 = s * weight(p2, p)
    return (p2, s2)


def w(i):
    # 依赖到达相位：同一节点在不同相位权重不同；不同节点权重不同
    return lambda p2, p: 1.0 + 0.10 * ((p2 + i) % P)


def run_path(start, nodes):
    st = start
    for delta, i in nodes:
        st = op(st, delta, w(i))
    return st


def main():
    start = (0, 1.0)
    # 三条路径 0→2，节点顺序不同
    paths = [
        {"name": "via1", "nodes": [(1, 1), (1, 2)]},   # 0→1→2
        {"name": "via2", "nodes": [(2, 3)], },          # 0→2 直达（克步）
        {"name": "via3", "nodes": [(1, 4), (-2, 1), (2, 2)]},  # 0→4→2? 0+1=1,1-2=4,4+2=1? 需重算
    ]
    # 重新定义 via3：0→3→1→2，步长 2,2,1? 0+2=2 不是3；用 2,-2,1: 0→2→0→1 不是2。
    # 简单：0→4（-1）→3（-1）→2（-1）
    paths[2]["nodes"] = [(-1, 4), (-1, 3), (-1, 2)]
    results = []
    for path in paths:
        st = run_path(start, path["nodes"])
        results.append({"path": path["name"], "nodes": path["nodes"],
                        "final_phase": st[0], "final_strength": round(st[1], 6)})
    strengths = [r["final_strength"] for r in results]
    spread = max(strengths) - min(strengths)
    # 顺序效应：同一组两个算子交换顺序
    a = run_path(start, [(1, 1), (2, 2)])
    b = run_path(start, [(2, 2), (1, 1)])
    order_effect = {"order_12": [a[0], round(a[1], 6)],
                    "order_21": [b[0], round(b[1], 6)],
                    "same_phase": a[0] == b[0],
                    "strength_diff": round(abs(a[1] - b[1]), 6)}
    # 空亡：删除 via1 中间节点 1；只剩 via2/via3
    remaining = [r for r in results if r["path"] != "via1"]
    rem_strengths = [r["final_strength"] for r in remaining]
    # 若一条路径必经被删节点，则 blocked
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r9",
                 "scope": "相位-强度路径动力学；修正 C5 静态代数的中介悖论。",
                 "warning": "这是候选模型；没有用真实术数案例拟合。强度阈值/权重必须登记。"},
        "static_c5": {
            "label_rule": "R(a,b)=b−a mod5",
            "tautology": "R(a,c)+R(c,b)=R(a,b)：静态标签路径必消去中介。",
            "consequence": "不能由静态 C5 推出‘中介改变结果’；C5 只是标签规范，不是因果动力学。"
        },
        "pdps": {
            "state": "(phase p∈Z5, strength s∈R)",
            "operator": "p'=p+δ mod5; s'=s·w_i(p')",
            "weights": "w_i(p')=1+0.10·((p'+i) mod5)（示例参数，需登记）",
            "paths": results,
            "strength_spread": round(spread, 6),
            "indeterminate": spread > 0.15,
            "order_effect": order_effect,
            "empty_node": {"removed": "via1 node1", "remaining": remaining,
                           "note": "空亡=删除路径；若仍有替代路径，结果可保留但强度改变。"}
        },
        "predictions": [
            "顺序效应：同一组救应/制化在初/中/末不同位置，强度/结果可不同；静态 C5 预测相同。",
            "阈值效应：单个中介能否救应取决于当前强度，不是二元‘有/无’；可出现 dose-response。",
            "空亡路径：目标空亡但有替代路径时，不应一律判不得；无替代路径才阻断。",
            "路径竞争：多路径结果分歧时，应输出宜忌并存/未知，而非强行单一吉凶。",
            "可反证：若真实案例中出现‘顺序完全不影响结果’且强度无差异，则 PDPS 的权重假设被削弱。"
        ],
        "findings": [
            "C5 静态关系在路径上 telescoping，是标签规范，不是因果机制；原‘插入中介改变群乘积’的推论撤回。",
            "把相位与强度分离后，相位仍可交换，但强度算子不可交换；中介/顺序/阈值可以改变结果。",
            "空亡可建模为节点删除/路径阻断；多条路径竞争给出未知/宜忌并存。",
            "PDPS 可执行，但权重/阈值是自由参数；必须用真实案例检验，不能先验宣称。",
            "该模型产生传统静态规则没有的推论：顺序效应、强度阈值、替代路径保持。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out["pdps"], ensure_ascii=False, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
