"""R54 透干间的局部作用假说。区分可相遇、某一作用受阻、该作用所护。
只回答指定的局部问题，既不选用神也不推定合化。岁运和支中干无四柱距离。
"""
from itertools import combinations

from . import action_scope, canggan, experimental_r48, relations, shishen

ORDER = "年月日时"
MODES = ("不限", "紧邻柱", "隔即阻", "只制", "只通", "制或通", "日亦可隔")


def _rel(a, b):
    return relations.relation(relations.ELEM_OF_GAN[a], relations.ELEM_OF_GAN[b])


def _validate(stems):
    if (not stems or not set(stems) <= set(ORDER)
            or any(s not in relations.ELEM_OF_GAN for s in stems.values())):
        raise ValueError("请给出年月日时位置和对应的单干")


def reach(stems, source, target):
    """有向关系。五合以五行相克的一端为起点，保留合与克两种可能。"""
    _validate(stems)
    if source not in stems or target not in stems:
        raise ValueError("两端须为已知干位")
    a, b = stems[source], stems[target]
    if _rel(a, b) != "克":
        raise ValueError("需要指明施克和受克的位置")
    i, j = sorted((ORDER.index(source), ORDER.index(target)))
    between = ORDER[i+1:j]
    if not set(between) <= set(stems):
        raise ValueError("不能把未知中间位置视为空位")
    stops = [p for p in between if _rel(stems[p], a) == "克"]
    links = [p for p in between if _rel(a, stems[p]) == _rel(stems[p], b) == "生"]
    stop, link = set(stops)-{"日"}, set(links)-{"日"}
    direct = (True, not between, not between.replace("日", ""), not stop,
              not link, not (stop or link), not (stops or links))
    return {"施": source+a, "受": target+b, "兼合": frozenset((a, b)) in action_scope.HE,
            "中间": [p+stems[p] for p in between],
            "制施者": [p+stems[p] for p in stops], "转生": [p+stems[p] for p in links],
            "可直达": dict(zip(MODES, direct))}


def _god(day, slot, stem):
    return "日主" if slot == "日" else shishen.ten_god(day, stem)["name"]


def _target(god):
    # 仅试《论相神紧要》这对特定问题。存在官多作杀等别读，故不自动裁定全局目的。
    return {"正官": "若取护官则不利", "偏官": "若取制杀则有利"}.get(god, "待定目标")


def interrupt(day, binder, restrained, released, end):
    """假设 binder 合住 restrained 的制约，使 released 可克 end。仅这一条链。"""
    if any(g not in relations.ELEM_OF_GAN for g in (day, binder, restrained, released, end)):
        raise ValueError("需单干")
    if frozenset((binder, restrained)) not in action_scope.HE:
        raise ValueError("起点两干不合")
    if not _rel(restrained, released) == _rel(released, end) == "克":
        raise ValueError("需有连续两段克")
    god = shishen.ten_god(day, end)["name"]
    return {"假定失效": restrained+"克"+released, "可能恢复": released+"克"+end,
            "末端十神": god, "若无别救": _target(god)}


def _effects(nodes, actor, partner):
    # 候选的两步路径使用不同位置。独立记录其他名义制约，未做循环传播。
    paths = []
    for slot, stem in nodes.items():
        if slot in (actor, partner):
            continue
        kind = _rel(nodes[actor], stem)
        if kind not in ("生", "克"):
            continue
        record = {"外用": actor+nodes[actor]+kind+slot+stem,
                  "受者": _god(nodes["日"], slot, stem), "只失外克时保留": kind != "克",
                  "只失外生时保留": kind != "生"}
        if kind == "克":
            record["其余可制此处"] = [p+s for p,s in nodes.items()
                                   if p != actor and _rel(s, stem) == "克"]
            record["若此处得解"] = []
            for pos, end in nodes.items():
                if pos in (slot, actor, partner) or _rel(stem, end) != "克":
                    continue
                effect = interrupt(nodes["日"], nodes[partner], nodes[actor], stem, end)
                record["若此处得解"].append({"可转克": pos+end,
                    "末端": _god(nodes["日"], pos, end), "若取此用": effect["若无别救"]})
        paths.append(record)
    return paths


def inspect(pillars, dayun=None, year=None):
    """逐对列出。只在原局透干间测试阻隔。月支本气是问及的作用对象，不另参加干合。"""
    p = tuple(pillars)
    experimental_r48._check(p, dayun, year)
    natal = {k: gz[0] for k, gz in zip(ORDER, p)}
    visible = dict(natal)
    for k, gz in (("运", dayun), ("岁", year)):
        if gz:
            visible[k] = gz[0]
    nodes = dict(visible, 月令=canggan.HIDDEN[p[1][1]]["ben_qi"])
    attacks = [reach(natal, a, b) for a in natal for b in natal
               if _rel(natal[a], natal[b]) == "克"]
    pairs = []
    for a,b in combinations(visible, 2):
        if frozenset((visible[a], visible[b])) not in action_scope.HE:
            continue
        src,dst = (a,b) if _rel(visible[a], visible[b]) == "克" else (b,a)
        pairs.append({"两端": [a+visible[a], b+visible[b]], "日干参与": "日" in (a,b),
                      "原局位置测试": reach(natal, src, dst) if a in natal and b in natal else None,
                      "逐端假设": {x+visible[x]: _effects(nodes, x, y) for x,y in ((a,b),(b,a))}})
    return {"四柱": list(p), "运": dayun, "岁": year, "原局克向": attacks, "五合": pairs,
            "范围": "外用只列两端以外的透干及月令本气。失克与失生分测，其他作用均保留。"
                   "不判断实际失用、竞争先后、合化及现实吉凶。"}

def food_routes(pillars, dayun=None, year=None):
    """仅问原局偏印与食神双透。分开透财、藏财、财有何根和是否兼合。
    从透干构造候选。中间有日主相生，不能无条件抹掉枭克食。
    """
    p = tuple(pillars)
    experimental_r48._check(p, dayun, year)
    slots = list(zip(ORDER, p)) + [("运", dayun), ("岁", year)]
    natal = {s: gz[0] for s, gz in slots[:4]}
    dm = natal["日"]

    def god(g):
        return shishen.ten_god(dm, g)["name"]

    hidden = [(s, h["stem"], h["qi"]) for s, gz in slots if gz
              for h in canggan.hidden_of(gz[1]) if god(h["stem"]) in ("正财", "偏财")]
    wealth = []
    for s, gz in slots:
        if not gz or god(gz[0]) not in ("正财", "偏财"):
            continue
        wealth.append({"位置": s+gz[0], "原局": s in ORDER,
                       "同字藏": [k+g for k,g,_ in hidden if g == gz[0]],
                       "同类本气": [k+g for k,g,q in hidden if q == "本气"]})
    routes = []
    for i, a in natal.items():
        if god(a) != "偏印":
            continue
        for j, b in natal.items():
            if god(b) == "食神":
                routes.append({"偏印克食神": reach(natal, i, j),
                               "兼与此印五合的透财": [w["位置"] for w in wealth
                                                  if frozenset((w["位置"][-1], a)) in action_scope.HE]})
    return {"原局印食": routes, "透财": wealth, "藏财": [k+g+q for k,g,q in hidden],
            "范围": "根只列出处，含所给运岁。透财可制偏印，也可能兼合。未判实际救应及是否宜制印。"}


def exposure(pillars, year, dayun=None, mode="制或通"):
    """只扰动岁干所合的非日原局干。仅观察原局内的外用，岁运均不作新起点。
    备援指其余原局透干仍有同类直达，未检查根气与强度，也不表示效果等同。
    """
    p = tuple(pillars)
    experimental_r48._check(p, dayun, year)
    if year is None or mode not in MODES:
        raise ValueError("需指定流年柱及已知位置假说")
    stems = {k: gz[0] for k, gz in zip(ORDER, p)}
    bound = [s for s, a in stems.items()
             if s != "日" and frozenset((year[0], a)) in action_scope.HE]
    routes = []
    for s, a in stems.items():
        for t, b in stems.items():
            kind = _rel(a, b)
            if kind == "克" and not reach(stems, s, t)["可直达"][mode]:
                continue
            if kind in ("生", "克"):
                routes.append((s, kind, t))
    result = {"流年": year, "位置假说": mode, "受合候选": [s+stems[s] for s in bound],
              "同一岁干已见": [s for s, a in stems.items() if a == year[0]]
                        + (["运"] if dayun and dayun[0] == year[0] else [])}
    for kind in ("生", "克"):
        interrupted = []
        for s, k, t in routes:
            if k == kind and s in bound:
                others = [u+stems[u] for u, v, w in routes if v == k and w == t and u not in bound]
                interrupted.append({"源": s+stems[s], "受": t+stems[t],
                                    "受者": _god(stems["日"], t, stems[t]), "其余同向": others})
        result["若只停外"+kind] = interrupted
    return result
