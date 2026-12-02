# -*- coding: utf-8 -*-
"""轻量六爻基础计算：卦变、纳支、八宫、世应、宫六亲、旬空、旺衰。

只覆盖本项目原典案例需要的部分；不建设通用术数引擎。
"""

import json
import os

BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEMS = "甲乙丙丁戊己庚辛壬癸"
B = {b: i for i, b in enumerate(BRANCHES)}
ELEMENT_OF_BRANCH = {
    "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火",
    "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水",
}
WUXING = ["木", "火", "土", "金", "水"]
TRIGRAMS = {
    "乾": ("111", "子寅辰", "午申戌"),
    "兑": ("110", "巳卯丑", "亥酉未"),
    "离": ("101", "卯丑亥", "酉未巳"),
    "震": ("100", "子寅辰", "午申戌"),
    "巽": ("011", "丑亥酉", "未巳卯"),
    "坎": ("010", "寅辰午", "申戌子"),
    "艮": ("001", "辰午申", "戌子寅"),
    "坤": ("000", "未巳卯", "丑亥酉"),
}
IMAGES = {"乾": "天", "兑": "泽", "离": "火", "震": "雷",
          "巽": "风", "坎": "水", "艮": "山", "坤": "地"}
PALACE_BASE = {
    "乾": ("111111", "金"), "坎": ("010010", "水"), "艮": ("001001", "土"),
    "震": ("100100", "木"), "巽": ("011011", "木"), "离": ("101101", "火"),
    "坤": ("000000", "土"), "兑": ("110110", "金"),
}
PALACE_CHANGES = [[], [1], [1, 2], [1, 2, 3], [1, 2, 3, 4],
                  [1, 2, 3, 4, 5], [1, 2, 3, 5], [5]]
GENERATIONS = ["本宫", "一世", "二世", "三世", "四世", "五世", "游魂", "归魂"]
SHI_POS = [6, 1, 2, 3, 4, 5, 4, 3]

GUA_NAMES = {
    "111111": "乾", "000000": "坤", "100010": "屯", "010001": "蒙",
    "111010": "需", "010111": "讼", "010000": "师", "000010": "比",
    "111011": "小畜", "110111": "履", "111000": "泰", "000111": "否",
    "101111": "同人", "111101": "大有", "001000": "谦", "000100": "豫",
    "100110": "随", "011001": "蛊", "110000": "临", "000011": "观",
    "100101": "噬嗑", "101001": "贲", "000001": "剥", "100000": "复",
    "100111": "无妄", "111001": "大畜", "100001": "颐", "011110": "大过",
    "010010": "坎", "101101": "离", "001110": "咸", "011100": "恒",
    "001111": "遁", "111100": "大壮", "000101": "晋", "101000": "明夷",
    "101011": "家人", "110101": "睽", "001010": "蹇", "010100": "解",
    "110001": "损", "100011": "益", "111110": "夬", "011111": "姤",
    "000110": "萃", "011000": "升", "010110": "困", "011010": "井",
    "101110": "革", "011101": "鼎", "100100": "震", "001001": "艮",
    "001011": "渐", "110100": "归妹", "101100": "丰", "001101": "旅",
    "011011": "巽", "110110": "兑", "010011": "涣", "110010": "节",
    "110011": "中孚", "001100": "小过", "101010": "既济", "010101": "未济",
}


def flip_bits(bits, positions):
    arr = list(bits)
    for p in positions:
        arr[p - 1] = "1" if arr[p - 1] == "0" else "0"
    return "".join(arr)


def build_hexagrams():
    out = {}
    for lower, (lbits, linner, _lo) in TRIGRAMS.items():
        for upper, (ubits, _ui, uouter) in TRIGRAMS.items():
            bits = lbits + ubits
            short = GUA_NAMES[bits]
            if lower == upper:
                full = lower + "为" + IMAGES[lower]
            else:
                full = IMAGES[upper] + IMAGES[lower] + short
            out[bits] = {
                "bits": bits, "name": short, "full": full,
                "lower": lower, "upper": upper,
                "nayin": linner + uouter,
            }
    assert len(out) == 64
    return out


HEXES = build_hexagrams()
BY_BITS = {b: h for b, h in HEXES.items()}
BY_NAME = {}
for h in HEXES.values():
    BY_NAME[h["name"]] = h
    BY_NAME[h["full"]] = h


def build_palaces():
    info = {}
    for palace, (base, elem) in PALACE_BASE.items():
        for gi, change in enumerate(PALACE_CHANGES):
            bits = flip_bits(base, change)
            shi = SHI_POS[gi]
            ying = (shi + 2) % 6 + 1
            assert bits not in info, bits
            info[bits] = {
                "palace": palace, "palace_element": elem,
                "generation": GENERATIONS[gi], "shi": shi, "ying": ying,
            }
    assert len(info) == 64
    return info


PALACE_INFO = build_palaces()


def resolve(name):
    if not name or name.startswith("无"):
        return None
    if name in BY_NAME:
        return BY_NAME[name]
    raise KeyError("未知卦名: %s" % name)


def relative(palace_element, branch):
    other = ELEMENT_OF_BRANCH[branch]
    d = (WUXING.index(other) - WUXING.index(palace_element)) % 5
    return {0: "兄弟", 1: "子孙", 2: "妻财", 3: "官鬼", 4: "父母"}[d]


def try_xun_kong(day):
    if not day or len(day) < 2 or day[0] not in STEMS or day[1] not in B:
        return None
    return xun_kong(day)


def xun_kong(day):
    """day 如 '戊申日'；返回本旬空亡两支。"""
    stem, branch = day[0], day[1]
    idx = None
    for i in range(60):
        if STEMS[i % 10] == stem and BRANCHES[i % 12] == branch:
            idx = i
            break
    assert idx is not None, "非法日干支: %s" % day
    start = idx - idx % 10
    sb = start % 12
    return {BRANCHES[(sb + 10) % 12], BRANCHES[(sb + 11) % 12]}


def month_master(month):
    mb = month[0]
    if mb in "寅卯":
        return "木"
    if mb in "巳午":
        return "火"
    if mb in "申酉":
        return "金"
    if mb in "亥子":
        return "水"
    return "土"


def wangshuai(month):
    m = WUXING.index(month_master(month))
    return {
        WUXING[m]: "旺", WUXING[(m + 1) % 5]: "相",
        WUXING[(m - 1) % 5]: "休", WUXING[(m - 2) % 5]: "囚",
        WUXING[(m + 2) % 5]: "死",
    }


def line_rows(ben, bian=None, dong=None):
    """返回六爻：位、支、五行、宫六亲、世应、动静、变爻。"""
    h = resolve(ben)
    if not h:
        return None
    p = PALACE_INFO[h["bits"]]
    dong = set(dong or [])
    changed = resolve(bian) if bian else None
    rows = []
    for i, branch in enumerate(h["nayin"], 1):
        rel = relative(p["palace_element"], branch)
        moving = i in dong
        ch = None
        if moving and changed:
            cb = changed["nayin"][i - 1]
            ch = {
                "branch": cb, "element": ELEMENT_OF_BRANCH[cb],
                "relative": relative(p["palace_element"], cb),
            }
        rows.append({
            "pos": i, "branch": branch, "element": ELEMENT_OF_BRANCH[branch],
            "relative": rel,
            "shi": i == p["shi"], "ying": i == p["ying"],
            "moving": moving, "changed": ch,
        })
    return {
        "name": h["name"], "full": h["full"], "bits": h["bits"],
        "palace": p["palace"], "palace_element": p["palace_element"],
        "generation": p["generation"], "shi": p["shi"], "ying": p["ying"],
        "rows": rows,
    }


def scope_check(case):
    """作用范围校验：世应唯一、变爻只在动位、静爻不主动。"""
    h = line_rows(case["ben"], case["bian"], case["dong"])
    if not h:
        return {"id": case["id"], "valid": False, "violations": ["无法装卦"]}
    rows = h["rows"]
    moving = [r["pos"] for r in rows if r["moving"]]
    changed = [r["pos"] for r in rows if r["changed"]]
    violations = []
    if sum(1 for r in rows if r["shi"]) != 1:
        violations.append("世爻不唯一")
    if sum(1 for r in rows if r["ying"]) != 1:
        violations.append("应爻不唯一")
    if changed != moving:
        violations.append("变爻位置与动爻不一致: 动=%s 变=%s" % (moving, changed))
    for r in rows:
        if r["changed"] and not r["moving"]:
            violations.append("静爻设变: 第%d爻" % r["pos"])
    return {
        "id": case["id"], "moving": moving, "changed": changed,
        "valid": not violations, "violations": violations,
        "rules": {"变爻": "只作用本位动爻", "动爻": "可作用他爻",
                  "静爻": "不主动生克动爻"},
    }


def parse_claude_row(s):
    parts = s.split("|")
    assert len(parts) == 4, s
    pos, rel_branch, shi, move = parts
    rel = rel_branch[:2]
    branch = rel_branch[2]
    elem = rel_branch[3]
    return {
        "pos_label": pos, "relative": rel, "branch": branch, "element": elem,
        "shi": shi == "世", "ying": shi == "应",
        "moving": move.startswith("动"),
        "changed_text": move.split("→", 1)[1] if "→" in move else None,
    }


def validate_library(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    rows = []
    for c in data["cases"]:
        if c["split"] == "holdout":
            continue
        derived = line_rows(c["ben"], c["bian"], c["dong"])
        mism = []
        for i, (d, s) in enumerate(zip(derived["rows"], c["liuyao"]), 1):
            p = parse_claude_row(s)
            checks = [
                ("relative", d["relative"], p["relative"]),
                ("branch", d["branch"], p["branch"]),
                ("element", d["element"], p["element"]),
                ("shi", d["shi"], p["shi"]),
                ("ying", d["ying"], p["ying"]),
                ("moving", d["moving"], p["moving"]),
            ]
            for key, a, b in checks:
                if a != b:
                    mism.append("%s-%d %s: 派生=%s 录入=%s" % (c["id"], i, key, a, b))
            if d["moving"] and p["changed_text"]:
                ct = p["changed_text"]
                if len(ct) >= 4:
                    cr, cb, ce = ct[:2], ct[2], ct[3]
                    ch = d["changed"]
                    if ch and (ch["relative"], ch["branch"], ch["element"]) != (cr, cb, ce):
                        mism.append("%s-%d 变爻: 派生=%s%s%s 录入=%s" %
                                    (c["id"], i, ch["relative"], ch["branch"],
                                     ch["element"], ct))
        rows.append({"id": c["id"], "mismatches": mism})
    return rows


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "research", "oracle_cases", "原典六爻案例库.json")
    result = validate_library(path)
    bad = [r for r in result if r["mismatches"]]
    print("校准案例 %d，字段不一致 %d" % (len(result), len(bad)))
    for r in bad:
        print(r["id"])
        for m in r["mismatches"][:8]:
            print("  ", m)
