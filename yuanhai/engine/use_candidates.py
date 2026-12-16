# -*- coding: utf-8 -*-
"""R9p: compare scoped intact-use routes under a shared partial assignment.

These are deliberately narrow route tests, not all possible uses of a god.
A failed guard excludes the specified intact route, not a carrier or a whole chart.
"""
from .effect_counterfactual import evaluate, key

WEALTH = ("正财","偏财")
PRINT = ("正印","偏印")


def compare(graph, *, strength=None, manifested=None, assumptions=()):
    if strength not in (None,"身旺","身弱"):
        raise ValueError("invalid strength")
    if manifested is not None and type(manifested) is not bool:
        raise ValueError("manifested must be bool or None")
    nodes={n["id"]:n for n in graph["载体"]}
    edges=graph["潜在关系"]
    body=next(n["id"] for n in nodes.values() if n["十神"]=="日主")
    assumptions=list(assumptions)
    actual=evaluate(graph,assumptions)
    states={key(e):e["条件状态"] for e in actual["改变的边"]}
    def state(e):
        return states.get(key(e),"欠定")
    def clause(es, expect, name, basis):
        vals=[state(e) for e in es]
        # Positive clauses require all edges effective. Negative clauses
        # forbid the simultaneous efficacy of every edge in the path.
        if expect:
            result="受阻" if "失效" in vals else "满足" if all(v=="有效" for v in vals) else "欠定"
        else:
            result="受阻" if all(v=="有效" for v in vals) else "满足" if "失效" in vals else "欠定"
        return {"条件":name,"边":[list(key(e)) for e in es],"逐边状态":vals,
                "要求":"全部有效" if expect else "不得全部有效","状态":result,"依据":basis}

    def route(name, clauses):
        failed=[c for c in clauses if c["状态"]=="受阻"]
        unknown=[c for c in clauses if c["状态"]=="欠定"]
        return {"方案":name,"状态":"局部受阻" if failed else "待证" if unknown else "所检条件满足",
                "冲突条件":failed,"未决条件":unknown,
                "已满足条件":[c for c in clauses if c["状态"]=="满足"]}

    groups={n["十神"] for n in nodes.values()}
    has_triad=("伤官" in groups and bool(groups.intersection(WEALTH)) and bool(groups.intersection(PRINT)))
    if manifested is True and not has_triad:
        raise ValueError("俱彰 assumption requires all three groups structurally present")
    selected=("财" if strength=="身旺" else "印") if manifested is True and strength else None
    rows=[]
    for i,n in nodes.items():
        god=n["十神"]
        paths=[]
        if god in PRINT:
            guards=[clause([e],False,"此印不受有效财克","YH-P-023/082")
                    for e in edges if e["目标"]==i and e["关系"]=="财克印"]
            for e in edges:
                if e["源"]==i and e["目标"]==body and e["关系"]=="印生身":
                    paths.append(route("印生身且所检财不破此印",
                                       [clause([e],True,"此印有效生身","YH-P-062/064")]+guards))
        elif god in WEALTH:
            guards=[]
            for e in edges:
                if e["源"]!=i or e["关系"]!="财生杀":
                    continue
                for a in edges:
                    if a["源"]==e["目标"] and a["目标"]==body and a["关系"]=="杀攻身":
                        guards.append(clause([e,a],False,"此财不形成党杀攻身路径","YH-P-057/062"))
            for e in edges:
                if e["目标"]==i and e["关系"] in ("食神生财","伤官生财"):
                    paths.append(route(e["关系"]+"且所检党杀路径不贯通",
                                       [clause([e],True,"该来源有效生此财",e["依据"])]+guards))
        else:
            continue
        states_in=[p["状态"] for p in paths]
        summary=("未涵盖其取用方式" if not paths else
                 "至少一条所检条件满足" if "所检条件满足" in states_in else
                 "全部所检路线受阻" if all(x=="局部受阻" for x in states_in) else "待证")
        family="财" if god in WEALTH else "印"
        rows.append({"载体":n,"族":family,"所检路线":paths,"局部汇总":summary,
                     "玄机赋取舍":("符合该分支" if family==selected else "不符合该分支")
                                      if selected else "未裁"})
    return {"共享假设":actual["假设"],"强弱假设":strength,"俱彰假设":manifested,
            "三类结构俱见":has_triad,"玄机赋限定取舍":selected,"逐载体比较":rows,
            "实际用神":"欠定",
            "限制":"只检印生身/食伤生财及已建模的财破印、财党杀；未覆盖财劫、其他格局、控制轻重及救应。全部所检路线受阻不是该载体无用；玄机赋取舍仅限俱彰外部假设，不推广为身旺皆用财。"}
