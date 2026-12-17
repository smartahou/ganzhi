# -*- coding: utf-8 -*-
"""R11i: reachability of no-root/time predicates; selective models only."""
import json
from yuanhai.engine import paipan, strength_evidence, relations as rel, canggan, changsheng, temporal_layers
from yuanhai.tools import r11g_root_audit as prior, r11e_autonomy_audit as autonomy, r11h_group_root_experiment as group

MODELS=("R11h旧无冲策略","无本气根且月印弃权","无本气根且粗四时同类弃权",
        "无本气根且透劫弃权","无本气根且任一上述线索弃权","无本气根且有任一藏根亦弃权")

def month_rows():
    rows=[]
    for stem in rel.GAN:
        e=rel.ELEM_OF_GAN[stem]
        for b in rel.ZHI:
            hs=canggan.hidden_of(b)
            roots=[h for h in hs if rel.ELEM_OF_GAN[h["stem"]]==e]
            t=temporal_layers.inspect(stem,b)
            rows.append({"干":stem,"月":b,"月全藏无根":not roots,
                         "月无本气根":not any(h["qi"]=="本气" for h in roots),
                         "月支同类":t["月支五行对身"]=="同",
                         "粗四时同类":t["四时"]["与日干同五行"],
                         "月支印":t["月支五行对身"]=="生",
                         "月长生临官帝旺":t["十二长生"]["位"] in ("长生","临官","帝旺")})
    def counts(key):
        return {"月关系匹配":sum(r[key] for r in rows),
                "且月全藏无根":sum(r[key] and r["月全藏无根"] for r in rows),
                "且月无本气根":sum(r[key] and r["月无本气根"] for r in rows)}
    return {k:counts(k) for k in ("月支同类","粗四时同类","月支印","月长生临官帝旺")}

def inspect(p):
    c=paipan.build_chart_from_pillars(p)
    ev=strength_evidence.inspect(c)
    roots=ev["得地"]["根载体"]
    dm=c["day_master"]["stem"]
    month=c["pillars"][1]["branch"]
    t=temporal_layers.inspect(dm,month)
    peer=any(x["载体"]["位"]=="透干" and x["载体"]["十神"]=="劫财" for x in ev["得助"]["生扶载体"])
    no_main=ev["得地"]["无本气根"]
    signals=[t["月支五行对身"]=="生",t["四时"]["与日干同五行"],peer]
    base=group.predict(roots)[group.MODELS[3]]
    gates=[False,*signals,any(signals),any(signals) or bool(roots)]
    return {"无本气根":no_main,"全藏无根":not roots,"月印":signals[0],"粗四时同类":signals[1],"透劫":peer,
            "预测":{m:"弃权" if no_main and gate else base for m,gate in zip(MODELS,gates)},
            "实际旺衰":ev["综合旺衰"]}

def run():
    rows=[{**r,**inspect(r["四柱"])} for r in prior.run()["命例"]]
    main=[r for r in rows if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）")]
    def score(rs):
        return {m:{"总数":len(rs),"吻合":sum(r["预测"][m]==r["标签"] for r in rs),
                   "相反":sum(r["预测"][m] in ("旺","弱") and r["预测"][m]!=r["标签"] for r in rs),
                   "弃权":sum(r["预测"][m]=="弃权" for r in rs),
                   "弃权例":[r["id"] for r in rs if r["预测"][m]=="弃权"]} for m in MODELS}
    a=autonomy.run(autonomy.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    charts=[{"id":r["id"],**inspect(r["四柱"])} for r in a["命例"]]
    return {"月干支120对":month_rows(),"主比较":score(main),
            "语境敏感性":score([r for r in rows if r["分组"]=="A语境限定"]),
            "待校眉批":score([r for r in rows if r["id"]=="R10S-03"]),
            "全39盘作答":{m:sum(r["预测"][m]!="弃权" for r in charts) for m in MODELS},
            "无本气根命例":[r for r in charts if r["无本气根"]],
            "生产自主覆盖":a["总体"],
            "限制":"月份局部结构非完整命例；月印、四时、透劫只是代理线索，不等于得时、无气或劫有效。仅弃权不改判旺，无新权重、不接生产。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
