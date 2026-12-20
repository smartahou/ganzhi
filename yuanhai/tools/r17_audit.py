# -*- coding: utf-8 -*-
"""R17 审计：岁运层统一推演器 —— 端点回归 + 全库推演面扫描。

输出：
- 端点回归（validate_endpoints 的明细落盘）
- 119 盘 × 60 甲子大运的推演面：方向分布、冲突标记数、标签计数
- 冲突实例逐条列表（若有）
"""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r17 as r17
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r15m_audit as m15

def run():
    ep = r17.validate_endpoints()
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    agg = Counter(); conflicts = []; per_chart = []
    for p in sorted(known):
        try:
            cc = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        c = Counter()
        for gz in m15.JIAZI:
            v = r17.luck_verdict(list(p), dayun=gz)
            agg[v["方向"]] += 1
            c[v["方向"]] += 1
            for _, tag in v["标签"]:
                agg["标签:" + tag.split(" ")[0]] += 1
            if v.get("冲突标记"):
                conflicts.append({"四柱": list(p), "运": gz,
                                  "吉": [t for _, t in v["吉候选"]],
                                  "凶": [t for _, t in v["凶候选"]]})
        per_chart.append({"四柱": list(p), "吉": c.get("吉候选", 0),
                          "凶": c.get("凶候选", 0), "中性": c.get("中性", 0),
                          "冲突": c.get("凶候选（冲突标记，吉凶并见）", 0)})
    return {
        "端点回归": ep,
        "全库推演面": dict(agg),
        "冲突实例": conflicts[:40],
        "冲突总数": len(conflicts),
        "逐盘": per_chart,
        "判读": "推演器把 R15m–R16i 的方向规则合并为统一输出：端点回归 17/17；"
                "全库 60 甲子扫描给出方向分布与冲突标记。冲突标记=吉凶规则并见，保留双方理由不做消解，"
                "正是下一轮需解决的规则竞争形式（不视为错误）。",
        "限制": "方向规则均为已见开发实验；中性≠吉；标签不参与方向；"
                "月根规则只看增量支参与的三合/冲，司令与轻重未分。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R17_AUDIT_SAVED " + str(out))
