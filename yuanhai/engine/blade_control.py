# -*- coding: utf-8 -*-
"""R10q: branch-role scope of officer control of day blade (P027)."""
from .shensha_day import DAY_REN

def inspect(chart, graph):
    day=chart["pillars"][2]
    gz=day["stem"]+day["branch"]
    if gz not in DAY_REN:
        return {"日刃":None,"官制刃":[],"实际制伏":"不适用"}
    target={"柱位":"日","干支":gz,"支":day["branch"],"角色":"日刃",
            "载体类型":"地支角色（非藏干十神）"}
    rows=[]
    for n in graph["载体"]:
        if n["十神"]!="正官":
            continue
        # P027 names the officer country; C014 specifically has 乙卯时.
        exact=(gz=="戊午" and n["stem"]=="乙" and n["position"]=="时"
               and chart["pillars"][3]["branch"]=="卯")
        rows.append({"关系":"官制刃","源":dict(n),"目标":dict(target),
                     "C014局部结构匹配":exact,
                     "依据":"YH-P-027 L791（乙卯时官制日刃）" if exact else
                            "YH-P-027 L777（官乡条件检索）",
                     "待证":["实际日刃作用资格","官星有效制伏","制伏轻重及冲合竞争"],
                     "实际制伏":"欠定"})
    return {"日刃":target,"官制刃":rows,"实际制伏":"欠定",
            "戊午月印刃另辨":day["stem"]=="戊" and chart["pillars"][1]["branch"]=="午",
            "限制":"仅三种日刃；正官存在不是有效制伏，日支角色不等于任一藏干或全部比劫。七杀制刃与其他阳刃另考。"}
