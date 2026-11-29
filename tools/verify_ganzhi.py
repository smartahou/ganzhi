# -*- coding: utf-8 -*-
"""验证干支实际统计（事件数量 / 基础评分 / 历史影响加权）。

统计口径与前端一致：
  - 事件数量：该年干支下的事件条数（默认"扩展探索"模式：非node、非近似、非C、无日期争议）。
  - 基础评分：已评价事件的基础评分总和（母子去重：非独立子事件不重复累计）。
  - 历史影响加权：已评估权重且已评价事件的 base×weight 总和（同去重）。
只报告实际数值，不调整任何评价或权重。重点打印丙午、丁未。
"""
import json
from collections import defaultdict

d = json.load(open("events.sample.json", encoding="utf-8"))
E = d["events"]
idset = {e["id"] for e in E}


def eligible(e):
    return (e.get("kind") != "node" and e.get("date_kind") != "approx"
            and e.get("evidence_grade") != "C" and not (e.get("disputes") or {}).get("date"))


def is_dup(e):
    p = e.get("parent_event_id")
    return bool(p and p in idset and not e.get("independent_node"))


agg = defaultdict(lambda: {"n": 0, "base": 0, "baseN": 0, "wsum": 0, "wN": 0})
for e in E:
    if not eligible(e):
        continue
    gz = e["ganzhi"].get("year")
    if not gz:
        continue
    a = agg[gz]
    a["n"] += 1
    s = e["evaluation"].get("score")
    dup = is_dup(e)
    if s is not None and not dup:
        a["base"] += s
        a["baseN"] += 1
        w = e.get("impact_weight")
        if w is not None:
            a["wsum"] += s * w
            a["wN"] += 1

# 全库汇总
tot = {"n": 0, "base": 0, "wsum": 0}
for a in agg.values():
    tot["n"] += a["n"]; tot["base"] += a["base"]; tot["wsum"] += a["wsum"]
print("全库(扩展探索口径): 事件 %d | 基础评分总和 %+d | 影响加权总和 %+d" % (tot["n"], tot["base"], tot["wsum"]))
assessed = sum(1 for e in E if e.get("impact_weight") is not None)
print("权重已评估 %d 条 / 待评估 %d 条" % (assessed, len(E) - assessed))
print()


def show(gz):
    a = agg.get(gz, {"n": 0, "base": 0, "baseN": 0, "wsum": 0, "wN": 0})
    avgB = (a["base"] / a["baseN"]) if a["baseN"] else 0
    avgW = (a["wsum"] / a["wN"]) if a["wN"] else 0
    print("【%s】事件 %d | 基础评分 %+d (均值 %+.2f, 有效%d) | 影响加权 %+d (均值 %+.2f, 有效%d)"
          % (gz, a["n"], a["base"], avgB, a["baseN"], a["wsum"], avgW, a["wN"]))
    for e in E:
        if e["ganzhi"].get("year") == gz and eligible(e):
            s = e["evaluation"].get("score")
            w = e.get("impact_weight")
            dup = " [母子去重]" if is_dup(e) else ""
            wd = (s * w) if (s is not None and w is not None) else None
            print("   %s | %s | score %s | 权重 %s | 加权 %s%s"
                  % (e["id"], e["name"][:20], s, w, wd, dup))
    print()


for gz in ["丙午", "丁未"]:
    show(gz)

print("=== 其他偏高/偏低样本（影响加权口径前/后若干，供对照，非结论） ===")
rank = sorted(agg.items(), key=lambda kv: kv[1]["wsum"])
print("影响加权最低 5 个干支:")
for gz, a in rank[:5]:
    print("   %s: n=%d 基础%+d 加权%+d" % (gz, a["n"], a["base"], a["wsum"]))
print("影响加权最高 5 个干支:")
for gz, a in rank[-5:]:
    print("   %s: n=%d 基础%+d 加权%+d" % (gz, a["n"], a["base"], a["wsum"]))
