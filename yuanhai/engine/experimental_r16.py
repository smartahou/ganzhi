# -*- coding: utf-8 -*-
"""R16 experimental blocks. R15g: 刚柔 operational readings for 弃财就杀
(YH-033-P039) built on the frozen 从格 machinery; nominations only."""
from . import congrong, heju, relations, shishen_profile

# Explicit verse lines (底本A, 段号回链 data/corpus.json). Used as evidence,
# not as chart labels: YH-041/042 身弱论·弃命从杀论.
YIN_FLEX_CONTRA = [
    ("YH-042-P005", "丙火申提，无根从杀", "阳干丙无根可从杀"),
    ("YH-042-P010", "庚金无根，寅宫火局；南方有贵", "阳干庚无根可从杀势"),
    ("YH-042-P009", "戊己亥月，身弱为弃", "阳干戊身弱可弃（从财）"),
    ("YH-041-P016", "癸巳无根，火土重见；透财名彰，露根则贱", "阴干从财；露根破格"),
    ("YH-042-P008", "阴火酉月，弃命就财", "阴干从财"),
    ("YH-042-P015", "从财忌杀；从杀喜财；命逢根气，命殞无猜", "根气一票否决与忌喜"),
]
YIN_SOFT_MENTIONS = [("YH-041-P011", "丁酉阴柔，不怕多水"), ("YH-042-P011", "辛巳阴柔，休囚官杀")]


def _force_tag(chart, elem, count):
    hj = heju.heju_profile(chart)
    formed = any(g["五行"] == elem and g.get("成局") for g in hj["三合"] + hj["三会"])
    present = any(g["五行"] == elem for g in hj["三合"] + hj["三会"])
    if formed:
        return "刚", "全字会局成局"
    if count >= 3:
        return "中", "计数三见（未证成势）"
    if count:
        return "柔", "有载体未成局"
    return "无", "无载体"


def _pos_of(chart, branches):
    bs = set(branches)
    return {p["position"] for p in chart["pillars"] if p["branch"] in bs}


def _carriers(chart, elem):
    out = []
    for p in chart["pillars"]:
        if relations.ELEM_OF_GAN[p["stem"]] == elem:
            out.append((p["position"], "stem", p["stem"]))
        for h in p["hidden"]:
            if h["element"] == elem:
                out.append((p["position"], "hidden", h["stem"]))
    return out


def double_follow(chart):
    """J1 vs J2: 刚柔 readings for the 弃财就杀 verse.

    J1 (刚柔=日干阴阳) is rejected by explicit verse counterexamples (丙/庚/戊
    yang stems 从杀/从财); it is kept only as a falsified reference. J2 reads
    刚柔 as the force tag of the follow-target element (formed group = 刚,
    count>=3 = 中/未证, carriers = 柔) together with the root veto
    (YH-042-P015 命逢根气，命殞无猜). A formed group absorbs carriers of the
    competing element that sit in its branches (same principle as R2: the
    group consumes branch carriers); visible stems are not absorbed.
    Outputs are nominations only: both 成局 = 两从争 (从财忌杀); one 成局 =
    that side nominated; count-only sides are 成势 candidates that never
    decide alone; no formed group = 欠定 pending 会财/会杀 (YH-042-P013/P014).
    """
    base = congrong.cong_ge(chart)
    dm = chart["day_master"]["stem"]
    elem = relations.ELEM_OF_GAN[dm]
    wealth = relations.KE[elem]
    kill_elem = next(x for x, v in relations.KE.items() if v == elem)
    states = base["从格三态"]
    hj = heju.heju_profile(chart)
    formed = {g["五行"]: set(g["支"]) for g in hj["三合"] + hj["三会"] if g.get("成局")}
    cai_car = _carriers(chart, wealth)
    sha_car = _carriers(chart, kill_elem)
    if kill_elem in formed:  # attacking group consumes wealth carriers in its branches
        cai_car = [x for x in cai_car if x[1] == "stem" or x[0] not in _pos_of(chart, formed[kill_elem])]
    if wealth in formed:
        sha_car = [x for x in sha_car if x[1] == "stem" or x[0] not in _pos_of(chart, formed[wealth])]
    cai_n = len(cai_car)
    sha_n = len(sha_car)
    cai_tag = _force_tag(chart, wealth, cai_n)
    sha_tag = _force_tag(chart, kill_elem, sha_n)
    roots = base["无根判定"]
    wugen = roots["无根"]
    zhong_root = bool(roots.get("本气根支"))
    if not wugen and zhong_root:
        j2 = j2m = "不适用（命逢本气根，YH-042-P015）"
    elif not wugen:
        j2 = j2m = "欠定（仅中余气根，能否为依未证）"
    else:
        c, s = cai_tag[0], sha_tag[0]
        strong = ("刚", "中")
        # J2_A: 会局必要读法 (A本 YH-042-P013/P014) — only formed groups decide.
        if c == "刚" and s == "刚":
            j2 = "两从争（从财忌杀，YH-042-P015）"
        elif c == "刚":
            j2 = "从财提名"
        elif s == "刚":
            j2 = "弃财就杀提名"
        else:
            j2 = "欠定（成势读法未证，须会财会杀 YH-042-P013/P014）" if (c == "中" or s == "中") \
                else "欠定（未见成局或成势，须会财会杀 YH-042-P013/P014）"
        # J2_M: 成势读法 (M卷五 弃命从杀格注释) — three carriers count.
        if c in strong and s in strong:
            j2m = "两从争（从财忌杀，YH-042-P015）"
        elif c in strong:
            j2m = "从财提名"
        elif s in strong:
            j2m = "弃财就杀提名"
        else:
            j2m = "欠定（未见成局或成势）"
    return {"J2": j2, "J2_M": j2m, "日主": dm,
            "无根": wugen, "本气根": roots.get("本气根支"), "中余气根": {
                k: roots.get(k) for k in ("中气根支", "余气根支") if roots.get(k)},
            "财刚柔": {"标签": cai_tag[0], "理由": cai_tag[1], "计数": cai_n,
                      "原计数": states["从财"]["计数"]},
            "杀刚柔": {"标签": sha_tag[0], "理由": sha_tag[1], "计数": sha_n,
                      "原计数": states["从杀"]["计数"]},
            "成局吸收": {"杀局支": sorted(formed.get(kill_elem, [])),
                        "财局支": sorted(formed.get(wealth, []))},
            "J1参考已否证": {"读法": "刚柔=日干阴阳（阴柔易从）", "反例": YIN_FLEX_CONTRA,
                            "阴柔描述": YIN_SOFT_MENTIONS},
            "从格三态": {k: {"状态": v["状态"], "因": v["因"]} for k, v in states.items()},
            "忌喜": "从财忌杀；从杀喜财（YH-042-P015）",
            "依据": "YH-041-P001–P016 身弱论；YH-042-P001–P015 弃命从杀论；YH-033-P039 弃财就杀论刚柔",
            "限制": "J1已被明文反例否证，仅存参考；J2把刚柔操作化为从神成局之刚/计数之中/载体之柔，属原创假说；成局吸收仿R2机制，透干不absorb，属原创；根气否决沿用冻结全藏口径；不透支为成从或吉凶；『露根则贱』(YH-041-P016)只在根气否定中体现，不作独立贵贱断。"}


ITEMS = {
    "R16A-01": {
        "locator": "YH-007-P008",
        "pillars": ["乙巳", "乙酉", "癸酉", "乙卯"],
        "result": "名利都无成",
        "reasons": [
            {"名": "金局剋食", "边类": ["偏印夺食"], "文": "被金局来剋乙木", "方向": "印→食"},
            {"名": "食伤剋官", "边类": ["伤官伤官星", "食神克官候选"], "文": "三乙木并卯旺剋我官", "方向": "食伤→官"},
        ],
        "scope": "败局自述原因：食神受制+官星受剋；非单一旺衰标签",
    },
    "R16A-02": {
        "locator": "YH-012-P075",
        "pillars": ["癸酉", "癸亥", "己丑", "乙亥"],
        "result": "财重产厄、亲属亡（非医学）",
        "reasons": [
            {"名": "财重", "边类": [], "文": "此命四柱财重", "方向": "计数"},
            {"名": "财生杀", "边类": ["财生杀"], "文": "（财多身弱、杀随之）", "方向": "财→杀"},
            {"名": "杀攻身", "边类": ["杀攻身"], "文": "杀攻身", "方向": "杀→身"},
        ],
        "scope": "事项层断语；六亲轴只登记不裁决",
    },
}


def item_reason_scan(chart):
    """R16a: project a text item-reason chain onto the frozen edge taxonomy.

    Counts existing edges per class and enumerates structurally missing
    control pairs implied by the five-element cycle but not generated by the
    production RULES (食伤→正官 beyond the R11U 辛日 special case,
    官杀→比劫 entirely). Counts only: no efficacy, no new production edge.
    """
    from . import phase_effects, shishen_profile
    prof = shishen_profile.build_profile(chart)
    g = phase_effects.phase_graph(chart, prof)
    ns = {n["id"]: n for n in g["载体"]}
    by_class = {}
    for e in g["潜在关系"]:
        by_class.setdefault(e["关系"], []).append(
            [list(ns[e["源"]]["稳定标识"]), list(ns[e["目标"]]["稳定标识"])])
    shishang = [n for n in g["载体"] if n["十神"] in ("食神", "伤官")]
    guan = [n for n in g["载体"] if n["十神"] == "正官"]
    guansha = [n for n in g["载体"] if n["十神"] in ("正官", "偏官")]
    bijie = [n for n in g["载体"] if n["十神"] in ("比肩", "劫财")]
    existing = [tuple(map(tuple, x)) for x in by_class.get("伤官伤官星", [])] + \
               [tuple(map(tuple, x)) for x in by_class.get("食神克官候选", [])]
    gap_ss_guan = [[list(x["稳定标识"]), list(y["稳定标识"])] for x in shishang for y in guan
                   if (tuple(x["稳定标识"]), tuple(y["稳定标识"])) not in existing]
    gap_gs_bj = [[list(x["稳定标识"]), list(y["稳定标识"])] for x in guansha for y in bijie]
    return {"边类计数": {k: len(v) for k, v in sorted(by_class.items())},
            "食伤->正官": {"已有": by_class.get("伤官伤官星", []) + by_class.get("食神克官候选", []),
                        "缺失候选": gap_ss_guan},
            "官杀->比劫": {"缺失候选": gap_gs_bj,
                        "说明": "五行动力克向存在，但RULES未生成该类边；文本锚未整理，仅计数"},
            "限制": "只投影冻结边类，不新增生产边、不判效力；缺失候选是分类学缺口，不是自动成立的克。"}


SHADOW_RULES = (
    ("食伤克官候选(影子)", ("食神", "伤官"), ("正官",),
     "YH-007-P008 三乙木并卯旺剋我官（癸用乙为食神被剋后化为伤官）", "有锚"),
    ("官杀克比劫候选(影子)", ("正官", "偏官"), ("比肩", "劫财"), "", "无文本锚"),
)


def _shadow_from_graph(g):
    ns = {n["id"]: n for n in g["载体"]}
    real = {(tuple(ns[e["源"]]["稳定标识"]), tuple(ns[e["目标"]]["稳定标识"]), e["关系"])
            for e in g["潜在关系"]}
    out = []
    for name, src, dst, anchor, anchor_state in SHADOW_RULES:
        for a in g["载体"]:
            if a["十神"] not in src:
                continue
            for b in g["载体"]:
                if b["十神"] not in dst or a["id"] == b["id"]:
                    continue
                key = (tuple(a["稳定标识"]), tuple(b["稳定标识"]), name)
                covered = any((tuple(a["稳定标识"]), tuple(b["稳定标识"]), r) in real
                              for r in ("伤官伤官星", "食神克官候选", "食伤制杀", "杀攻身", "官克身"))
                if key in real or covered:
                    continue
                out.append({"边": name, "源": a["稳定标识"], "目标": b["稳定标识"],
                            "锚": anchor, "锚状态": anchor_state})
    return out


def shadow_edges(chart):
    """R16b: candidate 十神克向 edges missing from the frozen taxonomy.

    Separate layer: never added to the production graph. 食伤→正官 has a
    direct anchor (YH-007-P008); 官杀→比劫 has none and is flagged. Pairs
    already produced by production RULES (伤官伤官星 / 食神克官候选 R11U
    special) are excluded so the shadow layer only counts new coverage.
    """
    from . import phase_effects, shishen_profile
    prof = shishen_profile.build_profile(chart)
    g = phase_effects.phase_graph(chart, prof)
    return {"影子边": _shadow_from_graph(g),
            "限制": "影子层不入生产图、不判效力、不迭代传递；食神克官已有R11U辛日特例时排除重复；官杀克比劫无文本锚，只计数。"}


def luck_shadow_scan(chart, dayun=None, year=None):
    """R16d: shadow pairs per phase, with explicit 'phase-entered' tagging.

    Coexisting layers only (no sequence); a pair is 新生 iff at least one
    carrier belongs to the 大运/流年 injection. No efficacy, no verdict.
    """
    from . import phase_effects, shishen_profile
    prof = shishen_profile.build_profile(chart)
    base_g = phase_effects.phase_graph(chart, prof)
    ph_g = phase_effects.phase_graph(chart, prof, dayun=dayun, year=year)
    base_pairs = {tuple(map(tuple, (e["源"], e["目标"]))) for e in _shadow_from_graph(base_g)}
    out = []
    for e in _shadow_from_graph(ph_g):
        s_pos, t_pos = e["源"][0], e["目标"][0]
        fresh = any(p in ("大运", "流年") for p in (s_pos, t_pos))
        out.append({**e, "新入": fresh,
                    "原局对": tuple(map(tuple, (e["源"], e["目标"]))) in base_pairs})
    return {"大运": dayun, "流年": year,
            "剋官对": [x for x in out if x["边"] == "食伤克官候选(影子)"],
            "限制": "阶段并见，不构成先后；新入边只是候选，不判效力或官星受损程度。"}
