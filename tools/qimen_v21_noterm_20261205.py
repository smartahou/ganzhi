# -*- coding: utf-8 -*-
"""奇门 v2.1：135 个 no_term_in_group 的边界修复与覆盖复算 · 2026-12-05

发现：135 例全部是“下一节气恰在 U+15（组末）”的边界组；其中 30 例是芒种/大雪
置闰组（上一组触发），本应先判闰，再判组内有无节气。旧 state_v2 先判 S is None，
导致这些合法状态报错。

修复：
  1) 先判 Sprev/Prun（闰组/闰后组）；
  2) 普通边界组：候选 prev_term/下（补局）或 next_term/上（超）两版对照；
  3) 不跳过任何日期；报告覆盖率、29例、5/15 差异。

输出：research/qimen_v21_noterm_20261205.json
"""
import calendar
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_v21_noterm_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import qimen_core as qc
import qimen_continuous_20261205 as q15
from qimen_v2_controlled_20261205 import state_v2, trigger

BASE = json.load(open(os.path.join(ROOT, "research", "qimen_chaijie_20261205.json"), encoding="utf-8"))


def next_term(js, j):
    for r in js:
        if r["jdn"] > j:
            return r
    return None


def prev_term(js, j):
    p = None
    for r in js:
        if r["jdn"] < j:
            p = r
        else:
            break
    return p


def state_fix(y, m, d, run_len=15, boundary="prev_down", th=8):
    base = state_v2(y, m, d, th=th, post_run=True, run_len=run_len) if run_len == 15 else state_v2(y, m, d, th=th, post_run=False, run_len=run_len)
    if base.get("error") != "no_term_in_group":
        return base
    j = qc.jdn(y, m, d); js = qc.terms(y)
    U, gz = qc.shang_futou_before(j); q = (j - U) // 5
    Sprev = trigger(js, U - 15, th)
    Prun = trigger(js, U - 30, th)
    if Sprev is not None:
        yuan = ["上", "中", "下"][q] if run_len == 15 else "闰"
        term = Sprev; mode = "置闰(闰)"
    elif Prun is not None:
        term = next_term(js, Prun["jdn"]); yuan = ["上", "中", "下"][q]; mode = "闰后接气"
    else:
        prev = prev_term(js, U); nxt = next_term(js, U)
        if boundary == "prev_down":
            term, yuan, mode = prev, "下", "边界补局(prev下)"
        else:
            term, yuan, mode = nxt, "上", "边界补局(next上)"
    if term is None:
        return {"error": "still_no_term", "date": [y, m, d]}
    dun, ju = qc.ju_of(term["name"], yuan)
    return {"solar": [y, m, d], "jdn": j, "gz": qc.day_gz(y, m, d), "U": U, "q": q,
            "jie": term["name"], "yuan": yuan, "dun": dun, "ju": ju, "mode": mode,
            "fixed": True}


def validate(boundary="prev_down"):
    hit = 0; n = 0; miss = []
    for r in BASE["validation"]["rows"]:
        if "expected" not in r:
            continue
        sy, sm, sd = r["solar"]; e = r["expected"]
        st = state_fix(sy, sm, sd, 15, boundary)
        n += 1
        ok = st.get("ju") == e["ju"] and st.get("yuan") == e["yuan"]
        hit += ok
        if not ok:
            miss.append({"input": r["input_lunar"], "expected": e,
                         "got": {k: st.get(k) for k in ("jie", "yuan", "ju", "mode", "fixed")}})
    return {"n": n, "match": hit, "miss": miss}


def coverage(boundary="prev_down", run_len=15):
    total = valid = errors = 0
    cats = Counter()
    diff = 0; both = 0
    for y in range(2024, 2044):
        for m in range(1, 13):
            for d in range(1, calendar.monthrange(y, m)[1] + 1):
                total += 1
                a = state_fix(y, m, d, run_len, boundary)
                if "ju" in a:
                    valid += 1
                    if a.get("fixed"):
                        cats[a.get("mode")] += 1
                else:
                    errors += 1; cats[a.get("error", "err")] += 1
                if run_len == 15:
                    b = state_fix(y, m, d, 5, boundary)
                    if "ju" in a and "ju" in b:
                        both += 1
                        if a["ju"] != b["ju"] or a["dun"] != b["dun"]:
                            diff += 1
    return {"total": total, "valid": valid, "errors": errors,
            "fixed_cats": dict(cats), "both": both, "diff5v15": diff,
            "diff_rate": round(diff / both, 4) if both else None}


def main():
    out = {"meta": {"date": "2026-12-05",
                    "scope": "135 no_term 的 v2.1 修复；prev下/next上两版边界对照；29例与7305覆盖。",
                    "note": "边界补局是候选，不是原典定理；不得用修复后覆盖率冒充原典正确率。"},
           "validation": {}, "coverage": {}}
    for b in ("prev_down", "next_up"):
        out["validation"][b] = validate(b)
        out["coverage"][b] = coverage(b)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    for b in ("prev_down", "next_up"):
        print(b, "val", out["validation"][b]["match"], "/", out["validation"][b]["n"],
              "cov", out["coverage"][b])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
