# -*- coding: utf-8 -*-
"""格局生死引用与岁运引发（YH-A-021，依据 YH-P-066、YH-P-083）。

依据《渊海子平·格局生死引用》与《五行元理消息赋》。只做“原局病根 × 岁运冲合触发 × 有无救应”的
候选输出；‘必死/必入黄泉’作最高风险级候选，不落生死结论，不作现实医学/预测。
合局/冲合判据部分缺失（见 YH-P-001），触发检查标‘待补’，不强行给确定触发。
"""
from . import shishen_profile


def _n(profile, name):
    alias = {"七杀": "偏官", "倒食": "偏印", "枭神": "偏印"}
    name = alias.get(name, name)
    return profile["counts"].get(name, {}).get("total", 0)


def geju_life_death(chart, liunian_gz=None):
    profile = shishen_profile.build_profile(chart)
    yin = _n(profile, "正印") + _n(profile, "偏印")
    guan = _n(profile, "正官")
    sha = _n(profile, "偏官")
    cai = _n(profile, "正财") + _n(profile, "偏财")
    shi = _n(profile, "食神")
    shang = _n(profile, "伤官")
    bijie = _n(profile, "比肩") + _n(profile, "劫财")
    yangren = sum(profile["yangren"].values()) if profile.get("yangren") else 0

    roots = []  # 原局病根
    if yin > 0 and cai > 0:
        roots.append({"病根": "印綬见财", "判": "破印", "救": "柱有比肩庶几有解" if bijie > 0 else "无救则凶", "evidence": "YH-P-054"})
    if guan > 0 and sha > 0:
        roots.append({"病根": "正官见杀（官杀混杂）", "判": "岁运相併必死候选", "救": "", "evidence": "YH-P-054"})
    if cai > 0 and bijie > 0:
        roots.append({"病根": "正财偏财见比肩劫财（分夺）", "判": "岁运冲合必死候选", "救": "", "evidence": "YH-P-054"})
    if shang > 0 and (cai > 0 or guan > 0 or sha > 0):
        roots.append({"病根": "伤官之格（财旺身弱/官杀重见/混杂冲刃）", "判": "岁运又见必死；活则残伤", "救": "", "evidence": "YH-P-054"})
    if guan > 0 and cai > 0 and sha > 0:
        roots.append({"病根": "杀官大忌（财官杀并见）", "判": "岁运相併必死候选", "救": "", "evidence": "YH-P-054"})
    if sha > 0 and shi == 0 and yin == 0:
        roots.append({"病根": "杀重无制", "判": "险", "救": "", "evidence": "YH-P-082"})

    trigger = {"liunian_gz": liunian_gz, "状态": "未检查" if not liunian_gz else "待补（冲合判据缺失）", "note": "岁运冲合/死绝并临判据据 YH-P-001 部分挂起"}

    return {
        "调候用法": "格局生死引用",
        "原局病根": roots,
        "岁运触发": trigger,
        "救应": {"柱有比肩": bijie > 0, "身轻有救提示": True},
        "候选": [
            "最高风险级（必死候选）仅当：原局病根 + 岁运冲合死绝并临 + 无救（待补触发判据）",
            "残伤候选：伤官之格岁运又见（活则残伤）",
            "吉候选：印绶见财但柱有比肩（庶几有解）",
        ],
        "声明": "‘必死/必入黄泉’作古籍条件性最高风险级，不落现实生死或医学判断。",
        "note": "原局病根按十神分布识别；岁运触发判据待补。",
    }
