# -*- coding: utf-8 -*-
"""
应期规则生成实验 · 2026-12-03

从客观占问输入（月建/日辰/爻支/机制）出发，由冻结规则生成预测时间集合，
再分别与作者断语时间、实际记载时间比较。

只做有限机制：月破、旬空。
不构建完整吉凶模型；不以自动装卦反选原文；不报告准确率。
输出：research/oracle_cases/应期生成实验_结果_20261203.json
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yingqi_verify as Y  # noqa: E402
from sixyao import ELEMENT_OF_BRANCH, WUXING, STEMS, BRANCHES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "oracle_cases",
                   "应期生成实验_输入_20261203.json")
OUT = os.path.join(ROOT, "research", "oracle_cases",
                   "应期生成实验_结果_20261203.json")

# 六合：子丑、寅亥、卯戌、辰酉、巳申、午未
HE = dict(zip("子丑寅卯辰巳午未申酉戌亥",
              "丑子亥戌酉申未午巳辰卯寅"))

# 五行相生：木→火→土→金→水→木
GEN = {}
for i, el in enumerate(WUXING):
    GEN[el] = WUXING[(i - 1) % 5]


def clash(b):
    return BRANCHES[(BRANCHES.index(b) + 6) % 12]


def gz_index(gz):
    for i in range(60):
        if STEMS[i % 10] == gz[0] and BRANCHES[i % 12] == gz[1]:
            return i
    return None


def gz_at(i):
    i %= 60
    return STEMS[i % 10] + BRANCHES[i % 12]


def xun_start(gz):
    i = gz_index(gz)
    return i - i % 10


def chu_kong_day(day_gz, empty_branch):
    """出空：本旬结束后，第一个该空支之日。"""
    start = xun_start(day_gz) + 10
    for k in range(12):
        gz = gz_at(start + k)
        if gz[1] == empty_branch:
            return gz
    return None


def day_candidates(branch, month_branch):
    """月破的日级恢复候选：合日、实破日、生助日。"""
    el = ELEMENT_OF_BRANCH[branch]
    gen_el = GEN[el]
    sheng = [b for b in BRANCHES if ELEMENT_OF_BRANCH[b] == gen_el]
    return {
        "合日": HE[branch] + "日",
        "实破日": branch + "日",
        "生助日": [b + "日" for b in sheng],
    }


def empty_candidates(branch, day_gz):
    """旬空的日级恢复候选：冲空、填实、出空。"""
    ck = chu_kong_day(day_gz, branch)
    return {
        "冲空": clash(branch) + "日",
        "填实": branch + "日",
        "出空": (ck + "日") if ck else None,
    }


def generate(case, rule):
    """按冻结规则生成时间集合；gu 月破无恢复条款，仅列未知。"""
    month_branch = case["month"][0]
    next_month = BRANCHES[(BRANCHES.index(month_branch) + 1) % 12]
    day_gz = Y.parse_question_day(case["day"])
    out = []
    for ln in case.get("lines", []):
        b = ln["branch"]
        for mech in ln["mechanisms"]:
            if mech == "month_break":
                if rule == "gu":
                    out.append({"line": b, "mechanism": mech,
                                "times": [], "note": "古法未给恢复条款（未知）"})
                else:
                    c = day_candidates(b, month_branch)
                    times = [c["合日"], c["实破日"]] + c["生助日"] + [next_month + "月"]
                    out.append({"line": b, "mechanism": mech,
                                "times": times,
                                "note": "野鹤：出月/实破/合日/生助"})
            elif mech == "empty":
                c = empty_candidates(b, day_gz)
                times = [c["冲空"], c["填实"]] + ([c["出空"]] if c["出空"] else [])
                out.append({"line": b, "mechanism": mech,
                            "times": times,
                            "note": "出空/冲空/填实"})
    return out


def coverage(generated, observed, anchors):
    """观测时间是否被生成集合覆盖；只报覆盖，不报准确率。"""
    cov, unc = [], []
    for o in observed:
        tok = Y.parse_token(o)
        if not tok:
            continue
        hit = False
        for g in generated:
            if Y.match_one(Y.parse_token(g), tok, anchors) in (
                    "exact", "member", "same_set", "branch", "relative"):
                hit = True
                break
        (cov if hit else unc).append(o)
    return cov, unc


with open(SRC, encoding="utf-8") as f:
    CASES = json.load(f)["cases"]


def main():
    rows = []
    for c in CASES:
        anchors = {"day": Y.parse_question_day(c["day"]), "year": None}
        per_rule = {}
        for rule in ("gu", "yehe"):
            gen = generate(c, rule)
            times = []
            for g in gen:
                times.extend(g["times"])
            # 去重保序
            times = list(dict.fromkeys(times))
            ac, au = coverage(times, c["author"], anchors)
            rc, ru = coverage(times, c["actual"], anchors)
            per_rule[rule] = {
                "generated": gen,
                "time_set": times,
                "n_candidates": len(times),
                "author_covered": ac, "author_uncovered": au,
                "actual_covered": rc, "actual_uncovered": ru,
            }
        rows.append({
            "id": c["id"], "month": c["month"], "day": c["day"],
            "lines": c["lines"], "author": c["author"], "actual": c["actual"],
            "note": c["note"], "by_rule": per_rule,
        })
    payload = {
        "meta": {
            "date": "2026-12-03",
            "scope": "月破/旬空的有限应期生成；只报覆盖与候选数，不报准确率。",
            "policy": [
                "预测来自冻结规则，不来自结果反推。",
                "作者断语时间与实际时间分别比较。",
                "不构建完整吉凶模型；不预测现实。",
                "古法月破无恢复条款记未知，不编码为永不恢复。",
            ],
        },
        "summary": {
            "n_cases": len(rows),
            "n_mechanisms": sum(len(c["lines"]) for c in CASES),
            "note": "候选取自有限机制；未覆盖不等于规则错，覆盖也不等于预测准。",
        },
        "rows": rows,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    for r in rows:
        print(r["id"])
        for rule in ("gu", "yehe"):
            x = r["by_rule"][rule]
            print(" ", rule, "n", x["n_candidates"],
                  "author", x["author_covered"], "miss", x["author_uncovered"],
                  "actual", x["actual_covered"], "miss", x["actual_uncovered"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
