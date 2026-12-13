# -*- coding: utf-8 -*-
"""P3 六亲配属与受克（YH-A-018，依据 YH-P-032 六亲总篇）。

配属两套（原文并列）：
- 通用（男女皆用）：正印=母、偏印=偏母/祖父、偏财=父（兼偏妻/妾）、正财=妻、
  比肩=兄弟姐妹、七杀=男（子）、正官=女（女）、食神=男孙、伤官=女孙及祖母；
- 妇人另套：正官=夫、七杀=偏夫、食神=男、伤官=女。

受克规则（原文）：印见财克母及祖母；见比劫阳刃克妻妾及父；官杀多难兄弟；
食伤多难子息；枭印伤孙克祖母。

纪律：受克为定性候选；子女配属多套口径并列，引擎以本篇通用为原文口径，
      现代口径（男命官杀=子女、女命食伤=子女）仅作对照标记，不入结论。
"""
from . import shishen_profile

# 通用配属：十神 -> 六亲（原文 YH-P-032）
GENERAL = [
    ("正印", "母"), ("偏印", "偏母/祖父"),
    ("偏财", "父（兼偏妻/妾）"), ("正财", "妻"),
    ("比肩", "兄弟姐妹"), ("劫财", "兄弟姐妹（异）"),
    ("七杀", "男（子）"), ("正官", "女（女）"),
    ("食神", "男孙"), ("伤官", "女孙及祖母"),
]
# 妇人另套（原文并列）
FEMALE_ALT = [
    ("正官", "夫"), ("七杀", "偏夫"), ("食神", "男"), ("伤官", "女"),
]
# 现代通行子女口径（对照用，不入结论）
MODERN_CHILDREN = "现代通行：男命官杀=子女、女命食伤=子女（非本书原文口径）"


def _n(profile, name):
    alias = {"七杀": "偏官", "倒食": "偏印", "枭神": "偏印"}
    name = alias.get(name, name)
    return profile["counts"].get(name, {}).get("total", 0)


def liuqin_profile(chart, gender="M"):
    profile = shishen_profile.build_profile(chart)
    yin = _n(profile, "正印") + _n(profile, "偏印")
    cai = _n(profile, "正财") + _n(profile, "偏财")
    bijie = _n(profile, "比肩") + _n(profile, "劫财")
    guansha = _n(profile, "正官") + _n(profile, "七杀")
    shishang = _n(profile, "食神") + _n(profile, "伤官")

    rows = []
    for star, rel_name in GENERAL:
        n = _n(profile, star)
        rows.append({"十神": star, "六亲": rel_name, "可见": n > 0, "数": n,
                     "状态": ("旺" if n >= 2 else ("可见" if n == 1 else "无"))})
    alt_rows = []
    if gender == "F":
        for star, rel_name in FEMALE_ALT:
            n = _n(profile, star)
            alt_rows.append({"十神": star, "六亲": rel_name, "可见": n > 0, "数": n})

    keis = []  # 受克候选
    if yin > 0 and cai > 0:
        keis.append({"rule": "印见财→克母及祖母", "evidence": "YH-P-032"})
    if cai > 0 and bijie > 0:
        keis.append({"rule": "见比劫/阳刃→克妻妾及父", "evidence": "YH-P-032"})
    if guansha >= 3:
        keis.append({"rule": "官杀多→难为兄弟", "evidence": "YH-P-032"})
    if shishang >= 3:
        keis.append({"rule": "伤官食神多→难为子息", "evidence": "YH-P-032"})
    if _n(profile, "偏印") > 0 and _n(profile, "食神") > 0:
        keis.append({"rule": "枭印伤孙→克祖母（候选）", "evidence": "YH-P-032"})

    return {
        "gender": gender,
        "配属口径": "YH-P-032 通用（七杀男/正官女）" + ("；妇人另套并列" if gender == "F" else ""),
        "general": rows,
        "female_alt": alt_rows,
        "受克候选": keis,
        "对照标记": [MODERN_CHILDREN,
                   "YH-P-000 十神表以食神为男/伤官为子甥，与总篇七杀男/正官女口径冲突，并列不裁"],
        "宫位": {"年": "祖上", "月": "父母伯叔兄弟门户", "日": "妻妾己身", "时": "子孙"},
        "note": "受克为定性候选；应期属岁运；合化‘不正’判断未实现（合局判据缺失）。",
    }
