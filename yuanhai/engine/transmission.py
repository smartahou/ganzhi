"""R52 反证实验。对所有事项和时段保持同一组生克选择，比较允许的方向。
数值表示假设下首次到达的有符号次数，不作旺衰、取用或现实结果判断。
"""
from functools import lru_cache
from itertools import product

from . import canggan, continuity, experimental_r50 as older, relations

ROLES = older.ROLES
# 每个位置依次对应比劫、食伤、财、官杀、印。仅作问题的操作定义。
TARGET = {"家业": 2, "仕途": 3, "科举": 4}
RULES = tuple("".join(steps) for steps in product("生克", repeat=5))
FULL = tuple(range(5))


def _order(p):
    n = relations.WUXING.index(relations.ELEM_OF_GAN[p[2][0]])
    return relations.WUXING[n:] + relations.WUXING[:n]


def board(p, d=None, y=None):
    """沿用 R51 保留情形。各显位各发出一次，兼显且有根才可作中继。"""
    roles = continuity.inspect(p, d, y)["假设"]["保留"]["五行"]
    ordered = [roles[e] for e in _order(p)]
    return (tuple(len(r["显"]) for r in ordered),
            tuple(i for i, r in enumerate(ordered) if r["显"] and r["根"]))


def partial(p, token):
    """单撤运干或运支的结构反事实。不规定各管几年。"""
    if len(token) == 2:
        return board(p, token)
    if len(token) != 1 or token not in relations.GAN + relations.ZHI:
        raise ValueError("请输入完整运柱、单干或单支")
    roles = continuity.inspect(p)["假设"]["保留"]["五行"]
    show = {e:len(r["显"]) for e,r in roles.items()}
    roots = {e for e,r in roles.items() if r["根"]}
    if token in relations.GAN:
        show[relations.ELEM_OF_GAN[token]] += 1
    else:
        show[relations.ELEM_OF_ZHI[token]] += 1
        roots.update(relations.ELEM_OF_GAN[t["stem"]] for t in canggan.hidden_of(token))
    order = _order(p)
    return (tuple(show[e] for e in order),
            tuple(i for i,e in enumerate(order) if show[e] and e in roots))


def context(p, period, token):
    """以完整运柱为背景，和只留另一字的情况比较；完整运则与原局相比。"""
    final = board(p, period)
    if token == period:
        return board(p), final
    if token not in tuple(period):
        raise ValueError("该字不在所指运中")
    return partial(p, period[1] if token == period[0] else period[0]), final


def walk(source, rule, active=FULL):
    """起点自计一次。后续先记到达，再查能否转出。第一次回访前停。"""
    if source not in FULL or rule not in RULES:
        raise ValueError("起点须为 0 到 4，依五类角色各选一次生或克")
    pos, sign = source, 1
    path = [(pos, sign)]
    seen = {pos}
    while True:
        step = 1 if rule[pos] == "生" else 2
        pos = (pos + step) % 5
        if pos in seen:
            break
        seen.add(pos)
        sign *= 1 if step == 1 else -1
        path.append((pos, sign))
        if pos not in active:
            break
    return path


@lru_cache(maxsize=32)
def _matrices(active):
    def column(rule, src):
        hits = dict(walk(src, rule, active))
        return tuple(hits.get(i, 0) for i in FULL)
    return tuple(tuple(column(rule, src) for src in FULL) for rule in RULES)


@lru_cache(maxsize=2048)
def totals(counts, active):
    """每一行是全盘共用的一种选择。不可把不同列的极值拼成一行。"""
    return tuple(tuple(sum(n * v for n, v in zip(counts, col)) for col in zip(*matrix))
                 for matrix in _matrices(active))


def delta(left, right):
    return tuple(tuple(x-y for x,y in zip(a,b)) for a,b in zip(left,right))


def by_target(diff, issue):
    return tuple(row[TARGET[issue]] for row in diff)


def contrast(before, after):
    """先只让新增显位使用运后条件，再分离原有各位因中继变化而改道的影响。"""
    n0, a0 = before
    n1, a1 = after
    base = totals(n0, a0)
    changed = totals(n0, a1)
    end = totals(n1, a1)
    return {"合计": delta(end, base), "新到": delta(end, changed),
            "旧位改道": delta(changed, base)}


def _summary(diff):
    result = {}
    for issue in TARGET:
        values = by_target(diff, issue)
        low, high = min(values), max(values)
        result[issue] = {"最小": low, "最大": high, "正负零": [
            sum(v > 0 for v in values), sum(v < 0 for v in values), values.count(0)],
            "严格同向": "增" if low > 0 else "减" if high < 0 else "未定",
            "可反向": low < 0 < high,
            "最小见证": RULES[values.index(low)], "最大见证": RULES[values.index(high)]}
    return result


def _names(active):
    return [ROLES[i] for i in active]


def assess(pillars, dayun=None, year=None):
    p = tuple(pillars)
    older.whole._check(p, dayun, year)
    prev = board(p)
    report = {"顺序": list(ROLES), "原局可转出中继": _names(prev[1]),
              "检验对象": {k: ROLES[i] for k, i in TARGET.items()}, "阶段": [],
              "限制": "逐段与前段比较。正负只指在指定路径下的到达变化，不能直接断吉凶。"
                     "各项极值可能需要不同选择，须用同一选择核对联合解释。"}
    stages = ([(dayun, None)] if dayun else []) + ([(dayun, year)] if year else [])
    for d, y in stages:
        end = board(p, d, y)
        parts = contrast(prev, end)
        report["阶段"].append({"运": d, "年": y, "新增中继": _names(i for i in end[1] if i not in prev[1]),
                             "分项": _summary(parts["合计"]), "旧位改道": _summary(parts["旧位改道"])})
        prev = end
    return report
