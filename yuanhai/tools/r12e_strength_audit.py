# -*- coding: utf-8 -*-
"""R12e: monotonic-model falsification on scoped classical strength contrasts."""
import json
from pathlib import Path
from itertools import product
from yuanhai.engine import paipan, polarity_strength, relations
from yuanhai.tools import r11g_root_audit as old, r11h_group_root_experiment as guarded
from yuanhai.tools import r12a_joint_audit as prior, r12d_quality_audit as quality
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT=Path(__file__).resolve().parents[1]
PATH="kb/supplemental/strength_challenge_r12e.json"
FEATURES=("全藏根","同干根","本气根","无冲同类根","日支同类根","透印比劫",
          "全部印比劫","月支生同","负压力载体数")
def features(p):
    c=paipan.build_chart_from_pillars(p)
    d=c["pillars"][2]
    roots=old.inspect(p)["根"]
    gods=[x["stem_ten_god"] for x in c["pillars"] if x["position"]!="日"]
    hidden=[h["ten_god"] for x in c["pillars"] for h in x["hidden"]]
    support={"正印","偏印","比肩","劫财"}
    return dict(zip(FEATURES,(
        len(roots),sum(r["同干"] for r in roots),sum(r["位"]=="本气" for r in roots),
        sum(not r["冲对象"] for r in roots),sum(r["柱"]=="日" for r in roots),
        sum(g in support for g in gods),sum(g in support for g in gods+hidden),
        int(relations.relation(c["pillars"][1]["branch_element"],d["stem_element"]) in ("同","生")),
        -sum(g not in support for g in gods+hidden))))
def dominates(a,b,keys=FEATURES):
    return all(a[k]>=b[k] for k in keys)
def predict(p):
    base=old.inspect(p)["预测"]
    h=guarded.inspect(p)["预测"]
    pol=polarity_strength.inspect(paipan.build_chart_from_pillars(p))
    return {**base,"旧无冲会局弃权":h[guarded.MODELS[3]],
            "乙寅限定读法修订": "弱" if pol["月令持势结构"] else base["同类本气"],
            "仅乙寅限定候选":"弱" if pol["月令持势结构"] else "弃权"}
def run():
    base=old.run()["命例"]
    rows=[{"id":r["id"],"四柱":r["四柱"],"标签":r["标签"],"分组":r["分组"]} for r in base]
    seen={tuple(r["四柱"]) for r in rows}
    def add(id,p,label,group):
        if tuple(p) in seen:
            return
        if not calendar_consistent(p):
            raise ValueError(id)
        seen.add(tuple(p))
        rows.append({"id":id,"四柱":p,"标签":label,"分组":group})
    data=json.loads((ROOT/quality.PATH).read_text(encoding="utf8"))["cases"]
    c=next(x for x in data if x["id"]=="R12D-07")
    add(c["id"],c["pillars"],"弱","新增明确（评注）")
    for c in json.loads((ROOT/PATH).read_text(encoding="utf8"))["cases"]:
        add(c["id"],c["pillars"],c["label"],"新增明确（评注）" if c["id"]=="R12E-02" else "新增相对语境")
    for r in rows:
        r["特征"]=features(r["四柱"])
        r["预测"]=predict(r["四柱"])
    oldmain=[r for r in rows if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）")]
    newmain=[r for r in rows if r["分组"]=="新增明确（评注）"]
    scope=[r for r in rows if r["分组"]=="新增相对语境"]
    def score(rs):
        return {m:{"总数":len(rs),"吻合":sum(r["预测"][m]==r["标签"] for r in rs),
                   "相反":sum(r["预测"][m] in ("旺","弱") and r["预测"][m]!=r["标签"] for r in rs),
                   "弃权":sum(r["预测"][m]=="弃权" for r in rs),
                   "反例":[r["id"] for r in rs if r["预测"][m] in ("旺","弱") and r["预测"][m]!=r["标签"]]}
                for m in predict(rows[0]["四柱"])}
    def contradictions(rs):
        return [{"弱":w["id"],"旺":s["id"],"同日干":w["四柱"][2][0]==s["四柱"][2][0],
                 "弱特征":w["特征"],"旺特征":s["特征"]}
                for w,s in product(rs,rs) if w["标签"]=="弱" and s["标签"]=="旺"
                and dominates(w["特征"],s["特征"])]
    historical=set()
    for _,p in prior.BASE+(("R11x",prior.EXTRA),("R12d",quality.PATH)):
        for c in json.loads((ROOT/p).read_text(encoding="utf8"))["cases"]:
            if all(c["pillars"]) and (p!=quality.PATH or calendar_consistent(c["pillars"])):
                historical.add(tuple(c["pillars"]))
    extras=json.loads((ROOT/PATH).read_text(encoding="utf8"))["cases"]
    added=[c["id"] for c in extras if tuple(c["pillars"]) not in historical]
    return {"旧明确":score(oldmain),"新增明确":score(newmain),"相对语境敏感性":score(scope),
            "明确标签单调反例":contradictions(oldmain+newmain),
            "含相对语境单调反例":contradictions(oldmain+newmain+scope),
            "旧开发库":len(historical),"新增独有四柱":added,
            "逐例":rows,"限制":"特征坐标越大越支持身强是假设；支配反例否定该类单调规则，不否定所有数值模型。相对强弱单列；非独立盲测。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
