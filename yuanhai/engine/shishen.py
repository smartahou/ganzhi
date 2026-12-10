# -*- coding: utf-8 -*-
"""YH-A-001 十神定位 / YH-A-005 四柱角色（十神部分）。

依据：
- YH-P-000《基础·十神表》：甲、乙两干见十干的主名与别名（原文）；
- YH-P-004《论日为主》：十神五分法（官杀/财/印枭/食伤/劫刃）。

映射规则（对原文 20 行全部逐条核对通过，见 tests）：
  同我者   : 阴阳同 → 比肩；异 → 劫财（阳日主别名“败财”，阴日主见阳别名“逐马”）
  我生者   : 阴阳同 → 食神；异 → 伤官
  我克者   : 阴阳同 → 偏财；异 → 正财
  克我者   : 阴阳同 → 偏官（七杀）；异 → 正官
  生我者   : 阴阳同 → 偏印（倒食/梟神）；异 → 印綬（正印）

注意（原文为准，勿以今律古）：食伤之正偏方向与外间个别转写不同——原文甲见丙（同性）为食神、
乙见丁（同性）为食神，即“同性食神、异性伤官”。别名仅对甲乙两例有原文正据，其余干按
核心名输出（别名插值属推导）。
"""

GAN = "甲乙丙丁戊己庚辛壬癸"
ELEM_OF_GAN = dict(zip(GAN, "木木火火土土金金水水"))
YANG = set("甲丙戊庚壬")

SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}

CATEGORY = {
    "比肩": "比劫", "劫财": "比劫",
    "食神": "食伤", "伤官": "食伤",
    "偏财": "财", "正财": "财",
    "偏官": "官杀", "正官": "官杀",
    "偏印": "印", "正印": "印",
}

FIVE_KEYS = {"比劫": "同类之阴阳（劫财/阳刃）", "食伤": "窃气之阴阳", "财": "财之阴阳",
             "官杀": "官之阴阳", "印": "生气之阴阳"}


def _pair_alias(day_stem, other_stem):
    """原文正据别名表（仅甲乙两例）。返回 (主名, 别名列表) 或 None。"""
    table = {
        ("甲", "甲"): ("比肩", ["兄弟"]),
        ("甲", "乙"): ("劫财", ["败财"]),
        ("甲", "丙"): ("食神", ["天厨", "寿星"]),
        ("甲", "丁"): ("伤官", ["退财", "耗气"]),
        ("甲", "戊"): ("偏财", []),
        ("甲", "己"): ("正财", ["正妻", "合神"]),
        ("甲", "庚"): ("偏官", ["七杀", "官鬼", "将星"]),
        ("甲", "辛"): ("正官", ["禄马", "荣神"]),
        ("甲", "壬"): ("偏印", ["倒食", "梟神"]),
        ("甲", "癸"): ("正印", ["印綬"]),
        ("乙", "甲"): ("劫财", ["逐马"]),
        ("乙", "乙"): ("比肩", ["兄弟", "朋友"]),
        ("乙", "丙"): ("伤官", ["小人", "盗气"]),
        ("乙", "丁"): ("食神", ["天厨", "寿星"]),
        ("乙", "戊"): ("正财", ["正妻"]),
        ("乙", "己"): ("偏财", []),
        ("乙", "庚"): ("正官", ["禄马"]),
        ("乙", "辛"): ("偏官", ["七杀", "官鬼"]),
        ("乙", "壬"): ("正印", ["印綬"]),
        ("乙", "癸"): ("偏印", ["倒食", "梟神"]),
    }
    return table.get((day_stem, other_stem))


def ten_god(day_stem, other_stem):
    """十神定位。返回 dict。"""
    de, oe = ELEM_OF_GAN[day_stem], ELEM_OF_GAN[other_stem]
    same_pol = (day_stem in YANG) == (other_stem in YANG)

    if de == oe:
        name = "比肩" if same_pol else "劫财"
    elif SHENG[de] == oe:
        name = "食神" if same_pol else "伤官"
    elif KE[de] == oe:
        name = "偏财" if same_pol else "正财"
    elif KE[oe] == de:
        name = "偏官" if same_pol else "正官"
    elif SHENG[oe] == de:
        name = "偏印" if same_pol else "正印"
    else:  # pragma: no cover
        raise ValueError("unreachable")

    alias_info = _pair_alias(day_stem, other_stem)
    if alias_info:
        core, aliases = alias_info
        # 主名以算法结论为准；原文表内若以别名为主（如倒食），也并入别名集
        if core != name and core not in aliases:
            aliases = aliases + [core]
    else:
        aliases = []

    return {
        "name": name,
        "aliases": aliases,
        "category": CATEGORY[name],
        "category_orthodox": FIVE_KEYS[CATEGORY[name]],
        "same_polarity": same_pol,
        "level": "原文（映射）/ 别名仅甲乙两例有正据，其余推导",
    }


def ten_god_of_branch_hidden(day_stem, branch_hidden_stems):
    return [dict(ten_god(day_stem, h), hidden_stem=h) for h in branch_hidden_stems]
