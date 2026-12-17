# -*- coding: utf-8 -*-
"""R12d: one generating edge, distinct source/target role interpretations."""
from .effect_counterfactual import key,evaluate

RULES={
    "财生官":("财源可能耗泄","官受生","固定A L440/446/1894"),
    "官生印":("官源可能耗泄","印受生","评注五行元理消息赋 L1232；固定A L1892"),
}

def inspect(graph,*,selected_use=None,assumptions=()):
    ns={n["id"]:n for n in graph["载体"]}
    if selected_use is not None and (type(selected_use) is not int or selected_use not in ns):
        raise ValueError("selected use requires exact carrier ID")
    states={key(e):e["条件状态"] for e in evaluate(graph,list(assumptions))["改变的边"]}
    rows=[]
    for e in graph["潜在关系"]:
        if e["关系"] not in RULES:
            continue
        source,target,basis=RULES[e["关系"]]
        state=states.get(key(e),"欠定")
        rows.append({"边":list(key(e)),"源载体":ns[e["源"]],"目标载体":ns[e["目标"]],
                     "源端语义":source,"目标端语义":target,"作用状态":state,
                     "指定用在源端":selected_use==e["源"],"指定用在目标端":selected_use==e["目标"],
                     "条件取用提醒":"须审生出是否使所用源失其任事能力" if selected_use==e["源"] else
                        "须审生入是否足以支持所用目标" if selected_use==e["目标"] else "未指定本边任一端为用",
                     "依据":basis,"实际得失":"欠定"})
    return {"逐边双端":rows,"实际用神":"欠定",
            "限制":"同一条边只有一个效力状态，不新增独立泄气边；生成有效不等于源受损或目标获益充分，不能自动计入日主强弱或断吉凶。"}
