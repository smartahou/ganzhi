"""R44 食伤多路生财、制杀和偏印先到的岁运实验。仅推演结构界限。"""
from . import calendar, experimental_r43, paipan, phase_effects, shishen_profile


def intersecting_years(jd_birth, step, year_days=365.2422):
    """按实际交运时刻和立春分割运期，保留首尾不满一年的交集。区间左闭右开。"""
    lo, hi = (jd_birth + step[key] * year_days for key in ("start_age", "end_age"))
    if not hi > lo or year_days <= 0:
        raise ValueError("运期为空或年长无效")
    first = calendar.greg_from_jdn(int(lo + 0.5))[0] - 1
    last = calendar.greg_from_jdn(int(hi + 0.5))[0]
    rows = []
    start = calendar._lichun_jd_of_year(first)
    for year in range(first, last + 1):
        end = calendar._lichun_jd_of_year(year + 1)
        a, b = max(start, lo), min(end, hi)
        if b > a:
            rows.append({"公历年": year, "流年": calendar.year_ganzhi_of_astro_year(year),
                         "起点": a, "终点": b, "交集天数": b - a})
        start = end
    return rows


def annual_segments(pillars, solar, steps, year):
    """按立春年与已排大运的交集逐段复算，不拿整数年龄指定全年唯一大运。"""
    birth = calendar._civil_to_jd(*(solar[k] for k in ("y", "m", "d", "hour", "minute")))
    lo, hi = calendar._lichun_jd_of_year(year), calendar._lichun_jd_of_year(year + 1)
    gz = calendar.year_ganzhi_of_astro_year(year)
    segments = []
    for step in steps:
        a = max(lo, birth + step["start_age"] * 365.2422)
        b = min(hi, birth + step["end_age"] * 365.2422)
        if a >= b:
            continue
        comparison = experimental_r43.compare(pillars, step["ganzhi"], gz)
        segments.append({"大运": step["ganzhi"], "距立春天数": round(a - lo, 3),
                         "交集天数": round(b - a, 3), "规则对照": comparison["对照"],
                         "岁干机制": comparison["岁干证据"]["机制"]})
    covered = sum(s["交集天数"] for s in segments)
    return {"流年": gz, "运段": segments, "已排运限外天数": round(max(0, hi - lo - covered), 2),
            "约定": "立春起算。按既有起运岁数和每年365.2422日近似切分，交运时点受起运取整影响。"}

OUTPUT = ("食神", "伤官")
PRINT = ("偏印", "正印")
WEALTH = ("正财", "偏财")


def _ref(n):
    return n["position"] + (n["qi"] or "透干") + n["stem"]


def bounds(food, hurt, indirect, direct):
    """给定每印最多拦一源，留存源的下界。偏印可拦两类，正印只拦伤官。

    若每印最多拦 k 个，完全截断须同时满足 kX≥F、k(X+Y)≥F+H。
    让偏印先拦食，再用剩余容量拦伤即可达到此界。数量不是气量。
    """
    f, h, x, y = food, hurt, indirect, direct
    if any(type(n) is not int or n < 0 for n in (f, h, x, y)):
        raise ValueError("载体数必须为非负整数")
    total = f + h
    impossible = (f and not x) or (total and not (x + y))
    k = None if impossible else max((f + x - 1) // x if f else 0,
                                    (total + x + y - 1) // (x + y) if total else 0)
    return {"单印单源余源下界": max(0, f - x, total - x - y),
            "不限制容量余源下界": (f if not x else 0) + (h if not (x + y) else 0),
            "全断所需最小统一容量": k}


def _time(nodes, phase):
    """A3009 年时取明干、月令取月支本气。放宽读法另列，所列为出现顺序。"""
    natal = [n for n in nodes if n["position"] in ("年", "月", "日", "时")]
    original = [n for n in natal if n["position"] != "日" and n["十神"] == "偏印"]
    narrow = [n for n in original if (n["position"] == "月" and n["qi"] == "本气")
              or (n["position"] in ("年", "时") and n["where"] == "stem")]
    broad = [n for n in original if n["qi"] in (None, "本气")]
    stage = [n for n in nodes if n["position"] == phase]
    food = [n for n in stage if n["十神"] == "食神"]
    before = natal + ([n for n in nodes if n["position"] == "大运"] if phase == "流年" else [])
    old = {n["十神"] for n in before if n["where"] == "stem"}
    added = {n["十神"] for n in stage if n["where"] == "stem"}
    return {"阶段": phase, "原局偏印": [_ref(n) for n in narrow],
            "扩展原局偏印": [_ref(n) for n in broad],
            "阶段食神": [_ref(n) for n in food if n["qi"] in (None, "本气")],
            "原枭逢食": bool(narrow and "食神" in added),
            "原枭逢食扩展": bool(broad and any(n["qi"] in (None, "本气") for n in food)),
            "旧食新透枭": "食神" in old and "偏印" not in old and "偏印" in added,
            "旧枭新透食": "偏印" in old and "食神" not in old and "食神" in added}


def _world(nodes, include_main):
    active = [n for n in nodes if n["where"] == "stem" or (include_main and n["qi"] == "本气")]
    def count(gods):
        return sum(n["十神"] in gods for n in active)
    f, h, x, y = [count((god,)) for god in OUTPUT + PRINT]
    c = count(WEALTH)
    base = bounds(f, h, x, y)
    free = base["单印单源余源下界"]
    # 极强的竞争读法。只有比较上界时才把财当独立可调用的救援。
    rescued = bounds(f, h, max(0, x - c), y)
    return {"食": f, "伤": h, "枭": x, "正印": y, "财": c, **base,
            "枭只夺食且不限容量余源下界": (0 if x else f) + (0 if y else h),
            "一财必救一枭后余源下界": rescued["单印单源余源下界"],
            "一财必救一枭后枭余数": max(0, x - c),
            "一源一职可兼顾两职": free >= 2, "一源兼职可兼顾两职": free >= 1}


def _control(nodes, edges):
    """制杀接入消融。仅改制神资格，不断已制或制伏轻重，合杀另列。"""
    index = {n["id"]: n for n in nodes}
    exposed = any(n["十神"] == "偏官" and n["where"] == "stem" for n in nodes)
    output_stem = any(n["十神"] in OUTPUT and n["where"] == "stem" for n in nodes)
    result = {"杀透": exposed, "全边": [], "仅明制": [], "逐边分层": [], "整组分层": [], "同类透引": [],
              "组内枭印压力": [], "合杀另路": []}
    pressure = {}
    for e in edges:
        if e["关系"] in ("偏印夺食", "印制伤官") and index[e["源"]]["where"] == "stem":
            pressure.setdefault(e["目标"], []).append(_ref(index[e["源"]]))
    for e in edges:
        if e["关系"] not in ("食伤制杀", "合杀"):
            continue
        src, dst = index[e["源"]], index[e["目标"]]
        pair = [_ref(src), _ref(dst)]
        if e["关系"] == "合杀":
            result["合杀另路"].append(pair)
            continue
        result["全边"].append(pair)
        if output_stem:
            result["同类透引"].append(pair)
        if src["where"] == "stem":
            result["仅明制"].append(pair)
        if src["where"] == "stem" or dst["where"] == "hidden":
            result["逐边分层"].append(pair)
        if src["where"] == "stem" or not exposed:
            result["整组分层"].append(pair)
            if src["id"] in pressure:
                result["组内枭印压力"].append({"制杀": pair, "印": pressure[src["id"]]})
    group = result["整组分层"]
    if not result["全边"]:
        state = "无食伤制杀路径"
    elif not group:
        state = "杀透而食伤未透，整组读法不接入"
    elif len(result["组内枭印压力"]) == len(group):
        state = "制神均有明印可克，制伏程度未定"
    else:
        state = "有制神可接入，制伏程度未定"
    result["整组试判"] = state
    return result


def inspect(pillars, dayun=None, year=None):
    """只输入干支。两种职责先定位到同一具体源，再比较压力与可替代性。"""
    chart = paipan.build_chart_from_pillars(list(pillars))
    graph = phase_effects.phase_graph(chart, shishen_profile.build_profile(chart), dayun, year)
    nodes = graph["载体"]
    index = {n["id"]: n for n in nodes}
    visible = {n["stem"] for n in nodes if n["where"] == "stem"}
    # 不把映射到月中余气的具体证据抹去，也不把同五行其他藏干全当成有效。
    routes = {}
    for n in nodes:
        if n["十神"] in OUTPUT and n["qi"] in (None, "本气"):
            routes[n["id"]] = {"来源": _ref(n), "十神": n["十神"], "生财": [], "制杀": [],
                               "受制于": [], "明干": n["where"] == "stem"}
    for e in graph["潜在关系"]:
        src, dst, rel = e["源"], e["目标"], e["关系"]
        if src in routes and rel in ("食神生财", "伤官生财", "食伤制杀"):
            target = index[dst]
            grade = ("透或本气" if target["qi"] in (None, "本气") else
                     "同干透出" if target["stem"] in visible else "仅次藏")
            routes[src]["制杀" if rel == "食伤制杀" else "生财"].append(
                {"目标": _ref(target), "资格": grade})
        if dst in routes and rel in ("偏印夺食", "印制伤官"):
            pressure = index[src]
            if pressure["qi"] in (None, "本气"):
                routes[dst]["受制于"].append(_ref(pressure))
    timeline = [_time(nodes, phase) for phase, gz in (("大运", dayun), ("流年", year)) if gz]
    worlds = {"明干": _world(nodes, False), "明干及本气": _world(nodes, True)}
    duties = [role for role in ("生财", "制杀") if any(
        t["资格"] != "仅次藏" for r in routes.values() for t in r[role])]
    for world in worlds.values():
        if len(duties) < 2:
            world["一源一职可兼顾两职"] = world["一源兼职可兼顾两职"] = None
    return {"载体路径": list(routes.values()), "岁运次序": timeline, "可见目标用途": duties,
            "制杀接入": _control(nodes, graph["潜在关系"]),
            "容量对照": worlds,
            "限制": "同干透出只扩展目标候选。容量对照假设所有候选均能接入，制杀接入另做筛选。余源下界不能判定实际成败。"}
