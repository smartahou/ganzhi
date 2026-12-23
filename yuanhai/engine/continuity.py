"""R51 假说。给定需要维持的一段相生，最少撤掉几处盘面证据才会中断？"""
from itertools import combinations
from . import action_scope, canggan, experimental_r48, heju, relations as rel

LINKS = tuple(e + rel.SHENG[e] for e in rel.WUXING)
WORLDS = ("保留", "合绊", "冲失", "合绊且冲失")
CLASH = {frozenset(pair) for pair in heju.LIUCHONG}


def _seats(p, d=None, y=None):
    experimental_r48._check(p, d, y)
    slots = list(zip("年月日时", p)) + [("运", d), ("岁", y)]
    sites = {}
    for pos, gz in slots:
        if not gz:
            continue
        g, z = gz
        sites[pos+"干"+g] = (rel.ELEM_OF_GAN[g], ())
        roots = tuple(dict.fromkeys(rel.ELEM_OF_GAN[h["stem"]] for h in canggan.hidden_of(z)))
        sites[pos+"支"+z] = (rel.ELEM_OF_ZHI[z], roots)
    return sites


def _state(sites, excluded=()):
    # 一处支既可能显见又是根。撤掉整处时，它提供的两种证据同时消失。
    active = {s: v for s,v in sites.items() if s not in excluded}
    roles = {}
    for e in rel.WUXING:
        seen = [s for s,(main, _) in active.items() if main == e]
        roots = [s for s,(_, hidden) in active.items() if e in hidden]
        roles[e] = {"显": seen, "根": roots}
    links = {}
    for link in LINKS:
        terms = {e+k: roles[e][k] for e in link for k in ("显", "根")}
        size = min(len(v) for v in terms.values())
        links[link] = {"最少撤位": size, "最短板": {k:v for k,v in terms.items() if len(v) == size}}
    return {"五行": roles, "路径": links}


def inspect(pillars, dayun=None, year=None):
    """四种极端假设均计算。合者或冲者同时撤出是压力测试，无配对独占和合化推断。"""
    p = tuple(pillars)
    sites = _seats(p, dayun, year)
    ties, shocks = [], []
    for a,b in combinations(sites, 2):
        key = frozenset((a[-1], b[-1]))
        if key in action_scope.HE:
            ties.append([a,b])
        if key in CLASH:
            shocks.append([a,b])
    bound = {s for pair in ties for s in pair}
    lost = {s for pair in shocks for s in pair}
    worlds = {}
    for name, missing in zip(WORLDS, (set(), bound, lost, bound | lost)):
        worlds[name] = _state(sites, missing)
    return {"干合": ties, "支冲": shocks, "假设": worlds}


def _best(board):
    # 只用原局保留情形选定；零表示目前没有一段具备两端见而有根的条件。
    paths = board["假设"]["保留"]["路径"]
    high = max(row["最少撤位"] for row in paths.values())
    return [k for k in LINKS if high and paths[k]["最少撤位"] == high]


def capacities(board):
    return {link: [board["假设"][w]["路径"][link]["最少撤位"] for w in WORLDS] for link in LINKS}


def order(first, second, links):
    """只比较同一假设、同一目标。允许部分并列，存在相反方向即保留分歧。"""
    if any(link not in LINKS for link in links):
        raise ValueError("只接受相邻相生的两行")
    diff = [a-b for link in links for a,b in zip(first[link], second[link])]
    return (1 if diff and min(diff) >= 0 and max(diff) > 0 else
            -1 if diff and max(diff) <= 0 and min(diff) < 0 else 0)


def _stage(base, current, links, d, y):
    old, new = capacities(base), capacities(current)
    out = {}
    for link in links:
        out[link] = {"相对原局": order(new, old, [link]), "原局": old[link], "当前": new[link],
                     "保留时短板": current["假设"]["保留"]["路径"][link]["最短板"],
                     "不同假设下的短板": {w: list(current["假设"][w]["路径"][link]["最短板"]) for w in WORLDS}}
    return {"运": d, "年": y, "各段": out, "干合": current["干合"], "支冲": current["支冲"],
            "各段共同方向": order(new, old, links)}


def assess(pillars, dayun=None, year=None, link=None):
    """默认事先锁定原局最耐撤的相生段。外部指定时只给条件解释。"""
    p = tuple(pillars)
    experimental_r48._check(p, dayun, year)
    if link is not None and link not in LINKS:
        raise ValueError("指定关系应为木火、火土、土金、金水或水木")
    base = inspect(p)
    links = _best(base) if link is None else [link]
    stages = [_stage(base, base, links, None, None)]
    if dayun:
        stages.append(_stage(base, inspect(p, dayun), links, dayun, None))
    if year:
        stages.append(_stage(base, inspect(p, dayun, year), links, dayun, year))
    message = "未找到两端均显且有根的相生段。"
    if links:
        paths = base["假设"]["保留"]["路径"]
        name = "、".join("生".join(pair) for pair in links)
        limit = paths[links[0]]["最少撤位"]
        message = ("指定检验" if link else "原局最耐撤的是") + name + "。"
        message += ("在保留合冲双方的假设下，每段至少撤去%d处才会中断。" % limit
                    if limit else "该段原局尚缺必要条件。")
        if len(stages) > 1:
            msg = {1:"维持条件增加", -1:"维持条件减少", 0:"条件未变或各读法有分歧"}
            message += "相对原局，" + msg[stages[-1]["各段共同方向"]] + "。"
    return {"模式": "指定关系" if link else "原局选段", "观察对象": links, "假设顺序": list(WORLDS),
            "原局证据": base["假设"]["保留"], "阶段": stages, "摘要": message,
            "限制": "计数只表示证据是否容易被撤空。耐撤不保证有利，合冲双方退出仅作假设，不能据此断取用或吉凶。"}
