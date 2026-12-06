# -*- coding: utf-8 -*-
"""协纪六等 vs 独立月表（2024-02，70thvictory 通书，冻结盲测） · 2026-12-06

性质：**开放标签的跨版本试点**，不是盲测。
- 六等算法在 2026-12-05 报告中已冻结（tiered_max）；本脚本不调规则。
- 月表是 2024-02 独立通书（现代版本），规则版本与协纪不同；差异不能直接判协纪错。
- 算法/关键词/映射与 2024-01 试点完全相同；未因 01 结果调规则。
- 目的：取得第一份独立月表铺注对照，报告严格复现、忌一致性、冲突与不注/混合率。

输出：research/zeri_month_validate_20261206.json
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, "data", "huangli_2024_02.html")
ADJ = os.path.join(ROOT, "research", "zeri_adjudicator_20261205.json")
OUT = os.path.join(ROOT, "research", "zeri_month_validate_2024_02_20261206.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zeri_sixgrade_20261205 import sixgrade  # noqa: E402

CAT_KW = {
    "祭祀": ["祭祀"],
    "嫁娶": ["嫁娶"],
    "修造动土": ["修造", "動土", "动土", "豎柱", "竖柱", "上樑", "上梁", "蓋屋", "盖屋", "起基", "安門", "安门"],
    "出行": ["出行"],
    "安葬": ["安葬"],
}


def parse_almanac():
    s = open(HTML, encoding="utf-8", errors="ignore").read()
    pat = re.compile(r"2024年2月(\d+)日</a></li><p><span class=\"yi\">宜：</span>(.*?)</p><p><span class=\"ji\">忌：</span>(.*?)</p>", re.S)
    out = {}
    for m in pat.finditer(s):
        day = int(m.group(1))
        yi = set(x for x in re.split(r"\s+", m.group(2).strip()) if x and x != "****")
        ji = set(x for x in re.split(r"\s+", m.group(3).strip()) if x and x != "****")
        out[day] = {"yi": yi, "ji": ji}
    return out


def almanac_label(rec, cat, soft_yushi=False):
    yi, ji = rec["yi"], rec["ji"]
    if any(k in ji for k in ("諸事不宜", "诸事不宜")):
        return "忌"
    y = any(k in yi for k in CAT_KW[cat])
    j = any(k in ji for k in CAT_KW[cat])
    if y and j:
        return "宜忌"
    if y:
        return "宜"
    if j:
        return "忌"
    if soft_yushi and any(k in ji for k in ("餘事勿取", "余事勿取")):
        return "忌"
    return "不注"


def main():
    alm = parse_almanac()
    adj = json.load(open(ADJ, encoding="utf-8"))
    cats = adj["categories"]
    days = [d for d in adj["days_2024"] if d["date"][1] == 2]
    rows = []
    for d in days:
        day = d["date"][2]
        for cat in cats:
            g, out, det = sixgrade(d["shensha"], cats[cat], (False, "max", False))
            a_strict = almanac_label(alm[day], cat, False)
            a_soft = almanac_label(alm[day], cat, True)
            rows.append({"date": d["date"], "gz": d["gz"], "category": cat,
                         "six_grade": g, "six_out": out,
                         "almanac_strict": a_strict, "almanac_soft": a_soft,
                         "yi": sorted(alm[day]["yi"]), "ji": sorted(alm[day]["ji"])})
    def compare(key):
        # 映射：可=宜，不可=忌，混=宜忌；不注为 neutral
        map_out = {"可": "宜", "不可": "忌", "混": "宜忌"}
        exact = 0; conflict = 0; adj_ok = 0; neutral = 0
        conf = defaultdict(int)
        for r in rows:
            ours = map_out[r["six_out"]]
            al = r[key]
            conf[(ours, al)] += 1
            if al == "不注":
                neutral += 1
                continue
            if ours == al:
                exact += 1
            if (ours == "可" and al == "忌") or (r["six_out"] == "不可" and al == "宜"):
                conflict += 1
            # 忌一致性：不可 vs 忌；其余 vs 非忌
            if (r["six_out"] == "不可") == (al == "忌"):
                adj_ok += 1
        n = len(rows)
        return {"n": n, "exact": exact, "exact_rate": round(exact / n, 3),
                "conflict": conflict, "conflict_rate": round(conflict / n, 3),
                "ji_agreement": adj_ok, "ji_agreement_rate": round(adj_ok / n, 3),
                "neutral_almanac": neutral,
                "confusion": {f"{a}|{b}": v for (a, b), v in sorted(conf.items(), key=lambda x: -x[1])}}
    per_cat = {}
    for cat in cats:
        rs = [r for r in rows if r["category"] == cat]
        for key in ("almanac_strict", "almanac_soft"):
            pass
    out = {"meta": {"date": "2026-12-06",
                    "source": HTML,
                    "scope": "2024-01 独立通书 vs 协纪六等 tiered_max；开放标签跨版本试点。",
                    "warning": "不是盲测；现代通书规则版本与协纪不同；差异不直接判协纪错。"},
           "days": len(days), "labels": len(rows),
           "overall_strict": compare("almanac_strict"),
           "overall_soft": compare("almanac_soft"),
           "per_category": {}}
    for cat in cats:
        rs = [r for r in rows if r["category"] == cat]
        def cmp(rs2, key):
            m = {"可": "宜", "不可": "忌", "混": "宜忌"}
            n = len(rs2); exact = conflict = adj = neutral = 0
            conf = defaultdict(int)
            for r in rs2:
                ours = m[r["six_out"]]; al = r[key]
                conf[(ours, al)] += 1
                if al == "不注":
                    neutral += 1; continue
                if ours == al: exact += 1
                if (ours == "宜" and al == "忌") or (ours == "忌" and al == "宜"): conflict += 1
                if (r["six_out"] == "不可") == (al == "忌"): adj += 1
            return {"n": n, "exact": exact, "exact_rate": round(exact / n, 3) if n else None,
                    "conflict": conflict, "conflict_rate": round(conflict / n, 3) if n else None,
                    "ji_agreement": adj, "ji_agreement_rate": round(adj / n, 3) if n else None,
                    "neutral": neutral,
                    "confusion": {f"{a}|{b}": v for (a, b), v in sorted(conf.items(), key=lambda x: -x[1])}}
        out["per_category"][cat] = {"strict": cmp(rs, "almanac_strict"),
                                    "soft": cmp(rs, "almanac_soft"),
                                    "six_dist": dict(Counter(r["six_out"] for r in rs)),
                                    "alm_dist": dict(Counter(r["almanac_strict"] for r in rs))}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("days", len(days), "labels", len(rows))
    print("overall strict", {k: v for k, v in out["overall_strict"].items() if k != "confusion"})
    print("overall soft", {k: v for k, v in out["overall_soft"].items() if k != "confusion"})
    for cat, v in out["per_category"].items():
        print(cat, v["strict"], v["six_dist"], v["alm_dist"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
