"""R45 制伏的来源、分配与次序。实验层不以条文后果作输入，不推断实际祸福。"""
from functools import lru_cache

from . import dayun as luck, heju, paipan, phase_effects, relations, shishen_profile
from . import experimental_r13 as r13, experimental_r14 as r14, experimental_r15 as r15
from . import experimental_r44 as r44

READINGS = ("整组分层", "同类透引")
MODELS = ("H11", "H13")


@lru_cache(maxsize=256)
def _strength(pillars):
    chart = paipan.build_chart_from_pillars(list(pillars))
    graph = phase_effects.phase_graph(chart, shishen_profile.build_profile(chart))
    pred = r13.infer(chart, graph)
    w = r13.scoped_worlds(chart, graph, pred, r13.function_worlds(graph, pred)["H8"])
    return tuple(r15.strength_clash(chart, graph, w[m], r14.strength(chart, graph, w[m]))
                 ["模型"]["G17"] for m in MODELS)


def _capacity(sources, killers, nodes):
    """每制一杀、每明印最多拦一源。整组与透引的合格源均可连每一杀。"""
    f = sum(n["十神"] == "食神" for n in sources)
    x, y = [sum(n["十神"] == god and n["where"] == "stem" for n in nodes)
            for god in r44.PRINT]
    lo = r44.bounds(f, len(sources) - f, x, y)["单印单源余源下界"]
    hi = len(sources)
    if not killers:
        verdict = "无杀"
    elif hi == 0:
        verdict = "无食伤接入"
    elif hi < killers:
        verdict = "一源一杀不遍"
    elif lo < killers:
        verdict = "能否遍制取决于印"
    elif lo > killers:
        verdict = "遍制后仍有余源"
    elif hi == killers:
        verdict = "一对一恰足"
    else:
        verdict = "可遍制，余量待辨"
    return {"余源区间": [lo, hi], "遍制后净余区间": [lo - killers, hi - killers],
            "分配": verdict}


def _stage(chart, profile, d, y, strong, previous):
    graph = phase_effects.phase_graph(chart, profile, d, y)
    nodes = graph["载体"]
    edges = r44._control(nodes, graph["潜在关系"])
    ref = r44._ref
    killers = [n for n in nodes if n["十神"] == "偏官"]
    exposed = [n for n in killers if n["where"] == "stem"]
    stage = "流年" if y else "大运" if d else "原局"
    incoming = [n for n in nodes if n["position"] == stage]
    branches = {p["branch"] for p in chart["pillars"]} | {p[1] for p in (d, y) if p}
    output = relations.SHENG[chart["pillars"][2]["stem_element"]]
    joined = ["".join(g) for g, element in heju.SANHE.items()
              if element == output and set(g) <= branches]
    result = {"阶段": stage, "干支": y or d, "杀": sorted(map(ref, killers)),
              "见正官": any(n["十神"] == "正官" for n in nodes),
              "合杀": edges["合杀另路"], "食伤三合齐支": joined,
              "本层添杀": [ref(n) for n in incoming if n["十神"] == "偏官"],
              "本层见财": [ref(n) for n in incoming if n["十神"] in r44.WEALTH]}
    for reading in READINGS:
        eligible = {src for src, _ in edges[reading]}
        sources = [n for n in nodes if ref(n) in eligible]
        if len(edges[reading]) != len(sources) * len(killers):
            raise ValueError("存在局部缺边，需改用逐目标分配")
        cols = sorted({n["position"] for n in sources})
        visible = [n for n in sources if n["where"] == "stem"]
        local = [ref(visible[0]), ref(exposed[0])] if len(visible) == len(exposed) == 1 else []
        cap = _capacity(sources, len(killers), nodes)
        # 新印也可能拦旧制。仅将两阶段都可接入的旧源交给当前明印，排除新源补位。
        retained = None
        if previous:
            old = [n for n in sources if ref(n) in previous[reading]["制源"]]
            retained = _capacity(old, len(killers), nodes)["余源区间"]
        hour = (stage == "原局" and len(killers) == 1 and len(exposed) == 1
                and exposed[0]["position"] == "时" and strong)
        result[reading] = {
            **cap, "制源": sorted(eligible), "制柱": cols, "旧源在本层余源区间": retained,
            "本层新制": [ref(n) for n in sources if n["position"] == stage],
            "明干一对一": local, "同对亦合": bool(local and local in edges["合杀另路"]),
            "时杀三处皆制候选": hour and set("年月时") <= set(cols),
            "时杀任一处制候选": hour and bool(set("年月时").intersection(cols)),
            "多明制会局过制候选": len(killers) == 1 and len(visible) >= 2 and bool(joined)}
    return result


def _transition(before, after, reading):
    """原局到大运才对读 A547。区分新增来源、旧源获准、更换接入规则后的退出。"""
    left, right = before[reading], after[reading]
    old, new = set(left["制源"]), set(right["制源"])
    arrivals = right["本层新制"]
    lost = sorted(old - new)
    activated = sorted(new - old - set(arrivals))
    extra = bool(after["本层添杀"])
    repeated = (before["阶段"] == "原局" and after["阶段"] == "大运"
                and len(before["杀"]) == 1 and not extra and bool(arrivals) and not lost)
    paths = []
    if before["杀"]:
        if arrivals and not old:
            paths.append("前阶段无食伤接入而新得制源")
        if extra:
            paths.append("前阶段有食伤接入再添杀" if old else "前阶段无食伤接入再添杀")
        if after["本层见财"]:
            paths.append("财可生杀")
        if arrivals and extra:
            paths.append("杀制同来")
        if repeated and len(old) in (2, 3):
            paths.append("一杀二三制再逢制运")
    return {"至": after["阶段"], "路径": paths, "旧源新接入": activated, "旧源退出": lost,
            "按源再制候选": repeated and len(old) in (2, 3),
            "按柱再制候选": repeated and len(left["制柱"]) in (2, 3),
            "运干明制": after["阶段"] == "大运" and any("透干" in n for n in arrivals),
            "原制受印后仍至少二源": right["旧源在本层余源区间"][0] >= 2}


def assess(pillars, dayun=None, year=None):
    """分原局、入运、叠年复建图。缺大运时绝不把流年升格成制运。"""
    p = tuple(pillars)
    for gz in (dayun, year):
        if gz is not None and gz not in luck.JIAZI:
            raise ValueError("运年须用六十甲子")
    chart = paipan.build_chart_from_pillars(list(p))
    profile = shishen_profile.build_profile(chart)
    g17 = _strength(p)
    moments = [(None, None)]
    if dayun:
        moments.append((dayun, None))
    if year:
        moments.append((dayun, year))
    stages = []
    for d, y in moments:
        stages.append(_stage(chart, profile, d, y, g17 == ("旺", "旺"), stages[-1] if stages else None))
    changes = {k: [_transition(a, b, k) for a, b in zip(stages, stages[1:])] for k in READINGS}
    return {"原局G17": dict(zip(MODELS, g17)), "分层": stages, "变化": changes,
            "限制": "食伤制杀与合杀分列。每源最多制一杀、每明印最多拦一源只是容量假设。"
                  "未判得位、实际气量和制伏成败。三合只核齐支。复逢制运还须与得位再制对读。"}


def succession(pillars, forward, n=12):
    """对读 A1868。换运撤去前柱，逐对检验，不把前运制神带入下运。"""
    if type(forward) is not bool or not isinstance(n, int) or not 2 <= n <= 12:
        raise ValueError("需明确顺逆，运步取二至十二")
    seq = luck.dayun_sequence(pillars[1], forward, n)
    stages = [assess(pillars, d)["分层"] for d in seq]
    natal = stages[0][0]
    out = []
    for (_, a), (_, b) in zip(stages, stages[1:]):
        if not natal["杀"] or not b["本层见财"]:
            continue
        for k in READINGS:
            if natal[k]["制源"] or not a[k]["本层新制"]:
                continue
            out.append({"接入": k, "前运": a["干支"], "后运": b["干支"],
                        "原局未见官与合杀": not natal["见正官"] and not natal["合杀"],
                        "前运新制": a[k]["本层新制"], "后运见财": b["本层见财"],
                        "后运仍有制源": bool(b[k]["制源"]), "后运另有合杀": bool(b["合杀"]),
                        "后运添杀": bool(b["本层添杀"])})
    return out
