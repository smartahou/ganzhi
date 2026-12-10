# -*- coding: utf-8 -*-
"""从格弃命条件（YH-A-023，依据 YH-P-047、YH-P-048、YH-P-049）。

依据《身弱论》《弃命从杀论》《五行生克赋》：
- 从格成立：日主无根（无本气根、无印/比生扶）且弃命相从；
- 必须“会财/会杀”（财/杀成会局），否则不入从格；
- 从财忌杀、从杀喜财；命逢根气则格破主凶（命殞无猜）。
合局判据（会财/会杀）部分缺失（见 YH-P-001），以十神数量作近似并标‘待补’，不强行给确定从格。
"""
from . import shishen_profile


def _n(profile, name):
    return profile["counts"].get(name, {}).get("total", 0)


def cong_ge(chart, day_root_counts=None):
    """day_root_counts: 可选，日主根气计数（藏干本气/禄、印比生扶）判定‘无根’；
    未提供时用印比偏少近似并标‘启发式’。"""
    profile = shishen_profile.build_profile(chart)
    yin = _n(profile, "正印") + _n(profile, "偏印")
    bijie = _n(profile, "比肩") + _n(profile, "劫财")
    cai = _n(profile, "正财") + _n(profile, "偏财")
    sha = _n(profile, "七杀")
    guan = _n(profile, "正官")
    shishang = _n(profile, "食神") + _n(profile, "伤官")

    shengfu = yin + bijie  # 生扶（印+比劫）
    wugen = shengfu == 0
    root_basis = "藏干根气计数" if day_root_counts is not None else "启发式（印比=0近似无根）"
    if day_root_counts is not None:
        wugen = day_root_counts == 0

    candidates = []
    if wugen:
        if cai > 0 and cai >= sha and cai >= guan:
            candidates.append({"格": "弃命从财格", "会财": "待补（合局判据缺失）", "忌喜": "从财忌杀", "evidence": "YH-P-048"})
        if sha > 0 and sha >= cai:
            candidates.append({"格": "弃命从杀格", "会杀": "待补（合局判据缺失）", "忌喜": "从杀喜财", "evidence": "YH-P-048"})
    popo = []
    if shengfu > 0:
        popo.append({"项": "命逢根气", "判": "从格破格主凶（命殞无猜候选）", "evidence": "YH-P-048"})

    return {
        "日主": chart.get("day") if isinstance(chart, dict) else None,
        "无根判定": {"无根": wugen, "依据": root_basis, "生扶计数": shengfu},
        "从格候选": candidates,
        "破格项": popo,
        "背景": "五行贵在中和；过寒/太过为背景，不作独立规则（YH-P-049）",
        "note": "会财/会杀判据待补；无根判定未提供根气计数时为启发式。",
    }
