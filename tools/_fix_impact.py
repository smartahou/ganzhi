# -*- coding: utf-8 -*-
"""修复 impact_weights.json 的 ID<->评估 错位（v2：改用 worklist 行顺序对齐）。

根因：上一轮在 EVT-0301~0430 段按「连续编号」填写，但主库在此段删除了
EVT-0315/0388/0390/0414/0424 五个 ID，导致每个删除点之后 my_id 与真实 id 平移一位。
修法：my_id m（m=301..430）实际对应 worklist 第 m 行事件的真实 id（wl_order[m-1]）。
其余区间（<0301、>0430）my_id 与真实 id 一致，直接取。arc(原71) 保留原评估。
输出：重写 tools/impact_weights.json（仅主库 1003 个有效 id，不含废弃 ID）。
"""
import json, os, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

E = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))["events"]
E_order = [e["id"] for e in E]
name_by_id = {e["id"]: e["name"] for e in E}

wl_arc = {}
wl_order = []
for line in open(os.path.join(HERE, "_worklist.txt"), encoding="utf-8"):
    if not line.strip():
        continue
    p = line.rstrip("\n").split("\t")
    wl_arc[p[1]] = p[6]
    wl_order.append(p[1])   # worklist 第 i 行（0基）的真实 id
arc_ids = set(rid for rid, a in wl_arc.items() if a == "Y")
print("worklist 行:", len(wl_order), " arc(原71):", len(arc_ids))

batch = {}
dups = []
for f in sorted(glob.glob(os.path.join(HERE, "_eval_parts", "batch_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for k, v in d.items():
        if k in batch:
            dups.append(k)
        batch[k] = v
print("批次条目:", len(batch), " 重复:", dups[:10])

cur = json.load(open(os.path.join(HERE, "impact_weights.json"), encoding="utf-8"))
new = {}
missing = []

# 1) arc（原71）：保留现有评估（或回退批次条目）
for rid in E_order:
    if rid in arc_ids:
        if cur.get(rid, {}).get("weight") is not None:
            new[rid] = cur[rid]
        elif rid in batch:
            new[rid] = batch[rid]
        else:
            missing.append(("arc", rid))

# 2) 0301–0430 段（我上一轮按连续编号写错）：my_id m -> worklist 第 m 行真实 id
for m in range(301, 431):
    my = "EVT-%04d" % m
    if m - 1 >= len(wl_order):
        break
    rid = wl_order[m - 1]
    if rid in arc_ids:
        continue                      # 该行是 arc，本轮未在 batch 写，已由步骤1处理
    if my in batch:
        new[rid] = batch[my]          # 用 my 编号的内容赋给真实 id
    else:
        missing.append(("range", my, rid))

# 3) 其余非 arc（my_id==真实 id）：直接取
for rid in E_order:
    if rid in new or rid in arc_ids:
        continue
    if rid in batch:
        new[rid] = batch[rid]
    else:
        missing.append(("batch", rid))

print("填充后:", len(new), " 缺失:", len(missing))
for m in missing[:20]:
    print("   MISS", m)

out = {rid: new[rid] for rid in E_order if rid in new}
with open(os.path.join(HERE, "impact_weights.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("写出 impact_weights.json:", len(out), "条")

# 抽样验证：事件名 vs 评估理由 是否语义一致
for t in ["EVT-0316", "EVT-0320", "EVT-0321", "EVT-0322", "EVT-0327", "EVT-0363", "EVT-0396", "EVT-0399", "EVT-0420", "EVT-0430"]:
    print(t, "| 事件:", name_by_id.get(t, "?"), "| w:", out.get(t, {}).get("weight"), "| 理由:", out.get(t, {}).get("basis", "")[:36])
