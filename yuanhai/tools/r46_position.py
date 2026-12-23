"""A543 和 A547 的竞争解释。穷举同年月日柱、同运而时柱不同的条件对。"""
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from itertools import product

from yuanhai.engine import dayun, experimental_r45 as prior, experimental_r46 as now
from yuanhai.tools import r44_audit, r45_match, r45_worlds as base, r46_scope


def run():
    roles = {dm: base._roles(dm) for dm in dayun.GAN}
    groups = {i: Counter() for i in (1, 2)}
    aligned = defaultdict(lambda: defaultdict(list))
    panel = Counter()
    witnesses = {}
    others = {"正财", "偏财", "正官"}

    @lru_cache(maxsize=None)
    def phase(p, d):
        x = prior.assess(p, d)
        return bool(x["分层"][-1]["合杀"]), all(m == "旺" for m in x["原局G17"].values())

    for p in r46_scope._space(dayun.GAN):
        r = roles[p[2][0]]
        stems = [r[g][0] for g in p]
        if stems.count("偏官") != 1:
            continue
        n = sum(x in base.OUTPUT for x in stems)
        if n not in (1, 2):
            continue
        counts = groups[n]
        counts["明干符合原局"] += 1
        if sum("偏官" in r[g][:2] for g in p) != 1:
            continue
        valid = (1,) if n == 1 else (2, 3)
        if sum(bool(base.OUTPUT.intersection(r[g][:2])) for g in p) not in valid:
            continue
        counts["再限透本按柱"] += 1
        all_sources = sum(x in base.OUTPUT for g in p for x in r[g])
        if sum(r[g].count("偏官") for g in p) != 1 or all_sources not in valid:
            continue
        counts["再限透藏逐枚"] += 1
        for forward in (True, False):
            for i, d in enumerate(dayun.dayun_sequence(p[1], forward, 12), 1):
                if r[d][0] not in base.OUTPUT or "偏官" in r[d]:
                    continue
                if i <= 8:
                    counts["前八运阶段"] += 1
                    month_stem = stems[1] in base.OUTPUT
                    main = r[p[1]][1] in base.OUTPUT
                    counts["月干食伤"] += int(month_stem)
                    counts["月支本气食伤"] += int(main)
                    counts["月干与本气同为食伤"] += int(month_stem and main)
                    if n == 2 and month_stem and main and "月干本气" not in witnesses:
                        witnesses["月干本气"] = {"四柱": list(p), "大运": d, "顺": forward, "步": i}
                    if n == 2:
                        # 独立地以现有三套计数接口复核穷举筛选。
                        values = now._repetition(p, d)
                        if not all(x["一杀二三制再制候选"] for x in values.values()):
                            raise ValueError("原局或岁运计数不一致")
                    aligned[p[:3], d, i][n].append(p)
                if any(others.intersection(r[g]) for g in (*p, d)):
                    continue
                counts["十二运无正官财"] += 1
                combined, strong = phase(p, d)
                counts["十二运再无合杀"] += int(not combined)
                if i <= 8:
                    counts["前八运无正官财"] += 1
                    counts["前八运再无合杀"] += int(not combined)
                    if n == 2:
                        witnesses.setdefault("二制排正官财后", []).append(
                            {"四柱": list(p), "大运": d, "步": i, "见合杀": combined, "双旺": strong})

    for (_, d, i), pair in aligned.items():
        for left, right in product(pair[1], pair[2]):
            panel["同年月日柱同运"] += 1
            a, b = phase(left, d), phase(right, d)
            if a[0] or b[0]:
                continue
            panel["同排合杀"] += 1
            if not (a[1] and b[1]):
                continue
            panel["再限原局双旺"] += 1
            def other(p):
                return sorted(g for g in roles[p[2][0]][p[3]] if g in others)
            panel["再限时柱财官十神多重集相同"] += int(other(left) == other(right))
            witnesses.setdefault("成对", {"一制": list(left), "二三制": list(right), "大运": d, "步": i,
                                           "两时柱正官与财": [other(left), other(right)]})
    return {"一制对照": groups[1], "二三制": groups[2], "配对": panel, "见证": witnesses,
            "假设": "明干、透本按柱、透藏逐枚同时支持一杀及指定制数，运干透食伤且运支不藏杀。"
                  "对照要求三读都仅一制，不拿一制充当得位。配对只固定年月日柱和运柱。"
                  "同排合杀据现有关系图，双旺据原局G17两个世界。数量不是成败标签。"}


def _dates(left, right, luck):
    """同干支日柱未必同公历日。取两个时支中点均能重排的交集。"""
    a = {birth for birth, _, _ in r44_audit._births(list(left))}
    w, = [x for x in dayun.implied_world(*right[:2], [luck]).values() if x["全部命中"]]
    gender = "M" if w["性别"] == "男" else "F"
    i = w["运序列"].index(luck) + 1
    for birth, h, ctx in r44_audit._births(list(right)):
        if birth in a:
            step = dayun.dayun_full(ctx, *birth, h, 0, gender, i)["steps"][-1]
            if step["ganzhi"] != luck:
                raise ValueError("重排运序变化")
            yield {"日期": date(*birth).isoformat(), "乙假设性别": gender, "乙入运岁数": step["start_age"]}


def matched():
    """不动 R45 入选条件，先复建旧配对，再检查明干与透本按柱的附加要求。"""
    index = defaultdict(list)
    for left in base.eligible():
        x = r45_match._evaluate(left)
        if x:
            index[x[0]].append((left, x[1]))
    result = {}
    for hidden, name in ((False, "运干明制"), (True, "仅运支藏制")):
        counts, examples = Counter(), []
        for right, lucks in r45_match._candidates(hidden):
            if not r45_match._evaluate(right):
                continue
            for luck in lucks:
                sig, clear = r45_match._evaluate(right, luck)
                if sig not in index:
                    continue
                b = now._repetition(right, luck)
                for left, free in index[sig]:
                    counts["旧同分"] += 1
                    counts["乙按明干仍属再制"] += int(b["明干"]["一杀二三制再制候选"])
                    if not b["透本按柱"]["一杀二三制再制候选"]:
                        continue
                    counts["乙按透本仍属再制"] += 1
                    # R45 甲盘的三源限定于年、月、时，故三柱都命中即满足三处。
                    if now._repetition(left, None)["透本按柱"]["原制数"] != 3:
                        continue
                    counts["再限甲按透本三处"] += 1
                    if not (free and clear):
                        continue
                    counts["再排明印合杀"] += 1
                    equal = r45_match._features(left) == r45_match._features(right, luck)
                    counts["再锁日干月支及财杀食伤干和气位"] += int(equal)
                    if not hidden and left[:3] == right[:3]:
                        examples.append({"甲": list(left), "乙": list(right), "乙运": luck,
                                         "旧模型": {w: dict(zip(r45_match.r13.DEGREE_MODELS, v[0]))
                                                   for w, v in zip(base.WORLDS, sig)},
                                         "共同可行日": list(_dates(left, right, luck))})
        result[name] = {"计数": counts, "明制同日柱例": examples}
    return result
