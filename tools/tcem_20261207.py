# -*- coding: utf-8 -*-
"""TCEM v2：时间约束事件模型（2026-12-07，r13）

条件→事件不是一律交集：
  - conj：E=A∩B（同时满足）
  - override：B 成立时覆盖 A（如合救解克）
  - neg_conj：E=(T−A)∩B（A 消失且 B 成立）
  - disj：E=A∪B（任一触发）
max 只在单调 conj 时等于 max(earliest)。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "tcem_20261207.json")
T = set(range(0, 31))


def earliest(S):
    return min(S) if S else None


def build(name, A, B, mode, desc):
    if mode == "conj":
        E = A & B
    elif mode == "override":
        E = B  # B 成立时覆盖 A
    elif mode == "neg_conj":
        E = (T - A) & (T - B)
    elif mode == "neg_then_B":
        E = (T - A) & B
    elif mode == "disj":
        E = A | B
    else:
        raise ValueError(mode)
    ea, eb = earliest(A), earliest(B)
    max_earliest = max([x for x in (ea, eb) if x is not None], default=None)
    return {"name": name, "mode": mode, "desc": desc,
            "A": sorted(A), "B": sorted(B), "event": sorted(E),
            "earliest_A": ea, "earliest_B": eb,
            "max_of_earliest": max_earliest,
            "earliest_event": earliest(E),
            "max_formula_applicable": mode == "conj",
            "max_formula_ok": (earliest(E) == max_earliest) if mode == "conj" and E else None}


def main():
    cases = [
        build("monotone_conj", set(range(5, 31)), set(range(8, 31)), "conj",
              "A 5.., B 8..；单调，max=8 成立"),
        build("nonmonotone_gap", {3, 4}, {5, 6}, "conj",
              "A 3-4, B 5-6；max=5，但交集空 → 不发生；max 错"),
        build("HX09B_empty_ke", set(range(0, 6)), set(range(0, 31)), "neg_conj",
              "空 0-5，回头克 0..；E=(不空)∩(不克)=空 → 书信不得"),
        build("HX08_ke_he", set(range(0, 8)), set(range(8, 15)), "override",
              "忌神克 0-7，合救 8-14；合救覆盖克，E=8..14"),
        build("HX10_empty_disj", set(range(0, 6)), {6, 9}, "neg_then_B",
              "空 0-5；值日/冲实 6/9；E=(不空)∩{6,9}={6,9}"),
        build("competing", {10, 11, 12}, {7, 8, 9}, "disj",
              "E1 窗 10-12，E2 窗 7-9；E2 先发生，E1 可能被竞争/窗口错过"),
    ]
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r13",
                 "scope": "TCEM 时间约束事件模型；小型时间集演示，不是原典数据拟合。",
                 "warning": "max 只在单调 conj 时成立；override/neg_conj/disj 是不同机制。"},
        "model": {
            "T": "离散时间轴（日/月/年可换）",
            "condition": "S_i ⊆ T",
            "conj": "E=∩S_i；t=min(∩S_i)",
            "override": "B 成立时覆盖 A；E=B",
            "neg_conj": "E=(T−A)∩B（A 消失且 B 成立）",
            "disj": "E=∪S_i；t=min(∪S_i)",
            "non_occurrence": "E=∅ 或竞争事件先发生 或 窗口截止",
            "probability": "需 (发生,时间) 联合分布；π=P(发生)，q_t=P(t|发生)"
        },
        "cases": cases,
        "findings": [
            "条件串联不能直接取 max：只有单调 conj 时，最早交集=max(最早条件)。",
            "非单调/会消失/重复出现时，交集可能为空，max 会给出不存在的时间。",
            "HX09B 型是 neg_conj：空消失且回头克不成立才可应；若回头克持续，E 为空。",
            "HX08 型是 override：合救覆盖忌神克，E=合救窗口，不是‘无克∩合救’。",
            "HX10 型是 neg_conj+析取：空消失且（值日或冲实）；最早为 min。",
            "竞争事件：E2 先发生会占据窗口，E1 可能错过；需竞争风险模型，不是独立概率相加。",
            "概率修饰必须给出 π 与 q_t；没有概率空间的‘概率’只是措辞。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in cases:
        print(c["name"], c["mode"], "event", c["earliest_event"],
              "max", c["max_of_earliest"], "max_ok", c["max_formula_ok"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
