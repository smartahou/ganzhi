# -*- coding: utf-8 -*-
"""涉害顺数 v0.3：87 课例与原典参照的配置网格评估 + 8640 状态影响。

不改 v1 的 liuren_nine_20261203 与既有 JSON；只读取课例库并另写结果。
"""
import io
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import liuren_foundations_20261203 as L0
import liuren_nine_20261203 as LN
import liuren_nine_v03 as V3

OUT = os.path.join(ROOT, "research", "liuren_shehai_v03_20261205.json")


def n_of(gz):
    for n in range(60):
        if L0.STEMS[n % 10] == gz[0] and L0.BRANCHES[n % 12] == gz[1]:
            return n
    return None


def sanc_str(t):
    return "".join(t) if t else None


def main():
    cases = json.load(io.open(os.path.join(ROOT, "research", "liuren_kegjing_cases_20261205.json"),
                              encoding="utf-8"))["cases"]
    # 参照：优先原典明载三传，其次天将格三传
    refs = []
    for c in cases:
        ref = c.get("stated_sanc") or c.get("grid_sanc")
        refs.append(ref)
    n_ref = sum(1 for r in refs if r)
    cfgs = V3.make_configs()
    results = []
    for cfg in cfgs:
        match = 0
        match_ref = 0
        diff_states = 0
        by_rule = Counter()
        by_rule_match = Counter()
        mism = []
        for c, ref in zip(cases, refs):
            n = n_of(c["day"]); d = c["d"]
            r = V3.classify_with(cfg, n, d)
            got = sanc_str(r.get("sanc"))
            if got == ref and ref:
                match_ref += 1
            if ref:
                by_rule[r.get("rule")] += 1
                if got == ref:
                    by_rule_match[r.get("rule")] += 1
            elif got == c.get("computed_sanc"):
                match += 1
            if ref and got != ref:
                mism.append({"day": c["day"], "shi": c["shi"], "jiang": c["jiang"],
                             "rule": r.get("rule"), "got": got, "ref": ref,
                             "ke": c.get("ke")})
        # 8640 状态：与 v1 三传比较（v1 原样）
        for n in range(60):
            for d in range(12):
                r1 = LN.classify_nine(n, d)
                r3 = V3.classify_with(cfg, n, d)
                if sanc_str(r1.get("sanc")) != sanc_str(r3.get("sanc")):
                    diff_states += 1
        results.append({
            "config": cfg["name"], "match_ref": match_ref, "n_ref": n_ref,
            "rate_ref": round(match_ref / n_ref, 4) if n_ref else None,
            "diff_states_8640": diff_states,
            "by_rule": dict(by_rule), "by_rule_match": dict(by_rule_match),
            "mismatches": mism[:20],
        })
    results.sort(key=lambda x: (-x["match_ref"], x["diff_states_8640"]))
    payload = {
        "meta": {
            "date": "2026-12-05",
            "source": "《六壬大全》卷七—十课经集 87 例；v0.3 顺数涉害配置网格。",
            "note": "参照=原典明载三传(stated_sanc)或天将格三传(grid_sanc)。v0.3 只改涉害方向与计数约定，其余八门沿用 v1。",
        },
        "n_cases": len(cases), "n_ref": n_ref,
        "results": results,
        "best": results[0] if results else None,
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("n_ref", n_ref)
    for r in results[:8]:
        print(r["config"], "match_ref", r["match_ref"], "/", r["n_ref"],
              "diff8640", r["diff_states_8640"], "by_rule", r["by_rule"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
