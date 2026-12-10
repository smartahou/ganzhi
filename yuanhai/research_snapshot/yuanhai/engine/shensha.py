# -*- coding: utf-8 -*-
"""YH-A-008 阳刃定位（附日刃识别）。

依据：YH-P-026《论阳刃》（YH-P-027《论日刃》属下一批，日刃在此仅作识别标记，不作断语）。
- 阳刃 = 五阳干禄前一位之支：甲→卯，丙→午，戊→午，庚→酉，壬→子；五阴干无刃（原文）。
- 例外：戊日午月勿作刃看；岁时火多，却为印綬（原文引《喜忌篇》）。
"""
GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"

# 禄（用于“禄前一位”之核验）：甲禄寅、乙禄卯、丙戊禄巳、丁己禄午、庚禄申、辛禄酉、壬禄亥、癸禄子
LU = {"甲": "寅", "乙": "卯", "丙": "巳", "丁": "午", "戊": "巳", "己": "午",
      "庚": "申", "辛": "酉", "壬": "亥", "癸": "子"}

YANG_REN = {"甲": "卯", "丙": "午", "戊": "午", "庚": "酉", "壬": "子"}  # 五阴干无刃

DAY_REN = {"丙午", "戊午", "壬子"}  # 日刃（YH-P-027，提前登记，供识别）


def lu_before(zhi):
    """禄前一位（地支顺行下一位）。"""
    return ZHI[(ZHI.index(zhi) + 1) % 12]


def verify_table():
    """自检：YANG_REN 与“禄前一位”定义一致。"""
    for stem, ren in YANG_REN.items():
        assert lu_before(LU[stem]) == ren, (stem, ren)
    return True


def locate_yang_ren(pillars):
    """pillars: [{'position','stem','branch'}...]。返回识别结果。"""
    day_stem = pillars[2]["stem"]
    hits = []
    if day_stem in YANG_REN:
        ren_branch = YANG_REN[day_stem]
        for p in pillars:
            if p["branch"] == ren_branch:
                hits.append({
                    "position": p["position"],
                    "branch": p["branch"],
                    "by": "禄前一位（{}禄{}，刃{}）".format(day_stem, LU[day_stem], ren_branch),
                })
    # 例外申报：戊日午月
    exception = None
    if day_stem == "戊" and pillars[1]["branch"] == "午":
        exception = {
            "rule": "戊日午月，勿作刃看；岁时火多，却为印綬",
            "status": "两读并列（原文引《喜忌篇》）",
        }
    return {
        "day_stem": day_stem,
        "has_yang_ren": bool(hits),
        "hits": hits,
        "day_ren": (pillars[2]["stem"] + pillars[2]["branch"]) in DAY_REN,
        "exception": exception,
        "yin_day_master_note": None if day_stem in YANG_REN else "五阴干无刃（原文）。",
    }
