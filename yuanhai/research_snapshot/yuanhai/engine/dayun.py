# -*- coding: utf-8 -*-
"""YH-A-009 大运排法（十年一运）。

依据分层：
- 原文：大运从月令起（“运就月上起”，YH-P-008）；
       十年一运（“运行则一辰十载”，YH-P-081 珞琭子消息赋）；
       起运折除“三日为年”（同上）。
- 通行排盘法（非本书原文，报告中标注）：
       顺逆：阳年男/阴年女顺行，阴年男/阳年女逆行；
       起运年数 = 出生到下一节（顺）/上一节（逆）的天数 ÷ 3；
       余数折月：1 日 = 4 个月。
- 接木：交运结构的提示性标记（干支接木 / 转角接木），原文措辞含混（见 YH-P-008 歧义），
       仅作“结构警示”输出，不单独生成吉凶结论。
"""
from . import calendar as cal

GAN = cal.GAN
ZHI = cal.ZHI
JIAZI = cal.JIAZI

CORNER = {("丑", "寅"), ("辰", "巳"), ("未", "申"), ("戌", "亥")}


def direction(year_stem, gender):
    """gender: 'M'/'F'。返回 +1 顺行 / -1 逆行 与口径说明。"""
    yang_year = year_stem in "甲丙戊庚壬"
    if gender == "M":
        d = 1 if yang_year else -1
    else:
        d = -1 if yang_year else 1
    return d, "通行排盘法：阳年男/阴年女顺行，阴年男/阳年女逆行（非本书原文）"


def start_age(pillars_ctx, y, m, d, hour, minute, gender):
    """计算起运。pillars_ctx 来自 calendar.pillars_from_datetime。"""
    year_stem = pillars_ctx["year_gz"][0]
    dirc, dnote = direction(year_stem, gender)
    jd_birth = pillars_ctx["jd_birth"]
    prev_jie = pillars_ctx["jie_ctx"]["prev_jie"]
    next_jie = pillars_ctx["jie_ctx"]["next_jie"]
    if dirc == 1:
        if not next_jie:
            raise ValueError("缺少下一节，无法起运")
        delta = next_jie["jd"] - jd_birth
        anchor = "距下一节（{}）".format(next_jie["name"])
    else:
        delta = jd_birth - prev_jie["jd"]
        anchor = "距上一节（{}）".format(prev_jie["name"])
    years = delta / 3.0  # 三日为年（原文，YH-P-081）
    total_months = int(round(years * 12))
    yy, mo = divmod(total_months, 12)
    return {
        "direction": dirc,
        "direction_rule": dnote,
        "anchor": anchor,
        "days": round(delta, 4),
        "start_age_years": round(years, 3),
        "start_age_desc": "{}岁{}个月（按三日为年折算）".format(yy, mo),
        "method_note": "起运折除：三日为年（原文）；方向为通行排盘法（非原文）",
    }


def dayun_list(month_gz, dirc, start_age_years, count=10):
    """自月柱起，按方向推 10 步大运。返回含接木标记。"""
    base = JIAZI.index(month_gz)
    out = []
    prev = None
    for i in range(1, count + 1):
        idx = (base + dirc * i) % 60
        gz = JIAZI[idx]
        age0 = round(start_age_years + (i - 1) * 10, 3)
        step = {
            "index": i,
            "ganzhi": gz,
            "start_age": age0,
            "end_age": round(age0 + 10, 3),
            "jie_mu": None,
        }
        if prev is not None:
            pb, cb = prev[1], gz[1]
            ps, cs = prev[0], gz[0]
            flags = []
            pair = (pb, cb) if dirc == 1 else (cb, pb)
            if pair in CORNER:
                flags.append("转角接木（{}→{}）".format(pb, cb))
            # 干支接木：癸甲相接（含六十甲子回环）。原文举例“甲戌接癸亥”与序列不符，存疑照录。
            if (ps, cs) in [("癸", "甲"), ("甲", "癸")]:
                flags.append("干支接木（{}→{}，出癸入甲之类）".format(ps, cs))
            if flags:
                step["jie_mu"] = flags
        out.append(step)
        prev = gz
    return out


def dayun_full(pillars_ctx, y, m, d, hour, minute, gender, count=10):
    sa = start_age(pillars_ctx, y, m, d, hour, minute, gender)
    steps = dayun_list(pillars_ctx["month_gz"], sa["direction"], sa["start_age_years"], count)
    return {"start": sa, "steps": steps}
