# -*- coding: utf-8 -*-
"""R11n: scoped qualitative conditions, not inferred temperature or moisture."""
from . import relations as rel
from .effect_counterfactual import key,evaluate

GENERATES={"印生身","食神生财","伤官生财","财生官","财生杀","官生印","杀生印"}
# Node-specific predicates: source wet/floating, target flame; contextual
# predicates are explicit hypotheses, not inferred from water counts.
RULES=(
 ("Q01","木","火","丁",("源湿木","木多"),"YH-P-011 A L222","纵多湿木不能生"),
 ("Q02","木","火",None,("源浮木","水泛"),"YH-P-080 A L4651","木浮水泛，火不能生"),
 ("Q03","木","火",None,("源湿木","目标无焰火"),"YH-P-023 A L687","湿木不生无燄火"),
)
def inspect(chart, graph):
    ns={n["id"]:n for n in graph["载体"]}
    body=chart["day_master"]["stem"]
    month=chart["pillars"][1]["branch"]
    rows=[]
    for e in graph["潜在关系"]:
        if e["关系"] not in GENERATES:
            continue
        s,t=ns[e["源"]],ns[e["目标"]]
        for rid,src,dst,stem,prem,basis,quote in RULES:
            if (rel.ELEM_OF_GAN[s["stem"]],rel.ELEM_OF_GAN[t["stem"]])!=(src,dst) or (stem and t["stem"]!=stem):
                continue
            # P023 context expressly fire day, 卯 month, no roots, many officers.
            # Do not generalize this verse to other target roles.
            if rid=="Q03":
                if t["十神"]!="日主" or body not in "丙丁" or month!="卯":
                    continue
                if any(rel.ELEM_OF_GAN[n["stem"]]=="火" and n["where"]=="hidden" for n in ns.values()):
                    continue
                prem=prem+("多官杀","全局无有效根")
            rows.append({"规则":rid,"边":list(key(e)),"前提":list(prem),"依据":basis,"原文":quote,
                         "实际效力":"欠定","限制":"形象状态需独立核实；不能由数量或季节推出"})
    return rows

def compare(chart,graph,edge,*,facts=(),denied=(),strong_read=False,assumptions=()):
    """One designated edge. Explicit predicates refer only to this edge.
    Even a matched negative text requires the chosen local complete-block reading.
    """
    if type(strong_read) is not bool:
        raise ValueError("strong_read must be bool")
    e=tuple(edge)
    rows=[r for r in inspect(chart,graph) if tuple(r["边"])==e]
    if not rows:
        raise ValueError("no scoped qualitative rule for edge")
    facts,denied=set(facts),set(denied)
    valid={p for r in rows for p in r["前提"]}
    if facts&denied or (facts|denied)-valid:
        raise ValueError("contradictory or out-of-scope predicates")
    ev=evaluate(graph,list(assumptions))
    states={key(r):r["条件状态"] for r in ev["改变的边"]}
    for r in rows:
        required=set(r["前提"])
        r["匹配"]="不满足" if required&denied else "满足（假设）" if required<=facts else "欠定"
    matched=[r for r in rows if r["匹配"]=="满足（假设）"]
    infer=bool(matched) and strong_read
    prior=states.get(e,"欠定")
    conflict=infer and prior=="有效"
    return {"边":list(e),"逐规则":rows,"原边假设":prior,
            "条件结论":"假设冲突" if conflict else "条件推得失效" if infer else "欠定",
            "新增假设":[{"边":list(e),"状态":"失效","理由":"；".join(r["依据"] for r in matched)+"（额外逐边强读）"}]
                         if infer and not conflict and prior!="失效" else [],
            "实际效力":"欠定","限制":"不推断其他同类木火作用、状态恢复或全局旺衰；前提不满足不能反推生效。"}


# Advice is a textual contextual role, not edge efficacy or global selection.
REMEDIES=(
 ("R01",None,None,("火炎","无水"),"水","宜","YH-P-058 A L1940","火势炎炎如无水，运行水乡亦是美"),
 ("R02",None,None,("水盛","无火"),"火","宜","YH-P-058 A L1942","水势滔滔若无火，运入火乡亦为奇"),
 ("R03",None,None,("三冬","水冷","金寒"),"火","宜","YH-P-058 A L1938","生居三冬，水冷金寒；得火相扶"),
 ("R04","庚","午",("支火炎炎",),"土","宜","YH-P-077 A L4510","庚午日主，支火炎炎；见土取贵"),
 ("R05","庚","午",("支火炎炎",),"水","忌","YH-P-077 A L4510","见水为嫌"),
 ("R06","庚",None,("水重","水冷","金寒"),"火","宜","固定A L3305","庚逢水重，水冷金寒喜炎热"),
)
def remedy_compare(chart, *, facts=(), denied=()):
    """Preserve overlapping textual suggestions; do not prioritize by specificity."""
    facts,denied=set(facts),set(denied)
    allowed={p for r in REMEDIES for p in r[3]}
    if facts&denied or (facts|denied)-allowed:
        raise ValueError("contradictory or unknown qualitative predicate")
    d=chart["pillars"][2]
    month=chart["pillars"][1]["branch"]
    rows=[]
    for rid,stem,branch,prem,elem,direction,basis,quote in REMEDIES:
        if (stem and d["stem"]!=stem) or (branch and d["branch"]!=branch):
            continue
        if rid=="R03" and month not in "亥子丑":
            continue
        # Only the calendrical three-winter context is derived, not actual cold.
        known=facts|({"三冬"} if month in "亥子丑" else set())
        if "三冬" in denied and month in "亥子丑" or "三冬" in facts and month not in "亥子丑":
            raise ValueError("three-winter predicate conflicts with natal month")
        ps=set(prem)
        state="不满足" if ps&denied else "满足（假设）" if ps<=known else "欠定"
        rows.append({"规则":rid,"前提":list(prem),"五行":elem,"原文建议":direction,
                     "状态":state,"依据":basis,"原文":quote})
    conflicts=[e for e in rel.WUXING if {r["原文建议"] for r in rows if r["五行"]==e and r["状态"]=="满足（假设）"}=={"宜","忌"}]
    return {"月支":month,"原文条件":rows,"同五行建议冲突":conflicts,
            "实际调节":"欠定","实际用神":"欠定",
            "限制":"原文建议的重叠不证明同一物理状态下的实质矛盾；火炎与支火炎炎不自动互推，具体语境与优先级待辨。"}
