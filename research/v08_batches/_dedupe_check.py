# -*- coding: utf-8 -*-
"""扩容批次语义去重检查：与库内全部事件比对名称相似度与同年近义，输出可疑重复供处理。"""
import json
import re
import difflib

d = json.load(open("events.sample.json", encoding="utf-8"))
evs = d["events"]


def norm(s):
    s = re.sub(r"[·\s（）()《》“”、，,·：:;；—-]", "", s or "")
    return s


def year_of(e):
    return e["gregorian"]["start"]["year"]


sus = []
for i, a in enumerate(evs):
    for b in evs[i + 1:]:
        na, nb = norm(a["name"]), norm(b["name"])
        r = difflib.SequenceMatcher(None, na, nb).ratio()
        ya, yb = year_of(a), year_of(b)
        cond = r >= 0.72 and abs(ya - yb) <= 3
        cond2 = r >= 0.55 and abs(ya - yb) <= 1 and min(len(na), len(nb)) >= 4
        cond3 = ya == yb and (na in nb or nb in na) and min(len(na), len(nb)) >= 3
        if cond or cond2 or cond3:
            sus.append((round(r, 2), abs(ya - yb), a["id"], a["name"], ya, b["id"], b["name"], yb))

sus.sort(key=lambda x: (-x[0], x[1]))
print("可疑重复对:", len(sus))
for s in sus[:60]:
    print("  %.2f Δ%-4d %s %s(%d)  <->  %s %s(%d)" % s)
print("总条数:", len(evs))
