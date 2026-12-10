# -*- coding: utf-8 -*-
"""排盘与静态解析（十神、藏干、五行分布、阳刃）。"""
from . import calendar as cal
from . import canggan, shishen, relations, shensha

POSITIONS = ["年", "月", "日", "时"]


def _ganzhi_parts(gz):
    return gz[0], gz[1]


def build_chart(y, m, d, hour, minute=0, gender="M", late_zi_shift=True):
    pc = cal.pillars_from_datetime(y, m, d, hour, minute, late_zi_shift=late_zi_shift)
    gzs = [pc["year_gz"], pc["month_gz"], pc["day_gz"], pc["hour_gz"]]
    solar = {"y": y, "m": m, "d": d, "hour": hour, "minute": minute,
             "calendar": "推算格里历（输入口径）"}
    ctx = {
        "jdn": pc["jdn"],
        "jie_ctx": pc["jie_ctx"],
        "conventions": pc["conventions"],
        "notes": pc["notes"],
    }
    chart = _assemble(gzs, solar, gender, ctx)
    chart["_pc"] = pc
    return chart


def build_chart_from_pillars(gzs, gender="M", solar=None):
    """由给定四柱直接建盘（原典命例回推用；不涉及出生时刻与节气）。"""
    ctx = {
        "jdn": None,
        "jie_ctx": {"prev_jie": None, "next_jie": None},
        "conventions": {"source": "给定四柱（不排历）"},
        "notes": ["本盘由四柱直接给定，不含出生时刻；起运/流年换柱等依赖时刻的计算不适用。"],
    }
    return _assemble(gzs, solar or {"calendar": "给定四柱"}, gender, ctx)


def _assemble(gzs, solar, gender, calendar_ctx):
    day_stem = gzs[2][0]

    pillars = []
    for pos, gz in zip(POSITIONS, gzs):
        stem, branch = _ganzhi_parts(gz)
        hidden = canggan.hidden_of(branch)
        hidden_detail = []
        for h in hidden:
            tg = shishen.ten_god(day_stem, h["stem"])
            hidden_detail.append({
                "stem": h["stem"],
                "qi": h["qi"],
                "element": relations.ELEM_OF_GAN[h["stem"]],
                "ten_god": tg["name"],
                "ten_god_aliases": tg["aliases"],
                "qi_level": h["qi_level"],
            })
        stem_tg = shishen.ten_god(day_stem, stem)
        pillars.append({
            "position": pos,
            "ganzhi": gz,
            "stem": stem,
            "branch": branch,
            "stem_element": relations.ELEM_OF_GAN[stem],
            "branch_element": relations.ELEM_OF_ZHI[branch],
            "stem_ten_god": stem_tg["name"],
            "stem_ten_god_aliases": stem_tg["aliases"],
            "stem_is_day_master": (pos == "日"),
            "hidden": hidden_detail,
        })

    # 五行分布（加权=启发式，见 relations.weighted_counts）
    stems = [p["stem"] for p in pillars]
    ben = []
    mid_yu = []
    for p in pillars:
        rec = canggan.HIDDEN[p["branch"]]
        ben.append(relations.ELEM_OF_GAN[rec["ben_qi"]])
        for s in rec["derived_order"][1:]:
            mid_yu.append(relations.ELEM_OF_GAN[s])
    weighted = relations.weighted_counts([relations.ELEM_OF_GAN[s] for s in stems], ben, mid_yu)
    raw = {w: 0 for w in relations.WUXING}
    for s in stems:
        raw[relations.ELEM_OF_GAN[s]] += 1
    for p in pillars:
        for h in p["hidden"]:
            raw[h["element"]] += 1

    zhihua = relations.zhihua_candidates(weighted)
    yr = shensha.locate_yang_ren(pillars)

    return {
        "solar": solar,
        "gender": gender,
        "pillars": pillars,
        "day_master": {
            "stem": day_stem,
            "element": relations.ELEM_OF_GAN[day_stem],
            "polarity": "阳" if day_stem in "甲丙戊庚壬" else "阴",
        },
        "wuxing": {"raw_counts": raw, "weighted_counts": weighted,
                   "weight_note": "天干1.0、支本气1.0、中余气0.5（启发式，推导层，非原文）"},
        "zhihua_candidates": zhihua,
        "yang_ren": yr,
        "calendar_ctx": calendar_ctx,
    }
