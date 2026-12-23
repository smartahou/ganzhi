"""R46 取局、补局与岁运制杀。只用干支作输入，局名候选不充当化气或吉凶。"""
from . import action_scope, calendar, canggan, heju, relations, shishen

POSITIONS = ("年", "月", "日", "时")
ROLES = {"同": "比劫", "生": "食伤", "克": "财", "被生": "印", "被克": "官杀"}
EARTH_BRANCHES = frozenset("辰戌丑未巳午")
OVER = {a: b for x, y in heju.LIUCHONG for a, b in ((x, y), (y, x))}


def hidden_water(p):
    """壬癸日官杀暗藏。按支位和实际藏干复核，四支约束与弱读单列。"""
    if p[2][0] not in "壬癸":
        return {"水日": False, "四支限定且官杀俱藏": False}
    stems = {g[0] for g in p}
    earth = {s: [pos for pos, g in zip(POSITIONS, p)
                 if any(h["stem"] == s for h in canggan.hidden_of(g[1]))] for s in "戊己"}
    count = sum(g[1] in EARTH_BRANCHES for g in p)
    both = not stems.intersection("戊己") and all(earth.values())
    return {"水日": True, "土藏于": earth, "六支命中数": count,
            "官杀俱藏且不透": both, "四支限定且官杀俱藏": count == 4 and both,
            "原局无明木": not stems.intersection("甲乙"),
            "原局无透本木": not stems.intersection("甲乙") and not any(g[1] in "寅卯" for g in p)}


def _supply(need, d, y):
    """针对原局缺支求最小补集，区分两者均必要和两者各自足够。"""
    if not need:
        return "原局已齐", [[]]
    a, b = ({g[1]} if g else set() for g in (d, y))
    if need <= a and need <= b:
        return "运年各足", [["大运"], ["流年"]]
    if need <= a:
        return "运足", [["大运"]]
    if need <= b:
        return "年足", [["流年"]]
    if need <= a | b:
        return "运年合足", [["大运", "流年"]]
    return "仍缺", []


def _groups(p, d, y):
    natal = {g[1] for g in p}
    layers = list(zip(POSITIONS, p)) + [(k, g) for k, g in (("大运", d), ("流年", y)) if g]
    branches = {g[1] for _, g in layers}
    dm = relations.ELEM_OF_GAN[p[2][0]]
    groups = {}
    for triad, element in heju.SANHE.items():
        at = {z: [k for k, g in layers if g[1] == z] for z in triad}
        missing = [z for z in triad if not at[z]]
        source, support = _supply(set(triad) - natal, d, y)
        clashes = [z for z in triad if at[z] and OVER[z] in branches]
        visible = [k + g[0] for k, g in layers if k != "日" and relations.ELEM_OF_GAN[g[0]] == element]
        # 中神指各组三合中的子午卯酉。日主不作另一个透干。
        middle = triad[1] in branches
        groups[element] = {
            "组": "".join(triad), "对日主": ROLES[relations.relation(dm, element)],
            "位置": at, "缺支": missing, "中神在局": middle, "同气透": visible,
            "三支齐": not missing, "受冲支": clashes, "无冲全局": not missing and not clashes,
            "两支有中神或同气透": len(missing) <= 1 and (middle or bool(visible)),
            "齐支来源": source, "最小补支": support}
    return groups


def _delta(dm, phase, gz, before, after, d):
    stem_god = shishen.ten_god(dm, gz[0])["name"]
    carriers = [("透干", gz[0])] + [(x["qi"], x["stem"]) for x in canggan.hidden_of(gz[1])]
    entries = [(pos, shishen.ten_god(dm, s)["name"]) for pos, s in carriers]
    control = [pos for pos, role in entries if role in ("食神", "伤官")]
    changes = []
    for elem, current in after.items():
        previous = before[elem]
        if not current["三支齐"]:
            continue
        role = current["对日主"]
        if not previous["三支齐"]:
            changes.append(role + "局补齐")
        elif current["齐支来源"] == "原局已齐" and role == "官杀" and stem_god == "偏官":
            changes.append("原局官杀局逢杀透")
        if set(current["受冲支"]) - set(previous["受冲支"]):
            changes.append(role + "局增冲")
    if phase == "流年" and d and frozenset((d[0], gz[0])) in action_scope.HE:
        changes.append("岁干合运干")
    simultaneous = phase == "大运" and "透干" in control and "官杀局补齐" in changes
    return {"阶段": phase, "干支": gz, "天干": stem_god, "本气": entries[1][1],
            "食伤位置": control, "运干食伤与官杀局同来": simultaneous, "变化": changes}


def _control(p, d, y, groups):
    """比较透干、支局、二支三种接入门槛。支局只许可成员所藏食伤，不虚增一枚制神。"""
    columns = list(zip(POSITIONS, p)) + [(k, g) for k, g in (("大运", d), ("流年", y)) if g]
    dm = p[2][0]
    element = relations.SHENG[relations.ELEM_OF_GAN[dm]]
    trine = groups.get(element)  # 土没有对应三合，不能误作缺支待补。
    sources, members, targets = [], [], []
    visible = False
    for pos, gz in columns:
        bits = [("透干", gz[0])] + [(h["qi"], h["stem"]) for h in canggan.hidden_of(gz[1])]
        for rank, stem in bits:
            ref = pos + rank + stem
            god = shishen.ten_god(dm, stem)["name"]
            if god == "偏官":
                targets.append(ref)
            if god in ("食神", "伤官"):
                sources.append(ref)
                if rank == "透干":
                    visible = True
                elif trine and gz[1] in trine["组"]:
                    members.append(ref)
    base = sources if visible and targets else []
    def extend(test):
        return list(base or (members if targets and trine and trine[test] else []))
    return {"杀": targets, "透引": base, "透引或齐支": extend("三支齐"),
            "透引或无冲齐支": extend("无冲全局"), "透引或二支": extend("两支有中神或同气透")}


def _repetition(p, d):
    """两种能解释明数干名的读法分别检验一杀、二三制、运添制而不添杀。"""
    dm = p[2][0]
    def roles(gz, include_main):
        stems = [gz[0]]
        if include_main:
            stems.append(canggan.hidden_of(gz[1])[0]["stem"])
        return {shishen.ten_god(dm, stem)["name"] for stem in stems}
    output = {"食神", "伤官"}
    results = {}
    for name, main in (("明干", False), ("透本按柱", True)):
        original = [roles(gz, main) for gz in p]
        k = sum("偏官" in gods for gods in original)
        c = sum(bool(output & gods) for gods in original)
        more = roles(d, main) if d else set()
        results[name] = {"原杀数": k, "原制数": c,
                         "运添制": bool(output & more), "运添杀": "偏官" in more,
                         "一杀二三制再制候选": bool(d and k == 1 and c in (2, 3)
                                                   and output & more and "偏官" not in more)}
    return results


def assess(pillars, dayun=None, year=None):
    """原局、运、运年。对单个指定阶段做反事实拆分，运序与时间可行性在审计端检验。"""
    p = tuple(pillars)
    if len(p) != 4 or any(g not in calendar.JIAZI for g in p):
        raise ValueError("需四柱干支")
    if any(g is not None and g not in calendar.JIAZI for g in (dayun, year)):
        raise ValueError("运年须用六十甲子")
    groups = _groups(p, None, None)
    changes = []
    for name, gz, y in (("大运", dayun, None), ("流年", year, year)):
        if gz is None:
            continue
        new = _groups(p, dayun, y)
        changes.append(_delta(p[2][0], name, gz, groups, new, dayun))
        groups = new
    return {"暗藏官杀": hidden_water(p), "三合": groups, "阶段": changes,
            "制杀接入": _control(p, dayun, year, groups),
            "再制计数": _repetition(p, dayun),
            "限制": "齐支与受冲并记。两支只作局名候选，官杀局与食伤明制可能同时出现，"
                  "干合不保证合去。局的实效、制伏得位及全局吉凶未定。"}
