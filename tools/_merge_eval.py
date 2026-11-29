# -*- coding: utf-8 -*-
"""合并各批历史影响权重评估到 tools/impact_weights.json。
规则：主文件已有 id 保留不覆盖；批次文件只补充缺失 id。
"""
import json, glob, os

BASE = "tools/impact_weights.json"
base = {}
if os.path.exists(BASE):
    base = json.load(open(BASE, encoding="utf-8"))

added = 0
for f in sorted(glob.glob("tools/_eval_parts/batch_*.json")):
    part = json.load(open(f, encoding="utf-8"))
    for k, v in part.items():
        # 仅补充主文件中缺失或仍为 null（待评估）的条目；已有非 null 评估不覆盖。
        if k not in base or base[k].get("weight") is None:
            if base.get(k, {}).get("weight") != v.get("weight") or k not in base:
                base[k] = v
                added += 1

json.dump(base, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("主文件现有条目:", len(base), " 本次新增:", added)
print("权重分布:", {w: sum(1 for v in base.values() if v.get("weight") == w) for w in (5,4,3,2,None)})
