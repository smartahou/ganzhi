# -*- coding: utf-8 -*-
"""撤销本轮 404 条模板式升级（2026-06-16）— 修正版。

识别标志：notes / add_notes 中含 "等级复评A(2026-06-16)" 且含 "年精度原文支撑"。

A. new_events 中 250 条模板记录：
   - grade 恢复 "B"
   - 原有 primary 来源 verified 恢复 False（T4 曾把它们从 False 改为 True）
   - 移除 verification.checks 中模板条目
   - 移除 notes 尾部的模板复评说明（截断到 marker 之前）
B. patches 中 set_grade="A" 且 add_notes 含 "年精度原文支撑" 的模板 patch（154 条 + EVT-0275 第二条）：
   - 整条删除
   - 保留 EVT-0275 第一条（set_grade None，去重合并补证维持B）
C. EVT-0040 的 set_grade="A" patch（若尚存）：整条删除（错误引用《史记·滑稽列传》《汉书·匈奴列传》）

运行后删除自身。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "main_augment.json")
with open(P, encoding="utf-8") as f:
    d = json.load(f)

MARK = "等级复评A(2026-06-16)"
MARK2 = "年精度原文支撑"
MARK_TAIL = " 等级复评A(2026-06-16)：依"

new_events = d.get("new_events", [])
patches = d.get("patches", [])

# ----- A. new_events 模板记录 -----
new_rb = 0
for e in new_events:
    nt = e.get("notes") or ""
    if not (MARK in nt and MARK2 in nt):
        continue
    e["evidence_grade"] = "B"
    for s in (e.get("sources") or []):
        if s.get("role") == "primary":
            s["verified"] = False
    vc = (e.get("verification") or {}).get("checks", [])
    e["verification"]["checks"] = [c for c in vc if MARK2 not in (c or "")]
    # 截断 notes 尾部模板
    idx = nt.rfind(MARK_TAIL)
    if idx != -1 and MARK2 in nt[idx:]:
        e["notes"] = nt[:idx].rstrip()
    new_rb += 1
    if new_rb <= 5:
        print("new_event rollback:", e["id"], "-> grade", e["evidence_grade"])

# ----- B & C. patches -----
# EVT-0040 单独：任意 set_grade="A" 的 patch 都删（错误引用）
kept = []
pt_rb = 0
evt040_removed = 0
for p in patches:
    pid = p.get("id")
    an = p.get("add_notes") or ""
    if pid == "EVT-0040" and p.get("set_grade") == "A":
        evt040_removed += 1
        print("patch EVT-0040 removed (set_grade A wrong ref)")
        continue
    if p.get("set_grade") == "A" and (MARK in an and MARK2 in an):
        pt_rb += 1
        if pt_rb <= 5:
            print("patch rollback:", pid)
        continue
    kept.append(p)
d["patches"] = kept

with open(P, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

print("new_events rolled back:", new_rb)
print("patches rolled back:", pt_rb)
print("EVT-0040 patch removed:", evt040_removed)
print("total patches kept:", len(kept))
