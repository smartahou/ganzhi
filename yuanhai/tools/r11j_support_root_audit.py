# -*- coding: utf-8 -*-
"""R11j-b: does a support carrier's own root establish actual body strength?"""
import json
from yuanhai.engine import paipan, strength_evidence, relations
from yuanhai.tools import r11g_root_audit as prior

MODELS=("有印","有透印且同类藏根","有透比劫且同类藏根",
        "有任一有根透扶身","有任一有根透扶身且无结构克合")
PRINT={"正印","偏印"}
PEER={"比肩","劫财"}

def inspect(p):
    chart=paipan.build_chart_from_pillars(p)
    ev=strength_evidence.inspect(chart)
    hidden=[{"id":q["position"]+"藏"+str(i),"柱":q["position"],"支":q["branch"],
             "干":h["stem"],"位":h["qi"],"五行":h["element"]}
            for q in chart["pillars"] for i,h in enumerate(q["hidden"])]
    rows=[]
    for s in ev["得助"]["生扶载体"]:
        n=s["载体"]
        # An occurrence is not an independent supporting root of itself.
        others=[r for r in hidden if r["id"]!=n["id"] and r["五行"]==n["五行"]]
        exact=[r for r in others if r["干"]==n["干"]]
        rows.append({"载体":n,"同类其他藏根":others,"同干其他藏根":exact,
                     "自身为藏干":n["位"]!="透干",
                     "结构克合线索":s["竞争线索"],"实际生扶":s["效力"]})
    visible=[r for r in rows if not r["自身为藏干"]]
    rooted=[r for r in visible if r["同类其他藏根"]]
    gates=(any(r["载体"]["十神"] in PRINT for r in rows),
           any(r["载体"]["十神"] in PRINT for r in rooted),
           any(r["载体"]["十神"] in PEER for r in rooted),
           bool(rooted),
           any(not r["结构克合线索"] for r in rooted))
    # Positive-only hypotheses: no claim of weakness from absence.
    return {"日主":chart["day_master"]["stem"],"日主全藏无根":ev["得地"]["全藏无根"],
            "扶身载体":rows,"预测":{m:"旺" if g else "弃权" for m,g in zip(MODELS,gates)},
            "实际旺衰":ev["综合旺衰"]}

def run():
    rows=[{**r,**inspect(r["四柱"])} for r in prior.run()["命例"]]
    main=[r for r in rows if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）")]
    def score(rs):
        return {m:{"总数":len(rs),"作答":sum(r["预测"][m]=="旺" for r in rs),
                   "吻合":sum(r["预测"][m]==r["标签"] for r in rs),
                   "反例":[r["id"] for r in rs if r["预测"][m]=="旺" and r["标签"]=="弱"],
                   "弃权":sum(r["预测"][m]=="弃权" for r in rs)} for m in MODELS}
    # Historical R9/R11 grouping used label scope, not actual edition for C021.
    # P095 is expressly M volume 3 in kb/passages/m_vol3_5.json.
    fixed_a=[r for r in main if r["id"]!="C-YH-021" and r["分组"].startswith("A")]
    m=[r for r in main if r["id"]=="C-YH-021"]
    other=[r for r in main if r["分组"]=="异本明确（暂校读）"]
    return {"主比较":score(main),"按真实来源":{"固定A":score(fixed_a),"M卷三C021":score(m),"异本暂校读":score(other)},
            "A语境":score([r for r in rows if r["分组"]=="A语境限定"]),
            "待校眉批":score([r for r in rows if r["id"]=="R10S-03"]),"命例":rows,
            "限制":"正向充分条件假说，未作答不等于弱；他根为独立藏干结构，不证明根实际有效。克合线索不是实际制约。已见文本样本，不接生产。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
