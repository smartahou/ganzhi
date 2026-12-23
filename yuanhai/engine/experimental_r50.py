"""R50 子平整盘试验。先定需解决的问题，再比较可推翻主线的运。"""
from itertools import combinations

from . import dayun as dayun_module, experimental_r48 as whole, heju, relations as rel

ELEMENTS = tuple(rel.WUXING)
ROLES = ("比劫", "食伤", "财", "官杀", "印")
# 五行次序从日主起，依次是同类、所生、所克、克我、生我。
# 每一行只描述该解释下新增一类力量的作用方向，绝非通用吉凶表。
ROUTES = {
    "扶身承载": ((1, -1, -1, -1, 1), "先保住日主承受财官与泄耗的能力",
               "若再得印比反而壅塞，或撤去印比仍能任财官，应重审扶身"),
    "制印解壅": ((0, 1, 1, -1, -1), "印聚可能使日主难以受生，取财节印并给食伤留出口",
               "若增财先破坏化杀所依，或再增印反令全局得助，应改查护印"),
    "泄食滋杀": ((0, -1, 1, 1, -1), "制杀的食伤过重，取财疏泄并接续偏轻的官杀",
               "若官杀仍能攻身，财将助压力，需改查承载"),
    "泄秀生财": ((-1, 1, 1, 0, -1), "同类聚集，宜有食伤泄出并由财接续",
               "若食伤一来就加重身弱，或官杀失制，泄秀不能作主线"),
    "官杀制比": ((-1, -1, 1, 1, 0), "比劫聚而财难留，考察官杀能否约束同类",
               "若官杀无从约束比劫却先攻身，须改查泄秀或扶身"),
    "通关化杀": ((1, -1, -1, 0, 1), "官杀临身，先看印能否承接其气而生身",
               "若食伤足以直接制杀，转强的印可能反碍制杀"),
    "食伤制杀": ((1, 1, -1, -1, -1), "有根能泄，取食伤约束官杀，防财转而资杀",
               "若食伤已过制，或克泄一起超过承载，需改取财或印"),
    "财官相生": ((-1, 0, 1, 1, 0), "有根可任，借财接通官星，防比劫分财",
               "若财官相继耗克而根援不足，应转查扶身"),
    "寒取暖": ((0, 1, 0, 0, -1), "冬寒而火不显，先查温暖条件", "若增火伤及唯一所依，需退回原局的承载问题"),
    "热取润": ((0, -1, 0, 0, 1), "夏热而水不显，先查润燥条件", "若增水毁去唯一支撑，需退回原局的承载问题"),
}


def _route(name, dm):
    vector, purpose, risk = ROUTES[name]
    start = 0 if name in ("寒取暖", "热取润") else ELEMENTS.index(dm)
    order = ELEMENTS[start:] + ELEMENTS[:start]
    return {"路线": name, "目的": purpose, "取向": dict(zip(order, vector)), "何时重审": risk}


def diagnose(p, d=None, y=None):
    o = whole.observe(p, d, y)
    n = o["显处数"]
    b, x, w, k, i = n["比劫"], n["食伤"], n["财"], n["官"] + n["杀"], n["印"]
    dm = rel.ELEM_OF_GAN[o["日主"]]
    marks = o["各象"]
    roots = o["位置"]["比劫"]
    rooted = "本气" in marks["比劫"]
    hidden = sum("中气" in s or "余气" in s for s in roots)
    frame = "齐局" in marks["印"]
    # 藏根只作为“已有承接”的另一种证据，不能单独宣布身旺。
    holds = rooted or hidden >= 2 or (b and hidden > 0)
    if frame or (i >= 3 and i > k):
        lead, other, why = "制印解壅", "扶身承载", "印已齐支或显处集中，先检验生扶是否反成负担"
    elif x >= 3 and k == 1 and holds:
        lead, other, why = "泄食滋杀", "扶身承载", "食伤集中而官杀只有一处显见，日主另有根援"
    elif k >= 2 and k >= x:
        if holds and x and b + i >= 3:
            lead, other, why = "食伤制杀", "通关化杀", "官杀多见，日主有根，印比合计有三处以上且食伤可见"
        else:
            lead, other, why = "通关化杀", "食伤制杀", "官杀压力在前，直接制杀还需另查根援和泄耗"
    elif not holds or b + i < 3:
        lead, other, why = "扶身承载", "财官相生", "根援有限或印比不足三处，先检查是否能承担克泄"
    elif b >= 3 and w and not x:
        lead, other, why = "官杀制比", "泄秀生财", "比劫聚集而财显，缺少显见食伤作为出口"
    elif b + i >= 4 or x >= 2:
        lead, other, why = "泄秀生财", "扶身承载", "有根且印比集中或食伤已有出口，优先顺泄"
    else:
        lead, other, why = "财官相生", "扶身承载", "已有根援，试验能否承接财官"
    climate = season(p)
    slots = tuple(p) + tuple(g for g in (d, y) if g)
    visible = {rel.ELEM_OF_GAN[g[0]] for g in slots} | {rel.ELEM_OF_ZHI[g[1]] for g in slots}
    if climate and climate[1] not in visible and lead not in ("制印解壅", "泄食滋杀"):
        lead, other, why = climate[0], lead, "冬夏所需的调候五行在干支表层均不见，暂列在承载判断之前"
    evidence = {"日主五行": dm, "月支": p[1][1], "显处": dict(zip(ROLES, (b,x,w,k,i))),
                "比劫位置": roots, "齐支": o["齐支"], "冲": o["冲"], "优先理由": why}
    return _route(lead, dm), _route(other, dm), evidence


def season(p):
    if p[1][1] in "亥子丑":
        return "寒取暖", "火"
    if p[1][1] in "巳午未":
        return "热取润", "水"
    return None


def weights(route):
    """外部试读也只接受五行方向。只在试验工具调用，不将原断送入引擎。"""
    if (not isinstance(route, dict) or set(route) != set(ELEMENTS) or
            any(type(v) is not int or v not in (-1, 0, 1) for v in route.values())):
        raise ValueError("五行方向均应为 -1、0、1")
    return {e: route[e] for e in ELEMENTS}


def effects(before, gz):
    """只取相对前段新增的结构。冲作削弱被冲旧支的假设，不直接等同冲去。"""
    events = [("干" + gz[0], rel.ELEM_OF_GAN[gz[0]], 1), ("支" + gz[1], rel.ELEM_OF_ZHI[gz[1]], 1)]
    branches = {g[1] for g in before}
    if gz[1] not in branches:
        for group, elem in {**heju.SANHE, **heju.SANHUI}.items():
            if set(group) - branches == {gz[1]}:
                events.append(("新齐" + "".join(group), elem, 1))
        for pair in heju.LIUCHONG:
            if set(pair) - branches == {gz[1]}:
                target = next(z for z in pair if z != gz[1])
                events.append(("新冲" + "".join(pair) + "及原有" + target, rel.ELEM_OF_ZHI[target], -1))
    return events


def evaluate(events, view):
    return {key: sign * view[elem] for key, elem, sign in events}


def _disputes(p, a, b):
    """每条运序中各提最早能区分两说的一对，允许没有可分对。"""
    examples = []
    for forward in (True, False):
        table = {}
        for gz in dayun_module.dayun_sequence(p[1], forward, 12):
            e = effects(p, gz)
            table[gz] = tuple(sum(evaluate(e, view).values()) for view in (a,b))
        for u, v in combinations(table, 2):
            x, y = table[u], table[v]
            if (x[0] - y[0]) * (x[1] - y[1]) < 0:
                best, alt = (u,v) if x[0] > y[0] else (v,u)
                examples.append({"方向": "顺" if forward else "逆", "主线偏取": best, "异解偏取": alt})
                break
    return examples



def assess(pillars, dayun=None, year=None):
    p = tuple(pillars)
    whole._check(p, dayun, year)
    lead, alt, evidence = diagnose(p)
    examples = _disputes(p, lead["取向"], alt["取向"])
    stages = []
    before = p
    for name, d, y in [("原局", None, None), ("大运", dayun, None), ("流年", dayun, year)]:
        if (name == "大运" and not d) or (name == "流年" and not y):
            continue
        gz = y or d
        incoming = effects(before, gz) if gz else []
        row = {"阶段": name, "运": d, "年": y}
        for key, route in (("主线", lead), ("异解", alt)):
            parts = evaluate(incoming, route["取向"])
            delta = sum(parts.values())
            total = delta + (stages[-1][key]["合计"] if stages else 0)
            row[key] = {"分项": parts, "本段变化": delta, "合计": total,
                        "相对原局": "助" if total > 0 else "损" if total < 0 else "未分"}
        row["两说相反"] = row["主线"]["合计"] * row["异解"]["合计"] < 0
        if gz:
            # 另一条假说允许重新取用。重估不用来回填既有主线的预测。
            fresh, _, info = diagnose(p, d, y)
            changes = {e: [lead["取向"][e], fresh["取向"][e]] for e in ELEMENTS
                       if lead["取向"][e] != fresh["取向"][e]}
            row["若重取"] = {"路线": fresh["路线"], "理由": info["优先理由"], "五行换用": changes,
                             "方向反转": [e for e, (u,v) in changes.items() if u*v < 0],
                             "本段变化": sum(evaluate(incoming, fresh["取向"]).values())}
        stages.append(row)
        if gz:
            before += (gz,)
    def elements(value):
        return "、".join(e for e in ELEMENTS if lead["取向"][e] == value)
    summary = ("先看" + lead["路线"] + "，" + lead["目的"] + "。在这条解释下，"
               + elements(1) + "有助，" + elements(-1) + "受忌。另查" + alt["路线"] + "。")
    if len(stages) > 1:
        last = stages[-1]
        summary += ((last["运"] + "运" if last["运"] else "") + (last["年"] + "年" if last["年"] else "")
                    + "相对原局，主线为" + last["主线"]["相对原局"] + "，异解为" + last["异解"]["相对原局"] + "。")
        if last["若重取"]["方向反转"]:
            summary += ("若此时改取" + last["若重取"]["路线"] + "，"
                        + "、".join(last["若重取"]["方向反转"]) + "的作用方向会反转。")
    return {"层": "跨书实验", "主线": lead, "异解": alt, "证据": evidence, "阶段": stages,
            "分歧运例": examples, "摘要": summary,
            "边界": "分歧运例为顺逆两套假设，未核实际交运。分值只比较对指定路线的助损，"
                  "不等于吉凶或事件概率。齐支和冲的作用为试验前提，未断合化与冲去。"}
