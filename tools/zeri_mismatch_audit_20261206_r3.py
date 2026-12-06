# -*- coding: utf-8 -*-
"""择日月表失配审计（2024-01/02）· 2026-12-06（批次 r3）

不调六等规则；只把已冻结的 sixgrade 输出与独立通书铺注逐日对照，
把失配分为：优先级/裁决、硬神煞阻断、基线无吉、单/混、通书不注、无识别神煞、其他。
开放标签；2024-01/02 已用于测试，不得再当独立验证。
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zeri_sixgrade_20261205 import sixgrade  # noqa: E402
from zeri_month_validate_20261206 import CAT_KW, almanac_label  # noqa: E402

ADJ = os.path.join(ROOT, "research", "zeri_adjudicator_20261205.json")
OUT = os.path.join(ROOT, "research", "zeri_mismatch_audit_20261206_r3.json")


def parse_month(path, year, month):
    s = open(path, encoding="utf-8", errors="ignore").read()
    pat = re.compile(r"%d年%d月(\d+)日</a></li><p><span class=\"yi\">宜：</span>(.*?)</p><p><span class=\"ji\">忌：</span>(.*?)</p>" % (year, month), re.S)
    out = {}
    for m in pat.finditer(s):
        day = int(m.group(1))
        yi = set(x for x in re.split(r"\s+", m.group(2).strip()) if x and x != "****")
        ji = set(x for x in re.split(r"\s+", m.group(3).strip()) if x and x != "****")
        out[day] = {"yi": yi, "ji": ji}
    return out


def classify(ours, alm, det):
    if alm == "不注":
        if ours == "宜":
            return "almanac_omission_yi"
        if ours == "忌":
            return "almanac_omission_ji"
        return "almanac_omission_mixed"
    if ours == alm:
        return "match"
    hard = det.get("hard") or []
    yi = det.get("yi") or []
    ji = det.get("ji") or []
    if hard and alm == "宜":
        return "hard_shensha_blocks"
    if hard and alm in ("忌", "宜忌") and ours in ("宜", "宜忌"):
        return "hard_not_enough"
    if yi and ji:
        return "priority_conflict"
    if det.get("base_out") == "不可" and not yi:
        return "baseline_no_yi"
    if ours == "宜" and alm in ("忌", "宜忌") and not ji:
        return "missing_negative_rule"
    if ours == "忌" and alm in ("宜", "宜忌") and not yi:
        return "missing_positive_rule"
    if ours == "宜忌" and alm != "宜忌":
        return "category_baseline_mixed" if not ji else "mixed_vs_single"
    if alm == "宜忌" and ours != "宜忌":
        return "single_vs_mixed"
    if not yi and not ji:
        return "no_recognized_shensha"
    return "other"


def audit_month(adj, year, month, html):
    alm = parse_month(html, year, month)
    cats = adj["categories"]
    days = [d for d in adj["days_2024"] if d["date"][1] == month]
    rows = []
    for d in days:
        day = d["date"][2]
        if day not in alm:
            continue
        for cat in cats:
            g, out, det = sixgrade(d["shensha"], cats[cat], (False, "max", False))
            ours = {"可": "宜", "不可": "忌", "混": "宜忌"}[out]
            a = almanac_label(alm[day], cat, True)
            typ = classify(ours, a, det)
            rows.append({"date": d["date"], "gz": d["gz"], "category": cat,
                         "ours": ours, "almanac": a, "type": typ,
                         "hard": det.get("hard") or [], "yi": det.get("yi") or [],
                         "ji": det.get("ji") or [], "base_out": det.get("base_out"),
                         "alm_yi": sorted(alm[day]["yi"]), "alm_ji": sorted(alm[day]["ji"])})
    n = len(rows)
    types = Counter(r["type"] for r in rows)
    mism = [r for r in rows if r["type"] != "match"]
    per_cat = {}
    for cat in cats:
        rs = [r for r in rows if r["category"] == cat]
        per_cat[cat] = {"n": len(rs), "mismatch": sum(1 for r in rs if r["type"] != "match"),
                        "types": dict(Counter(r["type"] for r in rs if r["type"] != "match"))}
    samples = {}
    for typ in types:
        if typ == "match":
            continue
        rs = [r for r in mism if r["type"] == typ][:4]
        samples[typ] = [{"date": r["date"], "gz": r["gz"], "category": r["category"],
                         "ours": r["ours"], "alm": r["almanac"],
                         "hard": r["hard"], "yi": r["yi"], "ji": r["ji"],
                         "alm_yi": r["alm_yi"][:12], "alm_ji": r["alm_ji"][:12]} for r in rs]
    return {"year": year, "month": month, "days": len(days), "labels": n,
            "mismatch": len(mism), "mismatch_rate": len(mism) / n if n else None,
            "types": dict(types), "per_category": per_cat, "samples": samples}


def main():
    adj = json.load(open(ADJ, encoding="utf-8"))
    out = {"meta": {"date": "2026-12-06", "batch": "20261206_r3",
                    "scope": "2024-01/02 现代通书 vs 协纪六等 tiered_max；开放标签失配审计。",
                    "warning": "不是盲测；两月已用于测试，不得再当独立验证；不据此调六等规则。",
                    "classifier": "基于 sixgrade detail 的启发式分类；samples 供人工复核。"},
           "months": {}}
    for m, fn in ((1, "huangli_2024_01.html"), (2, "huangli_2024_02.html")):
        out["months"][m] = audit_month(adj, 2024, m, os.path.join(ROOT, "data", fn))
    # 合并
    all_types = Counter()
    for m in out["months"].values():
        all_types.update(m["types"])
    out["combined"] = {"types": dict(all_types),
                       "mismatch": sum(m["mismatch"] for m in out["months"].values()),
                       "labels": sum(m["labels"] for m in out["months"].values())}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    for m, v in out["months"].items():
        print("month", m, "labels", v["labels"], "mismatch", v["mismatch"], "rate", round(v["mismatch_rate"], 3))
        print("  types", v["types"])
    print("combined", out["combined"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
