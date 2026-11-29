# -*- coding: utf-8 -*-
import json
d = json.load(open("events.sample.json", encoding="utf-8"))
E = d["events"]
lines = []
for i, e in enumerate(E, 1):
    note = (e.get("notes") or "").replace("\t", " ").replace("\n", " ")[:70]
    sc = e["evaluation"].get("score")
    w = e.get("impact_weight")
    arc = "Y" if e.get("historical_arc") else "-"
    name = e["name"].replace("\t", " ")
    lines.append("%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s" % (i, e["id"], e["period"], e["category"], sc, w, arc, name, note))
open("tools/_worklist.txt", "w", encoding="utf-8").write("\n".join(lines))
print("rows", len(lines))
print("已评估", sum(1 for e in E if e.get("impact_weight") is not None),
      "待评估", sum(1 for e in E if e.get("impact_weight") is None))
