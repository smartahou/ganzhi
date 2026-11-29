# -*- coding: utf-8 -*-
"""本轮批量升级/认证依据还原脚本（可重放）。

用途：从 tools/main_augment.json 还原本批（2026-06-16）等级复评为 A 的事件，
并逐条列出其认证依据（primary 来源、work、url、check、notes）。
原临时升级脚本已运行后删除；本脚本为等价审计/还原，用于确认本批实际认证依据。

输出：
  tools/batch_audit_20260616.json  —— 结构化报告
  tools/batch_audit_20260616.csv   —— 可读清单（id,target,grade,sources,url,check,note）
"""
import json
import os
import csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

aug_path = os.path.join(HERE, "main_augment.json")
sample_path = os.path.join(ROOT, "events.sample.json")

TAG = "等级复评A(2026-06-16)"

with open(aug_path, encoding="utf-8") as f:
    aug = json.load(f)
with open(sample_path, encoding="utf-8") as f:
    sample = json.load(f)

by_id = {e["id"]: e for e in sample.get("events", [])}

records = []

# 1) new_events 中本批升 A 的
for e in aug.get("new_events", []):
    notes = e.get("notes") or ""
    if TAG not in notes:
        continue
    primaries = [s for s in (e.get("sources") or []) if s.get("role") == "primary"]
    checks = (e.get("verification") or {}).get("checks", [])
    for s in primaries:
        records.append({
            "id": e["id"],
            "target": "new_event",
            "grade": e.get("evidence_grade"),
            "work": s.get("work"),
            "url": s.get("url"),
            "check": "; ".join(checks),
            "note": s.get("note"),
            "notes_tail": notes,
        })
    if not primaries:
        records.append({
            "id": e["id"], "target": "new_event", "grade": e.get("evidence_grade"),
            "work": "", "url": "", "check": "; ".join(checks), "note": "", "notes_tail": notes,
        })

# 2) patches 中本批升 A 的（原始 EVENTS）
for p in aug.get("patches", []):
    if p.get("set_grade") != "A":
        continue
    add_notes = p.get("add_notes") or ""
    if TAG not in add_notes:
        continue
    primaries = [s for s in p.get("add_sources", []) if s.get("role") == "primary"]
    checks = p.get("add_checks", [])
    for s in primaries:
        records.append({
            "id": p["id"], "target": "patch_event", "grade": "A",
            "work": s.get("work"), "url": s.get("url"),
            "check": "; ".join(checks), "note": s.get("note"), "notes_tail": add_notes,
        })
    if not primaries:
        records.append({
            "id": p["id"], "target": "patch_event", "grade": "A",
            "work": "", "url": "", "check": "; ".join(checks), "note": "", "notes_tail": add_notes,
        })

# 去重（同一 id 可能同时在两处出现）
seen = set()
uniq = []
for r in records:
    key = (r["id"], r["work"], r["url"], r["check"])
    if key in seen:
        continue
    seen.add(key)
    uniq.append(r)

uniq.sort(key=lambda r: r["id"])

report = {
    "generated_at": "2026-06-16",
    "tag": TAG,
    "total_records": len(uniq),
    "records": uniq,
}

out_json = os.path.join(HERE, "batch_audit_20260616.json")
out_csv = os.path.join(HERE, "batch_audit_20260616.csv")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)

with open(out_csv, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "target", "grade", "work", "url", "check", "source_note", "notes_tail"])
    for r in uniq:
        w.writerow([r["id"], r["target"], r["grade"], r["work"], r["url"], r["check"], r["note"], r["notes_tail"]])

print("total_records:", len(uniq))
print("new_event count:", sum(1 for r in uniq if r["target"] == "new_event"))
print("patch_event count:", sum(1 for r in uniq if r["target"] == "patch_event"))
print("write:", out_json)
print("write:", out_csv)
