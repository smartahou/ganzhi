# -*- coding: utf-8 -*-
"""《渊海子平》完整推演链（从原始四柱到受原文支持的判断）。

区别于「断语匹配器」：本模块按原文机制给出有序推演步骤，每步说明
  为什么成立 / 哪些条件影响 / 其他规则如何改变 / 例外 / 岁运是否改变 / 原典依据，
并把某步的确定性如实标为：原文 / 推导 / 并列 / 欠定。

不是预设固定流程，而是把前阶段 `docs/mechanism_study.md` 中据原文确立的
判断层次（月令提纲→旺衰分层→会合判据→取格→成破→病药→去留→位置→岁运）
显式化为可追溯链条。凡机制未确定的步，输出竞争/欠定而非强行结论。
"""
from . import paipan
from . import shishen
from . import shishen_profile
from . import relations
from . import heju as heju_mod
from . import congrong
from . import geju_life_death
from . import nvming
from . import experimental_r48
from . import experimental_r49
from . import practice_reading
from . import whole_flow
from . import liuqin
from . import tege
from . import rules, effect_paths, bao_selection, luck_change, conditional_use, strength_evidence, action_scope, effect_counterfactual, control_balance, relative_strength, nonlinear_effects, month_command, temporal_layers, use_arbitration, use_candidates, phase_effects, rescue_constraints, print_rescue, blade_control, killer_remedies, print_tradeoff, body_phase_direction, combination_block, quality_conditions, textual_patterns, month_family, use_roles, alternative_use, special_priority, indirect_officer, formation_scope, pattern_ledger, joint_use, effect_role_semantics, polarity_strength, command_scan, authority_scope, effect_implications, efficacy_limits


def _basis(pid, quote):
    return {"passage_id": pid, "quote": quote}


def _step(name, question, basis, finding, conditions, exceptions, luck_effect, certainty, alternatives=None):
    return {
        "step": name,
        "question": question,
        "basis": basis,
        "finding": finding,
        "conditions": conditions,
        "exceptions": exceptions,
        "luck_effect": luck_effect,
        "certainty": certainty,
        "alternatives": alternatives or [],
    }


def build_chain(pillars, gender="M", dayun_ganzhi=None, liunian_ganzhi=None, jie_ctx=None):
    y, m, d, h = pillars
    # 先从全盘建立可反驳的解释，再与严格链核对。实验结果不能反填严格裁决。
    whole = experimental_r48.assess(pillars, dayun_ganzhi, liunian_ganzhi)
    strategy = whole_flow.present(pillars, dayun_ganzhi, liunian_ganzhi)
    chart = paipan.build_chart_from_pillars([y, m, d, h], gender)
    if jie_ctx:
        chart["calendar_ctx"]["jie_ctx"] = jie_ctx
    dm = chart["day_master"]["stem"]
    dm_elem = relations.ELEM_OF_GAN[dm]
    prof = shishen_profile.build_profile(chart)

    # 十神别名归一：profile 以「偏官」「偏印」为规范键；「七杀」「倒食」「枭神」须先归一，
    # 否则读取恒为 0（R4 曾修 shishen_profile/各规则，独漏本推演链，见 R5 复检）。
    _ALIAS = {"七杀": "偏官", "倒食": "偏印", "枭神": "偏印"}

    def n(x):
        return prof["counts"].get(_ALIAS.get(x, x), {}).get("total", 0)

    steps = []

    # ---- S1 排盘与十神 ----
    counts = {k: n(k)
              for k in ["比肩", "劫财", "食神", "伤官", "正财", "偏财", "正官", "七杀", "正印", "偏印"]}
    steps.append(_step(
        "排盘·十神", "四柱既定，各干支对日主各为何十神？",
        [_basis("YH-P-002", "地支藏遁歌（藏干）"), _basis("YH-P-000", "十神表（阳见阴为正、阴见阳为正）")],
        {"四柱": [p["stem"] + p["branch"] for p in chart["pillars"]],
         "日主": dm, "十神计数": counts},
        "藏干展开后逐位定十神", "—", "十神为后续一切判断的基本单位", "原文"))

    # ---- S2 月令提纲 ----
    r_yl = rules.rule_yueling_tigang(chart)
    steps.append(_step(
        "月令提纲", "月令如何同时参与旺衰与取格？",
        [_basis("YH-P-047", "天时月令号提纲，元有元无旺重举。"),
         _basis("YH-P-047", "月令虽逢建禄，切忌会杀为凶。"),
         _basis("YH-P-086", "生於八月中氣之後，金旺在酉")],
        {"月令关系": r_yl["checks"][0]["result"] if r_yl["checks"] else "",
         "元有/元无": r_yl["checks"][1]["result"] if len(r_yl["checks"]) > 1 else "",
         "节气深浅": next(c["result"] for c in r_yl["checks"] if c["desc"] == "节气深浅"),
         "月内时间": r_yl.get("month_depth", {}),
         "分日司权候选": month_command.reading(chart["pillars"][1]["branch"], dm, chart.get("calendar_ctx", {}).get("jie_ctx")),
         "时间层次": temporal_layers.inspect(dm, chart["pillars"][1]["branch"], chart.get("calendar_ctx", {}).get("jie_ctx")),
         "正官中气例外": temporal_layers.officer_midterm_routes(chart),
         "进退气假说": r_yl.get("seasonal_tendency", []),
         "官星纯杂": r_yl["checks"][2]["result"] if len(r_yl["checks"]) > 2 else ""},
        "月令为提纲：分版本司权候选与实际得令分开，并据藏干透出检索取格锚点",
        ["月令建禄会杀为凶（特殊约束）", "月令司权底本未决；分版本候选另列，不作实际裁决"],
        "岁运与原局月令会合可改其势", "原文原则 / 历法事实 / 进退气假说（司权日数欠定）"))

    # ---- S3 旺衰分层 ----
    cong = congrong.cong_ge(chart)
    steps.append(_step(
        "旺衰·强弱分层", "日主是强是弱？可否弃命相从？",
        [_basis("YH-P-077", "阳木无根，生于丑月；水多转贵，金多则折。"),
         _basis("YH-P-080", "固用不如固本，花繁岂若根深。"),
         _basis("YH-P-064", "四柱无根，得时为旺。日干无气，遇劫为强。"),
         _basis("YH-P-079", "进气死不死，退气生不生。"),
         _basis("YH-P-003", "金能剋木，木坚金缺；木能剋土，土重木折。"),
         _basis("YH-P-069", "木柔金重，利则伤身。"),
         _basis("YH-P-003", "木赖水生，水多木漂；水能生木，木盛水缩。")],
        {"旺衰证据": strength_evidence.inspect(chart), "阴阳分月持势": polarity_strength.inspect(chart), "影印月令分日": command_scan.for_chart(chart), "生旺死绝反例": temporal_layers.stage_counterexamples(chart), "相对力量": relative_strength.inspect(chart), "生克条件": nonlinear_effects.inspect(chart), "寒暖条件建议": quality_conditions.remedy_compare(chart), "无根判定": cong["无根判定"], "阴阳维度": "日主{}（{}）".format(dm, "阳" if dm in "甲丙戊庚壬" else "阴"),
         "生扶": {"印": n("正印") + n("偏印"), "比劫": n("比肩") + n("劫财")},
         "受制": {"官杀": n("正官") + n("七杀"), "财": n("正财") + n("偏财"), "食伤": n("食神") + n("伤官")}},
        "并列得时、根载体、助身载体及竞争关系；不以无根作身弱开关，不以计数决定强弱",
        ["阴阳日主对同一五行吉凶可相反（身弱论）", "不折算百分制（五行生克赋：太过反害）"],
        "岁运得地/得比印可转强，受克泄可转弱", "推导（藏干分层，能否为依待考）",
        ["竞争读法：以五行力量的计分旺衰（本书不支持，仅并列备查）"]))

    # ---- S4 刑冲会合 ----
    # 原局和岁运分算。后来的补局不能倒填为原局取格依据。
    hj = heju_mod.heju_profile(chart)
    extra_zhi = [gz[1] for gz in (dayun_ganzhi, liunian_ganzhi) if gz]
    steps.append(_step(
        "刑冲会合", "地支之间有无三合/六合/冲/刑/害？",
        [_basis("YH-P-085", "寅午戌结成火局，巳酉丑会成金局，亥卯未会成木局，申子辰会成水局。")],
        {"三合": hj["三合"], "三会": hj["三会"], "半合待考": hj["半合待考"], "六合": hj["六合"],
         "六冲": hj["六冲"], "三刑": hj["三刑"], "六害": hj["六害"], "会局关系": hj["会局关系"],
         "冲合权限": hj["冲合权限"]},
        "三字全为会局结构候选，旧无冲口径不裁实际成破；六合/六冲/三刑/六害按配对",
        ["半合/拱合只标待考", "六合化气为推导", "三刑原文有讹取通行"], "岁运地支并入则重算会合",
        "推导（明本列冲对，遇冲是否失效待考）"))

    # ---- S5 取格候选 ----
    month = chart["pillars"][1]
    benqi = month["hidden"][0]["stem"] if month.get("hidden") else None
    ge_cands = []
    if benqi:
        ge_cands.append({"格候选": "月令本气：" + shishen.ten_god(dm, benqi)["name"], "源": "月令本气"})
    visible = {p["stem"] for p in chart["pillars"] if not p["stem_is_day_master"]}
    for hid in month.get("hidden", []):
        if hid["stem"] in visible:
            ge_cands.append({"格候选": "月令透干：" + hid["ten_god"], "源": "元有（藏干透出）"})
    for rel in hj["会局关系"]:
        if rel["全字齐"]:
            ge_cands.append({"格候选": "会局：{}（{}，{}）".format(rel["关系"], rel["局"],
                             "旧无冲口径" if rel["旧无冲口径"] else "有冲竞争待辨"),
                             "源": "三合/三会", "旧无冲口径": rel["旧无冲口径"],
                             "实际成格": "欠定"})
    for c in tege.tege_profile(chart)["候选"]:
        ge_cands.append({"格候选": "特格：{}（{}）".format(c["格"], c["结构检索状态"]), "源": c["evidence"], "实际成格": "欠定", "实际破格": "欠定"})
    for c in cong["从格候选"]:
        ge_cands.append({"格候选": c["格"] + ("（候选）" if c["成立"] else "（欠定）"),
                         "源": c["evidence"]})
    ge_conflicts = congrong.pattern_conflicts(chart, cong)
    steps.append(_step(
        "取格候选", "月令与透干、会局给出哪些格局候选？",
        [_basis("YH-P-047", "官星要纯粹，正偏杂乱反无情；露官藏杀方为福，露杀藏官是祸胎。"),
         _basis("YH-P-066", "八字得局失垣，平生不遇；四柱归垣得令，早岁轩昂。"),
         _basis("YH-P-092", "乙木四柱無依，則捨而從之"),
         _basis("YH-P-057", "六格法曰：『逢官看财』，『逢财看杀』，『逢杀看印』，『逢印看官』。")],
        {"格候选集": ge_cands, "统一格局证据": pattern_ledger.inspect(chart), "原典格名入口裁决": textual_patterns.inspect(chart), "特格排除读法": special_priority.inspect(chart), "虚邀官星路线": indirect_officer.inspect(chart), "专旺局内藏干必然性": formation_scope.inspect(chart), "月令类别跨读法": month_family.inspect(chart), "影印分日类别": command_scan.for_chart(chart), "柱位取格取用权限": authority_scope.inspect(chart), "月官纯杂字面条件": month_family.officer_purity(chart), "说明": "多候选并列，非唯一格",
         "宝法后查": bao_selection.inspect(month, prof["positions"]),
         "从格条件": {name: item["因"] for name, item in cong["从格三态"].items()},
         "从格检索状态": cong["从格三态"], "阴干从杀评注读法": cong["阴干从杀评注读法"], "根局并见": cong["根局并见"],
         "会局全字候选": hj["会局关系"], "实际成破": "欠定",
         "格局竞争": ge_conflicts or "未见化气/从格正面冲突"},
        "月令本气 + 藏干透出（元有）+ 会局；得局与得垣分算",
        ["格可去留变通（去杀留官/去官留杀）", "成局≠得令（得局失垣）",
         "化气真化与从格并存时并列不叠加（见格局竞争）"],
        "岁运可令格由成转破或由破转成",
        "推导（多候选，具体格名归属并列）",
        alternatives=ge_conflicts))

    # ---- S6 成格/破格 ----
    ys = rules.rule_yongshen_guard(chart)
    gj = geju_life_death.geju_life_death(chart, liunian_ganzhi, dayun_ganzhi)
    build = []
    for c in ys["checks"]:
        build.append(c["result"])
    gj_finding = {"病根（原局）": gj["原局病根"], "护用/互制": build or "未见明显伤破"}
    if gj["岁运触发"].get("引动病根"):
        gj_finding["岁运引动"] = gj["岁运触发"]["引动病根"]
    steps.append(_step(
        "成格·破格", "格神是否得用、是否被伤？",
        [_basis("YH-P-082", "用之为官，不可伤……七杀须要制，制伏太过反为凶。"),
         _basis("YH-P-047", "月令虽逢建禄，切忌会杀为凶。")],
        gj_finding,
        "格神实际得用且未受有效伤破方讨论成格；冲刑克合等仅作条件线索",
        ["制伏太过反为凶", "官杀混杂反贱"], "岁运冲合可破已成之格", "推导（结构线索，成破待辨）"))

    # ---- S7 病药 ----
    path_graph = effect_paths.analyze_paths(prof["positions"], day_stem=dm)
    scope = action_scope.inspect(chart, path_graph)
    meds = []
    if gj["救应"]["柱有比肩"] and any(r["病根"] == "印綬见财" for r in gj["原局病根"]):
        meds.append("比肩（印綬见财，庶几有解）")
    if n("食神") > 0 and n("七杀") > 0:
        meds.append("食神（制杀线索）")
    for pair in shishen_profile.seven_killings(chart, prof).get("合杀明细", []):
        meds.append("合杀线索（天干五合）：" + pair)
    steps.append(_step(
        "病药·救应", "原局之病有无药救？去病后何者为用？",
        [_basis("YH-P-020", "乙合之，谓之『贪合忘杀』。"),
         _basis("YH-P-078", "有病方为贵，无伤不是奇；格中如去病，财禄两相随。"),
         _basis("YH-P-083", "如柱有比肩，庶几有解；身轻有救则吉，无救则凶。"),
         _basis("YH-P-062", "财生官，官生印，印生身，富贵双全。"),
         _basis("YH-P-026", "却藉卯中乙木以配合，其杀有情"),
         _basis("YH-P-019", "不可太甚，亦不可不及。"),
         _basis("YH-P-074", "偏正会合，须知合正合偏。")],
        {"病": [r["病根"] for r in gj["原局病根"]] or "未见明显病根",
         "药/救应": meds or "未见明显救应",
         "作用路径": path_graph, "月神受损制益权限": authority_scope.protect_month(path_graph), "统一阻断救应约束": effect_implications.summary(path_graph),
         "作用权限": scope,
         "卯刃合杀阻断条件": combination_block.inspect(chart, path_graph, scope),
         "五行性质阻断候选": quality_conditions.inspect(chart, path_graph), "五行效力与充分性": efficacy_limits.summary(chart, path_graph),
         "官制日刃": blade_control.inspect(chart, path_graph),
         "作用反事实": effect_counterfactual.inspect(path_graph, scope),
         "制伏轻重": control_balance.inspect(path_graph, scope),
         "制杀与扶身竞争": killer_remedies.inspect(path_graph),
         "偏印双端点竞争": print_tradeoff.inspect(path_graph)},
        "先识病→寻药→去病后论用；药与病均须核实具体作用对象和条件",
        ["病重药轻/药被破则救应可能失效；共存不等于作用生效"],
        "岁运新增药的载体仍须核实作用资格", "推导（原文病药原则，路径与优先级待辨）"))

    # ---- S8 用神与去留 ----
    base_use = use_candidates.compare(path_graph)
    extra_use = alternative_use.inspect(path_graph)
    yousha = n("七杀") > 0
    qu = []
    if n("正官") > 0 and n("七杀") > 0:
        qu.append("官杀混杂→去留：去杀留官（论福）/去官留杀（威权）二读并列")
    steps.append(_step(
        "用神·去留", "有杀则先论杀、无杀方论用；官杀混杂如何去留？",
        [_basis("YH-P-079", "有杀只论杀，无杀方论用；只要去杀星，不怕提纲重。"),
         _basis("YH-P-066", "去杀留官方论福，去官留杀有威权。"),
         _basis("YH-P-064", "身旺者用财，身弱者用印。用财去印，用印去财")],
        {"主导": "见七杀，先审其作用与取用条件（非一律制杀）" if yousha else "无杀，论用",
         "去留候选": qu or "无官杀混杂",
         "官杀节气深浅": temporal_layers.officer_timing(dm, chart["pillars"][1]["branch"], prof["positions"], chart.get("calendar_ctx", {}).get("jie_ctx")),
         "伤官财印条件去留": conditional_use.inspect(prof["positions"]),
         "整盘取象实验": {k: whole[k] for k in ("主象", "主角", "所依", "状态", "并列首选", "次选", "边界")},
         "局部取用裁决": use_arbitration.inspect(path_graph), "撮要护用对象审查": use_roles.inspect(path_graph), "非必经取用路线": extra_use,
         "取用方案比较": base_use, "取用路线相容审计": joint_use.inspect(path_graph, base_use, extra_use), "生出与生入双端语义": effect_role_semantics.inspect(path_graph)},
        "有杀先审具体作用与取用条件；制、合、杀印相生、去留等分辨，不以藏杀存在否决财用",
        ["去留取向依身强弱与制化而定，未必唯一"], "岁运改变官杀力量→去留可反转", "原文原则 / 条件裁决（实际取用欠定）"))

    # ---- S9 十神位置作用 ----
    steps.append(_step(
        "十神·位置", "同一十神在天干/地支、在何宫，作用是否不同？",
        [_basis("YH-P-081", "天元羸弱，宫吉不及以为营；日下兴隆，月凶不能成其咎。"),
         _basis("YH-P-066", "天干杀显，无制者贱；地支财伏，暗生者奇。")],
        {"位置权重": "日主强弱优先于宫位；干主显、支主藏；尊（日主/用神）吉则卑凶可自愈"},
        "先看日主（本），再看宫位（末）；干显支藏分工",
        ["尊凶则卑吉无功"], "岁运干支偏重（明本：在干少论地支，在支弃天干）", "原文"))

    # ---- S10 六亲/女命 ----
    lq = liuqin.liuqin_profile(chart, gender)
    nv = nvming.nvming_profile(chart, gender)
    steps.append(_step(
        "六亲·女命", "六亲与（若女命）夫星格局如何？",
        [_basis("YH-P-032", "六亲总篇：偏财为父、正印为母、比肩兄弟、正财妻、七杀子（女命另论）"),
         _basis("YH-P-040", "女命取官为夫，为福星；财旺生官，则夫纳福。")],
        {"性别": gender, "六亲": lq if isinstance(lq, dict) else {}, "女命线索": nv.get("cues", []) if gender == "F" else "（男命略）"},
        "六亲以十神为星；女命取官为夫、官杀一位良",
        ["‘淫贱/孤寒’属类比，不落现实身份"], "岁运引动夫星/子星", "原文/部分（断语为类比）"))

    # ---- S11 岁运引动 ----
    if dayun_ganzhi or liunian_ganzhi:
        natal_graph = phase_effects.phase_graph(chart, prof)
        current_graph = phase_effects.phase_graph(chart, prof, dayun_ganzhi, liunian_ganzhi)
        steps.append(_step(
            "岁运引动", "大运/流年如何改变前述判断？",
            [_basis("YH-P-023", "最怕四柱中岁运临财乡，以伤其印。"),
             _basis("YH-P-083", "印綬见财，行财运、又兼死绝，必入黄泉；如柱有比肩，庶几有解。"),
             _basis("YH-P-078", "得一分三格，财官印綬同；运中逢剋破，一命丧黄泉。"),
             _basis("YH-P-054", "惟待运来制伏，杀神则化为权"),
             _basis("YH-P-055", "盖官星喜逢财旺以生之，印旺以护之"),
             _basis("YH-P-071", "岁宜生运，运喜生身；三位相生，一年称意。"),
             _basis("YH-P-072", "留官去杀莫逢杀，留杀去官官莫逢。")],
            {"大运": dayun_ganzhi, "流年": liunian_ganzhi, "岁运触发": gj.get("岁运触发", {}),
             "并入岁运后会局": heju_mod.heju_profile(chart, extra_zhi)["会局关系"],
             "并入岁运后冲合权限": heju_mod.inspect_clash_scope(chart, extra_zhi),
             "外加支来源": [name for name, gz in (("大运", dayun_ganzhi), ("流年", liunian_ganzhi)) if gz],
             "兴亡条件": luck_change.inspect(chart, prof, dayun_ganzhi, liunian_ganzhi),
             "虚邀官星阶段": indirect_officer.inspect(chart, dayun_ganzhi, liunian_ganzhi),
             "专旺原局岁运分域": formation_scope.inspect(chart, dayun_ganzhi, liunian_ganzhi),
             "岁运对身方向": {name: body_phase_direction.inspect(dm, gz) for name, gz in (("大运", dayun_ganzhi), ("流年", liunian_ganzhi)) if gz},
             "救应作用路径": rescue_constraints.inspect(current_graph),
             "天干合对变化": phase_effects.combination_changes(natal_graph, current_graph),
             "比劫护印阶段对照": print_rescue.compare_phases(natal_graph, current_graph),
             "官制日刃": blade_control.inspect(chart, current_graph),
             "说明": "区分原局重见与岁运新入载体，实际取用与救应另辨"},
            "原局候选→大运/流年分别检查→同阶段竞争与救应待裁；前后运不可由并见推出",
            ["比肩的救应限于印绶见财条，其他条文另辨"], "—（岁运本身即此步）", "推导（岁运触发条件）"))

    narrative = ("【整盘取象·实验假说】" + whole["摘要"] + "。\n"
                 "【全局取舍·实验假说】" + strategy["摘要"] + "\n" + whole["边界"] + "\n"
                 + _narrate(steps, gender))
    cert = {}
    for s in steps:
        cert[s["certainty"]] = cert.get(s["certainty"], 0) + 1
    return {
        "pillars": [y, m, d, h],
        "gender": gender,
        "chain": steps,
        "whole_analysis": whole,
        "cross_book_analysis": experimental_r49.assess(pillars, dayun_ganzhi, liunian_ganzhi),
        "whole_strategy": strategy,
        "practice_reading": practice_reading.read(pillars, dayun_ganzhi, liunian_ganzhi),
        "certainty_summary": cert,
        "narrative": narrative,
        "disclaimer": "本链按《渊海子平》已理解机制推演；未确定处并列/欠定；古籍疾病寿夭仅作历史理论研究，不作现代医学或确定性人生预测。",
    }


def _narrate(steps, gender):
    parts = []
    for s in steps:
        parts.append("【{}】{}".format(s["step"], s["question"]))
        f = s["finding"]
        if isinstance(f, dict):
            bits = []
            for k, v in f.items():
                if isinstance(v, (list, dict)):
                    continue
                bits.append("{}={}".format(k, v))
            if bits:
                parts.append("  结论：" + "；".join(bits))
        parts.append("  依据：" + "；".join("{}「{}」".format(b["passage_id"], b["quote"]) for b in s["basis"]))
        parts.append("  确定性：" + s["certainty"])
    return "\n".join(parts)
