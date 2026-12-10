# -*- coding: utf-8 -*-
"""YH-A-002 地支藏干。

依据：YH-P-002《又地支藏遁歌》。

分层纪律：
- members      = 全文成员，原文（歌诀字面）；
- text_order   = 歌诀中出现次序（原文，不等于气位次序）；
- derived_order= 本气/中气/余气次序（推导：以地支五行之同性天干为本气，余按常见气位；
                 原歌未逐支明言位次，禁止当作原文）；
- 权重         = 引擎未赋数值权重（原文无），由分析层以“位次”标签决定用法。

附：YH-P-001《论天干地支暗藏总诀》为“用事日数”表，因底本文字疑讹，未并入本表（见 YH-A-004）。
"""

ZHI = "子丑寅卯辰巳午未申酉戌亥"

HIDDEN = {
    "子": {"members": ["癸"], "text_order": ["癸"], "derived_order": ["癸"], "ben_qi": "癸"},
    "丑": {"members": ["癸", "辛", "己"], "text_order": ["癸", "辛", "己"], "derived_order": ["己", "癸", "辛"], "ben_qi": "己"},
    "寅": {"members": ["甲", "丙", "戊"], "text_order": ["甲", "丙", "戊"], "derived_order": ["甲", "丙", "戊"], "ben_qi": "甲"},
    "卯": {"members": ["乙"], "text_order": ["乙"], "derived_order": ["乙"], "ben_qi": "乙"},
    "辰": {"members": ["乙", "戊", "癸"], "text_order": ["乙", "戊", "癸"], "derived_order": ["戊", "乙", "癸"], "ben_qi": "戊"},
    "巳": {"members": ["庚", "丙", "戊"], "text_order": ["庚", "丙", "戊"], "derived_order": ["丙", "庚", "戊"], "ben_qi": "丙"},
    "午": {"members": ["丁", "己"], "text_order": ["丁", "己"], "derived_order": ["丁", "己"], "ben_qi": "丁"},
    "未": {"members": ["乙", "己", "丁"], "text_order": ["乙", "己", "丁"], "derived_order": ["己", "丁", "乙"], "ben_qi": "己"},
    "申": {"members": ["庚", "壬", "戊"], "text_order": ["庚", "壬", "戊"], "derived_order": ["庚", "壬", "戊"], "ben_qi": "庚"},
    "酉": {"members": ["辛"], "text_order": ["辛"], "derived_order": ["辛"], "ben_qi": "辛"},
    "戌": {"members": ["辛", "丁", "戊"], "text_order": ["辛", "丁", "戊"], "derived_order": ["戊", "辛", "丁"], "ben_qi": "戊"},
    "亥": {"members": ["壬", "甲"], "text_order": ["壬", "甲"], "derived_order": ["壬", "甲"], "ben_qi": "壬"},
}

QI_LABEL = ["本气", "中气", "余气"]


def hidden_of(zhi):
    """返回藏干列表 [{stem, qi, derived}]，derived 标记位次为推导。"""
    rec = HIDDEN[zhi]
    out = []
    for i, stem in enumerate(rec["derived_order"]):
        out.append({
            "stem": stem,
            "qi": QI_LABEL[i] if i < len(QI_LABEL) else "余气",
            "in_text": stem in rec["members"],
            "qi_level": "原文（成员）/ 推导（位次）",
        })
    return out


def members_of(zhi):
    return list(HIDDEN[zhi]["members"])
