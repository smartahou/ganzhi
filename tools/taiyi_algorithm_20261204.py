# -*- coding: utf-8 -*-
"""
太乙主客算算法 v0.1 · 2026-12-04

原典：
  《古今图书集成》Volume 477 p68：八正宫/八间神、正宫依宫数、间神起一、
    顺数至太乙前一宫止；大将满十去零，整十以九除；参将三因。
  《太乙统宗宝鉴》卷二：同结构；始击=计神加和德，视文昌所临。
  《太乙秘书》：72局数据。

实现：
  1. 16位有序结构（8正宫+8间神）；
  2. 主算=天目->太乙前一宫路径和；
  3. 客算=始击->太乙前一宫路径和；
  4. 始击的三种旋转候选，分别对表校验（不据客算反拟合）；
  5. 大将/参将归约；
  6. 分阳/阴、分列统计覆盖/匹配/缺失。

输出：research/taiyi_algorithm_20261204.json
"""

import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "research", "taiyi_72_table_20261204.json")
OUT = os.path.join(ROOT, "research", "taiyi_algorithm_20261204.json")

D = json.load(open(TABLE, encoding="utf-8"))

# 16位：8正宫与8间神交替；正宫宫数见下
POS = ["子", "丑", "艮", "寅", "卯", "辰", "巽", "巳",
       "午", "未", "坤", "申", "酉", "戌", "乾", "亥"]
PI = {p: i for i, p in enumerate(POS)}
ZHENG = {"子": 8, "艮": 3, "卯": 4, "巽": 9, "午": 2, "坤": 7, "酉": 6, "乾": 1}
JIAN = {"丑", "寅", "辰", "巳", "未", "申", "戌", "亥"}
PAL_TO_POS = {8: "子", 3: "艮", 4: "卯", 9: "巽", 2: "午", 7: "坤", 6: "酉", 1: "乾"}

# 16神名 -> 位置；注意阴阳遁名称同类，按位置命名
SHEN_TO_POS = {
    "地主": "子", "阳德": "丑", "和德": "艮", "吕申": "寅",
    "高丛": "卯", "太阳": "辰", "太炅": "巽", "太神": "巳",
    "大威": "午", "天道": "未", "大武": "坤", "武德": "申",
    "太簇": "酉", "阴主": "戌", "阴德": "乾", "大义": "亥",
}
POS_TO_SHEN = {v: k for k, v in SHEN_TO_POS.items()}


def norm_shen(s):
    if not s:
        return s
    s = s.strip()
    for suf in ("神", "宫"):
        if s.endswith(suf) and s[:-1] in SHEN_TO_POS:
            s = s[:-1]
    s = (s.replace("大簇", "太簇").replace("大族", "太簇")
          .replace("太蔟", "太簇").replace("大炅", "太炅")
          .replace("太昊", "太炅").replace("太灵", "太炅")
          .replace("大神", "太神"))
    return s


def path_sum(start_pos, taiji_palace, reverse=False):
    """从 start_pos 顺行（或逆行）至太乙前一宫；正宫加宫数，首间神加1。
    若起点与太乙同宫，表例给该宫宫数（同宫特例）。"""
    if taiji_palace not in PAL_TO_POS:
        return None
    taiji_pos = PAL_TO_POS[taiji_palace]
    if start_pos == taiji_pos:
        return ZHENG[taiji_pos]
    i = PI[start_pos]
    end = PI[taiji_pos]
    total = 0
    first = True
    steps = 0
    while i != end:
        pos = POS[i]
        if pos in ZHENG:
            total += ZHENG[pos]
        elif first:
            total += 1
        i = (i - 1) % 16 if reverse else (i + 1) % 16
        first = False
        steps += 1
        if steps > 16:
            return None
    return total


def ten_drop(n):
    if n is None:
        return None
    if n % 10 == 0:
        return n // 10
    return n % 10


def shiji_candidates(jishen, tianmu_pos):
    """两个独立旋转候选；rotate_minus 与旧 rotate_reverse 实为同一式，已合并。"""
    if jishen not in PI:
        return {}
    j = PI[jishen]
    h = PI["艮"]
    d = (h - j) % 16
    return {
        "rotate_plus": POS[(PI[tianmu_pos] + d) % 16],
        "rotate_minus": POS[(PI[tianmu_pos] - d) % 16],
    }


ROWS = []
for section, key in (("阳", "yang"), ("阴", "yin")):
    for r in D[key]:
        tm = norm_shen(r.get("tianmu"))
        tm_pos = SHEN_TO_POS.get(tm)
        taiji = r.get("taiji_palace")
        jishen = (r.get("jishen") or "").strip()
        shiji_table = norm_shen(r.get("ke_mu"))
        shiji_table_pos = SHEN_TO_POS.get(shiji_table)
        zhu_expected = path_sum(tm_pos, taiji) if tm_pos else None
        zhu_rev = path_sum(tm_pos, taiji, reverse=True) if tm_pos else None
        cand = shiji_candidates(jishen, tm_pos) if tm_pos else {}
        ke_expected = {k: path_sum(v, taiji) for k, v in cand.items()}
        zhu_da_calc = ten_drop(r.get("zhu_suan"))
        zhu_can_calc = ten_drop(zhu_da_calc * 3) if zhu_da_calc is not None else None
        ke_da_calc = ten_drop(r.get("ke_suan"))
        ke_can_calc = ten_drop(ke_da_calc * 3) if ke_da_calc is not None else None
        # 独立于表内算值：由路径和直接推大将/参将（用户要求的分模块验证）
        zhu_da_path = ten_drop(zhu_expected) if zhu_expected is not None else None
        zhu_can_path = ten_drop(zhu_da_path * 3) if zhu_da_path is not None else None
        ke_plus = ke_expected.get("rotate_plus")
        ke_da_path = ten_drop(ke_plus) if ke_plus is not None else None
        ke_can_path = ten_drop(ke_da_path * 3) if ke_da_path is not None else None
        row = {
            "section": section, "no": r["no"],
            "taiji": taiji, "tianmu": tm, "tianmu_pos": tm_pos,
            "jishen": jishen, "shiji_table": shiji_table,
            "shiji_table_pos": shiji_table_pos,
            "zhu_suan": r.get("zhu_suan"), "zhu_expected": zhu_expected,
            "zhu_ok": (r.get("zhu_suan") == zhu_expected) if r.get("zhu_suan") is not None and zhu_expected is not None else None,
            "zhu_reverse": zhu_rev,
            "zhu_reverse_ok": (r.get("zhu_suan") == zhu_rev) if r.get("zhu_suan") is not None and zhu_rev is not None else None,
            "shiji_candidates": cand,
            "shiji_match": {k: (POS_TO_SHEN.get(v) == shiji_table) if shiji_table else None
                            for k, v in cand.items()},
            "ke_suan": r.get("ke_suan"),
            "ke_expected": ke_expected,
            "ke_ok": {k: ((r.get("ke_suan") == v) if r.get("ke_suan") is not None and v is not None else None)
                      for k, v in ke_expected.items()},
            "zhu_da": r.get("zhu_da"), "zhu_da_exp": zhu_da_calc,
            "zhu_da_ok": (r.get("zhu_da") == zhu_da_calc) if r.get("zhu_da") is not None and zhu_da_calc is not None else None,
            "zhu_da_path": zhu_da_path,
            "zhu_da_path_ok": (r.get("zhu_da") == zhu_da_path) if r.get("zhu_da") is not None and zhu_da_path is not None else None,
            "zhu_can": r.get("zhu_can"), "zhu_can_exp": zhu_can_calc,
            "zhu_can_ok": (r.get("zhu_can") == zhu_can_calc) if r.get("zhu_can") is not None and zhu_can_calc is not None else None,
            "zhu_can_path": zhu_can_path,
            "zhu_can_path_ok": (r.get("zhu_can") == zhu_can_path) if r.get("zhu_can") is not None and zhu_can_path is not None else None,
            "ke_da": r.get("ke_da"), "ke_da_exp": ke_da_calc,
            "ke_da_ok": (r.get("ke_da") == ke_da_calc) if r.get("ke_da") is not None and ke_da_calc is not None else None,
            "ke_da_path": ke_da_path,
            "ke_da_path_ok": (r.get("ke_da") == ke_da_path) if r.get("ke_da") is not None and ke_da_path is not None else None,
            "ke_can": r.get("ke_can"), "ke_can_exp": ke_can_calc,
            "ke_can_ok": (r.get("ke_can") == ke_can_calc) if r.get("ke_can") is not None and ke_can_calc is not None else None,
            "ke_can_path": ke_can_path,
            "ke_can_path_ok": (r.get("ke_can") == ke_can_path) if r.get("ke_can") is not None and ke_can_path is not None else None,
        }
        ROWS.append(row)


def rate(rows, key):
    vals = [r for r in rows if r.get(key) is not None]
    ok = sum(1 for r in vals if r[key])
    return {"ok": ok, "n": len(vals), "rate": round(ok / len(vals), 4) if vals else None}


def shiji_rate(rows, cand):
    # 只统计表值为十六神之一者；“掩/无始击将”等状态另列，不混入分母
    vals = [r for r in rows if r["shiji_table"] in SHEN_TO_POS and r["shiji_match"].get(cand) is not None]
    ok = sum(1 for r in vals if r["shiji_match"][cand])
    return {"ok": ok, "n": len(vals), "rate": round(ok / len(vals), 4) if vals else None}


def ke_rate(rows, cand):
    vals = [r for r in rows if r["ke_ok"].get(cand) is not None]
    ok = sum(1 for r in vals if r["ke_ok"][cand])
    return {"ok": ok, "n": len(vals), "rate": round(ok / len(vals), 4) if vals else None}


SUMMARY = {}
for sec in ("阳", "阴", "合"):
    rows = ROWS if sec == "合" else [r for r in ROWS if r["section"] == sec]
    SUMMARY[sec] = {
        "zhu_suan": rate(rows, "zhu_ok"),
        "zhu_suan_reverse": rate(rows, "zhu_reverse_ok"),
        "shiji": {k: shiji_rate(rows, k) for k in ("rotate_plus", "rotate_minus")},
        "ke_suan": {k: ke_rate(rows, k) for k in ("rotate_plus", "rotate_minus")},
    }
# 大将/参将 rates (only where raw exists)
def val_rate(rows, raw_key, exp_key, ok_key):
    vals = [r for r in rows if r.get(raw_key) is not None and r.get(exp_key) is not None]
    ok = sum(1 for r in vals if r[ok_key])
    return {"ok": ok, "n": len(vals), "rate": round(ok / len(vals), 4) if vals else None}


for sec in ("阳", "阴", "合"):
    rows = ROWS if sec == "合" else [r for r in ROWS if r["section"] == sec]
    SUMMARY[sec]["zhu_da"] = val_rate(rows, "zhu_da", "zhu_da_exp", "zhu_da_ok")
    SUMMARY[sec]["zhu_can"] = val_rate(rows, "zhu_can", "zhu_can_exp", "zhu_can_ok")
    SUMMARY[sec]["ke_da"] = val_rate(rows, "ke_da", "ke_da_exp", "ke_da_ok")
    SUMMARY[sec]["ke_can"] = val_rate(rows, "ke_can", "ke_can_exp", "ke_can_ok")
    # 不用表内算值，直接由路径和推将（固定 rotate_plus）
    SUMMARY[sec]["zhu_da_from_path"] = val_rate(rows, "zhu_da", "zhu_da_path", "zhu_da_path_ok")
    SUMMARY[sec]["zhu_can_from_path"] = val_rate(rows, "zhu_can", "zhu_can_path", "zhu_can_path_ok")
    SUMMARY[sec]["ke_da_from_path"] = val_rate(rows, "ke_da", "ke_da_path", "ke_da_path_ok")
    SUMMARY[sec]["ke_can_from_path"] = val_rate(rows, "ke_can", "ke_can_path", "ke_can_path_ok")

def classify_suan(row, side):
    """区分：表算异文 / 规则例外 / 无法由表将裁决 / 表内自相矛盾。"""
    if side == "zhu":
        raw, exp = row["zhu_suan"], row["zhu_expected"]
        da, can = row["zhu_da"], row["zhu_can"]
    else:
        raw, exp = row["ke_suan"], row["ke_expected"].get("rotate_plus")
        da, can = row["ke_da"], row["ke_can"]
    if raw is None or exp is None:
        return "missing"
    if raw == exp:
        return "match"
    d_raw = ten_drop(raw)
    d_exp = ten_drop(exp)
    if da is not None:
        if da == d_raw and da == d_exp:
            return "ambiguous_same_general"
        if da == d_exp:
            return "table_general_follows_algorithm"
        if da == d_raw:
            return "table_internal_consistent"
        return "table_internal_conflict"
    if can is not None and can == ten_drop(d_exp * 3):
        return "table_can_follows_algorithm"
    return "unadjudicable_no_general"


MISMATCH = {}
for key in ("zhu_suan", "shiji", "ke_suan", "zhu_da", "zhu_can", "ke_da", "ke_can",
            "zhu_da_path", "zhu_can_path", "ke_da_path", "ke_can_path"):
    if key == "zhu_suan":
        MISMATCH[key] = [r for r in ROWS if r["zhu_suan"] is not None and not r["zhu_ok"]]
    elif key == "shiji":
        MISMATCH[key] = [r for r in ROWS if r["shiji_table"] in SHEN_TO_POS
                         and r["shiji_match"].get("rotate_plus") is not None
                         and not r["shiji_match"]["rotate_plus"]]
    elif key == "ke_suan":
        MISMATCH[key] = [r for r in ROWS if r["ke_ok"].get("rotate_plus") is not None
                         and not r["ke_ok"]["rotate_plus"]]
    else:
        raw, exp, ok = {
            "zhu_da": ("zhu_da", "zhu_da_exp", "zhu_da_ok"),
            "zhu_can": ("zhu_can", "zhu_can_exp", "zhu_can_ok"),
            "ke_da": ("ke_da", "ke_da_exp", "ke_da_ok"),
            "ke_can": ("ke_can", "ke_can_exp", "ke_can_ok"),
            "zhu_da_path": ("zhu_da", "zhu_da_path", "zhu_da_path_ok"),
            "zhu_can_path": ("zhu_can", "zhu_can_path", "zhu_can_path_ok"),
            "ke_da_path": ("ke_da", "ke_da_path", "ke_da_path_ok"),
            "ke_can_path": ("ke_can", "ke_can_path", "ke_can_path_ok"),
        }[key]
        MISMATCH[key] = [r for r in ROWS if r.get(raw) is not None and r.get(exp) is not None and not r[ok]]

# 算值例外的裁决分类（固定算法，不因候选命中而改判）
VERDICTS = {
    "zhu_suan": [{"section": r["section"], "no": r["no"], "table": r["zhu_suan"],
                  "calc": r["zhu_expected"], "verdict": classify_suan(r, "zhu")}
                 for r in MISMATCH["zhu_suan"]],
    "ke_suan": [{"section": r["section"], "no": r["no"], "table": r["ke_suan"],
                 "calc": r["ke_expected"].get("rotate_plus"), "verdict": classify_suan(r, "ke")}
                for r in MISMATCH["ke_suan"]],
}
SPECIAL_SHIJI = [{"section": r["section"], "no": r["no"], "ke_mu_table": r["shiji_table"],
                  "note": r.get("ke_mu_note", "")}
                 for r in ROWS if r["shiji_table"] and r["shiji_table"] not in SHEN_TO_POS]

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "source": "古今图书集成卷477 p68；太乙统宗宝鉴卷二；太乙秘书72局。",
        "scope": "主算/客算/始击/大将/参将 v0.1；定计目/定算未实现；不判吉凶。",
    },
    "structure": {
        "positions16": POS,
        "zheng_palace_numbers": ZHENG,
        "jian_positions": sorted(JIAN),
        "note": "八正宫与八间神交替；间神起1，正宫按宫数；至太乙前一宫止。",
    },
    "summary": SUMMARY,
    "mismatch_counts": {k: len(v) for k, v in MISMATCH.items()},
    "suan_verdicts": VERDICTS,
    "special_shiji": SPECIAL_SHIJI,
    "mismatch_examples": {k: v[:8] for k, v in MISMATCH.items()},
    "conclusions": [
        "主算路径和规则若与表高匹配，则证明‘正宫依宫数、间神起1、至太乙前一宫止’可独立复现主算。",
        "始击三候选分别对表校验；只有与表始击名/客算同时高匹配的候选才可作为算法，不据客算反拟合。",
        "大将/参将按满十去零、整十除九、参将三因归约；例外单列。",
        "定计目/定算/定计大小将尚未实现；五宫门杜等特殊状态单列。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print(json.dumps(SUMMARY, ensure_ascii=False, indent=1))
    print("mismatch", {k: len(v) for k, v in MISMATCH.items()})
    print("verdicts", json.dumps(VERDICTS, ensure_ascii=False))
    print("special_shiji", SPECIAL_SHIJI)
    for k in ("zhu_suan", "ke_suan"):
        print(k, [(r["section"], r["no"], r["tianmu"], r["taiji"], r["zhu_suan"], r["zhu_expected"]) for r in MISMATCH[k][:6]])
    print("wrote", OUT)
