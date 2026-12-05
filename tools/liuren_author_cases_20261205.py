# -*- coding: utf-8 -*-
"""六壬《课经》作者判断案例分类 v0.1 · 2026-12-05

从 87 条课经案例中抽取含判断/课体评语的 62 条，并进一步分类：
  hypothetical   假设例（假如/设/或问）
  possibly_real  可能真实占验（占/验/果/后 + 天将盘）
  complete       有日/时/将 + 三传（stated 或 grid） + 天将
  law_example    法条/课体说明（为...课/曰...课）
  judgment_text  其他有判断词者
输出独立文件，不覆盖 Claude 的 liuren_shehai_v03 JSON。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "research", "liuren_kegjing_cases_20261205.json")
OUT = os.path.join(ROOT, "research", "liuren_author_cases_20261205.json")

MARKERS = ["主", "宜", "忌", "吉", "凶", "病", "讼", "婚", "财", "官", "迁",
           "失", "忧", "喜", "祸", "福", "孕", "顺", "逆", "成", "败", "利", "害",
           "得", "退", "安", "危", "贵", "贱", "荣", "衰", "可", "难", "易"]


def classify(c, text, tags):
    s = text
    if any(k in s for k in ("假如", "设问", "假设", "或问")):
        return "hypothetical"
    if any(k in s for k in ("占", "验", "果", "后")) and c.get("grid_jiang"):
        return "possibly_real"
    if (c.get("stated_sanc") or c.get("grid_sanc")) and c.get("grid_jiang"):
        return "complete"
    if ("为" in s and "课" in s) or ("曰" in s and "课" in s):
        return "law_example"
    return "judgment_text"


def main():
    payload = json.load(open(CASES, encoding="utf-8"))
    cases = payload["cases"]
    out = []
    for c in cases:
        s = c.get("sentence") or ""
        if not s:
            continue
        tags = sorted({m for m in MARKERS if m in s})
        ke_def = ("课" in s and any(k in s for k in ("为", "曰", "主", "吉", "凶", "顺", "逆")))
        if not tags and not ke_def:
            continue
        ctype = classify(c, s, tags)
        out.append({
            "case_id": f"{c.get('volume')}|{c.get('ke')}|{c.get('day')}|{c.get('shi')}|{c.get('jiang')}",
            "volume": c.get("volume"), "ke": c.get("ke"),
            "day": c.get("day"), "shi": c.get("shi"), "jiang": c.get("jiang"),
            "d": c.get("d"),
            "computed_sanc": c.get("computed_sanc"), "stated_sanc": c.get("stated_sanc"),
            "grid_sanc": c.get("grid_sanc"), "grid_jiang": c.get("grid_jiang"),
            "author_text": s[:320],
            "judgment_tags": tags,
            "judgment_type": "situational" if tags else "ke_definition",
            "case_type": ctype,
        })
    counts = Counter(x["case_type"] for x in out)
    payload_out = {
        "meta": {"date": "2026-12-05",
                 "source": "《六壬大全》卷七—卷十课经集；liuren_kegjing_cases_20261205.json。",
                 "scope": "62条有判断/课体评语案例的分类；不是盲测集。",
                 "warning": "多数为法条/课体说明，不是带所问事项与结果的真占验；不能把62条当30条真占验盲测集。"},
        "n": len(out), "counts": dict(counts), "cases": out,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload_out, f, ensure_ascii=False, indent=1, default=str)
    print("n", len(out), counts)
    for k in counts:
        ex = [x for x in out if x["case_type"] == k][:2]
        print(k, [(x["ke"], x["day"], x["shi"], x["jiang"], x["author_text"][:50]) for x in ex])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
