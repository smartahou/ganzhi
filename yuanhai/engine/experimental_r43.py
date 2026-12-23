"""岁运反事实对照。R17 保持冻结，R43 只辨规则来源、岁干潜在作用和候选年。"""
from . import experimental_r17 as r17, paipan, phase_effects, shishen_profile

SIDES = ("凶候选", "吉候选")
WEALTH = {"正财", "偏财"}
OFFICIAL = {"正官", "偏官"}


def _rules(verdict):
    """同一方向的同名规则只计一次，保留全部不同说明。"""
    rules = {}
    for side in SIDES:
        for _, label in verdict[side]:
            key = (side, label.split(" ", 1)[0])
            labels = rules.setdefault(key, [])
            if label not in labels:
                labels.append(label)
    return rules


def natal_repeat(pillars, rule, *stages):
    """刑、冲、合是否只重见原有支。重见可能加强，不能据此称为新补。"""
    natal = {p[1] for p in pillars}
    extra = {gz[1] for gz in stages if gz}
    month = pillars[1][1]
    if rule == "P-X":
        # 与 R17 选中的首个三刑组对齐。
        for trio in r17.XING_TRIOS:
            group = set(trio)
            if group <= natal | extra and group & extra:
                return group <= natal
    if rule == "H-RC1":
        return any(r17._clash(month, b) for b in extra & natal)
    if rule == "H-RC2":
        group = next(set(t) for t, _ in r17.SANHE if month in t)
        return bool(group & extra) and not ((group & extra) - natal)
    return False


def _annual_evidence(pillars, dayun, year, new_bad, d_bad):
    """一源多靶按载体追踪。严格区分原局与运，透干和本气是实验口径。"""
    chart = paipan.build_chart_from_pillars(list(pillars))
    graph = phase_effects.phase_graph(chart, shishen_profile.build_profile(chart), dayun, year)
    nodes = {n["id"]: n for n in graph["载体"]}
    source = next(n for n in nodes.values() if n["position"] == "流年" and n["where"] == "stem")
    before = [n for n in nodes.values() if n["position"] != "流年"]
    luck = {n["qi"] or "透干": n["十神"] for n in before
            if n["position"] == "大运" and n["qi"] in (None, "本气")}
    targets = {}
    for edge in graph["潜在关系"]:
        if edge["源"] != source["id"] or edge["关系"] not in ("财克印", "财生杀", "偏印夺食"):
            continue
        target = nodes[edge["目标"]]
        if target["position"] in ("大运", "流年") or target["qi"] not in (None, "本气"):
            continue
        targets.setdefault(edge["关系"], []).append({
            "柱": target["position"], "层": target["qi"] or "透干",
            "干": target["stem"], "十神": target["十神"]})

    god = source["十神"]
    exposed = {n["stem"] for n in before if n["where"] == "stem"}
    hidden = {n["stem"] for n in before if n["where"] == "hidden"}
    emerging = year[0] in hidden - exposed
    mechanisms = []
    if targets.get("财克印") and targets.get("财生杀"):
        mechanisms.append("岁财同源生杀克印")
    if (god == "偏印" and emerging and
            any(t["层"] == "透干" for t in targets.get("偏印夺食", []))):
        mechanisms.append("藏枭岁透遇明食")
    # A150 的运支、岁干读法与加入运干的读法分开，官杀亦可拆开消融。
    complement = []
    if "P-J" in new_bad:
        needed = OFFICIAL if god in WEALTH else WEALTH if god in OFFICIAL else set()
        complement = [layer for layer, role in luck.items() if role in needed]
    if complement:
        mechanisms.append("岁干补运财官杀")
    if ("H-RC2" in d_bad and "H-RC1" in new_bad
            and not natal_repeat(pillars, "H-RC2", dayun)):
        mechanisms.append("运合岁冲月根")
    return {"岁干": year[0], "十神": god, "运中十神": luck, "原局及运藏而未透": emerging,
            "原局潜在靶点": targets, "运中互补位置": complement, "机制": mechanisms}


def compare(pillars, dayun=None, year=None):
    """输入仅四柱与阶段干支。仅年是去运对照，不是另一条真实时间线。"""
    if not (dayun or year):
        raise ValueError("至少指定大运或流年")
    joint = r17.luck_verdict(pillars, dayun=dayun, year=year)
    active = _rules(joint)
    if dayun and year:
        d = _rules(r17.luck_verdict(pillars, dayun=dayun))
        y = _rules(r17.luck_verdict(pillars, year=year))
    else:
        d, y = (active, {}) if dayun else ({}, active)
    rows = []
    for key, labels in active.items():
        side, rule = key
        origin = {(True, True): "运年各自可触发", (True, False): "大运",
                  (False, True): "流年", (False, False): "须岁运合看"}[key in d, key in y]
        repeat = natal_repeat(pillars, rule, dayun, year)
        rows.append({"方向": side, "规则": rule, "说明": labels, "来源": origin,
                     "原局支重见": repeat, "流年新增": key not in d and not repeat})
    delta = {}
    for side in SIDES:
        delta[side] = {
            "仅运": sorted(k for s, k in d if s == side),
            "仅年": sorted(k for s, k in y if s == side),
            "合看": sorted(k for s, k in active if s == side),
            "新增": sorted(r["规则"] for r in rows if r["方向"] == side and r["流年新增"]),
            "运中规则不再输出": sorted(k for s, k in d.keys() - active.keys() if s == side),
        }
    bad = delta["凶候选"]
    evidence = _annual_evidence(pillars, dayun, year, bad["新增"], bad["仅运"]) if year else None
    return {"合看": joint, "归因": rows, "对照": delta, "岁干证据": evidence,
            "限制": "规则级变化不代表作用强度。未入选仍欠定，潜在靶点不等于已生效。"}


def screen_years(pillars, dayun, years):
    """遍历调用方给定的年份，不接受原断或目标年。三项筛年假说与独立的功能线索分列。"""
    if not dayun:
        raise ValueError("筛年需指定大运")
    rows = []
    for year in years:
        if not year:
            raise ValueError("流年不能为空")
        result = compare(pillars, dayun, year)
        ev = result["岁干证据"]
        signals = [s for s in ev["机制"] if s in ("岁干补运财官杀", "藏枭岁透遇明食", "运合岁冲月根")]
        rows.append({"流年": year, "对照": result["对照"], "筛年依据": signals,
                     "岁干证据": ev, "吉凶并见": bool(result["合看"].get("冲突标记"))})
    return rows
