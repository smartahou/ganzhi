"""A602 原局三制与 A547 原有两制、运再明制的等值检验。

python -B -m yuanhai.tools.r45_match
"""
import json
from collections import Counter, defaultdict

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from yuanhai.engine import calendar, canggan, dayun, experimental_r13 as r13
from yuanhai.engine import experimental_r14 as r14, experimental_r15 as r15
from yuanhai.engine import experimental_r44 as r44
from yuanhai.tools import r13f_audit, r45_worlds as a


def _candidates(hidden=False):
    """B 原局按载体计数。主检验运干必须食伤，对照仅运支藏食伤。"""
    roles = {s: a._roles(s) for s in dayun.GAN}
    for di, day in enumerate(a.JIAZI):
        r = roles[day[0]]
        for h in range(12):
            hour = a.JIAZI[(12 * di + h) % 60]
            rest = r[day][1:] + r[hour][1:]
            if r[hour][0] != "偏官" or "偏官" in rest:
                continue
            for yi, year in enumerate(a.JIAZI):
                for m in range(12):
                    month = a.JIAZI[(12 * yi + 2 + m) % 60]
                    if r[year][0] not in a.OUTPUT and r[month][0] not in a.OUTPUT:
                        continue
                    other = rest + r[year] + r[month]
                    if "偏官" in other or sum(x in a.OUTPUT for x in other) != 2:
                        continue
                    phases = [gz for forward in (True, False)
                              for gz in dayun.dayun_sequence(month, forward, n=8)
                              if "偏官" not in r[gz] and (
                                  r[gz][0] not in a.OUTPUT and a.OUTPUT.intersection(r[gz][1:])
                                  if hidden else r[gz][0] in a.OUTPUT)]
                    if phases:
                        yield (year, month, day, hour), phases


def _evaluate(pillars, luck=None):
    """仅在原局要求两世界 G17 旺。等值键含每个参数的上下界，保持次序。"""
    chart, graph, _, worlds = r13f_audit.predict(pillars, luck)
    signature = []
    for name in a.WORLDS:
        w = worlds[name]
        if luck is None:
            match = r14.strength(chart, graph, w)
            if r15.strength_clash(chart, graph, w, match)["模型"]["G17"] != "旺":
                return None
        d = r13.killer_degree(chart, graph, w)
        signature.append((tuple(d["模型"][k] for k in r13.DEGREE_MODELS),
                          tuple(map(tuple, d["Q3逐参数区间"]))))
    clear = not any(n["where"] == "stem" and n["十神"] in ("正印", "偏印")
                    for n in graph["载体"]) and not any(e["关系"] == "合杀" for e in graph["潜在关系"])
    return tuple(signature), clear


def _witness():
    """同一推算格里历日期换时支。运序由 B 的实际节距和假设性别计算。"""
    birth = (1153, 8, 21)
    ca = calendar.pillars_from_datetime(*birth, 0, 30)
    cb = calendar.pillars_from_datetime(*birth, 20)
    pa, pb = [tuple(ctx[k + "_gz"] for k in ("year", "month", "day", "hour")) for ctx in (ca, cb)]
    step = dayun.dayun_full(cb, *birth, 20, 0, "F", count=2)["steps"][1]
    luck = step["ganzhi"]
    if pa[:3] != pb[:3] or luck != "壬戌" or dayun.direction(pb[0][0], "F")[0] != 1:
        raise ValueError("同日见证或顺排第二运变化")
    expected = tuple((2 + hidden) * (1 + (season - 1) / 2)
                     for hidden, season, _, _, _ in r13.DEGREE_GRID)
    rows = {}
    for name, p, gz in (("A", pa, None), ("B", pb, None), ("B加运", pb, luck)):
        sig, clear = _evaluate(p, gz)
        if not clear:
            raise ValueError("见证出现明印或合杀")
        paths = r44.inspect(p, gz)["制杀接入"]["同类透引"]
        rows[name] = {"四柱": list(p), "制杀": paths}
        for model, (states, bounds) in zip(a.WORLDS, sig):
            if name != "B" and bounds != tuple((v, v) for v in expected):
                raise ValueError("见证逐参数比例与解析式不符")
            rows[name][model] = dict(zip(r13.DEGREE_MODELS, states))
    return {**rows, "推算格里历北京时间": "1153-08-21，A 00:30，B 20:00",
            "B假设女顺排第二运": step,
            "等值式": "A与B加运各有两枚透干或本气水、一枚中气水，申月金生水，独丙无木财。"
                     "比例恒为 (2 + hidden) × (1 + (season − 1)/2)。",
            "逐参数核验数": len(expected), "比例范围": [min(expected), max(expected)]}


def _features(p, luck=None):
    """给旧分数补入可见度、气位及财杀食伤载体，刻意保留相同载体的重复次数。"""
    roles = a._roles(p[2][0])
    items = []
    for gz in (*p, luck) if luck else p:
        stems = [(gz[0], "透干")] + [(x["stem"], x["qi"]) for x in canggan.hidden_of(gz[1])]
        items.extend((name, s, qi) for name, (s, qi) in zip(roles[gz], stems)
                     if name in a.OUTPUT or name in ("偏官", "偏财", "正财"))
    return (sum(g in a.OUTPUT and q == "透干" for g, _, q in items),
            sorted(q for g, _, q in items if g in a.OUTPUT),
            sorted(items), p[1][1], p[2][0])


def _sensitivity(index, hidden, funnel=None, groups=None):
    counts = {"全体": Counter(), "双方无明印无合杀": Counter()}
    positions = Counter()
    witness = None
    for pb, phases in _candidates(hidden):
        if not _evaluate(pb):
            continue
        if funnel is not None:
            funnel["B双旺且有合格运"] += 1
            funnel["B合格阶段"] += len(phases)
        for luck in phases:
            sig, clear_b = _evaluate(pb, luck)
            if sig not in index:
                continue
            if funnel is not None:
                funnel["存在同分A的阶段"] += 1
            b = _features(pb, luck)
            for pa, clear_a in index[sig]:
                if groups is not None:
                    for group, keep in zip(groups.values(), (True, clear_b, clear_a and clear_b)):
                        if not keep:
                            continue
                        group["对数"] += 1
                        group["同日干"] += int(pa[2][0] == pb[2][0])
                        group["同年月日柱"] += int(pa[:3] == pb[:3])
                        group["同年月日柱且全判太过"] += int(pa[:3] == pb[:3] and all(
                            all(v == "太过" for v in states) for states, _ in sig))
                x = _features(pa)
                for k, keep in (("全体", True), ("双方无明印无合杀", clear_a and clear_b)):
                    if not keep:
                        continue
                    counter = counts[k]
                    counter["旧比例同分"] += 1
                    counter["加明制数仍同"] += int(x[0] == b[0])
                    counter["加制源气位仍同"] += int(x[:2] == b[:2])
                    counter["再锁日干月支及财杀食伤干和气位仍同"] += int(x == b)
                if not (clear_a and clear_b and x == b):
                    continue
                roles = a._roles(pb[2][0])[luck]
                i, = [i for i, role in enumerate(roles) if role in a.OUTPUT]
                pos = "透干" if i == 0 else canggan.hidden_of(luck[1])[i-1]["qi"]
                positions[pos] += 1
                if pos == "本气" and pa[1:] == pb[1:] and pa[0] == luck and not witness:
                    from yuanhai.tools.r44_audit import _births
                    ba, ha, _ = next(_births(list(pa)))
                    bb, hb, ctx = next(_births(list(pb)))
                    w, = [v for v in dayun.implied_world(*pb[:2], [luck]).values() if v["全部命中"]]
                    gender = "M" if w["性别"] == "男" else "F"
                    step = dayun.dayun_full(ctx, *bb, hb, 0, gender, w["运序列"].index(luck) + 1)["steps"][-1]
                    if step["ganzhi"] != luck:
                        raise ValueError("见证运序有变")
                    witness = {"A": list(pa), "B": list(pb), "B性别假设": w["性别"], "B大运": step,
                               "A假设生日时": [*ba, ha], "B假设生日时": [*bb, hb],
                               "相同载体": [list(t) for t in b[2]]}
    return {**counts, "双方无明印无合杀且全部相同的运制位置": positions, "本气见证": witness}


def _one_change(index):
    """先导实验。只换年或月，要求被换下的同一柱在十二运内返回。"""
    j = a.JIAZI
    counts = Counter()
    for sig, originals in index.items():
        for pa, _ in originals:
            roles = a._roles(pa[2][0])
            yi = j.index(pa[0])
            choices = (j[yi % 5::5], [j[(12*yi + 2 + m) % 60] for m in range(12)])
            for i, replacements in enumerate(choices):
                luck = pa[i]
                for g in replacements:
                    if (a.OUTPUT | {"偏官"}).intersection(roles[g]):
                        continue
                    pb = pa[:i] + (g,) + pa[i+1:]
                    if not any(w["全部命中"] for w in dayun.implied_world(*pb[:2], [luck]).values()):
                        continue
                    counts["可达"] += 1
                    if not _evaluate(pb):
                        continue
                    counts["双旺"] += 1
                    if _evaluate(pb, luck)[0] != sig:
                        continue
                    counts["全同"] += 1
                    if all(len(r44.inspect(pb, d)["制杀接入"]["同类透引"]) == n
                           for d, n in ((None, 2), (luck, 3))):
                        counts["原两制运后三制"] += 1
    return counts


def run():
    index = defaultdict(list)
    counts = Counter()
    for pa in a.eligible():
        result = _evaluate(pa)
        if result:
            sig, clear = result
            index[sig].append((pa, clear))
            counts["A双旺"] += 1
    groups = {name: Counter() for name in ("全体", "仅B及运无明印无合杀", "双方无明印无合杀")}
    visible = _sensitivity(index, False, counts, groups)
    return {"筛选": dict(counts), "配对": {k: dict(v) for k, v in groups.items()}, "见证": _witness(),
            "单柱替换十二运": _one_change(index),
            "可见度消融": {"运干明制": visible, "仅运支藏制": _sensitivity(index, True)},
            "口径": "A取A602三处恰三食伤，B恰两食伤，两盘均时干独杀、食伤至少一透、原局H11与H13的G17均旺。"
                  "B顺逆各前八运取干透食伤且全柱不增杀。每对按A、B、运柱计，"
                  "两世界各自Q1/Q2/Q3和36组上下界全等。无合杀按现有关系图。"
                  "同年月日柱不保证同一历史日期。仅证比例不能辨来源时序，未证三处强读或实际制力。"}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
