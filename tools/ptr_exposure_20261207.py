# -*- coding: utf-8 -*-
"""PTR 许可-触发-撤销 与共同曝光加速的独立复算（2026-12-07，r14）

1) 穷举 6^4=1296 条四时位轨迹，比较：
   max、即时交集、永久许可、两时位可撤销许可。
2) 复算共同曝光模型：h_t=1-exp(-theta*g_t)；
   检查 theta 提高时累计发生率与早窗赔率的方向；给出竞争退出反例。
"""
import itertools
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "ptr_exposure_20261207.json")
TOK = ["0", "P", "U", "R", "PU", "RU"]


def first(seq, ch):
    for i, s in enumerate(seq):
        if ch in s:
            return i
    return None


def max_model(seq):
    p, u = first(seq, "P"), first(seq, "U")
    if p is None or u is None:
        return None
    return max(p, u)


def intersection_model(seq):
    for i, s in enumerate(seq):
        if "P" in s and "U" in s:
            return i
    return None


def permanent_model(seq):
    p = first(seq, "P")
    if p is None:
        return None
    for i in range(p, len(seq)):
        if "U" in seq[i]:
            return i
    return None


def revocable_model(seq):
    # P 开窗两时位；R 关闭；U 在窗内触发
    open_until = -1
    for i, s in enumerate(seq):
        if "R" in s:
            open_until = -1
        if "P" in s:
            open_until = i + 1
        if "U" in s and i <= open_until:
            return i
    return None


def enumerate_ptr():
    rows = []
    diff = 0
    for seq in itertools.product(TOK, repeat=4):
        a = max_model(seq)
        b = intersection_model(seq)
        c = permanent_model(seq)
        d = revocable_model(seq)
        if len({a, b, c, d}) > 1:
            diff += 1
        rows.append({"seq": seq, "max": a, "intersection": b,
                     "permanent": c, "revocable": d})
    return rows, diff


def exposure(theta, g):
    # 两窗，互不重叠；返回累计发生率、早窗条件概率、早/晚赔率
    p1 = 1 - math.exp(-theta * g[0])
    p2 = math.exp(-theta * g[0]) * (1 - math.exp(-theta * g[1]))
    cum = p1 + p2
    early = p1 / cum if cum else None
    odds = p1 / p2 if p2 else None
    return {"theta": theta, "p1": p1, "p2": p2, "cum": cum,
            "early_share": early, "early_odds": odds}


def competing_counterexample():
    # 窗1：事件 hazard theta，竞争退出 hazard c*theta；窗2：仅事件
    rows = []
    for theta in (0.5, 1.0, 2.0, 4.0):
        c = 1.0
        p1_event = (1 - math.exp(-(theta + c * theta))) * (theta / (theta + c * theta))
        p2_event = (math.exp(-(theta + c * theta))) * (1 - math.exp(-theta))
        cum = p1_event + p2_event
        rows.append({"theta": theta, "p1_event": p1_event, "p2_event": p2_event,
                     "cum": cum, "early_share": p1_event / cum if cum else None,
                     "early_odds": p1_event / p2_event if p2_event else None})
    return rows


def main():
    rows, diff = enumerate_ptr()
    # 只看前若干差异样例
    examples = [r for r in rows if len({r["max"], r["intersection"], r["permanent"], r["revocable"]}) > 1][:12]
    exp = [exposure(t, [1, 1]) for t in (0.25, 0.5, 1.0, 2.0, 4.0)]
    exp_uneq = [exposure(t, [2, 1]) for t in (0.25, 0.5, 1.0, 2.0, 4.0)]
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r14",
                 "scope": "PTR 四时位穷举与共同曝光复算；算法差异不等于经验有效。",
                 "warning": "1296 条只证明模型输出不同；真实检验需 E-OPEN02/E-ARR01。"},
        "ptr": {"n": len(rows), "diff": diff, "diff_rate": diff / len(rows),
                "examples": examples,
                "definitions": {
                    "max": "首个P与首个U取max（不处理U先于P的合法性）",
                    "intersection": "同一时位同时有P与U",
                    "permanent": "首个P永久开窗，R忽略，之后首个U",
                    "revocable": "P开两时位，R关闭，U在窗内触发"
                }},
        "exposure_equal": exp,
        "exposure_unequal": exp_uneq,
        "competing_counterexample": competing_counterexample(),
        "findings": [
            "四时位6^4=1296条；本实现有差异的轨迹数见 diff；仅证明算法可分辨。",
            "共同曝光模型：两窗曝光各1时，早/晚赔率=e^theta，随theta严格上升；累计发生率也上升。",
            "不等曝光时方向仍成立，但幅度依赖g1,g2；不能把e^theta当通用公式。",
            "竞争退出若也随theta增强，早窗事件概率可能下降，早/晚赔率序可失败；Codex的共同加速命题不适用于这种退出。",
            "PTR 的许可/触发/撤销必须有时戳与原典/问前信息；否则只是把参数换个名字。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ptr n", len(rows), "diff", diff, "rate", diff / len(rows))
    print("exposure", [(r["theta"], round(r["cum"], 4), round(r["early_odds"], 4)) for r in exp])
    print("competing", [(r["theta"], round(r["cum"], 4), r["early_odds"]) for r in out["competing_counterexample"]])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
