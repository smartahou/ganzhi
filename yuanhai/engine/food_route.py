"""R43b 实验。比较同一原局明食所连的财路，以及枭从藏到透、重见或退藏。
A704 支持倒食路径。变化是否决定本阶段的作用属假说，不给全局吉凶。
"""
from . import dayun as cycles, paipan, phase_effects, shishen_profile


def _state(chart, profile, dayun, year):
    graph = phase_effects.phase_graph(chart, profile, dayun, year)
    nodes = {n["id"]: n for n in graph["载体"]}
    natal_food = {i for i, n in nodes.items() if n["十神"] == "食神" and n["where"] == "stem"
                  and n["position"] not in ("大运", "流年")}
    links = [(e["源"], e["目标"]) for e in graph["潜在关系"]
             if e["源"] in natal_food and e["关系"] == "食神生财"
             and nodes[e["目标"]]["qi"] in (None, "本气")]
    supplies = {src for src, _ in links}
    targets = [nodes[i] for i in {dst for _, dst in links}]
    threats = {e["源"] for e in graph["潜在关系"]
               if e["目标"] in supplies and e["关系"] == "偏印夺食"}
    phase = "流年" if year else "大运"
    roles = {n["qi"] or "透干": n["十神"] for n in nodes.values() if n["position"] == phase}
    return {
        "食神": sorted(nodes[i]["position"] + nodes[i]["stem"] for i in supplies),
        "财": sorted(n["position"] + n["stem"] + (n["qi"] or "透干") for n in targets),
        "枭透": sorted(nodes[i]["position"] + nodes[i]["stem"] for i in threats if nodes[i]["where"] == "stem"),
        "枭藏": sorted(nodes[i]["position"] + nodes[i]["stem"] for i in threats if nodes[i]["where"] == "hidden"),
        "阶段干": roles.get("透干"), "阶段支本气": roles.get("本气"),
    }


def _change(base, current):
    """比较新进入的枭干，不把一个既有问题在所有后续阶段重复计成新增。"""
    if not current["食神"]:
        return None
    was_exposed = bool(base["枭透"])
    exposed = bool(current["枭透"])
    # 若基线没有显财，须区分原有枭与本阶段新增的受作用路径。
    new_route = not base["食神"]
    claims = []
    if new_route:
        claims.append("新增食神生财路径")
    if exposed and not was_exposed and not new_route:
        claims.append("枭新透，食神生财受阻候选")
    if was_exposed and not exposed and current["阶段干"] == "正印":
        claims.append("枭退而正印透，较前运缓解候选")
    if (not exposed and current["阶段干"] in ("正财", "偏财")
            and current["阶段支本气"] in ("正财", "偏财", "食神", "伤官")):
        claims.append("食神见财透且支助，财源增强候选")
    return {"基线": base, "当前": current, "局部判断": claims,
            "竞争假说": {"透藏均算": exposed or bool(current["枭藏"]), "只看透枭": exposed,
                        "相对基线新透": exposed and not was_exposed and not new_route},
            "限制": "仅看原局明食通往透财或本气财的路径。透藏是实验条件，仍须辨制化、承受及其他财源。"}


def compare(pillars, dayun=None, year=None, previous_dayun=None):
    """流年对比本运，大运对比上一步或原局。上一运不可混入当期图。"""
    if not (dayun or year) or (year and previous_dayun):
        raise ValueError("大运可指定前运，流年仅对比当下大运或原局")
    chart = paipan.build_chart_from_pillars(list(pillars))
    profile = shishen_profile.build_profile(chart)
    if not any(p["where"] == "stem" for p in profile["positions"].get("食神", [])):
        return None
    before = dayun if year else previous_dayun
    base = _state(chart, profile, before, None)
    result = _change(base, _state(chart, profile, dayun, year))
    if result:
        result["对照阶段"] = before or "原局"
    return result


def for_stage(pillars, dayun=None, year=None):
    """已知大运，若顺逆各十二步中唯一可达则以上一步作对照。不推断实际性别或交运日期。"""
    previous = None
    if dayun and not year:
        worlds = cycles.implied_world(pillars[0], pillars[1], [dayun])
        sequences = [w["运序列"] for w in worlds.values() if w["全部命中"]]
        if len(sequences) == 1:
            seq, = sequences
            index = seq.index(dayun)
            if index:
                previous = seq[index - 1]
    result = compare(pillars, dayun, year, previous)
    if result:
        result["对照来源"] = "按月柱顺逆十二步反推前运" if previous else (
            "本运" if dayun and year else "原局")
    return result
