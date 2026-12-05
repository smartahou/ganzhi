# -*- coding: utf-8 -*-
"""奇门 2024–2043 覆盖审计：7305 日 vs 旧 6596 日 · 2026-12-05

旧 5/15 比较用 for d in range(1,29)，分母 6596。
2024–2043 共 20 个公历年：15 平年 + 5 闰年 = 15*365+5*366 = 7305 日。
本脚本逐日跑完整日历，统计：
  - 总日数 7305；
  - 5 日闰/15 日闰各自有效局数、无局错误类型；
  - 旧 28 日循环的 6720 与 6596 的差；
  - 5 vs 15 的差异率（分母分别用 7305 与有效日）。
输出：research/qimen_coverage_20261205.json
"""
import calendar
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_coverage_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

from qimen_continuous_20261205 import state  # noqa: E402


def run_years(y0, y1, max_day=31):
    total = 0
    valid5 = valid15 = 0
    err5 = Counter(); err15 = Counter()
    diff = 0; both = 0
    samples = []
    for y in range(y0, y1 + 1):
        for m in range(1, 13):
            last = calendar.monthrange(y, m)[1] if max_day >= 31 else max_day
            for d in range(1, last + 1):
                total += 1
                try:
                    a = state(y, m, d, run_len=5, threshold=8)
                    b = state(y, m, d, run_len=15, threshold=8)
                except Exception as e:
                    err5[type(e).__name__] += 1; err15[type(e).__name__] += 1
                    continue
                if "ju" in a:
                    valid5 += 1
                else:
                    err5[a.get("error", "unknown")] += 1
                if "ju" in b:
                    valid15 += 1
                else:
                    err15[b.get("error", "unknown")] += 1
                if "ju" in a and "ju" in b:
                    both += 1
                    if a["ju"] != b["ju"] or a["dun"] != b["dun"]:
                        diff += 1
                        if len(samples) < 20:
                            samples.append({"date": [y, m, d], "gz": a["gz"],
                                            "s5": {k: a.get(k) for k in ("jie", "yuan", "ju", "dun", "mode")},
                                            "s15": {k: b.get(k) for k in ("jie", "yuan", "ju", "dun", "mode")}})
    return {"years": [y0, y1], "total": total, "valid5": valid5, "valid15": valid15,
            "both": both, "diff": diff, "diff_rate_total": round(diff / total, 4) if total else None,
            "diff_rate_valid": round(diff / both, 4) if both else None,
            "err5": dict(err5), "err15": dict(err15), "samples": samples}


def main():
    full = run_years(2024, 2043, 31)
    old = run_years(2024, 2043, 28)
    out = {
        "meta": {"date": "2026-12-05",
                 "scope": "2024–2043 完整日历覆盖；5/15 日闰；旧 28 日循环对照。",
                 "note": "7305 = 15*365 + 5*366；旧 6720 = 20*12*28；6596 = 6720 - 124 个无局日；709 = 585（29–31日）+124。"},
        "full": full,
        "old_28day": old,
        "breakdown": {
            "total_7305": full["total"],
            "old_loop_28": old["total"],
            "days_29_31": full["total"] - old["total"],
            "old_valid": old["valid5"],
            "old_errors": old["total"] - old["valid5"],
            "missing_709": full["total"] - old["valid5"],
            "explained_585_124": (full["total"] - old["total"]) + (old["total"] - old["valid5"]),
            "full_errors": full["total"] - full["valid5"],
        },
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print("full", {k: v for k, v in full.items() if k not in ("samples",)})
    print("old", {k: v for k, v in old.items() if k not in ("samples",)})
    print("breakdown", out["breakdown"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
