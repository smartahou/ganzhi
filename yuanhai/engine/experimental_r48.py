"""整盘取象的实验读法。先找覆盖全局的关系，再问它能否维持。
只接收四柱、运、年。与原典强断、样本校读及离线 AI 试读隔离。
"""
from . import calendar, experimental_r47, heju, relations

FAMILY = {"正财": "财", "偏财": "财", "正官": "官", "偏官": "杀",
          "正印": "印", "偏印": "印", "食神": "食伤", "伤官": "食伤",
          "比肩": "比劫", "劫财": "比劫"}
BLADE = dict(zip("甲丙戊庚壬", "卯午午酉子"))
# 主角、关联角色、功能所依、阻力。所依是这条路线要保住的环节，并非命局喜用断语。
# 两种官杀关系以及相同十神的相反作用同时参加解释，不按表序决胜。
SCENES = (
    ("食伤生财", "财", "食伤", "食伤", ("印",), "食伤把日主所生转成财，若印截断食伤，财源有变"),
    ("财来坏印", "印", "财", "印", ("财",), "日主靠印承接，财的扩张会削弱这条依托"),
    ("官印相生", "印", "官", "印", ("财",), "官借印转而生身，财损印会改变官的作用"),
    ("杀印相生", "杀", "印", "印", ("财",), "杀经印转为生身，财既生杀又损印时最脆弱"),
    ("食伤制杀", "杀", "食伤", "食伤", ("印",), "食伤约束杀，若其同时受印所制，制杀便失去保障"),
    ("枭印夺食", "食伤", "印", "食伤", ("印",), "食伤原可泄秀，印若反客为主，生身也可能堵住出口"),
    ("官制刃", "刃", "官", "官", ("食伤",), "刃得官约束，食伤损官则约束转弱"),
    ("刃杀相制", "刃", "杀", "杀", ("食伤",), "刃与杀相持，单方再增会改变原有关系"),
    ("财生官", "官", "财", "财", ("比劫",), "财供官用，财一旦分散，生官的条件也改变"),
    ("比劫争财", "财", "比劫", "财", ("比劫",), "财有多方分夺，须辨比劫助身与分财哪一面主导"),
    ("身任财", "财", None, "比劫", ("杀",), "财聚须能承受，身的根气比继续增加财更关键"),
    ("印扶身", "印", None, "印", ("财",), "以印为依托，须辨根气能否承接与印是否受损"),
    ("食伤泄秀", "食伤", None, "食伤", ("印",), "身有所泄，须有根气承受并保住出口"),
    ("杀临身", "杀", None, "印", ("财",), "杀临身而不见直接制衡，须察是否有印转化"),
    ("官临身", "官", None, "官", ("食伤",), "官能约束日主，须察日主能否承受"),
    ("比劫成势", "比劫", None, "食伤", ("官", "杀"), "同气聚集，能否泄出比单纯增加同气更关键"),
)
BY_NAME = {x[0]: x for x in SCENES}


def _check(p, d, y):
    if len(p) != 4 or any(g not in calendar.JIAZI for g in p):
        raise ValueError("需四柱干支")
    if any(g is not None and g not in calendar.JIAZI for g in (d, y)):
        raise ValueError("运年须用六十甲子")


def observe(pillars, dayun=None, year=None):
    """将位置、气位、重复、成局和冲分开。三支齐只描述形状，不宣称化气。"""
    p = tuple(pillars)
    _check(p, dayun, year)
    dm = p[2][0]
    seen = {f: [] for f in sorted(set(FAMILY.values()) | {"刃"})}
    for n in experimental_r47._nodes(p, dayun, year):
        if n["神"] in FAMILY:
            seen[FAMILY[n["神"]]].append((n["位置"], n["层"], n["名"]))
    slots = list(zip("年月日时", p)) + [("大运", dayun), ("流年", year)]
    branches = {gz[1] for _, gz in slots if gz}
    for slot, gz in slots:
        if gz and gz[1] == BLADE.get(dm):
            seen["刃"].append((slot, "本气", slot + "支" + gz[1] + "刃"))
    groups = {"".join(k): v for k, v in {**heju.SANHE, **heju.SANHUI}.items() if set(k) <= branches}
    clash = ["".join(k) for k in heju.LIUCHONG if set(k) <= branches]
    marks, counts = {}, {}
    for role, rows in seen.items():
        loud = [r for r in rows if r[1] in ("透干", "本气")]
        marks[role] = features = []
        visible = any(layer == "透干" for _, layer, _ in rows)
        rooted = any(layer == "本气" for _, layer, _ in rows)
        if visible:
            features.append("明透")
        if rooted:
            features.append("本气")
        if any(pos == "月" and layer == "本气" for pos, layer, _ in rows):
            features.append("当令")
        if len({r[0] for r in loud}) >= 2:
            features.append("跨柱")
        if len([r for r in rows if r[1] == "透干"]) >= 2:
            features.append("复透")
        if role != "刃" and any(relations.ELEM_OF_GAN[r[2][-1]] in groups.values() for r in rows):
            features.append("齐局")
        if rows and not features:
            features.append("仅藏")
        counts[role] = len(loud)
    return {"日主": dm, "月支": p[1][1], "各象": marks, "显处数": counts,
            "位置": {k: [r[2] for r in v] for k, v in seen.items()}, "齐支": groups, "冲": clash}


def _body(o):
    roots, support = (o["各象"][r] for r in ("比劫", "印"))
    if "本气" in roots and ("当令" in roots or "跨柱" in roots or "本气" in support or "明透" in roots):
        return "旺"
    if "本气" not in roots and "本气" not in support and "跨柱" not in support:
        return "弱"
    return "欠定"


def _rank(o, ignore=None):
    # 同一角色证据只计一次。单角色与双角色按平均证据广度比较，双角色多一项关系解释。
    # 用两倍整数避免舍入拆散同分。没有可见支撑的隐干不能独立发起关系。
    features = o["各象"]
    width = {k: len([x for x in v if x != ignore and x != "仅藏"]) for k, v in features.items()}
    board = {}
    for name, hero, other, _, _, _ in SCENES:
        if not width[hero] or (other and not width[other]):
            continue
        if name in ("财来坏印", "枭印夺食", "比劫争财") and width[other] < width[hero]:
            continue
        if name == "食伤制杀" and width[other] < width["印"] and width["印"] > width["杀"]:
            continue
        board[name] = width[hero] + width[other] + 2 if other else 2 * width[hero]
    return {k: board[k] for k in sorted(board, key=lambda n: (-board[n], n))}


def _winners(board):
    return [k for k, v in board.items() if v == max(board.values())]


def _status(scene, o, body):
    name, hero, other, key, hazards, _ = scene
    marks = o["各象"]
    if name in ("财来坏印", "枭印夺食", "比劫争财"):
        return "受阻"
    if name == "杀临身" or (hero in ("财", "官", "食伤") and body == "弱"):
        return "受阻" if body == "弱" else "欠定"
    if key == "比劫":
        return "成立" if body == "旺" else "欠定"
    if any("明透" in marks[r] and "本气" in marks[r] for r in hazards):
        return "受阻"
    if key == "印" and hero == "杀" and body == "弱" and "本气" not in marks[key]:
        return "欠定"
    return "成立" if "本气" in marks[key] or "复透" in marks[key] else "欠定"


def _phase(scene, base, now):
    # 锁住原局问题，先复核维持这项功能的条件，再独立报告换象。新增属于当期而非原局重写。
    name, hero, other, key, hazards, _ = scene
    plus = [key]
    minus = list(hazards)
    if name in ("身任财", "食伤生财", "食伤泄秀"):
        plus += ["比劫"]
    if name == "食伤生财":
        minus += ["官"]
    if hero == "刃":
        minus += ["刃"]
    if name in ("杀临身", "杀印相生"):
        minus += ["杀"]
    new = {k: [x for x in v if x not in base["位置"][k]] for k, v in now["位置"].items()}
    def active(keys):
        return sorted(x for k in set(keys) for x in new[k] if "中气" not in x and "余气" not in x)
    aid, loss = active(plus), active(minus)
    verdict = "欠定" if aid and loss else "助" if aid else "损" if loss else "平"
    return {"所依": key, "助力": aid, "阻力": loss, "方向": verdict}


def _same(values):
    values = set(values)
    return next(iter(values)) if len(values) == 1 else "欠定"


def perspectives(o):
    """任一行的两步相生与一步相克同终点。只问中间环节能否接通。"""
    cycle = [("身",), ("食伤",), ("财",), ("官", "杀"), ("印",)]
    nodes = dict(o["位置"], 身=["日透干" + o["日主"]] + o["位置"]["比劫"])
    live = lambda f: [x for x in nodes[f] if "本气" in x or "透干" in x]
    choices = []
    for i, sources in enumerate(cycle):
        for start in sources:
            if not live(start):
                continue
            for end in cycle[(i+2) % 5]:
                if not live(end):
                    continue
                for via in cycle[(i+1) % 5]:
                    if not nodes[via]:
                        continue
                    direct = start + "克" + end
                    chain = start + "生" + via + "，" + via + "生" + end
                    choices.append({"从": start, "经": via, "至": end, "直接": direct, "间接": chain,
                                    "中间层": "显见" if live(via) else "仅藏",
                                    "经由位置": nodes[via], "起处": live(start), "落处": live(end),
                                    "检验": "若" + via + "不能承接，" + chain + "这条解释就失去中间环节。"})
    return choices


def _changed(initial, current):
    before = {v["间接"]: v for v in initial}
    result = []
    for item in current:
        old = before.get(item["间接"])
        if not old or old["中间层"] != item["中间层"]:
            result.append({"直接": item["直接"], "间接": item["间接"],
                           "从": old["中间层"] if old else "未入选", "至": item["中间层"]})
    return result


def _alternatives(base, now):
    """固定输入，只更换要解释的功能。保留仅藏的替代假说，不能回填自主首选。"""
    values = {}
    for scene in SCENES:
        name, hero, other, key, _, _ = scene
        roles = [f for f in (hero, other) if f]
        if any(not base["位置"][r] for r in roles):
            continue
        case = _phase(scene, base, now)
        case["仅藏角色"] = [r for r in roles if base["各象"][r] == ["仅藏"]]
        case["原局所依可见"] = bool(base["显处数"][key])
        values[name] = case
    return values


def assess(pillars, dayun=None, year=None):
    """并列解释仅在共同结论上裁决。遮去一个证据视角后重选，不改变原四柱。"""
    p = tuple(pillars)
    base = observe(p, dayun=None, year=None)
    _check(p, dayun, year)
    board = _rank(base)
    winners = _winners(board)
    body = _body(base)
    readings = []
    for name in winners:
        scene = BY_NAME[name]
        _, hero, other, key, hazards, thesis = scene
        readings.append({"象": name, "主角": hero, "关联": other, "所依": key, "所忌": list(hazards),
                         "说明": thesis, "状态": _status(scene, base, body),
                         "凭据": {f: base["位置"][f] for f in (hero, other) if f}})
    hero = _same(r["主角"] for r in readings)
    rank = list(board.values())
    runner = [name for name in board if rank and board[name] == max(rank[len(winners):], default=-1)]
    shifts = {}
    for mask in ("当令", "明透", "本气", "跨柱", "复透", "齐局"):
        changed = _winners(_rank(base, mask))
        if changed != winners:
            shifts[mask] = changed
    views = perspectives(base)
    moments = []
    for label, d, y in (("大运", dayun, None), ("流年", dayun, year)):
        if not (d if label == "大运" else y):
            continue
        now = observe(p, d, y)
        possibilities = _alternatives(base, now)
        rows = {name: possibilities[name] for name in winners}
        moments.append({"阶段": label, "运": d, "年": y, "各读": rows,
                        "若更换原局解释": {k: v for k, v in possibilities.items() if k not in rows},
                        "相对原局的路径变化": _changed(views, perspectives(now)),
                        "相对原局": _same(r["方向"] for r in rows.values()),
                        "重新取象": _winners(_rank(now)), "新冲": [k for k in now["冲"] if k not in base["冲"]],
                        "新增齐支": [k for k in now["齐支"] if k not in base["齐支"]]})
    primary = _same(winners)
    text = "、".join(winners) if winners else "未能取象"
    if readings:
        text += "。" + "。".join(r["说明"] for r in readings)
    tests = [v for v in views if hero in (v["从"], v["至"])]
    if tests:
        v = tests[0]
        text += "。另需辨明" + v["直接"] + "与" + v["间接"] + "能否并存"
    if moments:
        text += "。" + "，".join((x["年"] or x["运"]) + ("年" if x["年"] else "运") +
                                  "相对原局" + x["相对原局"] for x in moments)
    return {"版本": "R48", "层": "实验假说", "原局": base, "身": body, "主象": primary,
            "同一作用的两种解释": views,
            "主角": hero, "所依": _same(r["所依"] for r in readings),
            "状态": _same(r["状态"] for r in readings), "并列首选": readings, "次选": runner,
            "遮去证据后首选改变": shifts, "阶段": moments, "摘要": text,
            "边界": "取象着眼原局的主要关系。所依仅指该功能的支持条件。助损相对于这条功能，"
                  "平只表示未新增所查助损。更换原局解释只作反事实对照，不计为自主命中。"
                  "不裁现实吉凶、传统格名或唯一用神。冲与齐局单列，不假定合化或冲去。"}
