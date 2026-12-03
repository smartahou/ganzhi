# -*- coding: utf-8 -*-
"""
太乙扩展规则审计 · 2026-12-04

依据《太乙秘书》原文（research/原典库/太乙秘书.txt）：
  - 主客算：正宫依宫数，间神起本位作一数，至太乙宫后住算（行 602）。
  - 算格：上和/次和/下和/重阳/重阴/纯阳/纯阴/单阳/孤阴/无天/无地/无人/
          三才具足/八门杜塞（行 603）。
  - 大小将：十用零；参将用零数三因之；五为门杜（行 607）。
  - 掩：始击临太乙宫；击：始击在太乙左右；囚：文昌/将与太乙同宫；
          迫：文昌/将在太乙左右；关：将自相同宫、客将犯文昌、主将犯始击；
          格：始击将与太乙相望；对：文昌将与太乙相冲（行 613-619）。
  - 阴阳和：太乙在阳宫算偶、在阴宫算奇为和（行 690）。
  - 定计目：合神加太岁，视文昌下（行 610）。

只做可复算检查与文本对照；不据判词反拟合。
输出：research/taiyi_extended_20261204.json
"""

import importlib.util
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "research", "taiyi_72_table_20261204.json")
OUT = os.path.join(ROOT, "research", "taiyi_extended_20261204.json")

spec = importlib.util.spec_from_file_location(
    "alg", os.path.join(ROOT, "tools", "taiyi_algorithm_20261204.py"))
ALG = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ALG)

D = json.load(open(TABLE, encoding="utf-8"))

# 算格表（行 603）
HE_CLASS = {
    "上和": [14, 18],
    "次和": [23, 29, 32, 36],
    "下和": [12, 16, 21, 27, 34, 38],
    "重阳": [11, 13, 17, 19, 31, 33, 37, 39],
    "重阴": [22, 24, 26, 28],
    "纯阳": [33, 39],
    "纯阴": [22, 26],
    "阴中重阳": [11, 17],
    "杂重阳": [13, 19, 31, 37],
    "杂重阴": [24, 28],
    "单阳": [10, 30],
    "孤阴": [20, 40],
}
SANCAI = {16, 26, 36, 17, 27, 37, 18, 28, 38}
DUMEN = {5, 15, 25, 35}
WUTIAN = set(range(1, 10))
WUDI = set(range(1, 5))
WUREN = {1, 10, 20, 30, 40}
YANG_PALACES = {8, 3, 4, 9}
YIN_PALACES = {2, 7, 6, 1}


def he_class(n):
    if n is None:
        return None
    return [k for k, v in HE_CLASS.items() if n in v]


def palace_yinyang(palace):
    if palace in YANG_PALACES:
        return "阳宫"
    if palace in YIN_PALACES:
        return "阴宫"
    return None


def rel_desc(a, e):
    """a 相对太乙 e 的位置：同宫 / 前一宫 / 后一宫 / 前辰 / 后辰 / 对宫 / 其他。"""
    if a is None or e is None:
        return None
    d = (ALG.PI[a] - ALG.PI[e]) % 16
    if d == 0:
        return "同宫"
    if d == 1:
        return "前辰"
    if d == 2:
        return "前一宫"
    if d == 15:
        return "后辰"
    if d == 14:
        return "后一宫"
    if d == 8:
        return "对宫"
    return f"距{d}"


def pattern_flags(row):
    e = ALG.PAL_TO_POS.get(row["taiji"])
    tm = row["tianmu_pos"]
    sp = row["shiji_pos"]
    zd = row["zhu_da_pos"]
    zc = row["zhu_can_pos"]
    kd = row["ke_da_pos"]
    kc = row["ke_can_pos"]
    targets = {"太乙": e, "天目": tm, "主大": zd, "主参": zc, "客大": kd, "客参": kc}
    flags = {}
    # 掩/击：始击对目标
    for name, t in targets.items():
        flags[f"掩_{name}"] = (sp is not None and t is not None and sp == t)
        flags[f"击_{name}"] = (rel_desc(sp, t) in ("前辰", "前一宫", "后辰", "后一宫")
                               if sp and t else None)
    # 囚/迫：目标对太乙
    for name, t in targets.items():
        if name == "太乙":
            continue
        flags[f"囚_{name}"] = (t is not None and e is not None and t == e)
        flags[f"迫_{name}"] = (rel_desc(t, e) in ("前辰", "前一宫", "后辰", "后一宫")
                               if t and e else None)
    # 关：将与将同宫；客将犯文昌；主将犯始击
    flags["关_主客大"] = (zd is not None and kd is not None and zd == kd)
    flags["关_主大客参"] = (zd is not None and kc is not None and zd == kc)
    flags["关_主参客大"] = (zc is not None and kd is not None and zc == kd)
    flags["关_主参客参"] = (zc is not None and kc is not None and zc == kc)
    flags["关_客大犯天目"] = (kd is not None and tm is not None and kd == tm)
    flags["关_客参犯天目"] = (kc is not None and tm is not None and kc == tm)
    flags["关_主大犯始击"] = (zd is not None and sp is not None and zd == sp)
    flags["关_主参犯始击"] = (zc is not None and sp is not None and zc == sp)
    # 格/对：与太乙对宫（十六位环距八）
    def opp(t):
        return (t is not None and e is not None and (ALG.PI[t] - ALG.PI[e]) % 16 == 8)
    flags["格_始击"] = opp(sp)
    flags["格_客大"] = opp(kd)
    flags["格_客参"] = opp(kc)
    flags["对_天目"] = opp(tm)
    flags["对_主大"] = opp(zd)
    flags["对_主参"] = opp(zc)
    return flags


def aggregate(flags, prefix):
    vals = [v for k, v in flags.items() if k.startswith(prefix + "_") and v is not None]
    if not vals:
        return None
    return any(vals)


def text_mentions(text):
    body = text.replace("始击", "")  # 避免“始击”二字误计为“击”
    return {
        "掩": "掩" in body,
        "击": "击" in body,
        "囚": "囚" in body,
        "迫": "迫" in body,
        "关": "关" in body,
        "格": "格" in body,
        "对": "对" in body,
        "杜": "杜" in body,
        "三才": "三才" in body,
    }


def dingji_candidate(year_branch, wenchang_pos, lunar_branch=None, day_branch=None, hour_branch=None):
    """定计目候选：定计 = 文昌 + Σ(辰 - 合神)（文档式，仅岁计可单用合神）。
    合神：子丑、午未、寅亥、申巳、酉辰、卯戌。"""
    HE = {"子": "丑", "丑": "子", "午": "未", "未": "午", "寅": "亥", "亥": "寅",
          "申": "巳", "巳": "申", "酉": "辰", "辰": "酉", "卯": "戌", "戌": "卯"}
    if year_branch not in HE:
        return None
    h = HE[year_branch]
    # 支序差换算到十六位环：以支在环上的位置差计
    def idx(b):
        return ALG.PI[b]
    off = (idx(year_branch) - idx(h)) % 16
    if wenchang_pos is None:
        return None
    return ALG.POS[(ALG.PI[wenchang_pos] + off) % 16]


ROWS = []
for sec, key in (("阳", "yang"), ("阴", "yin")):
    for r in D[key]:
        tm = ALG.norm_shen(r.get("tianmu"))
        tm_pos = ALG.SHEN_TO_POS.get(tm)
        j = (r.get("jishen") or "").strip()
        cand = ALG.shiji_candidates(j, tm_pos) if tm_pos else {}
        sp = cand.get("rotate_plus")
        taiji_pos = ALG.PAL_TO_POS.get(r["taiji_palace"])
        zhu_calc = ALG.path_sum(tm_pos, r["taiji_palace"]) if tm_pos else None
        ke_calc = ALG.path_sum(sp, r["taiji_palace"]) if sp else None
        zd_n = ALG.ten_drop(zhu_calc) if zhu_calc is not None else None
        zc_n = ALG.ten_drop(zd_n * 3) if zd_n is not None else None
        kd_n = ALG.ten_drop(ke_calc) if ke_calc is not None else None
        kc_n = ALG.ten_drop(kd_n * 3) if kd_n is not None else None
        row = {
            "section": sec, "no": r["no"], "taiji": r["taiji_palace"],
            "taiji_pos": taiji_pos,
            "tianmu": tm, "tianmu_pos": tm_pos,
            "shiji": ALG.POS_TO_SHEN.get(sp) if sp else None, "shiji_pos": sp,
            "zhu_suan": r["zhu_suan"], "ke_suan": r["ke_suan"],
            "zhu_suan_calc": zhu_calc, "ke_suan_calc": ke_calc,
            "zhu_da": r["zhu_da"], "zhu_can": r["zhu_can"],
            "ke_da": r["ke_da"], "ke_can": r["ke_can"],
            "zhu_da_calc": zd_n, "zhu_can_calc": zc_n,
            "ke_da_calc": kd_n, "ke_can_calc": kc_n,
            "zhu_da_pos": ALG.PAL_TO_POS.get(zd_n),
            "zhu_can_pos": ALG.PAL_TO_POS.get(zc_n),
            "ke_da_pos": ALG.PAL_TO_POS.get(kd_n),
            "ke_can_pos": ALG.PAL_TO_POS.get(kc_n),
            "text": r["text"],
        }
        row["flags"] = pattern_flags(row)
        for p in ("掩", "击", "囚", "迫", "关", "格", "对"):
            row["flags"][p] = aggregate(row["flags"], p)
        row["mentions"] = text_mentions(r["text"])
        s = row["zhu_suan"]
        row["zhu_class"] = he_class(s)
        row["zhu_sancai"] = s in SANCAI if s else None
        row["zhu_dumen"] = s in DUMEN if s else None
        row["zhu_wutian"] = s in WUTIAN if s else None
        row["zhu_wudi"] = s in WUDI if s else None
        row["zhu_wuren"] = s in WUREN if s else None
        row["zhu_yinyang_he"] = None
        if s is not None:
            yy = palace_yinyang(r["taiji_palace"])
            row["zhu_yinyang_he"] = (yy == "阳宫" and s % 2 == 0) or (yy == "阴宫" and s % 2 == 1)
        k = row["ke_suan"]
        row["ke_class"] = he_class(k)
        row["ke_sancai"] = k in SANCAI if k else None
        row["ke_dumen"] = k in DUMEN if k else None
        row["ke_yinyang_he"] = None
        if k is not None:
            yy = palace_yinyang(r["taiji_palace"])
            row["ke_yinyang_he"] = (yy == "阳宫" and k % 2 == 0) or (yy == "阴宫" and k % 2 == 1)
        ROWS.append(row)

# 文本标注与几何规则的一致率（只在表内有对应字段时）
SUMMARY = {}
for flag in ("掩", "击", "囚", "迫", "关", "格"):
    pred = [r for r in ROWS if r["flags"].get(flag) is not None]
    tp = sum(1 for r in pred if r["flags"][flag] and r["mentions"][flag])
    fp = sum(1 for r in pred if r["flags"][flag] and not r["mentions"][flag])
    fn = sum(1 for r in pred if not r["flags"][flag] and r["mentions"][flag])
    tn = sum(1 for r in pred if not r["flags"][flag] and not r["mentions"][flag])
    SUMMARY[flag] = {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
                     "n": len(pred),
                     "precision": round(tp / (tp + fp), 4) if tp + fp else None,
                     "recall": round(tp / (tp + fn), 4) if tp + fn else None}

# 算格与文本判词抽样对照：只列“三才具足”“八门杜”“孤阴/单阳”等关键词是否同现
CLASS_MENTION = {}
for key in ("三才", "杜"):
    if key == "三才":
        pred = [r for r in ROWS if r["zhu_sancai"] or r["ke_sancai"]]
    else:
        pred = [r for r in ROWS if r["zhu_dumen"] or r["ke_dumen"]]
    CLASS_MENTION[key] = {
        "n_pred": len(pred),
        "n_text": sum(1 for r in pred if r["mentions"][key]),
        "examples_missing": [(r["section"], r["no"]) for r in pred if not r["mentions"][key]][:8],
    }

# 定计目：万历戊子（阳遁文昌巽、定计辰；阴遁文昌乾、定计戌）
DINGJI_TEST = {
    "year": "戊子",
    "candidate_阳": dingji_candidate("子", "巽"),
    "expected_阳": "辰",
    "candidate_阴": dingji_candidate("子", "乾"),
    "expected_阴": "戌",
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "source": "《太乙秘书》行602-623；research/taiyi_72_table_20261204.json",
        "scope": "算格、大小将、掩迫击囚关格对、三才具足、阴阳和、定计目候选；不判吉凶。",
    },
    "rules": {
        "算格": HE_CLASS,
        "三才具足": sorted(SANCAI),
        "八门杜": sorted(DUMEN),
        "无天": "1-9", "无地": "1-4", "无人": sorted(WUREN),
        "大小将": "大将=算去十用零；参将=零数三因之；得五为门杜（行607）",
        "阴阳和": "太乙在阳宫(8,3,4,9)算偶、在阴宫(2,7,6,1)算奇为和（行690）",
    },
    "pattern_summary": SUMMARY,
    "class_mention": CLASS_MENTION,
    "dingji_test": DINGJI_TEST,
    "rows": ROWS,
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1)
    print("pattern_summary", json.dumps(SUMMARY, ensure_ascii=False, indent=1))
    print("class_mention", json.dumps(CLASS_MENTION, ensure_ascii=False))
    print("dingji", DINGJI_TEST)
    print("wrote", OUT)
