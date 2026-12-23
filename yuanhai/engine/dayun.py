# -*- coding: utf-8 -*-
"""R22: 大运立柱世界（experimental）。

大运排法：年干阴阳 × 性别 决定顺逆，起于月柱，顺/逆行走六十甲子环。
- 阳年男 / 阴年女：顺排；阳年女 / 阴年男：逆排。
本模块只提供纯函数，不落任何默认世界；端点检验用于反向锁定命例隐含世界。
"""
from . import calendar as cal

GAN = cal.GAN
ZHI = cal.ZHI
JIAZI = cal.JIAZI
CORNER = {("丑", "寅"), ("辰", "巳"), ("未", "申"), ("戌", "亥")}


def direction(year_stem, gender):
    """原有排运接口。按年干阴阳和 M/F 性别决定顺逆。"""
    yang_year = year_stem in "甲丙戊庚壬"
    if gender == "M":
        d = 1 if yang_year else -1
    else:
        d = -1 if yang_year else 1
    return d, "明本 M 卷一论起大运法，阳男阴女顺、阴男阳女逆（按年干定阴阳为计算约定）"


def start_age(pillars_ctx, y, m, d, hour, minute, gender):
    """恢复原有起运接口，按实际节距三日折一年。"""
    dirc, dnote = direction(pillars_ctx["year_gz"][0], gender)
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
    years = delta / 3.0
    yy, mo = divmod(int(round(years * 12)), 12)
    return {
        "direction": dirc, "direction_rule": dnote, "anchor": anchor,
        "days": round(delta, 4), "start_age_years": round(years, 3),
        "start_age_desc": "{}岁{}个月（按三日为年折算）".format(yy, mo),
        "method_note": "明本 M 卷一论节、三日为年。按实际节距连续折算，同辰交节等又说另考",
    }


def dayun_list(month_gz, dirc, start_age_years, count=10):
    """恢复原有十年大运及接木提示，提示不生成吉凶。"""
    base = JIAZI.index(month_gz)
    out = []
    prev = None
    for i in range(1, count + 1):
        gz = JIAZI[(base + dirc * i) % 60]
        age0 = round(start_age_years + (i - 1) * 10, 3)
        step = {"index": i, "ganzhi": gz, "start_age": age0,
                "end_age": round(age0 + 10, 3), "jie_mu": None}
        if prev is not None:
            pb, cb = prev[1], gz[1]
            ps, cs = prev[0], gz[0]
            flags = []
            pair = (pb, cb) if dirc == 1 else (cb, pb)
            if pair in CORNER:
                flags.append("转角接木（{}→{}）".format(pb, cb))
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


def annual_context(solar, steps, year):
    """立春至下个立春，左闭右开。返回交集最长的原运步及全部时段，不补运。"""
    birth = cal._civil_to_jd(*(solar[k] for k in ("y", "m", "d", "hour", "minute")))
    lo, hi = cal._lichun_jd_of_year(year), cal._lichun_jd_of_year(year + 1)
    segments = []
    current = None
    longest = -1
    covered = 0.0
    for step in steps:
        a = max(lo, birth + step["start_age"] * 365.2422)
        b = min(hi, birth + step["end_age"] * 365.2422)
        if a >= b:
            continue
        covered += b - a
        days = round(b - a, 3)
        segments.append({"大运": step["ganzhi"], "距立春天数": round(a - lo, 3), "交集天数": days})
        # 与展示层按同一精度选择。等长时保留排在前面的一段。
        if days > longest:
            current, longest = step, days
    return current, {
        "公历年": year, "流年": cal.year_ganzhi_of_astro_year(year), "运段": segments,
        "已排运限外天数": round(max(0, hi - lo - covered), 2),
        "约定": "立春起算。按既有起运岁数和每年365.2422日近似切分，交运时点受起运取整影响。",
        "选运方式": "默认取立春年交集最长的运段，等长取前段，运限外不补运。",
    }


def _yang_year(year_gz):
    if year_gz not in JIAZI:
        raise ValueError('年柱不在六十甲子中')
    return direction(year_gz[0], 'M')[0] == 1

def worlds(year_gz):
    """Return dict of possible worlds: {'顺': forward_bool_true_gender...,}"""
    yang = _yang_year(year_gz)
    return {
        "顺": {"gender": "男" if yang else "女", "forward": True},
        "逆": {"gender": "女" if yang else "男", "forward": False},
    }

def dayun_sequence(month_gz, forward, n=10):
    """从月柱开始（不含月柱本身），顺/逆取 n 个大运柱。"""
    idx = JIAZI.index(month_gz)
    step = 1 if forward else -1
    return [JIAZI[(idx + step * (k + 1)) % 60] for k in range(n)]

def implied_world(year_gz, month_gz, named_pillars):
    """检验哪些世界包含全部被文本点名的运柱。返回 {世界: {'运序列': [...], '全部命中': bool}}"""
    out = {}
    for wname, w in worlds(year_gz).items():
        seq = dayun_sequence(month_gz, w["forward"], n=12)
        hit = all(p in seq for p in named_pillars)
        out[wname] = {"性别": w["gender"], "forward": w["forward"], "运序列": seq, "全部命中": hit}
    return out
