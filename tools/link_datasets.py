# -*- coding: utf-8 -*-
"""综合库(events.sample.json) 与专题库(war/earthquake/quake_gujin) 同事件关联。
- 只写 datasets/links.json（指针式关联），不修改任何库的原始记录（各自保留原始资料）。
- 复用主库已核验(A)日期证据：在关联里登记 reuse_date_evidence 指针，专题库据此免重复考据。
- 保守匹配：地震=年份+省(由主库名推断)；战争=年份+名称连续2字 token 重叠。
"""
import os, json, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DS = os.path.join(ROOT, "datasets")

main = json.load(open(os.path.join(ROOT, "events.sample.json"), encoding="utf-8"))["events"]
war = json.load(open(os.path.join(DS, "war", "war.events.json"), encoding="utf-8"))["events"]
qk = json.load(open(os.path.join(DS, "earthquake", "earthquake.events.json"), encoding="utf-8"))["events"]
gj = json.load(open(os.path.join(DS, "quake_gujin", "gujin_preview.events.json"), encoding="utf-8"))["events"]

def gyear(e):
    return e["gregorian"]["start"]["year"]

# 主库名 -> NOAA 省(拼音) 推断
PROV = [("洪洞", "SHANXI"), ("华县", "SHAANXI"), ("关中", "SHAANXI"), ("郯城", "SHANDONG")]

def main_province(name):
    for tok, prov in PROV:
        if tok in name:
            return prov
    return None

links = []

# ---------- 地震：主库 quake <-> NOAA 地震库 ----------
qk_by_year = {}
for e in qk:
    qk_by_year.setdefault(gyear(e), []).append(e)

for m in main:
    nm = m["name"]
    if "地震" not in nm and "震" not in nm:
        continue
    y = gyear(m)
    cand = qk_by_year.get(y, [])
    if not cand:
        continue
    prov = main_province(nm)
    chosen = None; method = ""
    if prov:
        for c in cand:
            if prov in (c["name"] or ""):
                chosen = c; method = "year+province"; break
    if not chosen and len(cand) == 1:
        chosen = cand[0]; method = "year(unique)"
    if not chosen:
        continue
    reuse = None
    if m.get("evidence_grade") == "A" and m["gregorian"]["precision"] == "day":
        reuse = {"from_main": m["id"],
                 "gregorian": m["gregorian"]["start"],
                 "ganzhi_day": m["ganzhi"].get("day"),
                 "note": "专题库可复用主库 A 级已核验日期，避免重复考据；不覆盖专题库原始记录"}
    links.append({
        "main_id": m["id"], "library": "earthquake", "library_id": chosen["id"],
        "relation": "same_event", "method": method,
        "confidence": "high" if method == "year+province" else "medium",
        "main_date": m["gregorian"]["start"], "library_date": chosen["gregorian"]["start"],
        "library_source_calendar": chosen["gregorian"]["source_calendar"],
        "reuse_date_evidence": reuse,
    })

# ---------- 战争：主库 war <-> 战事录 ----------
def norm(s):
    return re.sub(r"[之战役争的、（）()\s]", "", s or "")

war_by_year = {}
for e in war:
    war_by_year.setdefault(gyear(e), []).append(e)

for m in main:
    if m.get("category") != "战争":
        continue
    nm = m["name"]; nmn = norm(nm)
    if len(nmn) < 2:
        continue
    y = gyear(m)
    best = None; bestlen = 0
    for c in war_by_year.get(y, []):
        cn = norm(c["name"])
        # 连续 >=2 字公共子串（粗匹配）
        L = 0
        for i in range(len(nmn)):
            for j in range(i + 2, len(nmn) + 1):
                if nmn[i:j] in cn:
                    L = max(L, j - i)
        if L >= 2 and L > bestlen:
            best = c; bestlen = L
    if best and bestlen >= 3:  # 仅保留 >=3 字连续匹配，避免 2 字通用词误配
        links.append({
            "main_id": m["id"], "library": "war", "library_id": best["id"],
            "relation": "same_event_or_same_campaign", "method": "year+name_token",
            "confidence": "medium" if bestlen >= 3 else "low",
            "token_len": bestlen,
            "main_date": m["gregorian"]["start"], "library_date": best["gregorian"]["start"],
        })

# ---------- 地震：主库 <-> 顾目预览（仅前20条古代，可能与主库无重叠）----------
gj_by_year = {}
for e in gj:
    gj_by_year.setdefault(gyear(e), []).append(e)
for m in main:
    nm = m["name"]
    if "地震" not in nm and "震" not in nm:
        continue
    y = gyear(m)
    for c in gj_by_year.get(y, []):
        links.append({
            "main_id": m["id"], "library": "quake_gujin", "library_id": c["id"],
            "relation": "same_event_candidate", "method": "year",
            "confidence": "low", "main_date": m["gregorian"]["start"], "library_date": c["gregorian"]["start"],
        })

from collections import Counter
summary = dict(Counter("%s" % l["library"] for l in links))
out = {"meta": {"version": "2026-06-16",
                "principle": "指针式关联，不改各库原始资料；主库 A 级已核验日期经 reuse_date_evidence 供专题库复用"},
       "summary": summary, "links": links}
with open(os.path.join(DS, "links.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

print("关联总数", len(links), summary)
for l in links:
    print(l["main_id"], "->", l["library"], l["library_id"], l["method"], l["confidence"],
          ("复用A日期[%s]" % l["reuse_date_evidence"]["from_main"]) if l.get("reuse_date_evidence") else "")
