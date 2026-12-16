# -*- coding: utf-8 -*-
"""从格与专旺格（YH-A-029，依据 M 卷五「外十八格」「弃命从财/从杀」、YH-P-078/080）。

本版据明万历本卷五修正 R3 过强读法：
- 弃命从财：『财神极旺、四柱无依则舍而从之』——**不限于三合**，财旺成势（财极旺/财库多）亦可；
  三合/三会财局为其中一种充分形态，非普遍必要条件。
- 弃命从杀：『官杀（金局）太盛、又无制杀、身主无气则从』，忌日主有根及比肩；
  会局(三合/三会)为充分形态之一，官杀太盛成势亦可。
- 专旺五格：炎上(丙丁火局)、润下(壬癸水局)、从革(庚辛金局)、稼穑(戊己辰戌丑未全)、
  曲直(甲乙木局)，以同类局或四库全为结构候选；五格按各自原文另查，不套统一忌财官。

纪律：『会局』为充分非普遍必要；半合/拱合不判成局；结果均为候选，不落最终吉凶。
"""
from . import shishen_profile, heju, relations, huagi, zhuanwang, special_patterns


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
    # 异我之印（如乙见丑中之癸）不计为根。根与能否作为依托分开记录。
    roots = {qi: [] for qi in shishen_profile.QI_LEVELS}
    for p in chart["pillars"]:
        for h in p["hidden"]:
            if h["element"] == dm_elem:
                roots[h["qi"]].append(p["branch"])
    wugen = not any(roots.values())
    root_basis = "同五行藏干（全藏口径，气位为推导）"
    weak_only = not wugen and not roots["本气"] and day_root_counts is None
    if weak_only:
        root_basis += "，仅中余气能否作依托欠定"
    if day_root_counts is not None:
        wugen = day_root_counts == 0
        root_basis = "外部根气计数（反事实）"
    root_info = {"无根": wugen, "依据": root_basis, "生扶计数": shengfu,
                 **{qi + "根支": branches for qi, branches in roots.items()}}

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
    # YH-A-023 的会局必要读法与 YH-A-029 的成势读法分列。
    # 三见只是 R6 的检索阈值，不能凭此把原局有根解释成入从之后又逢根。
    candidates, unmet, popo = [], [], []
    states = {}
    support = shishen_profile.star_presence(profile, "正印", "偏印", "比肩", "劫财")
    for ge, count, enough, formed, present, label in (
        ("从杀", sha + guan, sha_you, hui_sha, hui_sha_present, "官杀"),
        ("从财", cai, cai_you, hui_cai, hui_cai_present, "财"),
    ):
        name = "弃命" + ge + "格"
        strength = label + ("会局" if formed else "三见或以上（计数假说）")
        if not count:
            status, reason = "不成立", "无" + label
        elif ge == "从财" and hui_sha:
            status, reason = "不成立", "官杀会局，从财忌杀，另查从杀条件"
        elif not enough:
            if present and wugen:
                status, reason = "条件不足", label + "会局受冲，成势证据不足"
            else:
                status, reason = "不成立", label + "未见成局或成势线索"
        elif not wugen:
            if formed:
                # 保存 R6 明确成局的反读，和静态认根事实区分。原局不能证明先从后破。
                status = "破格主凶"
                reason = strength + "而见根，仅 R6 假说，是否先从后破欠定"
                popo.append({"格": name, "项": "命逢根气（R6 假说）",
                             "判": "成局与根并见，先后关系欠定", "evidence": "YH-P-078"})
            elif weak_only:
                status, reason = "条件不足", strength + "，仅中余气根能否为依欠定"
            else:
                status, reason = "不成立", "日主有根，" + strength + "不足以推定先从后破"
        elif ge == "从杀" and not wuzhi_sha:
            status, reason = "条件不足", "透干有食伤或印，无制条件不足"
        else:
            # 透干生扶不等于地支有根。藏印只说明存在，不能直接肯定或否定无依。
            uncertain = support["透干"] > 0 or (not formed and yin > 0)
            if uncertain:
                status = "条件不足"
                reason = strength + ("，印比透干，无依未证" if support["透干"]
                                     else "，另见藏印，能否为依欠定")
            else:
                status, reason = "成立", "无根，" + strength + "（结构候选）"
                if yin:
                    reason += "，成局读法下仍须另辨藏印能否为依"
            candidate = {"格": name, "成立": not uncertain, "依据": reason,
                         "忌喜": "从杀喜财，忌根及比肩" if ge == "从杀" else "从财忌杀",
                         "evidence": "YH-P-092 / YH-P-078"}
            if ge == "从杀":
                candidate.update({"会杀": "会官杀局(成)" if formed else "官杀成势",
                                  "制杀": "无透干食伤/印制杀"})
            else:
                candidate["会财"] = "会财局(成)" if formed else "财旺成势"
            candidates.append(candidate)
        states[ge] = {"状态": status, "因": reason, "会局必要读法": "具备会局" if formed else "未成局"}
        if status == "条件不足":
            unmet.append(ge + "：" + reason)

    if len(candidates) >= 2:
        unmet.append("从财/从杀并列线索，须以月令司权与制化再裁")

    zhuangwang = _zhuangwang(chart, hj, profile)
    zw_popo, zw_observations, zw_pending = [], [], []
    for z in zhuangwang:
        if z["格"] == "稼穑格":
            wood = shishen_profile.star_presence(profile, "正官", "偏官")
            water = shishen_profile.star_presence(profile, "正财", "偏财")
            obs, pending = zhuanwang.jiase_checks(wood, water)
            zw_observations.extend(obs)
            zw_pending.extend(pending)
            # 四库齐仅为结构资格；藏木不能直接断为克，原局水财不等于财运。
            continue
        officer = shishen_profile.star_presence(profile, "正官", "偏官")
        wealth = shishen_profile.star_presence(profile, "正财", "偏财")
        obs, pending, excluded = special_patterns.checks(z, officer, wealth)
        zw_observations.extend(obs)
        zw_pending.extend(pending)
        # 兼容旧字段名：这里只记录明确原文条件不满足，不断最终破格。
        zw_popo.extend(excluded)

    return {
        "日主": chart["day_master"]["stem"],
        "无根判定": root_info,
        "从格候选": candidates,
        "专旺候选": zhuangwang,
        "从格三态": states,           # 不成立 / 条件不足 / 成立 / 破格主凶
        "专旺破格项": zw_popo,
        "专旺观察项": zw_observations,
        "专旺待辨项": zw_pending,
        "未成会项": unmet,
        "会局": {"三合": hj["三合"], "三会": hj["三会"],
                 "会财_成局": hui_cai, "会官杀_成局": hui_sha,
                 "会财存在": hui_cai_present, "会官杀存在": hui_sha_present},
        "破格项": popo,
        "背景": "五行贵在中和；过寒/太过为背景，不作独立规则（YH-P-080）",
        "note": "全藏判根、三见成势均属推导。原局有根不代表先从后破。成局见根保留 R6 假说，未决。",
    }


def pattern_conflicts(chart, result):
    """报告和推演链共用同一组竞争关系，不按 trace 是否触发猜测。"""
    candidates = result["从格候选"]
    if not candidates and not result["破格项"]:
        return []
    true_hua = [c["合"] for c in huagi.huagi_profile(chart)["化气候选"]
                if c["近似真化基线"] and not c["竞争条件"]["原文排除线索"]]
    conflicts = []
    if true_hua:
        conflicts.append("格局竞争：化气近似线索（{}）与从格线索并见，条件分别审查，不叠加".format(
            "、".join(true_hua)))
    if len(candidates) > 1:
        conflicts.append("从财、从杀均有线索，须再辨月令与制化")
    return conflicts
