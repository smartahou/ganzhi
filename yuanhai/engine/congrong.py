# -*- coding: utf-8 -*-
"""从格与专旺格（YH-A-029，依据 M 卷五「外十八格」「弃命从财/从杀」、YH-P-078/080）。

本版据明万历本卷五修正 R3 过强读法：
- 弃命从财：『财神极旺、四柱无依则舍而从之』——**不限于三合**，财旺成势（财极旺/财库多）亦可；
  三合/三会财局为其中一种充分形态，非普遍必要条件。
- 弃命从杀：『官杀（金局）太盛、又无制杀、身主无气则从』，忌日主有根及比肩；
  会局(三合/三会)为充分形态之一，官杀太盛成势亦可。
- 专旺五格：炎上(丙丁火局)、润下(壬癸水局)、从革(庚辛金局)、稼穑(戊己辰戌丑未全)、
  曲直(甲乙木局)，以同类三合或三会全为成立、忌官杀财冲。

纪律：『会局』为充分非普遍必要；半合/拱合不判成局；结果均为候选，不落最终吉凶。
"""
from . import shishen_profile, heju, relations


def _n(profile, name):
    alias = {"七杀": "偏官", "倒食": "偏印", "枭神": "偏印"}
    name = alias.get(name, name)
    return profile["counts"].get(name, {}).get("total", 0)


ZHUANWANG_NAME = {"火": "炎上格", "水": "润下格", "金": "从革格", "木": "曲直格", "土": "稼穑格"}


def _zhuangwang(chart, hj, profile):
    """专旺格候选：同类三合/三会全（日主与局五行相同），土取辰戌丑未全。"""
    dm_elem = relations.ELEM_OF_GAN[chart["day_master"]["stem"]]
    zhi = [p["branch"] for p in chart["pillars"]]
    out = []
    # 三合/三会同类且成局
    for s in hj["三合"] + hj["三会"]:
        if s["五行"] == dm_elem:
            out.append({"格": ZHUANWANG_NAME[dm_elem], "局": s["局"],
                        "成局": s.get("成局", True), "受破": s.get("受破", ""),
                        "成立": bool(s.get("成局", True)), "evidence": "YH-P-092"})
    # 稼穑：戊己日见辰戌丑未全（土无三合）
    if dm_elem == "土" and all(b in zhi for b in ("辰", "戌", "丑", "未")):
        out.append({"格": "稼穑格", "局": "辰戌丑未全", "成局": True, "受破": "",
                    "成立": True, "evidence": "YH-P-092"})
    # 去重
    seen, uniq = set(), []
    for x in out:
        if x["格"] not in seen:
            seen.add(x["格"]); uniq.append(x)
    return uniq


def cong_ge(chart, day_root_counts=None):
    """day_root_counts: 可选，外部日主根气计数；未提供时以『地支藏干同我之根』自动判定。"""
    profile = shishen_profile.build_profile(chart)
    dm_elem = relations.ELEM_OF_GAN[chart["day_master"]["stem"]]
    yin = _n(profile, "正印") + _n(profile, "偏印")
    bijie = _n(profile, "比肩") + _n(profile, "劫财")
    cai = _n(profile, "正财") + _n(profile, "偏财")
    sha = _n(profile, "偏官")
    guan = _n(profile, "正官")

    shengfu = yin + bijie
    # 日主之『根』：地支藏干中含『同我五行』者（比劫本中余气皆可为根，如戊见寅巳之戊、乙见辰之乙）；
    # 异我之印（如乙见丑中之癸）不计为根。无根方论从。
    root_branches = []
    for p in chart["pillars"]:
        if any(relations.ELEM_OF_GAN[h["stem"]] == dm_elem for h in p["hidden"]):
            root_branches.append(p["branch"])
    wugen = len(root_branches) == 0
    root_basis = "地支藏干同我根计数" if day_root_counts is None else "外部根气计数"
    if day_root_counts is not None:
        wugen = day_root_counts == 0
    can_root = len(root_branches) > 0

    hj = heju.heju_profile(chart)
    hui_cai = hj.get("会财_成局", hj["会财"])          # 须为『成局』方作会局之力
    hui_cai_present = hj["会财"]                        # 仅存在（含受破）
    hui_sha = hj.get("会官杀_成局", hj["会官杀"])
    hui_sha_present = hj["会官杀"]

    pillars = chart["pillars"]
    sheng_e = relations.SHENG[dm_elem]
    yin_e = next(k for k, v in relations.SHENG.items() if v == dm_elem)
    zhisha_stems = [p["stem"] for i, p in enumerate(pillars)
                    if i != 2 and relations.ELEM_OF_GAN[p["stem"]] in (sheng_e, yin_e)]
    wuzhi_sha = len(zhisha_stems) == 0

    sha_you = hui_sha or (sha + guan) >= 3          # 官杀旺（会局成 或 成势）
    cai_you = hui_cai or cai >= 3                   # 财旺（会局成 或 成势）
    # 从神之「势」是否已成（决定是否有从格之背景）——用于区分『不成立』与『似从而有根』
    cong_context = {"从杀": (sha + guan) > 0 and sha_you,
                    "从财": cai > 0 and cai_you}

    candidates = []
    unmet = []
    states = {}   # 三态：不成立 / 条件不足 / 成立 / 破格主凶（似从而有根）

    # ---- 从杀 ----
    if (sha + guan) == 0:
        states["从杀"] = {"状态": "不成立", "因": "无官杀，无从杀可言"}
    elif not sha_you:
        if can_root:
            states["从杀"] = {"状态": "不成立", "因": "官杀不旺且日主有根，普通命局"}
        elif hui_sha_present:
            states["从杀"] = {"状态": "条件不足", "因": "会官杀局受破（被冲）且官杀势不足"}
            unmet.append("会官杀局受破（被冲）且官杀势不足，未入从格")
        else:
            states["从杀"] = {"状态": "不成立", "因": "官杀势不足，无从可论"}
            unmet.append("从杀须官杀会局或太盛，本命官杀势不足，未入从格")
    else:  # 官杀旺
        if not wugen:
            # 似从而日主有根：原文『命逢根气，命殞无猜』——诚为破格主凶之候
            states["从杀"] = {"状态": "破格主凶", "因": "官杀旺而日主藏干有根，似从实不从"}
        elif not wuzhi_sha:
            states["从杀"] = {"状态": "条件不足", "因": "官杀旺但透干有食伤/印制化（无制不满足）"}
            unmet.append("从杀虽官杀旺，但透干有食伤/印制化，未入从格")
        else:
            candidates.append({"格": "弃命从杀格",
                               "会杀": "会官杀局(成)" if hui_sha else "官杀成势",
                               "制杀": "无透干食伤/印制杀",
                               "成立": True,
                               "忌喜": "从杀喜财，忌日主有根及比肩",
                               "evidence": "YH-P-092 / YH-P-078"})
            states["从杀"] = {"状态": "成立", "因": "无根＋官杀旺＋无透干制"}

    # ---- 从财 ----
    if cai == 0:
        states["从财"] = {"状态": "不成立", "因": "无财，无从财可言"}
    elif hui_sha:
        # 官杀会局，财之从格让位从杀（并列候选另议），不从财
        states["从财"] = {"状态": "不成立", "因": "本命官杀会局，格归从杀，不入从财"}
        unmet.append("本命官杀会局，格归从杀，不入从财")
    elif not cai_you:
        if can_root:
            states["从财"] = {"状态": "不成立", "因": "财不旺且日主有根，普通命局"}
        elif hui_cai_present:
            states["从财"] = {"状态": "条件不足", "因": "会财局受破（被冲）且财势不足"}
            unmet.append("会财局受破（被冲）且财势不足，未入从格")
        else:
            states["从财"] = {"状态": "不成立", "因": "财势不足，无从可论"}
            unmet.append("从财须财神极旺（会局或财旺成势），本命财势不足，未入从格")
    else:  # 财旺
        if not wugen:
            states["从财"] = {"状态": "破格主凶", "因": "财旺而日主藏干有根，似从实不从"}
        else:
            candidates.append({"格": "弃命从财格",
                               "会财": "会财局(成)" if hui_cai else "财旺成势",
                               "成立": True,
                               "忌喜": "从财忌杀", "evidence": "YH-P-092 / YH-P-078"})
            states["从财"] = {"状态": "成立", "因": "无根＋财旺＋无官杀会局"}

    # 财杀两旺并列提示
    if len(candidates) >= 2:
        unmet.append("财杀两旺，从财/从杀并列候选，须以月令司权与制化再裁")

    zhuangwang = _zhuangwang(chart, hj, profile)
    zw_popo = []
    for z in zhuangwang:
        # 忌官杀财冲：见官杀或财则破格
        if (sha + guan) > 0:
            zw_popo.append({"格": z["格"], "项": "见官杀", "判": "破格（专旺忌官杀）", "evidence": "YH-P-092"})
        if cai > 0:
            zw_popo.append({"格": z["格"], "项": "见财", "判": "专旺忌财（须辨护格）", "evidence": "YH-P-092"})
        if not z.get("成局", True):
            zw_popo.append({"格": z["格"], "项": "局受冲破", "判": "成局受破", "evidence": "YH-P-092"})

    # 破格主凶：**仅当确有从神旺之背景（cong_context）而日主有根**——即『似从而有根』，
    # 原文『命逢根气，命殞无猜』方有所指。普通有根命局不得输出从格破格主凶。
    popo = []
    if can_root:
        for ge, ctx in cong_context.items():
            if ctx:
                popo.append({"格": "弃命" + ("从杀格" if ge == "从杀" else "从财格"),
                             "项": "命逢根气（日主藏干根）", "判": "破格主凶（命殞无猜候选）",
                             "evidence": "YH-P-078"})

    return {
        "日主": chart.get("day") if isinstance(chart, dict) else None,
        "无根判定": {"无根": wugen, "依据": root_basis, "生扶计数": shengfu,
                     "本气根支": root_branches},
        "从格候选": candidates,        "专旺候选": zhuangwang,
        "从格三态": states,           # 不成立 / 条件不足 / 成立 / 破格主凶
        "专旺破格项": zw_popo,
        "未成会项": unmet,
        "会局": {"三合": hj["三合"], "三会": hj["三会"],
                 "会财_成局": hui_cai, "会官杀_成局": hui_sha,
                 "会财存在": hui_cai_present, "会官杀存在": hui_sha_present},
        "破格项": popo,
        "背景": "五行贵在中和；过寒/太过为背景，不作独立规则（YH-P-080）",
        "note": "三态（不成立/条件不足/成立/破格主凶）区分：仅『从神旺而有根』者方为破格主凶；"
                "会财/会杀为充分非普遍必要（财旺/杀盛成势亦可从）；半合不判成局；结果为候选。",
    }
