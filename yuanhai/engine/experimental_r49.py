"""子平跨书实验。只用四柱和运年。移去印的功能是反事实，不能直接认作财已经破印。"""
from . import experimental_r47 as officer
from . import experimental_r48 as whole
from . import heju

GOOD = "抑印有益"
HARM = "财坏印"
UNKNOWN = "欠定"


def _features(p, d, y):
    o = whole.observe(p, d, y)
    nodes = list(officer._nodes(p, d, y))
    chart = officer.assess(p, d, y)["各阶段"][-1]
    layer = o["各象"]
    monthly = next(n["神"] for n in nodes if n["位置"] == "月" and n["层"] == "本气")

    def visible(role):
        return [x for x in o["位置"][role] if "透干" in x or "本气" in x]

    peer = layer["比劫"]
    # 假设撤去印的生扶。没有把日主自身、日主自合或仅在印中寄藏的孤根算成外援。
    roots = visible("比劫")
    secondary = [n["名"] for n in nodes if n["神"] in ("比肩", "劫财") and n["层"] in ("中气", "余气")]
    independent = "本气" in peer or ("明透" in peer and bool(secondary))
    checks = [pair for pair in chart["首选合"]["双透"] if pair[1] in chart["偏官"]]
    output = "本气" in layer["食伤"] and "明透" in layer["食伤"]
    # 只保留可见杀。明合只覆盖相合的目标，其他柱的杀另留。
    free = [x for x in visible("杀") if not output and x not in [v for _, v in checks]]
    dense = any(k in layer["印"] for k in ("当令", "跨柱", "齐局"))
    return {"月本": monthly, "财显": visible("财"), "印显": visible("印"),
            "财仅藏": o["位置"]["财"] if not visible("财") else [],
            "印势集中": dense, "比劫透本": roots, "比劫次藏": secondary, "不经印的根援": independent,
            "明合杀": checks, "食伤透且有本气": output, "其余显杀": free,
            "财可生杀": bool(visible("财") and visible("杀")),
            "财可克印": bool(visible("财") and visible("印"))}


def _read(f):
    if not f["印显"]:
        return UNKNOWN, "印未透也不在本气，不能据此判断财印作用"
    if not f["财显"]:
        return UNKNOWN, "财仅藏，暂不认作财已接入" if f["财仅藏"] else "未见财，不能评价已经发生的财印作用"
    if f["其余显杀"]:
        return HARM, "假定印受损，仍有显杀未见替代制约，财又可生杀"
    if not f["不经印的根援"]:
        return HARM, "不计印的生扶，未找到能独立支持日主的根援"
    if f["印势集中"]:
        return GOOD, "印集中，撤去印的生扶仍有根援，未见必须经印承接的显杀"
    return UNKNOWN, "虽有根援，印是否多到需要抑制仍无充分证据"


def _climate(p, d, y):
    """只复算《穷通宝鉴》五月戊土条的提问范围。其余月份不套用。"""
    if p[2][0] != "戊" or p[1][1] != "午":
        return None
    slots = [(k, g) for k, g in list(zip("年月日时", p)) + [("大运", d), ("流年", y)] if g]
    stems = {c: [key for key, gz in slots if gz[0] == c] for c in "壬甲癸"}
    branches = {gz[1] for _, gz in slots}
    joined = any(set(group) <= branches for group, elem in heju.SANHE.items() if elem == "火")
    text = ("壬透，润土条件可见" if stems["壬"] else
            "火局齐而仅癸透，按本条须辨水力不足" if joined and stems["癸"] else "未见壬透")
    return {"范围": "午月戊日", "透出": stems, "火局齐": joined, "调候": text,
            "边界": "只识别所需条件，不能据此宣布水财有利于护印。运年并入属实验扩展。"}


def liang_context(pillars):
    """梁湘润所举例中的条件，不自行宣称格已经成立。仅查原局。"""
    p = tuple(pillars)
    o = whole.observe(p)
    notes = []
    nodes = list(officer._nodes(p, None, None))
    for title, gods, avoid in (("财格", ("正财", "偏财"), ("比劫", "刃")),
                               ("正官格", ("正官",), ("刃",)),
                               ("食神格", ("食神",), ("印",))):
        positions = [n["名"] for n in nodes if n["神"] in gods]
        seen = {k: o["位置"][k] for k in avoid if o["位置"][k]}
        if positions and seen:
            notes.append({"假设所取": title, "角色位置": positions, "以此扶身须查冲突": seen})
    winter = None
    if p[2][0] == "乙" and p[1][1] in "亥子丑":
        bing = [n["名"] for n in nodes if n["干"] == "丙"]
        winter = {"所需": "丙", "位置": bing,
                  "呈现": "透" if any("透干" in name for name in bing) else "仅藏" if bing else "未见",
                  "出处": "余氏用神辞渊·用神大纲" if p[1][1] == "亥" else "沈氏用神例解·常法绪论",
                  "说明": "冬乙取暖与日主受泄同时存在于理论上。仅藏能否满足所需另验。"}
    return {"条件冲突": notes, "冬乙调候": winter,
            "边界": "格的前提来自梁湘润《沈氏用神例解》所举问题。位置只作核查，不能由见十神认定成格。"}


def _one(p, d, y):
    f = _features(p, d, y)
    decision, reason = _read(f)
    # 跨书归纳试验。月印偏正为旧假说的简化对照，并未调用含样本上下文的历史评分器。
    polarity = {"正印": HARM, "偏印": GOOD}.get(f["月本"], UNKNOWN) if f["财显"] else UNKNOWN
    two = f["财可克印"]
    models = {"撤印后依赖": decision, "月印偏正": polarity,
              "只看印势": (GOOD if f["印势集中"] else HARM) if two else UNKNOWN,
              "只看根援": (GOOD if f["不经印的根援"] else HARM) if two else UNKNOWN}
    switches = {}
    for feature in ("不经印的根援", "印势集中", "其余显杀"):
        # 只切换一条逻辑前提，不宣称存在只改变一个前提的真实四柱。
        other, _ = _read(dict(f, **{feature: not f[feature]}))
        if other != decision:
            switches[feature] = other
    return {"阶段": "流年" if y else "大运" if d else "原局", "运": d, "年": y, "证据": f,
            "试判": decision, "理由": reason, "竞争读法": models, "若反转单项前提": switches,
            "季节取象": _climate(p, d, y)}


def assess(pillars, dayun=None, year=None):
    """输出的是财损印这一条关系的功能方向，不能替代整盘用神、格局或现实判断。"""
    p = tuple(pillars)
    whole._check(p, dayun, year)
    stages = [_one(p, None, None)]
    if dayun:
        stages.append(_one(p, dayun, None))
    if year:
        stages.append(_one(p, dayun, year))
    for prev, now in zip(stages, stages[1:]):
        now["相对前段"] = {"前判": prev["试判"], "方向改变": now["试判"] != prev["试判"],
                          "变化条件": [k for k, v in now["证据"].items() if v != prev["证据"][k]]}
    return {"层": "跨书实验假说", "问题": "若财抑印，原局所依能否维持", "阶段": stages,
            "梁氏条件对照": liang_context(p),
            "限制": "分开评估护印与调候。财印均以透干或本气为入口。印势、替代根援与制杀条件是模型假定，"
                  "未据此认定实际作用强度、取用、格局成败或人生事件。"}
