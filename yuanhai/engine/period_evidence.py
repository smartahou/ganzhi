"""R58 支位复核。把财、官杀两类的实支与另借夹支的取法分开。"""
from itertools import product

from . import calendar, experimental_r48, heju, practice_reading, relations as rel


def _group(slots, group, kind):
    candidates = [[k for k,v in slots.items() if v==z] for z in group]
    paths = list(product(*candidates))
    base = set("年月日时")

    def complete(allowed):
        return any(set(path)<=allowed for path in paths)

    sources = set(slots)
    full = bool(paths)
    no_hour = complete(sources-{"时"})
    no_luck = complete(sources-{"运"})
    # 排除原局其他位置也有同字，以及原局已齐、运年有一方多余的情况。
    pair = (no_hour and not complete(sources-{"时","运"})
            and not complete(sources-{"时","岁"}))
    substitute = (pair and no_luck and slots["时"]==slots.get("运"))
    return {"结构":"".join(group)+kind,
            "尚缺":[z for z,c in zip(group,candidates) if not c],
            "每种取法":[[k+slots[k] for k in path] for path in paths],
            "原局":complete(base), "原局加运":complete(base|{"运"}),
            "原局加岁":complete(base|{"岁"}), "全取":full,
            "齐支必需位置":[k for k in slots if full and not complete(sources-{k})],
            "暂不取时支":{"前三支":complete(base-{"时"}),
                       "加运":complete((base-{"时"})|{"运"}),
                       "加岁":complete((base-{"时"})|{"岁"}),
                       "运岁都取":no_hour},
            "不取时支时运岁缺一不可":pair,
            "运支可代时支与岁同用":substitute}


def trace(pillars, luck=None, year=None):
    """时支不参与仅用来查每种取法。日主和各柱位置不变，不借夹拱。"""
    p = tuple(pillars)
    experimental_r48._check(p,luck,year)
    slots = {k:gz[1] for k,gz in zip("年月日时运岁",p+(luck,year)) if gz}
    target = rel.KE[rel.ELEM_OF_GAN[p[2][0]]]
    rows = _rows(slots,target)
    return {"财五行":target, "各支":slots,
            "运支本行属财":bool(luck and rel.ELEM_OF_ZHI[luck[1]]==target),
            "运支重见时支":slots.get("运")==slots["时"],
            "复核":rows,
            "界限":("只看实支来源，不能定成化、所得、归属或早晚。" if rows
                  else "土财无对应三合三会组合，不能据此说无财。")}


def _rows(slots, target):
    return [_group(slots,g,kind) for kind,table in (("三合",heju.SANHE),("三会",heju.SANHUI))
            for g,e in table.items() if e==target]


def screen(pillars, luck):
    """对照同一次大运的十二年支。额外试验只许年柱与运同干隔位夹支。"""
    p = tuple(pillars)
    experimental_r48._check(p,luck,None)
    if luck is None:
        raise ValueError("比较年支需要指定大运")
    dm = rel.ELEM_OF_GAN[p[2][0]]
    targets = {"财":rel.KE[dm], "官杀":next(e for e,v in rel.KE.items() if v==dm)}
    base = {k:gz[1] for k,gz in zip("年月日时运",p+(luck,))}
    extra = [a["夹支"] for a in practice_reading._arch((p[0],luck))
             if a["来源"]=="隔位夹支" and a["夹支"] not in base.values()]
    results = []
    for z in calendar.ZHI:
        slots = dict(base,岁=z)
        for role,target in targets.items():
            for row in _rows(slots,target):
                if row["全取"]:
                    required = row["齐支必需位置"]
                    if "岁" not in required:
                        continue
                    if "运" in required:
                        why = "运岁均必需"
                    elif row["运支可代时支与岁同用"]:
                        why = "运支可代时支"
                    else:
                        why = "原局加岁已足"
                    paths = row["每种取法"]
                elif extra and row["尚缺"]==extra:
                    # 若年支本身就带来所夹之字，上面已经按实支处理。
                    borrowed = next(r for r in _rows(dict(slots,夹=extra[0]),target)
                                    if r["结构"]==row["结构"])
                    if "岁" not in borrowed["齐支必需位置"]:
                        continue
                    why, paths = "须借年运夹支",borrowed["每种取法"]
                else:
                    continue
                results.append({"岁支":z,"十神类":role,"结构":row["结构"],"根据":why,"取法":paths})
    return {"运":luck,"另试年运夹支":extra,"须流年才齐的候选":results,
            "界限":"穷举年支非排历。实支优先，借支单列，未论成化吉凶。"}
