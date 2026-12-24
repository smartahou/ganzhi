"""R64 复排旧摘记中的结构相遇，另查五鼠遁带来的换时限制。"""
from collections import Counter
import json

from yuanhai.engine import calendar, heju, relations as rel
from yuanhai.engine.liang_basics import liang_basics
from yuanhai.tools.practice import cases


def hour_options(day, group, elem):
    """设前三支已经合会齐，枚举时干属该行的全部时柱。只查与原三支之间的六冲。"""
    start = 2 * calendar.GAN.index(day)
    result = {}
    for t, z in enumerate(calendar.ZHI):
        g = calendar.GAN[(start+t) % 10]
        if rel.ELEM_OF_GAN[g] == elem:
            result[g+z] = [a+b for a, b in heju.LIUCHONG
                           if (a == z and b in group) or (b == z and a in group)]
    return result


def coupled_hours():
    """只列日干和合会种类，检查其中至少一支能作日支。未指定年柱、月柱或公历日。"""
    count, forced = 0, {}
    for table in (heju.SANHE, heju.SANHUI):
        for group, elem in table.items():
            for day in calendar.GAN:
                if rel.ELEM_OF_GAN[day] == elem or not any(day+z in calendar.JIAZI for z in group):
                    continue
                count += 1
                hours = hour_options(day, group, elem)
                if hours and all(hours.values()):
                    forced[day+"日"+"".join(group)] = hours
    return {"日干与支组": count, "该行透时必带冲": forced}


def replay():
    charts = {}
    for row in cases():
        if 57 <= int(row["例号"].split("/")[0][1:]) <= 62:
            for p in row["四柱"]:
                charts.setdefault(tuple(p.split()), []).append(row["例号"])
    counts, both = Counter(), []
    for p, ids in charts.items():
        r = liang_basics(p)["取格"]
        counts[r["取格依据"]] += 1
        for group in r["合会与四库"]:
            if r["同字透藏"] and group["普通格候选"]:
                both.append({"例号": ids, "四柱": " ".join(p), "首序所在组": r["首序所在组"],
                             "另见": group})
    return {"四柱去重": len(charts), "分布": counts, "并见": both}


if __name__ == "__main__":
    print(json.dumps({"旧摘记": replay(), "五鼠遁约束": coupled_hours()}, ensure_ascii=False, indent=2))
