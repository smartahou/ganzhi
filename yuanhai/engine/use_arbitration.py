# -*- coding: utf-8 -*-
"""R9o: conditional local use/guard decisions, not a unique global pattern."""
from .effect_counterfactual import evaluate, key


def inspect(graph, *, strength=None, selected_use=None, assumptions=()):
    """Strength and selected use are independently supplied hypotheses.

    An effective edge is not equivalent to adequate control. A supported
    route can coexist with a threat. Never infer effective from presence.
    """
    if strength not in (None,"身旺","身弱"):
        raise ValueError("invalid strength")
    nodes={n["id"]:n for n in graph["载体"]}
    if selected_use is not None and (type(selected_use) is not int or selected_use not in nodes
                                    or nodes[selected_use]["十神"] not in ("正印","偏印","正财","偏财")):
        raise ValueError("selected use must identify a particular wealth/print carrier")
    result=evaluate(graph, assumptions)
    states={key(e):e["条件状态"] for e in result["改变的边"]}
    def state(e):
        return states.get(key(e),"欠定")
    edges=graph["潜在关系"]
    body=next(i for i,n in nodes.items() if n["十神"]=="日主")
    rows=[]
    for i,n in nodes.items():
        if n["十神"]!="偏官":
            continue
        attack=next(e for e in edges if e["源"]==i and e["目标"]==body and e["关系"]=="杀攻身")
        routes=[]
        for e in edges:
            if e["目标"]==i and e["关系"] in ("合杀","食伤制杀","财生杀"):
                routes.append({"路线":e["关系"],"作用边":list(key(e)), "条件状态":state(e),
                               "限制":"有效不等于制伏得宜或已经合去"})
            if e["源"]==i and e["关系"]=="杀生印":
                for b in edges:
                    if b["源"]!=e["目标"] or b["目标"]!=body or b["关系"]!="印生身":
                        continue
                    vals=[state(e),state(b)]
                    path_state=("受阻（假设）" if "失效" in vals else
                                "贯通（假设）" if all(v=="有效" for v in vals) else "欠定")
                    routes.append({"路线":"杀印生身","印":e["目标"],"作用边":[list(key(e)),list(key(b))],
                                   "逐边状态":vals,"条件状态":path_state,
                                   "局部取用":"所选印的生身路径得到支持（假设）"
                                     if strength=="身弱" and selected_use==e["目标"] and path_state=="贯通（假设）"
                                     else "不裁","依据":"YH-P-057/064"})
        rows.append({"七杀":n,"攻身状态":state(attack),"路线":routes,
                     "限制":"先检杀的作用，不等于必先制杀；印化、合、制均不自动消除攻身"})
    guards=[]
    if selected_use is not None:
        god=nodes[selected_use]["十神"]
        for e in edges:
            if god in ("正印","偏印") and e["目标"]==selected_use and e["关系"]=="财克印":
                verdict=("护所选印：处理此财克印（条件裁决）" if state(e)=="有效" else
                         "此边不构成伤印（假设）" if state(e)=="失效" else "欠定")
                guards.append({"作用边":list(key(e)),"状态":state(e),"裁决":verdict,"依据":"YH-P-023/082"})
            if god in ("正财","偏财") and e["目标"]==selected_use and e["关系"]=="比劫分财":
                verdict=("护所选财：处理此比劫分夺（条件裁决）" if state(e)=="有效" else
                         "此边不构成分夺（假设）" if state(e)=="失效" else "欠定")
                guards.append({"作用边":list(key(e)),"状态":state(e),"裁决":verdict,"依据":"YH-P-016/017/082"})
            if god in ("正财","偏财") and e["源"]==selected_use and e["关系"]=="财生杀":
                attack=next(a for a in edges if a["源"]==e["目标"] and a["目标"]==body and a["关系"]=="杀攻身")
                vals=[state(e),state(attack)]
                verdict=("所选财有党杀攻身之病：须处理此路径（条件裁决）" if vals==["有效","有效"] else
                         "此路径受阻（假设）" if "失效" in vals else "欠定")
                guards.append({"作用边":[list(key(e)),list(key(attack))],"状态":vals,"裁决":verdict,"依据":"YH-P-057/062"})
    return {"强弱假设":strength,"所选用载体假设":nodes.get(selected_use),
            "逐杀选路":rows,"护用局部裁决":guards,
            "实际格局":"欠定","实际用神":"欠定",
            "限制":"局部条件裁决只约束指明的作用与载体；可与其他条件并存，不推出唯一取格、强弱、实际吉凶。"}
