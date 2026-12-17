# -*- coding: utf-8 -*-
"""R11c: one print occurrence, competing body support and food restraint."""
from .effect_counterfactual import evaluate, key

def inspect(graph, assumptions=()):
    nodes={n["id"]:n for n in graph["载体"]}
    edges=graph["潜在关系"]
    states={key(e):e["条件状态"] for e in evaluate(graph,list(assumptions))["改变的边"]}
    def v(e):
        return {"边":list(key(e)),"状态":states.get(key(e),"欠定")}
    rows=[]
    for b in edges:
        if b["关系"]!="印生身" or nodes[b["源"]]["十神"]!="偏印":
            continue
        for h in edges:
            if h["关系"]!="偏印夺食" or h["源"]!=b["源"]:
                continue
            for o in edges:
                if o["源"]!=h["目标"] or o["关系"] not in ("食神生财","食伤制杀"):
                    continue
                for w in edges:
                    if w["关系"]!="财克印" or w["目标"]!=b["源"]:
                        continue
                    ws,bs,hs,os=[v(e)["状态"] for e in (w,b,h,o)]
                    body=("指定印生身失效（假设）" if bs=="失效" else
                          "指定印仍生身（假设）" if bs=="有效" else "欠定")
                    food=("所检夺食失效且食神作用有效（假设）" if hs=="失效" and os=="有效" else
                          "指定夺食仍有效（假设）" if hs=="有效" else
                          "指定食神作用失效（假设）" if os=="失效" else "欠定")
                    rows.append({"财":nodes[w["源"]],"偏印":nodes[b["源"]],"食神":nodes[h["目标"]],
                                 "食神作用目标":nodes[o["目标"]],
                                 "财克印":v(w),"印生身":v(b),"偏印夺食":v(h),"食神原作用":v(o),
                                 "生身端点":body,"食神端点":food,
                                 "双端点代价":("财克印有效、印生身失效而食神作用有效（假设）"
                                     if (ws,bs,hs,os)==("有效","失效","失效","有效") else "欠定"),
                                 "同一财闭环":o["关系"]=="食神生财" and o["目标"]==w["源"],
                                 "依据":"YH-P-023/024/050；P064（双端点竞争推导）"})
    return {"逐偏印竞争":rows,"实际偏印喜忌":"欠定","实际救应":"欠定",
            "限制":"只比较同一偏印、同一食神及其具体下游；财克印有效不自动使夺食或生身失效，食神作用有效不证明由财救起。未裁全局取用。"}
