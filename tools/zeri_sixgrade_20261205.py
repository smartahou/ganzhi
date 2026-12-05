# -*- coding: utf-8 -*-
"""协纪六等裁决 v0.1：恢复原典六等，替代 strict/dejie/zhuanji · 2026-12-05

原典（《协纪辨方书》卷10，平/收日条后）：
  “除建破等日条例简易及专忌之日无庸分别外，余分为六等：
   上吉足胜凶，从宜不从忌；
   上次吉足抵凶，遇德从宜不从忌，不遇从宜亦从忌；
   中等吉不抵凶，遇德则吉胜从宜不从忌，不遇从忌不从宜；
   中次凶胜于吉，遇德始相抵从宜亦从忌，不遇从忌不从宜；
   其下凶又逢凶，遇德从忌不从宜，不遇诸事皆忌；
   最下凶叠大凶，遇德仍诸事皆忌。”

本程序把六等实现为“吉力 G / 凶力 X / 遇德 D”的三元判定，输出 可 / 混 / 不可。
G/X 的权重是研究者设定的候选方案（tiered/equal/de_heavy；max/sum），不是原典数值；
原典只给六等次序与遇德规则。所有结果标为“候选形式化”。

输入：research/zeri_adjudicator_20261205.json（2024 日课与 strict 判定）
输出：research/zeri_sixgrade_20261205.json
"""
import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADJ = os.path.join(ROOT, "research", "zeri_adjudicator_20261205.json")
OUT = os.path.join(ROOT, "research", "zeri_sixgrade_20261205.json")

DE = {"天德", "月德", "月德合", "天赦", "天愿"}
G_TIER = {
    "天德": 3, "月德": 3, "天赦": 3, "天愿": 3,
    "月德合": 2, "月恩": 2, "四相": 2, "时德": 2,
    "三合": 2, "六合": 2, "天喜": 2,
    "开": 1, "成": 1, "除": 1, "危": 1, "定": 1, "母仓": 1,
}
X_TIER = {
    "月建": 4, "月破": 4,
    "月煞": 3, "月厌": 3, "月害": 3, "四废": 3, "五墓": 3, "往亡": 3,
    "复日": 2, "平": 2, "收": 2, "闭": 2,
    "建": 4, "破": 4,
}
GRADES = ["上吉", "上次吉", "中等", "中次", "其下", "最下"]
OUTCOMES = ["可", "混", "不可"]


def weight(x, table, equal=False):
    if equal:
        return 1
    return table.get(x, 1)


def combine(vals, mode):
    if not vals:
        return 0
    if mode == "max":
        return max(vals)
    return sum(vals)


def sixgrade(ss, cat, scheme):
    """返回 (grade, outcome, detail)。scheme=(equal,max|sum,de_heavy)"""
    equal, mode, de_heavy = scheme
    yi = set(cat["yi"]) & set(ss)
    ji = set(cat["ji"]) & set(ss)
    hard = ji & (set(cat["unneutral"]) | {"月建", "月破", "建", "破"})
    G = combine([weight(x, G_TIER, equal) for x in yi], mode)
    X = combine([weight(x, X_TIER, equal) for x in ji], mode)
    D = bool(DE & set(ss))
    if de_heavy and D:
        G += 2
    delta = G - X
    if delta >= 2:
        grade = "上吉"
    elif delta == 1:
        grade = "上次吉"
    elif delta == 0:
        grade = "中等"
    elif delta == -1:
        grade = "中次"
    elif delta == -2:
        grade = "其下"
    else:
        grade = "最下"
    if grade == "上吉":
        out = "可"
    elif grade == "上次吉":
        out = "可" if D else "混"
    elif grade == "中等":
        out = "可" if D else "不可"
    elif grade == "中次":
        out = "混" if D else "不可"
    else:
        out = "不可"
    # 专忌覆盖：从宜档仍注忌 → 宜+忌（混）；从忌档仍不可。不是一律“不可”。
    base_out = out
    if hard:
        out = "混" if base_out in ("可", "混") else "不可"
    return grade, out, {"G": G, "X": X, "D": D, "hard": sorted(hard),
                        "base_out": base_out, "yi": sorted(yi), "ji": sorted(ji)}


def jaccard(sets):
    pairs = {}
    keys = list(sets)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = sets[keys[i]], sets[keys[j]]
            u = len(a | b)
            pairs[f"{keys[i]}|{keys[j]}"] = round(len(a & b) / u, 3) if u else None
    vals = [v for v in pairs.values() if v is not None]
    return {"pairwise": pairs, "mean": round(sum(vals) / len(vals), 3) if vals else None}


def main():
    adj = json.load(open(ADJ, encoding="utf-8"))
    cats = adj["categories"]
    days = adj["days_2024"]
    schemes = {
        "tiered_max": (False, "max", False),
        "tiered_sum": (False, "sum", False),
        "equal_max": (True, "max", False),
        "equal_sum": (True, "sum", False),
        "de_heavy_max": (False, "max", True),
    }
    out = {"meta": {"date": "2026-12-05", "source": "协纪卷10六等原文 + 2024日课",
                    "scope": "六等候选形式化；G/X权重为研究者设定，不是原典数值",
                    "warning": "不作现实吉凶预测；只比较规则结构与事项分辨率。"},
           "six_grades_text": "上吉足胜凶从宜不从忌；上次吉足抵凶遇德从宜不从忌不遇从宜亦从忌；中等吉不抵凶遇德从宜不从忌不遇从忌不从宜；中次凶胜于吉遇德从宜亦从忌不遇从忌不从宜；其下凶又逢凶遇德从忌不从宜不遇诸事皆忌；最下凶叠大凶遇德仍诸事皆忌。",
           "schemes": {}}

    for sname, scheme in schemes.items():
        recs = []
        for d in days:
            ss = d["shensha"]
            row = {"date": d["date"], "gz": d["gz"], "jianchu": d["jianchu"],
                   "shensha": ss, "six": {}}
            for cat in cats:
                g, o, det = sixgrade(ss, cats[cat], scheme)
                row["six"][cat] = {"grade": g, "outcome": o, "detail": det,
                                   "strict": d["verdicts"][cat]["strict"]}
            recs.append(row)
        # outcome distribution
        dist = {cat: dict(Counter(r["six"][cat]["outcome"] for r in recs)) for cat in cats}
        # same-day flip
        mixed = sum(1 for r in recs if len({r["six"][c]["outcome"] for c in cats}) > 1)
        # Jaccard of 可 sets
        yes_sets = {cat: {tuple(r["date"]) for r in recs if r["six"][cat]["outcome"] == "可"} for cat in cats}
        jac = jaccard(yes_sets)
        # compare strict
        cmp = {}
        for cat in cats:
            six_yes = {tuple(r["date"]) for r in recs if r["six"][cat]["outcome"] == "可"}
            six_mix = {tuple(r["date"]) for r in recs if r["six"][cat]["outcome"] == "混"}
            strict_yes = {tuple(r["date"]) for r in recs if r["six"][cat]["strict"]}
            cmp[cat] = {
                "six_yes": len(six_yes), "six_mix": len(six_mix), "strict_yes": len(strict_yes),
                "six_yes_strict_no": len(six_yes - strict_yes),
                "six_no_strict_yes": len(strict_yes - six_yes),
                "six_mix_strict_yes": len(six_mix & strict_yes),
            }
        out["schemes"][sname] = {
            "outcome_distribution": dist,
            "same_day_flip_days": mixed,
            "same_day_flip_rate": round(mixed / len(recs), 4),
            "jaccard": jac,
            "compare_strict": cmp,
        }

    # 从重 vs 从多
    a = out["schemes"]["tiered_max"]
    b = out["schemes"]["tiered_sum"]
    out["congzhong_vs_congduo"] = {
        "note": "tiered_max=从重（取最重神），tiered_sum=从多（累加）。原典只说各从重论，未给统一加法公式。",
        "max_flip": a["same_day_flip_rate"], "sum_flip": b["same_day_flip_rate"],
        "max_jaccard": a["jaccard"]["mean"], "sum_jaccard": b["jaccard"]["mean"],
    }

    # 与 strict 的 Jaccard 对照
    strict_jac = 0.457  # 旧报告 strict 五类平均
    out["jaccard_comparison"] = {
        "strict_mean": strict_jac,
        "six_tiered_max": a["jaccard"]["mean"],
        "six_tiered_sum": b["jaccard"]["mean"],
        "six_equal_max": out["schemes"]["equal_max"]["jaccard"]["mean"],
        "six_equal_sum": out["schemes"]["equal_sum"]["jaccard"]["mean"],
        "six_de_heavy": out["schemes"]["de_heavy_max"]["jaccard"]["mean"],
    }

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)

    print(json.dumps(out["schemes"], ensure_ascii=False, indent=1, default=str)[:6000])
    print("jaccard comparison", out["jaccard_comparison"])
    print("congzhong", out["congzhong_vs_congduo"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
