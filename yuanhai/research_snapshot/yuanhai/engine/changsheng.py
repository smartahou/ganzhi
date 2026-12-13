# -*- coding: utf-8 -*-
"""十二长生（YH-A-032 辅助）：十干在十二支之长生/沐浴/…/死/墓/绝/胎/养。

原典依据：五行元理消息赋（YH-P-066）逐干给出长生与死地：
  「阳木（甲）生亥死午」「阴木（乙）跨马（午）逢猪（亥）」「艮（寅）生丙而遇鸡（酉）死」
  「兑（酉）生丁而逢虎（寅）伤」「戊藏寅而西方（酉）没」「己生酉而艮（寅）中亡」
  「庚逢蛇（巳）而崢嶸，运见鼠（子）亦难当」「辛生子死在巽（巳）地」
  「壬生申藏于震（卯）方」「兔（卯）生癸水衣禄足，运行猴（申）地见灾殃」。
据此十干长生位为：甲亥、乙午、丙寅、丁酉、戊寅、己酉、庚巳、辛子、壬申、癸卯；
阳干顺行、阴干逆行（通行排盘基础，标『通行』）。本表逐干复验，十干死地全部与原典吻合。

用途：格局生死引用（YH-P-083）『行财运又兼死绝』之『死/绝』判定；
      五言独步（YH-P-078）『进气死不死，退气生不生』之进退气参照。
纪律：长生位=原文（YH-P-066 死地反推＋阳顺阴逆通行法）；单干单支之『死/绝』为原文可判，
      非数值旺衰。
"""
GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"

# 十二长生名（索引 0..11）
STAGES = ["长生", "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝", "胎", "养"]

# 十干长生位（YH-P-066 反推；与死地逐干吻合）
CHANGSHENG = {"甲": "亥", "乙": "午", "丙": "寅", "丁": "酉", "戊": "寅",
              "己": "酉", "庚": "巳", "辛": "子", "壬": "申", "癸": "卯"}

YANG = set("甲丙戊庚壬")

# 死地（原文直给，单列以便核对）
SI_DI = {"甲": "午", "乙": "亥", "丙": "酉", "丁": "寅", "戊": "酉",
         "己": "寅", "庚": "子", "辛": "巳", "壬": "卯", "癸": "申"}


def stage(stem, branch):
    """返回 (stage_name, index)。阳干顺行、阴干逆行。"""
    if stem not in CHANGSHENG or branch not in ZHI:
        raise ValueError((stem, branch))
    base = ZHI.index(CHANGSHENG[stem])
    b = ZHI.index(branch)
    if stem in YANG:
        idx = (b - base) % 12
    else:
        idx = (base - b) % 12
    return STAGES[idx], idx


def is_si(stem, branch):
    return stage(stem, branch)[0] == "死"


def is_jue(stem, branch):
    return stage(stem, branch)[0] == "绝"


def si_or_jue(stem, branch):
    st = stage(stem, branch)[0]
    return st in ("死", "绝")


def verify():
    """自检：十干死地与 YH-P-066 原文死地逐一吻合。"""
    for stem, sid in SI_DI.items():
        got = stage(stem, sid)[0]
        assert got == "死", (stem, sid, got)
    return True
