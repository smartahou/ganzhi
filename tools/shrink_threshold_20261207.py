# -*- coding: utf-8 -*-
"""应期缩窗门槛：一般化 82.7% 条件（2026-12-07，批次 r11）

Codex 67：N=12, ε=0.2, b=2, a=1 → p*=log25/log49=0.8271。
本脚本推广到不同 N/b/a/ε 与误判代价，输出门槛表。
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "shrink_threshold_20261207.json")


def rates(N, b, a, eps):
    r0 = eps / N
    rb = eps / N + (1 - eps) / b
    ra = eps / N + (1 - eps) / a
    return r0, rb, ra


def threshold(N, b, a, eps, cost=0.0):
    r0, rb, ra = rates(N, b, a, eps)
    gain = math.log(ra / rb)   # log score improvement if in A
    loss = math.log(rb / r0)   # loss if in B\A
    # p*gain - (1-p)*(loss+cost) > 0
    p = (loss + cost) / (gain + loss + cost)
    return {"N": N, "b": b, "a": a, "eps": eps, "cost": cost,
            "r0": r0, "rb": rb, "ra": ra,
            "gain": gain, "loss": loss, "p_star": p}


def main():
    rows = []
    for N in (12, 30, 60, 365):
        for b in (2, 3, 4):
            for a in range(1, b):
                for eps in (0.05, 0.1, 0.2, 0.5):
                    rows.append(threshold(N, b, a, eps))
    # 代价敏感性：N=12,b=2,a=1,eps=.2
    costs = []
    for c in (0.0, 0.5, 1.0, 2.0, 5.0):
        costs.append(threshold(12, 2, 1, 0.2, c))
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r11",
                 "source": "Codex 67 缩窗公式，一般化",
                 "scope": "均匀候选/固定 ε/对数评分；cost 为额外误判代价（nats）。",
                 "warning": "门槛依赖评分/概率分配；82.7% 只是一个点，不是普遍规律。"},
        "formula": "p* = log(rb/r0)/(log(ra/rb)+log(rb/r0)) ; r_k=ε/N+(1−ε)/k",
        "reference_8271": threshold(12, 2, 1, 0.2),
        "table": rows,
        "cost_sensitivity": costs,
        "findings": [
            "82.7% 只在 N=12,b=2,a=1,ε=0.2 时成立；改变 N/b/a/ε 就变。",
            "N 越大（时间粒度越细），r0 越小，缩窗的潜在收益越大，但门槛也越高；不是越细越好。",
            "b 越大、a/b 越小，缩窗越激进，门槛越高；b=2,a=1 是最保守的缩窗。",
            "ε 越大，r0 越大，loss 越小，门槛越低；但 ε 大也表示候选窗本身不可靠，实际 P(A|B) 可能低，不能只看门槛。",
            "额外误判代价 cost 提高门槛；若缩窗错误会漏掉真实应期，代价必须写入。",
            "实际应用：先在独立案例中估计 P(Y∈A|Y∈B)，与对应门槛比较；没有达到就不缩窗。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ref", out["reference_8271"])
    for r in rows[:12]:
        print(r["N"], r["b"], r["a"], r["eps"], round(r["p_star"], 4))
    print("cost")
    for c in costs:
        print(c["cost"], round(c["p_star"], 4))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
