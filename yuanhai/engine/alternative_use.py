# -*- coding: utf-8 -*-
"""R11r: alternative conditional use routes, not an exhaustive use selector."""
from .effect_counterfactual import evaluate,key

WEALTH={"正财","偏财"}
PRINT={"正印","偏印"}

def inspect(graph, *, timely_wealth=None, wealth_capacity=None, selected_officer=None, assumptions=()):
    """Keep optional generation/rescue separate from direct wealth eligibility.
    
    timely_wealth maps exact wealth IDs to bool, not a count or month proxy.
    wealth_capacity is a separate whole-body premise, as in use_candidates.
    selected_officer is an independently supplied exact officer choice.
    """
    ns={n["id"]:n for n in graph["载体"]}
    edges=graph["潜在关系"]
    timely=dict(timely_wealth or {})
    if any(type(i) is not int or i not in ns or ns[i]["十神"] not in WEALTH or type(v) is not bool
           for i,v in timely.items()):
        raise ValueError("timely wealth requires exact wealth IDs and boolean facts")
    if wealth_capacity not in (None,"能任财","不能任财"):
        raise ValueError("invalid wealth capacity")
    if selected_officer is not None and (type(selected_officer) is not int or selected_officer not in ns
                                        or ns[selected_officer]["十神"]!="正官"):
        raise ValueError("invalid selected officer")
    if wealth_capacity is not None and not any(n["十神"] in WEALTH for n in ns.values()):
        raise ValueError("wealth capacity requires wealth")
    actual=evaluate(graph,list(assumptions))
    states={key(e):e["条件状态"] for e in actual["改变的边"]}
    body=next(i for i,n in ns.items() if n["十神"]=="日主")
    def pred(name,val,want,basis):
        return {"条件":name,"状态":"欠定" if val is None else "满足" if val==want else "受阻","依据":basis}
    def edge_clause(es,want,name,basis):
        vals=[states.get(key(e),"欠定") for e in es]
        status=("受阻" if "失效" in vals else "满足" if all(v=="有效" for v in vals) else "欠定") if want else (
                "受阻" if all(v=="有效" for v in vals) else "满足" if "失效" in vals else "欠定")
        return {"条件":name,"边":[list(key(e)) for e in es],"逐边状态":vals,"要求":"全部有效" if want else "不得全部有效","逐边":vals,"状态":status,"依据":basis}
    def route(name,cs,**extra):
        vals={c["状态"] for c in cs}
        return {"路线":name,"状态":"局部受阻" if "受阻" in vals else "待证" if "欠定" in vals else "所检条件满足",
                "条件":cs,**extra,"实际取用":"欠定"}
    wealth=[]
    for i,n in ns.items():
        if n["十神"] not in WEALTH:
            continue
        cs=[pred("此财实际得时",timely.get(i),True,"A L418"),
            pred("日主能任财",wealth_capacity,"能任财","A L420/426/480")]
        cs += [edge_clause([e],False,"此财未受有效分夺","A L4839")
               for e in edges if e["关系"]=="比劫分财" and e["目标"]==i]
        # Same narrow intact-wealth guard as earlier, not universal wealth prohibition.
        for e in edges:
            if e["关系"]=="财生杀" and e["源"]==i:
                for k in edges:
                    if k["关系"]=="杀攻身" and k["源"]==e["目标"] and k["目标"]==body:
                        cs.append(edge_clause([e,k],False,"所检党杀攻身路径不贯通","A L1898/482"))
        sources=[list(key(e)) for e in edges if e["目标"]==i and e["关系"] in ("食神生财","伤官生财")]
        wealth.append(route("得时任财且所检护财条件满足",cs,载体=n,可选生财边=sources,
                            限制="不要求食伤生财；财得时与任财仍须独立证实。非完整取用充分条件。"))
    protection=[]
    for h in edges:
        if h["关系"]!="伤官伤官星":
            continue
        for r in edges:
            if r["关系"]!="印制伤官" or r["目标"]!=h["源"]:
                continue
            cs=[pred("此官已指定为所用",selected_officer,h["目标"],"A L1870/4837"),
                edge_clause([r],True,"此印有效制此伤官","A L1870"),
                edge_clause([h],False,"该伤官不伤此官","A L1870/4837")]
            protection.append(route("印制伤官护指定官",cs,印载体=ns[r["源"]],官载体=ns[h["目标"]],
                                   限制="不要求此印同时生身；此伤官被制与伤官星边失效需分别证实。"))
    return {"直接任财路线":wealth,"印护官路线":protection,"实际用神":"欠定",
            "限制":"两类可选局部路线，未涵盖全部财用、官用或印用；所检条件满足不是实际成格。"}
