# -*- coding: utf-8 -*-
"""
应期规则生成实验 v2 · 2026-12-03

相对 v1 的改进：
  1. 输入只给客观卦画（月建、完整日干支、本/变六爻支、动爻），
     由生成器自行识别月破/旬空并选择对象线，不再预先指定 lines/mechanisms。
  2. 逐线逐机制生成；出空、填实、冲空分开，不合并。
  3. 并集只作对照，不作主结果；报告每集合的候选数、覆盖、漏项、不必要候选。
  4. 不扩大候选集合换取表面覆盖；不以覆盖当准确率。

输入：research/oracle_cases/应期生成实验_v2_输入_20261203.json
输出：research/oracle_cases/应期生成实验_v2_结果_20261203.json
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yingqi_verify as Y  # noqa: E402
from sixyao import (B, BRANCHES, ELEMENT_OF_BRANCH, WUXING,
                    try_xun_kong)  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "oracle_cases",
                   "应期生成实验_v2_输入_20261203.json")
OUT = os.path.join(ROOT, "research", "oracle_cases",
                   "应期生成实验_v2_结果_20261203.json")

HE = dict(zip("子丑寅卯辰巳午未申酉戌亥",
              "丑子亥戌酉申未午巳辰卯寅"))
GEN = {el: WUXING[(i - 1) % 5] for i, el in enumerate(WUXING)}


def clash(b):
    return BRANCHES[(BRANCHES.index(b) + 6) % 12]


def next_month(m):
    return BRANCHES[(BRANCHES.index(m) + 1) % 12]


def gz_index(gz):
    for i in range(60):
        from sixyao import STEMS
        if STEMS[i % 10] == gz[0] and BRANCHES[i % 12] == gz[1]:
            return i
    return None


def gz_at(i):
    from sixyao import STEMS
    i %= 60
    return STEMS[i % 10] + BRANCHES[i % 12]


def chu_kong_day(day_gz, branch):
    idx = gz_index(day_gz)
    start = idx - (idx % 10) + 10
    for k in range(12):
        gz = gz_at(start + k)
        if gz[1] == branch:
            return gz
    return None


def select_lines(case):
    """从客观卦画自动选择月破/旬空对象；不读 author/actual。"""
    month = case["month"][0]
    day = case["day"]
    xk = try_xun_kong(day) or set()
    out = []
    for ln in case["lines"]:
        mechs = []
        if (B[ln["branch"]] - B[month]) % 12 == 6:
            mechs.append("month_break")
        if ln["branch"] in xk:
            mechs.append("empty")
        if mechs:
            out.append({**ln, "mechanisms": mechs})
    return out


def month_sets(line, month, rule):
    if rule == "gu":
        return {"未知（无恢复条款）": []}
    el = ELEMENT_OF_BRANCH[line]
    gen = GEN[el]
    sheng = [b for b in BRANCHES if ELEMENT_OF_BRANCH[b] == gen]
    return {
        "出月": [next_month(month) + "月"],
        "实破日": [line + "日"],
        "合日": [HE[line] + "日"],
        "生助日": [b + "日" for b in sheng],
    }


def empty_sets(line, day):
    ck = chu_kong_day(day, line)
    return {
        "出空": [ck + "日"] if ck else [],
        "填实": [line + "日"],
        "冲空": [clash(line) + "日"],
    }


def coverage(generated, observed, anchors):
    hit, miss = [], []
    for o in observed:
        tok = Y.parse_token(o)
        ok = False
        for g in generated:
            gt = Y.parse_token(g)
            if gt and tok and Y.match_one(gt, tok, anchors) in (
                    "exact", "member", "same_set", "branch", "relative"):
                ok = True
                break
        (hit if ok else miss).append(o)
    return hit, miss


def unnecessary(generated, observed, anchors):
    out = []
    for g in generated:
        gt = Y.parse_token(g)
        used = False
        for o in observed:
            tok = Y.parse_token(o)
            if gt and tok and Y.match_one(gt, tok, anchors) in (
                    "exact", "member", "same_set", "branch", "relative"):
                used = True
                break
        if not used:
            out.append(g)
    return out


with open(SRC, encoding="utf-8") as f:
    D = json.load(f)

rows = []
for c in D["cases"]:
    anchors = {"day": Y.parse_question_day(c["day"]), "year": None}
    selected = select_lines(c)
    line_rows = []
    for ln in selected:
        sets = {}
        for mech in ln["mechanisms"]:
            raw = (month_sets(ln["branch"], c["month"][0], "gu")
                   if mech == "month_break" else empty_sets(ln["branch"], c["day"]))
            raw_y = (month_sets(ln["branch"], c["month"][0], "yehe")
                     if mech == "month_break" else empty_sets(ln["branch"], c["day"]))
            for rule, table in (("gu", raw), ("yehe", raw_y)):
                for kind, times in table.items():
                    ac, am = coverage(times, c["author"], anchors)
                    rc, rm = coverage(times, c["actual"], anchors)
                    sets[f"{rule}:{mech}:{kind}"] = {
                        "times": times,
                        "n": len(times),
                        "author_covered": ac, "author_miss": am,
                        "actual_covered": rc, "actual_miss": rm,
                        "unnecessary": unnecessary(times, c["author"] + c["actual"], anchors),
                    }
        # 并集只作对照
        union = []
        for v in sets.values():
            union.extend(v["times"])
        union = list(dict.fromkeys(union))
        uc, um = coverage(union, c["author"], anchors)
        urc, urm = coverage(union, c["actual"], anchors)
        line_rows.append({
            "role": ln["role"], "pos": ln.get("base_pos", ln["pos"]),
            "branch": ln["branch"], "mechanisms": ln["mechanisms"],
            "sets": sets,
            "union": {"n": len(union), "times": union,
                      "author_covered": uc, "author_miss": um,
                      "actual_covered": urc, "actual_miss": urm},
        })
    rows.append({"id": c["id"], "month": c["month"], "day": c["day"],
                 "author": c["author"], "actual": c["actual"],
                 "selected_lines": len(selected), "lines": line_rows,
                 "note": c.get("note")})

summary = {
    "n_cases": len(rows),
    "n_selected_lines": sum(r["selected_lines"] for r in rows),
    "n_mechanism_sets": sum(len(l["sets"]) for r in rows for l in r["lines"]),
    "note": "逐线逐机制比较；并集仅对照；覆盖不等于准确率。",
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "status": "conditional_candidate_only",
        "scope": "月破/旬空自动识别与有限候选时间生成；不是完整应期预测。",
        "input": "research/oracle_cases/应期生成实验_v2_输入_20261203.json",
        "policy": D.get("meta", {}).get("policy", []),
        "limitations": [
            "尚未按所问自动选择用神；当前只按客观月破/旬空选线。",
            "“出空”用“本旬结束后首遇该支”的候选算法，未完全区分出空/填实的原典语义。",
            "只覆盖月破/旬空；不含用神旺衰、事项发生(T3)与最终裁决(T4)。",
            "覆盖不等于准确率；并集仅对照。",
        ],
    },
    "summary": summary,
    "rows": rows,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print(json.dumps(summary, ensure_ascii=False, indent=1))
for r in rows:
    print(r["id"], "selected", r["selected_lines"])
    for l in r["lines"]:
        print(" ", l["role"], l["pos"], l["branch"], l["mechanisms"],
              "sets", len(l["sets"]), "union", l["union"]["n"])
print("wrote", OUT)
