"""R47 官杀混见的取舍实验。结构、分配、假定合去与取用分别记录。"""
from . import action_scope, calendar, canggan, heju, relations, shishen

TARGETS = ("正官", "偏官")
RANK = {"透干": 0, "本气": 1, "中气": 2, "余气": 3}
SCOPE = ("双透", "目标先", "来源先", "邻柱先")


def _nodes(p, luck, year):
    dm = p[2][0]
    slots = list(zip("年月日时", p)) + [("大运", luck), ("流年", year)]
    for i, (pos, gz) in enumerate(slots):
        if not gz:
            continue
        for rank, stem in [("透干", gz[0])] + [(h["qi"], h["stem"]) for h in canggan.hidden_of(gz[1])]:
            body = pos == "日" and rank == "透干"
            yield {"序": i, "位置": pos, "层": rank, "干": stem, "名": pos + rank + stem,
                   "神": "日主" if body else shishen.ten_god(dm, stem)["name"]}


def _top(edges, policy):
    """只排首个作用对象，不以数组顺序拆同分。两种岁运不当作紧邻时柱。"""
    def score(edge):
        a, b = edge
        s, t = RANK[a["层"]], RANK[b["层"]]
        if policy == "来源先":
            return s, t
        if policy == "邻柱先":
            distance = abs(a["序"] - b["序"]) if max(a["序"], b["序"]) < 4 else 4
            return distance, t, s
        return t, s
    if policy == "双透":
        edges = [(a, b) for a, b in edges if a["层"] == b["层"] == "透干"]
    best = min(map(score, edges), default=None)
    return [e for e in edges if score(e) == best]


def _choose(targets):
    if not targets:
        return "无候选"
    rank = min(RANK[x["层"]] for x in targets)
    winners = {x["神"] for x in targets if RANK[x["层"]] == rank}
    return next(iter(winners)) if len(winners) == 1 else "并列"


def _choices(targets, edges):
    """以首选合为条件，比较保留、仅撤具体目标、撤同类的不同后果。"""
    base = _choose(targets)
    choices = {}
    for key, selected in (("合留", lambda t: [t]),
                          ("合去一处", lambda t: [v for v in targets if v["名"] != t["名"]]),
                          ("合去同类", lambda t: [v for v in targets if v["神"] != t["神"]])):
        worlds = {_choose(selected(t)) for _, t in edges}
        choices[key] = base if not worlds else next(iter(worlds)) if len(worlds) == 1 else "并列"
    return {"透本次序": base, **choices}


def _degree(dm, p, targets, nodes):
    """明制重且仅有一枚七杀。三合仅取齐支，不把两支自动升级。"""
    ks = [t for t in targets if t["神"] == "偏官"]
    sources = [n["名"] for n in nodes if n["神"] in ("食神", "伤官") and n["层"] == "透干"]
    elem = relations.SHENG[relations.ELEM_OF_GAN[dm]]
    branches = {g[1] for g in p}
    group = next((x for x, e in heju.SANHE.items() if e == elem), ())
    missing = [z for z in group if z not in branches]
    label = "欠定"
    if len(sources) >= 2 and len(ks) == 1 and group:
        if not missing:
            label = "过制候选"
        elif ks[0]["位置"] == "月" and ks[0]["层"] == "本气":
            label = "不敌月杀候选"
    return {"明制": sources, "食伤局": "".join(group), "缺支": missing, "试判": label}


def _stage(p, d, y):
    nodes = list(_nodes(p, d, y))
    targets = [n for n in nodes if n["神"] in TARGETS]
    edges, own, controls = [], [], []
    for t in targets:
        for a in nodes:
            pair = [a["名"], t["名"]]
            if t["神"] == "偏官" and a["神"] in ("食神", "伤官"):
                controls.append(pair)
            if frozenset([a["干"], t["干"]]) not in action_scope.HE:
                continue
            if a["神"] == "日主":
                own.append(pair)
            else:
                edges.append((a, t))
    co = [[a["名"], t["名"]] for a, t in edges if [a["名"], t["名"]] in controls]
    focus = {k: _top(edges, k) for k in SCOPE}
    by_god = {k: [t["名"] for t in targets if t["神"] == k] for k in TARGETS}
    main = focus["目标先"]
    hit = {t["神"] for a, t in main}
    side = next(iter(hit)) if len(hit) == 1 else "并列" if hit else "无配对"
    # 不以一对合克双算两人，也不把同一天干在不同柱的出现合并。
    resources = sorted({a["名"] for a, t in edges if t["神"] == "偏官"} |
                       {pair[0] for pair in controls})
    return {"阶段": "流年" if y else "大运" if d else "原局", "干支": y or d, **by_god,
            "混见": all(by_god.values()), "合的对象": side,
            "日主自合": own, "第三方五合": [[a["名"], t["名"]] for a, t in edges],
            "首选合": {k: [[a["名"], b["名"]] for a, b in pairs] for k, pairs in focus.items()},
            "合杀兼食伤克杀": co, "制杀或合杀的不同来源": resources,
            "优先对象": _choices(targets, main),
            "原局制伏": _degree(p[2][0], p, targets, nodes) if not (d or y) else None}


def assess(pillars, dayun=None, year=None):
    """仅输入四柱及可选运年。暗合扩展为实验设定，绝不自动删除官杀。"""
    p = tuple(pillars)
    if len(p) != 4 or any(g not in calendar.JIAZI for g in p):
        raise ValueError("需四柱干支")
    if any(g is not None and g not in calendar.JIAZI for g in (dayun, year)):
        raise ValueError("运年须用六十甲子")
    stages = [_stage(p, None, None)]
    if dayun:
        stages.append(_stage(p, dayun, None))
    if year:
        stages.append(_stage(p, dayun, year))
    first = stages[0]
    trace = []
    for a, b in zip(stages, stages[1:]):
        changes = {k: [x for x in b[k] if x not in a[k]] for k in TARGETS}
        removed = first["合的对象"]
        trace.append({"至": b["阶段"], "新增": changes,
                      "首选合改变": a["首选合"]["目标先"] != b["首选合"]["目标先"],
                      "若原局合去同类则重见": changes.get(removed) if first["混见"] else None})
    return {"各阶段": stages, "岁运变化": trace,
            "边界": "第三方包括藏干。透、本、中、余的顺序为实验约定。首选只定位合的对象。"
                  "合留、合去一处及合去同类互为假设，不等于已经取用、合化或消除作用。"}
