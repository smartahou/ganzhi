"""梁湘润《子平基础概要》增订版纸 47–68。只复算普通格的依据和日主所受作用。
输入为书面四柱。只查各柱合法性，出生日期和月时遁法需另核。与原典裁决隔离。
"""
from . import canggan, heju, relations as rel, shishen
from .practice_structure import PLACES, _pillars

# 纸 48 的同五行双格取名。纸 49 甲日例向其余日干类推。
PAIR_NAME = {"财": "偏财", "印": "偏印", "食伤": "伤官", "官杀": "七杀"}


def _god(day, g):
    name = shishen.ten_god(day, g)["name"]
    return "七杀" if name == "偏官" else name


def _rank(i, j):
    # i 为透干柱，j 为藏支柱。纸 48 的 A、B、C、D。
    if j == 1:
        return "A" if i == 1 else "B"
    return "C" if i == 1 else "D"


def _groups(p):
    day = p[2][0]
    branches = [gz[1] for gz in p]
    families = {elem: shishen.ten_god(day, g)["category"] for g, elem in rel.ELEM_OF_GAN.items()}
    for kind, table in (("三合", heju.SANHE), ("三会", heju.SANHUI), ("四库", {tuple("辰戌丑未"): "土"})):
        for group, elem in table.items():
            if set(group).issubset(branches):
                family = families[elem]
                yield {"组合": "".join(group) + kind, "五行": elem, "含月支": branches[1] in group,
                       "可用柱位": [PLACES[i]+z for i, z in enumerate(branches) if z in group],
                       "同五行透出": [PLACES[i]+g for i, (g, _) in enumerate(p)
                                    if i != 2 and rel.ELEM_OF_GAN[g] == elem],
                       "涉及六冲": [a+b for a, b in heju.LIUCHONG if a in branches and b in branches
                                 and (a in group or b in group)],
                       "普通格候选": PAIR_NAME.get(family), "同日主": family == "比劫"}


def _patterns(p, hidden):
    day = p[2][0]
    exact, similar, excluded = [], [], []
    for i in (0, 1, 3):
        g = p[i][0]
        family = shishen.ten_god(day, g)["category"]
        name = _god(day, g)
        stem = PLACES[i] + g
        if family == "比劫":
            excluded.append(stem + name)
            continue
        for j, members in enumerate(hidden):
            for h in members:
                if rel.ELEM_OF_GAN[h] != rel.ELEM_OF_GAN[g]:
                    continue
                entry = {"透": stem, "十神": name, "藏": PLACES[j]+p[j][1]+h, "类": family}
                if h == g:
                    exact.append(dict(entry, 序=_rank(i, j)))
                else:
                    similar.append(dict(entry, 藏神=_god(day, h)))
    exact.sort(key=lambda r: r["序"])
    # 保留证据，不用根数排序。同类双格的取名与跨类的先后分开。
    families = {}
    for r in exact:
        families.setdefault(r["类"], set()).add(r["十神"])
    names = {f: PAIR_NAME[f] if len(gs) > 1 else next(iter(gs)) for f, gs in families.items()}
    first = list(dict.fromkeys(names[r["类"]] for r in exact if r["序"] == exact[0]["序"]))
    joined = list(_groups(p))
    usable = [x for x in joined if x["普通格候选"]]
    if exact and usable:
        stage = "透藏与合会并见，主次待辨"
    elif exact:
        stage = "有同字透藏"
    elif usable:
        stage = "无同字透藏，查合会"
    elif similar:
        stage = "仅留同类异干待审，勿自动立格"
    else:
        stage = "本法未取"
    return {"普通格排除": excluded, "同字透藏": exact, "透藏分组": names, "首序所在组": first,
            "合会与四库": joined, "同类异干": similar, "取格依据": stage}


def _strength(p, hidden):
    day = rel.ELEM_OF_GAN[p[2][0]]
    positions = {"得令": [], "得地": [], "得党": []}
    roots, sides = [], []
    impact = {"同": "同类", "生": "生我", "被生": "我生泄", "被克": "我克耗", "克": "克我"}
    for i, (g, z) in enumerate(p):
        place = PLACES[i]
        if i != 2 and rel.ELEM_OF_GAN[g] == day:
            positions["得党"].append(place+g)
        if rel.ELEM_OF_ZHI[z] == day or (day == "土" and z in "巳午"):
            positions["得令" if i == 1 else "得地"].append(place+z)
        roots.extend(place+z+h for h in hidden[i] if rel.ELEM_OF_GAN[h] == day)
        for kind, token, elem in (("干", g, rel.ELEM_OF_GAN[g]), ("支", z, rel.ELEM_OF_ZHI[z])):
            if i == 2 and kind == "干":
                continue
            effect = rel.relation(elem, day)
            sides.append({"位置": place+kind+token, "关系": impact[effect],
                          "方向": "助" if effect in ("同", "生") else "损"})
    return {"单式": positions, "藏比劫根": roots, "复式逐位": sides}


def liang_basics(pillars):
    """取格的同字、日主的同类、复式的支行各自计算，不相互替代。"""
    p = _pillars(pillars)
    hidden = [canggan.members_of(z) for _, z in p]
    return {"四柱": list(p), "取格": _patterns(p, hidden), "强弱": _strength(p, hidden),
            "范围": "梁氏《子平基础概要》纸47–68。合会仅查齐字，同类异干只供回看。未裁特别格、喜忌或应事。"}
