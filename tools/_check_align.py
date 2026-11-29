# -*- coding: utf-8 -*-
"""全库校验：事件 name 与 impact 评估 basis 是否语义对齐（最长公共子串长度筛查）。"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
E = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))["events"]
iw = json.load(open(os.path.join(HERE, "impact_weights.json"), encoding="utf-8"))

def han(s):
    return "".join(c for c in s if "\u4e00" <= c <= "\u9fff")

def lcs(a, b):
    if not a or not b:
        return 0
    prev = [0]*(len(b)+1)
    best = 0
    for i in range(1, len(a)+1):
        cur = [0]*(len(b)+1)
        ai = a[i-1]
        for j in range(1, len(b)+1):
            if ai == b[j-1]:
                cur[j] = prev[j-1]+1
                if cur[j] > best:
                    best = cur[j]
        prev = cur
    return best

sus = []
for e in E:
    name = han(e["name"])
    basis = han((iw.get(e["id"]) or {}).get("basis", ""))
    L = lcs(name, basis)
    if L < 4:   # 正确对齐通常共享≥4字事件关键词
        sus.append((L, e["id"], e["name"], (iw.get(e["id"]) or {}).get("basis","")[:40]))

sus.sort()
print("疑似错位条目数(LCS<4):", len(sus))
for L, i, n, b in sus:
    print("L=%d | %s | 名:%s | 理由:%s" % (L, i, n[:30], b))
