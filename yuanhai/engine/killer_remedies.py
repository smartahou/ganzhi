# -*- coding: utf-8 -*-
"""R11b: compare remedies of the same killer, without a universal priority."""
from .effect_counterfactual import evaluate, key

def inspect(graph, *, assumptions=(), strength=None):
    if strength not in (None,"身旺","身弱"):
        raise ValueError("invalid strength hypothesis")
    nodes={n["id"]:n for n in graph["载体"]}
    edges=graph["潜在关系"]
    actual=evaluate(graph,assumptions)
    states={key(e):e["条件状态"] for e in actual["改变的边"]}
    def view(e):
        return {"边":list(key(e)),"状态":states.get(key(e),"欠定")}
    def chain(es):
        vals=[view(e) for e in es]
        ss=[x["状态"] for x in vals]
        return {"逐边":vals,"状态":"受阻（假设）" if "失效" in ss else
                "贯通（假设）" if all(v=="有效" for v in ss) else "欠定"}
    body=next(i for i,n in nodes.items() if n["十神"]=="日主")
    support=[view(e) for e in edges if e["目标"]==body and e["关系"]=="比劫助身"]
    rows=[]
    for i,n in nodes.items():
        if n["十神"]!="偏官":
            continue
        attack=next(e for e in edges if e["源"]==i and e["目标"]==body and e["关系"]=="杀攻身")
        controls=[e for e in edges if e["目标"]==i and e["关系"]=="食伤制杀"]
        prints=[]
        overlaps=[]
        for k in edges:
            if k["源"]!=i or k["关系"]!="杀生印":
                continue
            for p in edges:
                if p["源"]!=k["目标"] or p["目标"]!=body or p["关系"]!="印生身":
                    continue
                path=chain([k,p])
                damage=[view(e) for e in edges if e["目标"]==p["源"] and e["关系"]=="财克印"]
                av=view(attack)["状态"]
                verdict=("所检杀印生身且此杀不攻身（假设）" if path["状态"]=="贯通（假设）" and av=="失效" else
                         "所检杀印生身与杀攻身并见（假设）" if path["状态"]=="贯通（假设）" and av=="有效" else
                         "所检杀印路径受阻（假设）" if path["状态"]=="受阻（假设）" else "欠定")
                prints.append({"印":nodes[p["源"]],"路径":path,"克印候选":damage,
                               "与攻身对照":verdict,"实际化杀":"欠定"})
                for c in controls:
                    for r in edges:
                        if r["源"]!=p["源"] or r["目标"]!=c["源"] or r["关系"] not in ("偏印夺食","印制伤官"):
                            continue
                        overlaps.append({"印":p["源"],"食伤":c["源"],"杀":i,
                                         "杀印生身":path,"印制食伤":view(r),"食伤制杀":view(c),
                                         "限制":"同一印既有生身资格又有制约制神资格；实际阻断与优先级欠定",
                                         "依据":"YH-P-019/024/055/064（竞争推导）"})
        rows.append({"杀":n,"杀攻身":view(attack),"比劫扶身":support,
                     "食伤制杀":[view(e) for e in controls],"杀印生身":prints,
                     "印与制杀竞争":overlaps,"实际制伏得宜":"欠定","实际任杀":"欠定",
                     "实际选路":"欠定"})
    return {"强弱假设":strength,"逐杀":rows,
            "实际优先级":"欠定","实际用神":"欠定",
            "依据":["YH-P-019 L559/565 身弱杀强难制、偏官偏印相生",
                    "YH-P-064 L2557/2559/2577 遇劫为强、身弱喜印、身弱有印杀旺无伤",
                    "YH-P-023/024 财破印及偏印夺食"],
            "限制":"只比较同一杀及同一印、食伤载体；扶身不等于杀不攻身，印路径贯通不等于化杀成功，制杀边有效不等于得宜。未设互斥或必然优先。"}
