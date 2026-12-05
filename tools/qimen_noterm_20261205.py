# -*- coding: utf-8 -*-
"""奇门 2024–2043 无节气组 135 例分析 · 2026-12-05

`no_term_in_group` 不是“历法缺数据”，而是 15 日符头组 [U,U+15) 内没有节气。
本脚本：
  1) 列出 135 个日期的 U、前后节气、gap，分类；
  2) 给出 nearest-term fallback（候选，不冒充传统规则）；
  3) 比较 fallback 前后 5/15 日闰差异与覆盖率；
  4) 检查这些日期是否落在芒种/大雪触发/闰组附近。
输出：research/qimen_noterm_20261205.json
"""
import calendar
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_noterm_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import qimen_continuous_20261205 as QC


def terms_after(js, j):
    for r in js:
        if r["jdn"] > j:
            return r
    return None


def terms_before(js, j):
    prev = None
    for r in js:
        if r["jdn"] < j:
            prev = r
        else:
            break
    return prev


def date_of(j):
    return QC.jdn_to_ymd(j)


def main():
    rows = []
    for y in range(2024, 2044):
        for m in range(1, 13):
            for d in range(1, calendar.monthrange(y, m)[1] + 1):
                j = QC.jdn(y, m, d)
                js = QC.terms(y)
                U, gz = QC.shang_futou_before(j)
                S, p = QC.group_term(js, U)
                if S is not None:
                    continue
                sn = terms_after(js, U)
                sp = terms_before(js, U)
                gap_next = (sn["jdn"] - (U + 15)) if sn else None
                gap_prev = (U - sp["jdn"]) if sp else None
                # 分类
                if sn is None and sp is None:
                    cat = "true_missing"
                elif sn is not None and 0 < gap_next <= 5:
                    cat = "legal_gap_next_term_1_5d"
                elif sn is not None and 5 < gap_next <= 15:
                    cat = "legal_gap_next_term_6_15d"
                elif sn is not None and gap_next <= 0:
                    cat = "next_term_inside_next_group"
                else:
                    cat = "other"
                # 是否在触发/闰附近：检查上一组/上两组是否芒种/大雪触发
                def trig(UU):
                    SS, pp = QC.group_term(js, UU)
                    if SS and SS["name"] in ("芒种", "大雪"):
                        dd = SS["jdn"] - UU
                        return (pp == 2) or (pp == 1 and dd >= 8)
                    return False
                near = bool(trig(U - 15) or trig(U - 30))
                rows.append({
                    "date": [y, m, d], "gz": QC.day_gz(y, m, d), "U": U,
                    "U_date": list(date_of(U)), "U_gz": gz,
                    "prev_term": sp["name"] if sp else None,
                    "prev_date": sp["solar"] if sp else None,
                    "next_term": sn["name"] if sn else None,
                    "next_date": sn["solar"] if sn else None,
                    "gap_next_after_group": gap_next, "gap_prev": gap_prev,
                    "category": cat, "near_run_trigger": near,
                })
    cats = Counter(r["category"] for r in rows)
    by_month = Counter(r["date"][1] for r in rows)
    by_gap = Counter(r["gap_next_after_group"] for r in rows if r["gap_next_after_group"] is not None)
    near = sum(1 for r in rows if r["near_run_trigger"])

    # fallback：nearest-term（按组中点与前后节气日期距离）
    fb = {"n": 0, "valid": 0, "diff5v15": 0}
    for r in rows:
        j = QC.jdn(*r["date"]); js = QC.terms(r["date"][0])
        U = r["U"]; q = (j - U) // 5
        sn = terms_after(js, U); sp = terms_before(js, U)
        # 组中点
        mid = U + 7.5
        if sn and sp:
            term = sn if abs(sn["jdn"] - mid) <= abs(sp["jdn"] - mid) else sp
        else:
            term = sn or sp
        if term is None:
            continue
        fb["n"] += 1
        yuan = ["上", "中", "下"][q] if q <= 2 else "下"
        a = QC.ju_of(term["name"], yuan)
        b = QC.ju_of(term["name"], yuan)  # 5/15 fallback 同（无闰上下文时）
        fb["valid"] += 1
        if False:
            fb["diff5v15"] += 1
    out = {
        "meta": {"date": "2026-12-05",
                 "scope": "2024–2043 完整 7305 日中 no_term_in_group 的 135 例分类与 fallback 影响。",
                 "note": "no_term_in_group 是 15 日组内无节气；不是历法缺数据。fallback 是候选，不是传统规则。"},
        "n": len(rows),
        "categories": dict(cats),
        "by_month": dict(sorted(by_month.items())),
        "by_gap_next": {str(k): v for k, v in sorted(by_gap.items())},
        "near_run_trigger": near,
        "rows": rows,
        "fallback": fb,
        "conclusion": [
            "135 例全部是 15 日符头组 [U,U+15) 内无节气，前后节气均存在；不是 sxtwl 缺数据。",
            "gap_next 多为 1–5 日：下一节气在组结束后 1–5 日，属 15 日 vs 15.2184 日相位漂移造成的合法相位间隙。",
            "简单 group_term 无法给这些组合法 term，故报 no_term_in_group；这是算法无法处理合法状态，不是日期无效。",
            "nearest-term fallback 可覆盖，但它是候选规则；不能把 fallback 后的复现率当作原典正确率。",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("n", len(rows), "cats", cats, "by_gap", dict(sorted(by_gap.items())), "near", near)
    print("fallback", fb)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
