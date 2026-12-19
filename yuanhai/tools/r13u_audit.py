# -*- coding: utf-8 -*-
"""R13u: same-recipient continuation, preserve source scope and old facts."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13s_audit as s,r13f_audit as prev,r12b_text_effect_audit as labels
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        worlds=exp.wealth_pressure_chain(c,g,w[m])["模型"]
        out[m]={}
        for name,v in worlds.items():
            u=exp.purpose_experiment(c,g,pr,v)
            cap=exp.capacity_uncertainty(c,g,v,u["承受"])
            wealth=exp.wealth_modes(c,g,v,u,cap)
            out[m][name]={"链数":len(v["实际链假说"]),"杀链":v["杀攻身链数"],"官链":v["官克身链数"],
                         "新增":len(v["新增续接"]),"新增有效":sum(x["状态"]=="有效" for x in v["新增续接"]),
                         "新增未决":sum(x["状态"]=="欠定" for x in v["新增续接"]),
                         "W1状态":wealth["模式"]["W1"]["模式"],"C4":cap["结果"],
                         "实际链假说":v["实际链假说"]}
    return out
def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={}
    for _,path in s.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p));split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) else "开发"
            for m,x in predict(p).items():
                rec={}
                for k,v in x.items():
                    rec[k+":有链"]=bool(v["链数"]);rec[k+":有杀链"]=bool(v["杀链"]);rec[k+":有官链"]=bool(v["官链"])
                    rec[k+":新增有效"]=bool(v["新增有效"]);rec[k+":新增未决"]=bool(v["新增未决"])
                stats[m].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[m].update(rec)
    panel=[("A456","庚申 乙酉 丙申 丙申",None,None,"财旺生鬼（西方运语境）"),
           ("A1022","庚子 戊寅 戊子 丁巳",None,None,"明确财生杀攻身"),
           ("A452","辛丑 丁酉 丁巳 丁未",None,None,"能任旺财（攻身链不等于受阻）"),
           ("S06","庚申 乙酉 丙申 己丑",None,None,"从财（有无实际攻身未标）"),
           ("A756","辛酉 甲午 戊午 甲寅","辛卯","壬辰","生杀坏印语境")]
    rows=[{"ID":i,"四柱":p,"岁运":[dy,yr],"口径":l,"模型":predict(p.split(),dy,yr)} for i,p,dy,yr,l in panel]
    west=[]
    for i in range(60):
        gz="甲乙丙丁戊己庚辛壬癸"[i%10]+"子丑寅卯辰巳午未申酉戌亥"[i%12]
        if gz[1] in "申酉":
            west.append({"假设西方运":gz,"模型":predict(panel[0][1].split(),gz)})
    # Regression on exact frozen positive and strong-read negative groups.
    # Label inputs are used only after running all three worlds.
    score={m:Counter() for m in WORLDS}
    for (_,dy,yr),record in labels.build_groups().items():
        c,g,pr,w=prev.predict(record["四柱"],dy,yr)
        for m in WORLDS:
            for name,v in exp.wealth_pressure_chain(c,g,w[m])["模型"].items():
                st={tuple(a["边"]):a["状态"] for a in v["边假设"]}
                for claim in record["主张"]+record["强读"]:
                    vals=[st.get(tuple(e),"欠定") for e in claim["边"]]
                    if claim["量词"]=="至少一边有效":
                        result="吻合" if "有效" in vals else "冲突" if all(x=="失效" for x in vals) else "弃权"
                        scope="正例"
                    else:
                        result="吻合" if all(x=="失效" for x in vals) else "冲突" if "有效" in vals else "弃权"
                        scope="强读负例"
                    score[m][name+":"+scope+":"+result]+=1
    return {"去重":len(seen),"统计":stats,"分组":splits,"端点":rows,"西方运":west,"窄域回归":score,
            "限制":"A456西方运枚举是一个历史方向的十种假设，不作十个独立样本；A452/S06未明示无攻身链，不能把有链当反例；新作用假说不进严格模型"}
