# -*- coding: utf-8 -*-
"""从格与专旺格（YH-A-029，依据 M 卷五「外十八格」「弃命从财/从杀」、YH-P-078/080）。

本版据明万历本卷五修正 R3 过强读法：
- 弃命从财：『财神极旺、四柱无依则舍而从之』——**不限于三合**，财旺成势（财极旺/财库多）亦可；
  三合/三会财局仅为结构检索形态，非实际成从的充分条件。
- 弃命从杀：『官杀（金局）太盛、又无制杀、身主无气则从』，忌日主有根及比肩；
  会局(三合/三会)为结构线索之一，官杀太盛成势亦可。
- 专旺五格：炎上(丙丁火局)、润下(壬癸水局)、从革(庚辛金局)、稼穑(戊己辰戌丑未全)、
  曲直(甲乙木局)，以同类局或四库全为结构候选；五格按各自原文另查，不套统一忌财官。

纪律：『会局』非实际成从的充分条件；半合/拱合不判成局；结果均为候选，不落最终吉凶。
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


def yin_follow_reading(chart):
    """R12f: retain the annotated Yin-stem following reading alongside old gates."""
    pillars=chart["pillars"]
    d=pillars[2]["stem"]
    if d not in "乙丁己辛癸":
        return {"入口":False,"实际成从":"欠定"}
    elem=pillars[2]["stem_element"]
    killer=[p["position"]+"支"+p["branch"] for p in pillars
            if any(h["qi"]=="本气" and h["ten_god"]=="偏官" for h in p["hidden"])]
    group=[g["局"] for g in heju.heju_profile(chart)["三合"]
           if relations.KE[g["五行"]]==elem]
    support=[p["position"]+"干"+p["stem"] for p in pillars if p["position"]!="日"
             and p["stem_ten_god"] in ("比肩","劫财","正印","偏印")]
    roots=[p["position"]+"藏"+h["stem"] for p in pillars for h in p["hidden"] if h["element"]==elem]
    return {"入口":len(killer)>=3 or bool(group),"三支本气偏官":killer,"官杀三合全字":group,
            "透扶身":support,"结构根":roots,"依据":"评注五行元理消息赋 L577–581、L906",
            "限制":"三支偏官或官杀三合为两种检索代理，不等于纯杀或无依已证；阴干适用范围为评注，不能直接否决阳干从格。原局扶身存在不等于有效依托。",
            "实际成从":"欠定"}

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
    candidates, unmet, popo, root_conflicts = [], [], [], []
    states = {}
    support = shishen_profile.star_presence(profile, "正印", "偏印", "比肩", "劫财")
    for ge, count, enough, formed, present, label in (
        ("从杀", sha + guan, sha_you, hui_sha, hui_sha_present, "官杀"),
        ("从财", cai, cai_you, hui_cai, hui_cai_present, "财"),
    ):
        name = "弃命" + ge + "格"
        strength = label + ("旧无冲会局线索" if formed else "三见或以上（计数线索，未证成势）")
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
                status = "条件不足"
                reason = strength + "与根并见，实际依托、会局效力及先后均欠定"
                root_conflicts.append({"格": name, "项": "根与会局并见",
                                       "判": "实际成从与破格均欠定", "evidence": "YH-P-078/092"})
            elif weak_only:
                status, reason = "条件不足", strength + "，仅中余气根能否为依欠定"
            else:
                status, reason = "不成立", "旧全藏无根检索门槛未通过；" + strength + "，实际从否欠定"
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
            if not formed:
                status = "条件不足"
                reason += "；计数只供检索，实际成势未证"
            candidate = {"格": name, "成立": bool(formed and not uncertain), "依据": reason,
                         "实际成从": "欠定", "成立字段口径": "旧无冲会局等结构门槛通过（非实际成从）",
                         "忌喜": "从杀喜财，忌根及比肩" if ge == "从杀" else "从财忌杀",
                         "evidence": "YH-P-092 / YH-P-078"}
            if ge == "从杀":
                candidate.update({"会杀": "会官杀局（旧无冲口径）" if formed else "官杀计数线索（成势未证）",
                                  "制杀": "无透干食伤/印制杀"})
            else:
                candidate["会财"] = "会财局（旧无冲口径）" if formed else "财计数线索（成势未证）"
            candidates.append(candidate)
        states[ge] = {"状态": status, "因": reason, "会局必要读法": "具备旧无冲会局" if formed else "未通过旧无冲会局门槛",
                      "实际成从": "欠定", "实际破格": "欠定", "计数": count,
                      "三见检索": count >= 3, "旧无冲会局": bool(formed)}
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
        "阴干从杀评注读法": yin_follow_reading(chart),
        "专旺候选": zhuangwang,
        "从格三态": states,           # 兼容检索状态，非实际成从
        "根局并见": root_conflicts,
        "专旺破格项": zw_popo,
        "专旺观察项": zw_observations,
        "专旺待辨项": zw_pending,
        "未成会项": unmet,
        "会局": {"三合": hj["三合"], "三会": hj["三会"],
                 "会财_成局": hui_cai, "会官杀_成局": hui_sha,
                 "会财存在": hui_cai_present, "会官杀存在": hui_sha_present},
        "破格项": popo,
        "背景": "五行贵在中和；过寒/太过为背景，不作独立规则（YH-P-080）",
        "note": "全藏认根、三见检索及无冲会局均为结构口径；不等于实际无依、无制、成势或成从。原局根局并见不推出先从后破。",
    }


def pattern_conflicts(chart, result):
    """报告和推演链共用同一组竞争关系，不按 trace 是否触发猜测。"""
    candidates = result["从格候选"]
    if not candidates and not result["破格项"] and not result.get("根局并见"):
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


def following_conditions(*,pressure_dominant=None,no_support=None,no_control=None,formed_group=None):
    """Original conditional distinctions; no chart labels inferred.
    M 卷五 从杀格 vs A L4545 会杀必要 reading.
    """
    vals=(pressure_dominant,no_support,no_control,formed_group)
    if any(v is not None and type(v) is not bool for v in vals):raise ValueError("expected bool or None")
    def match(xs):return "前提不符" if False in xs else "条件支持" if all(x is True for x in xs) else "欠定"
    return {"成势读法":match(vals[:3]),"会杀必要读法":match(vals),"实际成从":"欠定",
            "依据":"M卷五弃命从杀格；A L4545–4547",
            "限制":"根/印比的结构存在不等同有效依托；不以假设前提作为自主严格事实"}


def following_directions(*, following=None, phase_wealth=None, phase_killer=None,
                         phase_root=None, phase_peer=None, natal_yi_metal=None, natal_wealth=None):
    """Scoped source predicates, not an actual phase judgment.

    Distinguish natal wealth from luck wealth; the special 乙金局 verse is
    retained as a separate source condition, not a sufficient exclusion.
    """
    vals=(following,phase_wealth,phase_killer,phase_root,phase_peer,natal_yi_metal,natal_wealth)
    if any(v is not None and type(v) is not bool for v in vals):
        raise ValueError("expected bool or None")
    def match(*xs):
        return "前提不符" if False in xs else "条件支持" if all(x is True for x in xs) else "欠定"
    return {"岁运财乡":match(following,phase_wealth),"岁运杀乡":match(following,phase_killer),
            "岁运根气忌":match(following,phase_root),"岁运比肩忌":match(following,phase_peer),
            "乙金局原局财忌":match(following,natal_yi_metal,natal_wealth),
            "依据":{"通论":"固定A L4547；M外十八格弃命从杀格",
                    "专诀":"弃命从杀格附诗：六乙生人巳酉丑，局中切忌财星守（电子转录，待影印）"},
            "实际喜忌":"欠定","实际成破":"欠定",
            "限制":"财乡非原局财星；忌项非充分破格；不得以通论覆盖专诀，亦不得以专诀反断财运必忌"}


def wealth_follow_conditions(*, wealth_dominant=None, no_support=None, formed_group=None,
                             following=None, added_support=None, added_wealth=None,
                             added_officer=None, added_killer=None, body_weak=None):
    """Conditional original readings, not a self-sufficient chart classifier."""
    vals=(wealth_dominant,no_support,formed_group,following,added_support,added_wealth,added_officer,added_killer,body_weak)
    if any(v is not None and type(v) is not bool for v in vals):raise ValueError("expected bool or None")
    def match(*xs):return "前提不符" if False in xs else "条件支持" if all(x is True for x in xs) else "欠定"
    return {"成势读法":match(wealth_dominant,no_support),
            "会财必要读法":match(wealth_dominant,no_support,formed_group),
            "普通财弱喜扶":match(False if following is True else True if following is False else None,body_weak,added_support),
            "从财忌扶":match(following,added_support),"从财喜财":match(following,added_wealth),
            "从财官运诗诀":match(following,added_officer),"从财忌杀通论":match(following,added_killer),
            "实际成从":"欠定","实际喜忌":"欠定",
            "依据":"M外十八格弃命从财；A L4543–4547；论正财及弃命从财诗诀电子整理本",
            "限制":"普通财弱喜扶另须实际身弱；诗诀官与通论杀分列；不把无根等同无依"}
