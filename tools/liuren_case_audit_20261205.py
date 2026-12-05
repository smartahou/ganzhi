# -*- coding: utf-8 -*-
"""六壬《课经》案例层审计 v0.1 · 2026-12-05

背景：research/liuren_kegjing_cases_20261205.json 有 87 条原典课例，34 条有参照，
旧统计 26/34=76.5%。本审计区分三层：
  1) 章节名（如“知一课”“别责课”）；
  2) 具体九宗门（涉害/比用/见机/察微/缀瑕/昴星/别责/八专/伏吟/返吟/元首/重审）；
  3) 特殊课体名（轩盖/解离/盘珠等，属课体层，不是九宗门结构）。
并修复两条结构判据：
  A. 别责“四课不全”应以不同上神数=3 判定，而不是不同(上神,下神)对=3；
  B. 别责中末皆干上，不是三传递生。

输出：research/liuren_case_audit_20261205.json
"""
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_case_audit_20261205.json")
CASES = os.path.join(ROOT, "research", "liuren_kegjing_cases_20261205.json")
BIFA = os.path.join(ROOT, "research", "liuren_bifa_20261205.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import liuren_nine_20261203 as LN  # noqa: E402

B = LN.BRANCHES
BIDX = LN.BIDX
STEMS = LN.STEMS
JIGONG = LN.JIGONG
day_parity = LN.day_parity
course_candidates = LN.course_candidates
biyong = LN.biyong
shehai = LN.shehai
yaoke = LN.yaoke
is_bazhuan = LN.is_bazhuan
bazhuan = LN.bazhuan
angxing = LN.angxing
sanc = LN.sanc
lessons = LN.lessons
fuyin = LN.fuyin
jinglan = LN.jinglan
HE5 = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛", "辛": "丙",
       "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}
SANHE_BEFORE = {"申": "子", "子": "辰", "辰": "申", "亥": "卯", "卯": "未", "未": "亥",
                "寅": "午", "午": "戌", "戌": "寅", "巳": "酉", "酉": "丑", "丑": "巳"}


def classify_v2(n, d):
    L = lessons(n, d)
    if d == 0:
        f = fuyin(n)
        return {"rule": "伏吟", "initial": f["initial"],
                "sanc": (f["initial"], f["middle"], f["final"]), "detail": f}
    if d == 6:
        pool, base = course_candidates(L)
        if pool:
            if len(pool) == 1:
                return {"rule": "返吟", "initial": pool[0]["upper"],
                        "sanc": sanc(n, d, pool[0]["upper"]), "detail": {"base": base}}
            same, _ = biyong(pool, n)
            if same is not None:
                return {"rule": "返吟", "initial": same["upper"],
                        "sanc": sanc(n, d, same["upper"]), "detail": {"base": "比用"}}
            u, det = shehai(pool, n, d)
            return {"rule": "返吟", "initial": u, "sanc": sanc(n, d, u), "detail": det}
        jl = jinglan(n, d)
        return {"rule": "返吟", "initial": jl[0] if jl else None,
                "sanc": jl, "detail": {"note": "井栏"}}
    pool, base = course_candidates(L)
    if pool:
        if len(pool) == 1:
            return {"rule": "贼克", "initial": pool[0]["upper"],
                    "sanc": sanc(n, d, pool[0]["upper"]), "detail": {"base": base}}
        same, _ = biyong(pool, n)
        if same is not None:
            return {"rule": "比用", "initial": same["upper"],
                    "sanc": sanc(n, d, same["upper"]), "detail": {}}
        u, det = shehai(pool, n, d)
        return {"rule": "涉害", "initial": u, "sanc": sanc(n, d, u), "detail": det}
    if is_bazhuan(n, d):
        u, det = bazhuan(n, d, L)
        return {"rule": "八专", "initial": u, "sanc": (det["initial"], det["middle"], det["final"]),
                "detail": det}
    u, det = yaoke(n, d, L)
    if u is not None:
        return {"rule": "遥克", "initial": u, "sanc": sanc(n, d, u), "detail": det}
    # 四课不全：不同上神数=3（修复点 A）
    uppers = {x["upper"] for x in L}
    if len(uppers) == 3:
        g = STEMS[n % 10]; z = B[n % 12]
        if day_parity(n) == 0:  # 刚日：干合之干寄宫上神
            c = (BIDX[JIGONG[HE5[g]]] + d) % 12
            mode = "刚日干合"
        else:                   # 柔日：支前三合上神
            c = (BIDX[SANHE_BEFORE[z]] + d) % 12
            mode = "柔日支前三合"
        main = L[0]["upper"]     # 中末皆干上（修复点 B）
        return {"rule": "别责", "initial": B[c],
                "sanc": (B[c], main, main),
                "detail": {"mode": mode, "uppers": sorted(uppers), "zhongmo": main}}
    u, det = angxing(n, d, L)
    return {"rule": "昴星", "initial": u,
            "sanc": (det["initial"], det["middle"], det["final"]), "detail": det}


JIUMEN = {"元首课": "贼克", "重审课": "贼克", "知一课": "比用", "遥克课": "遥克",
          "昴星课": "昴星", "别责课": "别责", "八专课": "八专",
          "伏吟课": "伏吟", "返吟课": "返吟"}


def specific_ke(c):
    """返回 (具体九宗门 或 '特殊课体', 是否句中有歧义)。"""
    s = c.get("sentence") or ""
    sec = c.get("ke")
    if sec not in JIUMEN:
        return "特殊课体", False
    if sec == "知一课":
        if any(k in s for k in ("涉害", "见机", "察微", "缀瑕")):
            return "涉害", False
        if "比用" in s:
            return "比用", False
        return "比用", False
    if sec == "别责课":
        # 丙辰例句称“昴星四课不备…干合”，实为别责；标歧义
        if "昴星" in s:
            return "别责", True
    return JIUMEN[sec], False


def case_n(c):
    g, z = c["day"][0], c["day"][1]
    for n in range(60):
        if STEMS[n % 10] == g and B[n % 12] == z:
            return n
    return None


payload_cases = json.load(open(CASES, encoding="utf-8"))
rows = []
for c in payload_cases["cases"]:
    n = case_n(c)
    if n is None:
        continue
    v2 = classify_v2(n, c["d"])
    spec, ambig = specific_ke(c)
    rows.append({
        "volume": c["volume"], "section": c["ke"], "specific": spec, "sentence_ambiguous": ambig,
        "day": c["day"], "shi": c["shi"], "jiang": c["jiang"], "d": c["d"],
        "sentence": c.get("sentence"),
        "stated_sanc": c.get("stated_sanc"),
        "old_rule": c.get("rule"), "old_sanc": c.get("computed_sanc"),
        "v2_rule": v2["rule"], "v2_sanc": "".join(v2["sanc"]) if v2.get("sanc") else None,
        "v2_detail": v2.get("detail"),
    })

# 参照案例：旧统计的 34 条（stated/或原 mismatches）
old_mismatch_keys = {(m.get("ke"), m.get("day"), m.get("shi"), m.get("jiang")) for m in payload_cases.get("mismatches", [])}
ref = []
for r in rows:
    key = (r["section"], r["day"], r["shi"], r["jiang"])
    # 原库的参照 = stated_sanc 或 grid_sanc；另加旧 mismatches
    orig = next((x for x in payload_cases["cases"]
                 if (x["ke"], x["day"], x["shi"], x["jiang"]) == key), None)
    has_ref = bool(orig and (orig.get("stated_sanc") or orig.get("grid_sanc"))) or (key in old_mismatch_keys)
    if not has_ref:
        continue
    layer = "特殊课体" if r["specific"] == "特殊课体" else "九宗门"
    comparable = (layer == "九宗门")
    match = (r["v2_rule"] == r["specific"]) if comparable else None
    ref.append({**r, "layer": layer, "comparable": comparable, "v2_specific_match": match})

comp = [r for r in ref if r["comparable"]]
audit = {
    "reference_n": len(ref),
    "comparable_n": len(comp),
    "v2_match": sum(1 for r in comp if r["v2_specific_match"]),
    "v2_mismatch": [{"section": r["section"], "specific": r["specific"], "day": r["day"],
                     "shi": r["shi"], "jiang": r["jiang"], "v2_rule": r["v2_rule"],
                     "v2_sanc": r["v2_sanc"], "sentence": (r["sentence"] or "")[:180]}
                    for r in comp if not r["v2_specific_match"]],
    "special_layer": [{"section": r["section"], "day": r["day"], "shi": r["shi"],
                       "jiang": r["jiang"], "v2_rule": r["v2_rule"],
                       "v2_sanc": r["v2_sanc"], "note": "课体名层，不能与九宗门直接比对"}
                      for r in ref if not r["comparable"]],
    "old_section_match": payload_cases.get("n_match"),
    "old_reference_n": payload_cases.get("n_with_reference"),
    "reclassified_4_zhike": [r["day"] for r in comp if r["specific"] == "涉害" and r["old_rule"] == "涉害"],
}

# 同三传不同课体/判断
groups = defaultdict(list)
for r in rows:
    if r["v2_sanc"]:
        groups[r["v2_sanc"]].append(r)
same_sanc = []
for s, rs in groups.items():
    if len(rs) < 2:
        continue
    kes = {r["specific"] for r in rs}
    if len(kes) < 2:
        continue
    same_sanc.append({
        "sanc": s, "n": len(rs), "kes": sorted(kes),
        "examples": [{"section": r["section"], "specific": r["specific"], "day": r["day"],
                      "shi": r["shi"], "jiang": r["jiang"],
                      "sentence": (r["sentence"] or "")[:120]} for r in rs[:6]],
    })
same_sanc.sort(key=lambda x: (-x["n"], x["sanc"]))

# 毕法赋层：事项/机制
bifa = json.load(open(BIFA, encoding="utf-8")) if os.path.exists(BIFA) else {}
bifa_summary = {
    "n_fa": bifa.get("n_fa"),
    "matter_counts": bifa.get("matter_counts"),
    "mechanism_counts": bifa.get("mechanism_counts"),
    "n_day_examples": bifa.get("n_day_examples"),
    "n_jia_examples": bifa.get("n_jia_examples"),
    "note": "同一日课可在不同‘法’下读；法由事项/机制关键词索引，不是三传的单值函数。",
}

payload = {
    "meta": {
        "date": "2026-12-05",
        "source": "《六壬大全》卷七—卷十课经集；卷十一/十二毕法赋；liuren_kegjing_cases_20261205.json。",
        "scope": "案例层审计：章节名 vs 具体九宗门 vs 特殊课体；修复别责四课不全判据与中末。",
        "warning": "不做吉凶预测；只做结构复现与信息层分析。",
    },
    "audit": audit,
    "same_sanc_different_ke": same_sanc[:40],
    "bifa": bifa_summary,
    "rows": rows,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

print("reference", len(ref), "comparable", len(comp), "v2 match", audit["v2_match"])
print("mismatch")
for r in audit["v2_mismatch"]:
    print(" ", r)
print("special", audit["special_layer"])
print("same sanc groups", len(same_sanc))
for g in same_sanc[:8]:
    print(" ", g["sanc"], g["n"], g["kes"])
print("wrote", OUT)
