# -*- coding: utf-8 -*-
"""六壬赴任/前程：可执行判断算法与阶段审计（2026-12-07，批次 r6）

只做一个事项：赴任/前程成否。
输入只用盘式+事项+冻结规则；标签用 semantic60 人工主判断（pos/neg/mixed）。
这是内部 dry run，不是盲测；B5 需 Claude 独立预测。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(ROOT, "research", "liuren_prediction_time_audit_20261206.json")
OUT = os.path.join(ROOT, "research", "liuren_furen_20261207_v2.json")

LIUQIN_NORM = {
    "官": "官", "鬼": "官", "官鬼": "官",
    "父": "父", "父母": "父",
    "子": "子", "子孙": "子", "子孫": "子",
    "兄": "兄", "兄弟": "兄",
    "财": "财", "財": "财", "妻": "财", "妻财": "财", "妻財": "财",
}


def norm_liuqin(x):
    return LIUQIN_NORM.get(x, x)

MA = {"申": "寅", "子": "寅", "辰": "寅",
      "寅": "申", "午": "申", "戌": "申",
      "巳": "亥", "酉": "亥", "丑": "亥",
      "亥": "巳", "卯": "巳", "未": "巳"}


def features(chart):
    sanc = chart.get("sanc") or {}
    vals = list(sanc.values())
    branches = [s["branch"] for s in vals]
    liu = [norm_liuqin(s["liuqin"]) for s in vals]
    day = chart.get("day_gz") or ""
    day_branch = day[-1] if day else None
    ma = MA.get(day_branch)
    return {
        "n_sanc": len(vals),
        "raw_liuqin": [s["liuqin"] for s in vals],
        "norm_liuqin": liu,
        "guan": "官" in liu,
        "fu": "父" in liu,
        "cai": "财" in liu,
        "zi": "子" in liu,
        "xiong": "兄" in liu,
        "guan_kong": any(s["kong"] for s in vals if norm_liuqin(s["liuqin"]) == "官"),
        "fu_kong": any(s["kong"] for s in vals if norm_liuqin(s["liuqin"]) == "父"),
        "ma": ma,
        "ma_present": ma in branches if ma else False,
        "mo_branch": sanc.get("末", {}).get("branch"),
        "mo_home": (sanc.get("末", {}).get("branch") == day_branch) if day_branch else None,
        "day_branch": day_branch
    }


def rule(f):
    # 候选规则：官/父母为职位/文书；驿马为赴任；子孙克官；财生官。
    if f["n_sanc"] < 3:
        return "reject", "盘式不全"
    if not f["guan"] and not f["fu"]:
        return "reject", "官/父母皆不现"
    if f["guan_kong"]:
        return "neg", "官空"
    if f["zi"] and not f["cai"]:
        return "neg", "子孙克官且无财通关"
    if f["fu_kong"]:
        return "neg", "父母（文书）空"
    if f["ma_present"] and (f["guan"] or f["fu"]):
        return "pos", "驿马动+官/文书"
    if f["cai"] and f["guan"]:
        return "pos", "财生官"
    if f["fu"] and not f["fu_kong"]:
        return "pos", "文书不空"
    return "uncertain", "无明确成/不成条件"


def main():
    d = json.load(open(AUD, encoding="utf-8"))
    items = [it for it in d["items"] if it["matter"] == "前程"]
    rows = []
    for it in items:
        f = features(it["chart"])
        pred, reason = rule(f)
        rows.append({"cid": it["cid"], "label": it["manual_label"],
                     "pred": pred, "reason": reason, "features": f,
                     "sanc": it["chart"].get("sanc")})
    # 评估
    def ev(sub, labels):
        ok = [(r["pred"], r["label"]) for r in sub if r["label"] in labels]
        if not ok:
            return {"n": 0}
        acc = sum(1 for p, y in ok if p == y) / len(ok)
        return {"n": len(ok), "acc": acc,
                "confusion": {f"{y}|{p}": sum(1 for pp, yy in ok if pp == p and yy == y)
                              for y in labels for p in set([r["pred"] for r in sub])}}
    # 3 类：把 reject/uncertain 当第三类
    three = ev(rows, ["pos", "neg", "mixed"])
    # 二分类：只评 pos/neg，且预测非 reject/uncertain
    bin_rows = [r for r in rows if r["label"] in ("pos", "neg") and r["pred"] in ("pos", "neg")]
    binary = ev(bin_rows, ["pos", "neg"])
    coverage = len(bin_rows) / len([r for r in rows if r["label"] in ("pos", "neg")]) if rows else None
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r6",
                 "matter": "赴任/前程成否", "n_items": len(rows),
                 "scope": "只用盘式+事项+冻结规则；内部 dry run，不是盲测。",
                 "warning": "规则是候选，不是完整原典；标签是人工主判断，不是实际应验。"},
        "algorithm": {
            "类神": "官鬼=职位；父母=文书/任命；驿马=赴任；财=生官；子孙=克官",
            "步骤": ["盘式完整", "官/父母是否现", "空亡", "驿马", "财/子孙", "成/不成/不确定/拒判"],
            "rule": "官空→neg；子孙克官无财→neg；父母空→neg；驿马+官/文→pos；财生官→pos；文书不空→pos；否则 uncertain/reject"
        },
        "rows": rows,
        "eval_three": three,
        "eval_binary": binary,
        "coverage": coverage,
        "stage_audit": {
            "n": len(rows),
            "sanc_incomplete": sum(1 for r in rows if r["features"]["n_sanc"] < 3),
            "guan_absent": sum(1 for r in rows if not r["features"]["guan"]),
            "reject": sum(1 for r in rows if r["pred"] == "reject"),
            "uncertain": sum(1 for r in rows if r["pred"] == "uncertain"),
            "guan_kong": sum(1 for r in rows if r["features"]["guan_kong"]),
            "ma_present": sum(1 for r in rows if r["features"]["ma_present"])
        },
        "findings": [
            "前程/科试样本小，mixed 多；算法覆盖率与准确率都受限。",
            "官鬼不现/盘式不全时拒判是必要的；不能强行吉凶。",
            "驿马+官/文、财生官、文书不空是候选成条件；官空/子孙克官是候选不成条件。",
            "这是 dry run，不是 B5；B5 需 Claude 独立预测并分阶段评分。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("n", len(rows), "three", three, "binary", binary, "coverage", coverage)
    print("stage", out["stage_audit"])
    for r in rows:
        print(r["cid"], r["label"], r["pred"], r["reason"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
