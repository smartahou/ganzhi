# -*- coding: utf-8 -*-
"""历史影响加权的覆盖率/同一批样本加权前后对比/独立节点归属核验。"""
import json, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(os.path.dirname(HERE), "events.sample.json"), encoding="utf-8"))
E = d["events"]
total = len(E)
idset = set(e["id"] for e in E)

missing = [e["id"] for e in E if "impact_weight" not in e]
print("缺少 impact_weight 键的事件数:", len(missing), missing[:20])

def wv(e):
    return e.get("impact_weight")

w_ok = [e for e in E if wv(e) is not None]
sc_ok = [e for e in E if (e.get("evaluation") or {}).get("score") is not None]
indep = [e for e in E if e.get("independent_node")]
nodes = [e for e in E if e.get("kind") == "node"]
dup = [e for e in E if e.get("parent_event_id") and e["parent_event_id"] in idset and not e.get("independent_node")]
S = [e for e in E if (e.get("evaluation") or {}).get("score") is not None
     and wv(e) is not None
     and not (e.get("parent_event_id") and e["parent_event_id"] in idset and not e.get("independent_node"))]

base_before = sum(e["evaluation"]["score"] for e in S)
weighted_after = sum(e["evaluation"]["score"] * int(wv(e)) for e in S)

wt = Counter(wv(e) for e in E)
print("=== 覆盖率 ===")
print("全库事件总数:", total)
print("历史影响权重非空:", len(w_ok), " 覆盖率: %.1f%%" % (100.0*len(w_ok)/total))
print("基础评分 score 非空:", len(sc_ok), " 覆盖率: %.1f%%" % (100.0*len(sc_ok)/total))
print("权重分布(1-5):", {w: wt.get(w,0) for w in [5,4,3,2,1]}, " null:", wt.get(None,0))
print()
print("=== 母子去重与独立节点 ===")
print("节点类型事件(kind=node):", len(nodes))
print("独立节点(independent_node=True) 进入统计:", len(indep))
for e in indep:
    print("   ", e["id"], e["name"][:28], "| parent=", e.get("parent_event_id"), "| weight=", wv(e), "| score=", e["evaluation"]["score"])
print("被去重排除的非独立子事件:", len(dup))
for e in dup:
    print("   ", e["id"], e["name"][:28], "| parent=", e.get("parent_event_id"), "| weight=", wv(e))
print()
print("=== 同一批样本 加权前后对比 ===")
print("有效样本量(score已评 & 权重非空 & 非重复子事件):", len(S))
print("加权前 基础评分总和 Sum(score)        =", base_before)
print("加权后 Sum(score*weight)             =", weighted_after)
print("净变化:", weighted_after - base_before)
pos = [e for e in S if e["evaluation"]["score"] > 0]
neg = [e for e in S if e["evaluation"]["score"] < 0]
neu = [e for e in S if e["evaluation"]["score"] == 0]
for tag, lst in [("正面(score>0)", pos), ("中性(score=0)", neu), ("负面(score<0)", neg)]:
    b = sum(e["evaluation"]["score"] for e in lst)
    w = sum(e["evaluation"]["score"]*int(wv(e)) for e in lst)
    print("  %s: 条数=%d  加权前=%d  加权后=%d" % (tag, len(lst), b, w))
