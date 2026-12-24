"""R55 以不同支位见证原局一段连续相生，比较加入运岁后能否仍止于原处。
仅为跨书实验。根的独占、覆盖优先、收住为好及撤支顺序均可单独反驳。
"""
from functools import lru_cache

from . import canggan, experimental_r48, heju, relations as rel

ELEMENTS = "".join(rel.WUXING)
CLASHES = {frozenset(pair) for pair in heju.LIUCHONG}
VARIANTS = ("分根", "共根", "只取本气", "藏即用", "冲去旧支", "月令起")
GOALS = ("留", "续", "达")
LABELS = ("比劫", "食伤", "财", "官杀", "印")
PLACES = "年月日时"


def _walk(first, length):
    i = ELEMENTS.index(first)
    return (ELEMENTS * 2)[i:i+length]


@lru_cache(maxsize=2048)
def _supplies(branch, stems, mode):
    main = rel.ELEM_OF_ZHI[branch]
    result = {main}
    if mode != "只取本气":
        for row in canggan.hidden_of(branch):
            el = rel.ELEM_OF_GAN[row["stem"]]
            if mode == "藏即用" or el in stems:
                result.add(el)
    return frozenset(result)


def _board(p, extra, mode):
    stems = frozenset(rel.ELEM_OF_GAN[g[0]] for g in p+extra)
    return tuple(_supplies(g[1], stems, mode) if not (
        i < 4 and mode == "冲去旧支" and any(frozenset((g[1], h[1])) in CLASHES for h in extra)
    ) else frozenset() for i, g in enumerate(p+extra))


def _witnesses(board, path, shared):
    # 返回所有可用的支位集合及其一条指派。相同集合的不同指派不重复计票。
    choices = {0: ()}
    for element in path:
        nxt = {}
        for i, available in enumerate(board):
            if element not in available:
                continue
            for mask, assigned in choices.items():
                if not shared and mask & (1 << i):
                    continue
                nxt.setdefault(mask | (1 << i), assigned+(i,))
        choices = nxt
        if not choices:
            break
    return choices


def _matches(p, board, path, mode):
    # 首环必须为原局支本气，运不能独自充当源头。
    # 先固定起点，再分配其余节点，防止同一集合的另一指派隐藏合法源头。
    out = {}
    for i, gz in enumerate(p):
        if (mode == "月令起" and i != 1) or rel.ELEM_OF_ZHI[gz[1]] != path[0] or not board[i]:
            continue
        remaining = list(board)
        if mode != "共根":
            remaining[i] = frozenset()
        for mask, assigned in _witnesses(remaining, path[1:], mode == "共根").items():
            out.setdefault(mask | (1 << i), (i,)+assigned)
    return out


@lru_cache(maxsize=1024)
def _locked(p, mode):
    board = _board(p, (), mode)
    visible = [e for g,z in p for e in (rel.ELEM_OF_GAN[g], rel.ELEM_OF_ZHI[z])]
    pool = []
    for start in ELEMENTS:
        for size in range(1, 6):
            path = _walk(start, size)
            if not _matches(p, board, path, mode):
                break
            pool.append(((sum(e in path for e in visible), size), path))
    best = max(score for score, _ in pool)
    return tuple(path for score, path in pool if score == best), best


# 只撤原支，不撤透干。先比不撤，后比少撤到多撤。最后一档仍保留一支。
MASKS = tuple(tuple(m for m in range(1, 16) if bin(m).count("1") == n) for n in (4, 3, 2, 1))


def _states(matches):
    needs = {m & 15 for m in matches}
    return {mask for row in MASKS for mask in row if any(mask & m == m for m in needs)}


def _profile(states):
    return [sum(m in states for m in row) for row in MASKS]


def _measure(p, board, path, mode):
    reached = _states(_matches(p, board, path, mode))
    extended = (_states(_matches(p, board, _walk(path[0], len(path)+1), mode))
                if len(path) < 5 else set())
    if not extended <= reached:
        raise AssertionError("续行必须先到原落点")
    return {"留": _profile(reached-extended), "续": _profile(extended), "达": _profile(reached)}


def _label(p, path):
    start = ELEMENTS.index(rel.ELEM_OF_GAN[p[2][0]])
    return [LABELS[(ELEMENTS.index(e)-start) % 5] for e in path]


def _prepare(pillars, luck, year, mode):
    p = tuple(pillars)
    experimental_r48._check(p, luck, year)
    if mode not in VARIANTS:
        raise ValueError("未知的取根假说")
    return p, tuple(g for g in (luck, year) if g)


def _compare(a, b):
    return (a > b) - (a < b)


def _consensus(directions):
    unique = set(directions)
    return next(iter(unique)) if len(unique) == 1 else 0


def _outcome(values):
    return {1: "增", -1: "减", 0: "平或异向"}[_consensus(values)]


def assess(pillars, dayun=None, year=None, mode="分根"):
    """只从原局定路径。运、岁可以补位或使藏干有透，不能改写原局目标。"""
    p, extra = _prepare(pillars, dayun, year, mode)
    paths, rank = _locked(p, mode)
    natal, added = _board(p, (), mode), _board(p, extra, mode)
    places = PLACES + ("运" if dayun else "") + ("岁" if year else "")
    rows = []
    for path in paths:
        witnesses = _matches(p, natal, path, mode)
        example = min(witnesses.values())
        required = [PLACES[i]+p[i][1] for i in range(4)
                    if all(mask & (1 << i) for mask in witnesses)]
        onward = _walk(path[0], len(path)+1) if len(path)<5 else None
        nxt = _matches(p, added, onward, mode) if onward else {}
        base = _measure(p, natal, path, mode)
        now = _measure(p, added, path, mode) if extra else dict((k,list(v)) for k,v in base.items())
        rows.append({"路径": path, "作用顺序": _label(p, path),
                     "示例根位": [PLACES[i]+p[i][1] for i in example],
                     "原局不可缺支": required,
                     "续行示例": {"路径": onward, "示例根位": [
                         places[i]+(p+extra)[i][1] for i in min(nxt.values())]} if nxt else None,
                     "根位集合数": len(witnesses), "原局": base, "加入后": now,
                     "原位变化": "中断" if not now["达"][0] else
                               "多走一环" if now["续"][0] else "仍止原处"})
    direction = {k: _outcome(_compare(x["加入后"][k], x["原局"][k]) for x in rows) for k in GOALS}
    return {"假说": mode, "覆盖显位": rank[0], "连续行数": rank[1],
            "候选": rows, "较原局": direction,
            "说明": "从原局本气出发，先比涵盖的干支表层数，再比相生长度。并列全留。"
                   "达为能到旧终点，留为到而未续，续为再进一行，五行走完不绕回。"
                   "依次列原支撤零、一、二、三处仍成立的组合数，运岁不撤。各项变化不等于吉凶。"}


def compare(pillars, a, b, mode="分根"):
    """两个完整运柱分别加入同一原局。各原局路径须严格同向，否则弃权。"""
    if not a or not b:
        raise ValueError("需要两步大运")
    p, _ = _prepare(pillars, a, b, mode)
    paths, _ = _locked(p, mode)
    rows = []
    for path in paths:
        left, right = [_measure(p, _board(p, (luck,), mode), path, mode) for luck in (a, b)]
        rows.append({"路径": path, "甲": left, "乙": right})
    choice = {}
    for goal in GOALS:
        sign = _consensus(_compare(r["甲"][goal], r["乙"][goal]) for r in rows)
        choice[goal] = {1: a, -1: b, 0: "弃"}[sign]
    return {"两运": [a, b], "假说": mode, "逐路": rows, "取": choice}


def assignments(pillars, luck, path):
    """另算有序指派数。揭评后诊断，不回填封存。只按分根假说。"""
    from itertools import permutations
    p, extra = _prepare(pillars, luck, None, "分根")
    if not luck or path not in _locked(p, "分根")[0]:
        raise ValueError("需给定运柱及分根法的一条原局路径")
    board = _board(p, extra, "分根")
    places = PLACES+"运"
    matches = []
    for seq in permutations(range(len(board)), len(path)):
        if seq[0] == 4 or rel.ELEM_OF_ZHI[p[seq[0]][1]] != path[0]:
            continue
        if all(e in board[i] for e,i in zip(path, seq)):
            matches.append("".join(places[i] for i in seq))
    return matches


def diagnose_tie(pillars, a, b):
    """仅当两端都能收住，且每条路线的留向量完全相同时，试用可替代的分工数破同分。"""
    p = tuple(pillars)
    pair = compare(p, a, b)
    rows = pair["逐路"]
    if not all(r["甲"]["留"] == r["乙"]["留"] and r["甲"]["留"][0] for r in rows):
        return {"试取": "弃", "逐路": [], "适用": False}
    out, signs = [], []
    for r in rows:
        left, right = (assignments(p, d, r["路径"]) for d in (a, b))
        out.append({"路径": r["路径"], "甲指派": left, "乙指派": right})
        signs.append(_compare(len(left), len(right)))
    return {"试取": {1:a, -1:b, 0:"弃"}[_consensus(signs)], "逐路": out, "适用": True}


def report(pillars, dayun=None, year=None):
    """整盘报告保留假说分歧。原局有多条候选时不取第一条当结论。"""
    p = tuple(pillars)
    base = assess(p, dayun, year)
    alt = assess(p, dayun, year, "月令起")
    paths = [r["路径"] for r in base["候选"]]
    seasonal = [r["路径"] for r in alt["候选"]]
    base["若从月令出发"] = {"路径": seasonal, "较原局": alt["较原局"]}
    base["分歧"] = (["原局路径并列"] if len(paths)>1 else [])
    if paths != seasonal:
        base["分歧"].append("从月令出发会改变候选")
    if any(r["续行示例"] for r in base["候选"]):
        base["分歧"].append("若要保住原来的落点，续行会泄出。若要引向下一环，同一变化会打通出口。")
    base["边界"] = "实验层。未取定用神。运岁共同加入，未把大运已有变化单归给流年。"
    return base
