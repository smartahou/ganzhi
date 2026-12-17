# -*- coding: utf-8 -*-
"""R11h: selective root/group hypotheses, frozen before scoring."""
import json
from yuanhai.tools import r11g_root_audit as prior, r11e_autonomy_audit as autonomy
from yuanhai.engine import paipan, strength_evidence

MODELS=("本气根基线","任一本气根入异类局弃权","全部本气根入异类局弃权",
        "全部本气根入旧无冲异类局弃权","全部结构根入异类局弃权")
PRESSURE={"克","被生","被克"}

def predict(roots):
    main=[r for r in roots if r["位"]=="本气"]
    def conflicts(r,old=False):
        return any(g["对日主"] in PRESSURE and (not old or g["旧无冲口径"])
                   for g in r["所属全字会局"])
    base="旺" if main else "弱"
    def guarded(condition):
        return "弃权" if condition else base
    return {MODELS[0]:base,
            MODELS[1]:guarded(any(conflicts(r) for r in main)),
            MODELS[2]:guarded(bool(main) and all(conflicts(r) for r in main)),
            MODELS[3]:guarded(bool(main) and all(conflicts(r,True) for r in main)),
            MODELS[4]:guarded(bool(main) and all(conflicts(r) for r in roots))}

def inspect(p):
    e=strength_evidence.inspect(paipan.build_chart_from_pillars(p))
    roots=e["得地"]["根载体"]
    return {"预测":predict(roots),
            "会局根":[{"id":r["id"],"干":r["干"],"位":r["位"],"支":r["支"],
                       "会局":r["所属全字会局"]} for r in roots if r["所属全字会局"]],
            "实际旺衰":e["综合旺衰"]}

def score(rows):
    return {m:{"总数":len(rows),"吻合":sum(r["预测"][m]==r["标签"] for r in rows),
               "相反":sum(r["预测"][m] in ("旺","弱") and r["预测"][m]!=r["标签"] for r in rows),
               "弃权":sum(r["预测"][m]=="弃权" for r in rows),
               "相反例":[r["id"] for r in rows if r["预测"][m] in ("旺","弱") and r["预测"][m]!=r["标签"]],
               "弃权例":[r["id"] for r in rows if r["预测"][m]=="弃权"]} for m in MODELS}

def run():
    rows=[{**r,**inspect(r["四柱"])} for r in prior.run()["命例"]]
    main=[r for r in rows if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）")]
    scope=[r for r in rows if r["分组"]=="A语境限定"]
    provisional=[r for r in rows if r["id"]=="R10S-03"]
    sources=autonomy.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),)
    a=autonomy.run(sources)
    charts=[{"id":r["id"],**inspect(r["四柱"])} for r in a["命例"]]
    return {"主比较":score(main),"语境敏感性":score(scope),"待校眉批":score(provisional),
            "命例":rows,"全39盘研究模型作答数":{m:sum(r["预测"][m]!="弃权" for r in charts) for m in MODELS},
            "生产自主覆盖":a["总体"],
            "性质":"异类局指克我、我生、我克三个五行关系，不声称实际不利。仅旺分支弃权，不改变弱分支；无根得时旺仍未验证。非独立盲测，不接生产。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
