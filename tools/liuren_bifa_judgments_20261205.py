# -*- coding: utf-8 -*-
"""从《毕法赋》格例段中抽取“条件→判断”句，建立判断层案例库。

不是排课验证；每条要求同时含条件触发词（如/遇/值/若/占/日）与判断词
（宜/忌/必/主/吉/凶/成/败/升/迁/得/失/病/讼/财/官）。
输出：research/liuren_bifa_judgments_20261205.json
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "liuren_bifa_cases_20261205.json")
OUT = os.path.join(ROOT, "research", "liuren_bifa_judgments_20261205.json")

COND = ["如", "遇", "值", "若", "占", "日", "又", "凡"]
JUDG = ["宜", "忌", "必", "主", "吉", "凶", "成", "敗", "败", "升", "遷", "迁",
        "得", "失", "病", "訟", "讼", "財", "财", "官", "利", "不利", "無疑", "无疑",
        "不畏", "為害", "为害", "反吉", "反凶"]


def sentences(text):
    return [s.strip() for s in re.split(r"[。；;]", text) if s.strip()]


def subcase_name(p):
    # 常见格式：“拱贵格  引从...”“两贵引从天干格  如...”
    m = re.match(r"^([^\s，。]{2,12}格)\s+", p)
    if m:
        return m.group(1)
    m = re.match(r"^([^\s，。]{2,12}格)", p)
    if m:
        return m.group(1)
    return None


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    cases = []
    for law in d["laws"]:
        for pi, p in enumerate(law["paragraphs"]):
            sc = subcase_name(p)
            for s in sentences(p):
                if not any(c in s for c in COND):
                    continue
                if not any(j in s for j in JUDG):
                    continue
                # 去掉过短/纯定义句
                if len(s) < 18:
                    continue
                cases.append({
                    "id": f"BL-{law['num']:03d}-{pi:02d}-{len(cases):03d}",
                    "law_num": law["num"], "law": law["name"],
                    "subcase": sc or f"段{pi+1}",
                    "condition_judgment": s,
                    "example_days": law.get("examples", []),
                    "volume": law.get("volume"), "line": law.get("line"),
                })
    # 统计
    by_law = {}
    for c in cases:
        by_law.setdefault(c["law"], 0)
        by_law[c["law"]] += 1
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《六壬大全》卷十一/十二《毕法赋》；由 liuren_bifa_cases_20261205.json 格例段抽取。",
            "note": "每条是原文‘条件→判断’句，不是已复算盘式；用于判断层规则库，不用于宣称预测准确率。",
        },
        "n_cases": len(cases),
        "n_laws_with_cases": len(by_law),
        "by_law": sorted(by_law.items(), key=lambda kv: -kv[1]),
        "cases": cases,
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("cases", len(cases), "laws", len(by_law))
    for k, v in payload["by_law"][:15]:
        print(v, k)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
