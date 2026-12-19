# -*- coding: utf-8 -*-
"""R14d: grounded-root variants G6-G11 and capacity C5/C6, G1-G5/C1-C4 frozen.
All new rules are hypotheses; endpoint labels are seen, not a blind holdout."""
import json
from collections import Counter
from yuanhai.engine import experimental_r14 as new, experimental_r13 as old
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag
from yuanhai.tools import r13f_audit as f, r12e_strength_audit as labels
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")
PANEL="kb/supplemental/strength_endpoint_r14d.json"
MODELS=("G1","G2","G3","G4","G5","G6","G7","G8","G9","G10","G11")

def predict(p,dy=None,yr=None):
    c,g,pr,w=f.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        match=new.strength(c,g,w[m])
        x=new.independent_reserve(c,g,w[m],match)
        gr=new.grounded_strength(c,g,w[m],match)
        purpose=old.purpose_experiment(c,g,pr,w[m])
        cap4=old.capacity_uncertainty(c,g,w[m],purpose["承受"])
        cg=old.capacity_grounding(c,g,w[m],cap4)
        out[m]={**x,"模型":{**x["模型"],**gr["模型"]},
                "C4":cap4["结果"],"C5a":cg["C5a"],"C5b":cg["C5b"],"C6":cg["C6"],
                "C5接地条件":cg["C5接地条件"],"C6无气财旺条件":cg["C6无气财旺条件"],
                "无本气自根":cg["无本气自根"],"日干月十二运":cg["日干月十二运"],
                "月支本气为财":cg["月支本气为财"],
                "近身得地根":gr["近身得地根"],"任柱得地根":gr["任柱得地根"],
                "无本气根":gr["无本气根"],"无本气储备试验":gr["无本气储备试验"],
                "旧无独立储备试验":gr["旧无独立储备试验"],"可能直接克":gr["可能直接克"]}
    return out

def verdict(z,label):
    if label in ("旺","弱"):
        return "吻合" if z==label else "冲突" if z in ("旺","弱") else "弃权"
    if label=="非弱":
        return "吻合" if z=="旺" else "冲突" if z=="弱" else "弃权"
    return "不评分"

def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};trig={m:{"C5":[],"C6":[]} for m in WORLDS}
    trig_detail={m:[] for m in WORLDS}
    for p in sorted(known):
        x=predict(p)
        for m,v in x.items():
            stats[m].update({k+":"+z:1 for k,z in v["模型"].items()})
            for k in ("C4","C5a","C5b","C6"):stats[m][k+":"+v[k]]+=1
            if v["C5接地条件"]:
                stats[m]["C5条件触发"]+=1;trig[m]["C5"].append(list(p))
            if v["C6无气财旺条件"]:
                stats[m]["C6条件触发"]+=1;trig[m]["C6"].append(list(p))
            if v["C4"]=="能任财" and v["C5a"]=="欠定":stats[m]["C4能C5a撤"]+=1
            if v["C4"]=="能任财" and v["C5b"]=="不能任财":stats[m]["C4能C5b否"]+=1
            if v["C4"]=="能任财" and v["C6"]=="不能任财":stats[m]["C4能C6否"]+=1
            for g in ("G4","G6","G7","G8","G9","G10","G11"):
                z=v["模型"][g]
                if z=="旺" and v["C4"]=="不能任财":stats[m][g+"旺且C4不能"]+=1
                if z=="旺" and v["C4"]=="欠定":stats[m][g+"旺且C4欠定"]+=1
                if z=="旺" and v["C6"]=="不能任财":stats[m][g+"旺且C6不能任财"]+=1
            if v["C5接地条件"] or v["C6无气财旺条件"]:
                trig_detail[m].append({"四柱":list(p),"C4":v["C4"],"C5a":v["C5a"],"C5b":v["C5b"],
                                       "C6":v["C6"],"G8":v["模型"]["G8"],"G11":v["模型"]["G11"],"旧V6":v["原匹配V6"],
                                       "C5条件":v["C5接地条件"],"C6条件":v["C6无气财旺条件"],
                                       "日干月十二运":v["日干月十二运"],"月支本气为财":v["月支本气为财"]})
    score={m:Counter() for m in WORLDS};rows=[]
    labels_=[r for r in labels.run()["逐例"] if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）","新增明确（评注）")]
    for r in labels_:
        x=predict(r["四柱"])
        for m,v in x.items():
            for k in MODELS:
                score[m][k+":"+verdict(v["模型"][k],r["标签"])]+=1
        rows.append({**r,"模型":x})
    panel=json.loads((base.ROOT/PANEL).read_text(encoding="utf8"))
    newrows=[];newscore={m:Counter() for m in WORLDS}
    for case in panel["cases"]:
        p=case["pillars"];valid=calendar_consistent(p)
        row={**case,"形式一致":valid,"已见":tuple(p) in known or tuple(p) in {tuple(r["四柱"]) for r in labels_}}
        if valid:
            x=predict(p);row["模型"]=x
            for m,v in x.items():
                for k in MODELS:
                    newscore[m][case["id"]+":"+k+":"+verdict(v["模型"][k],case["label"])]+=1
        newrows.append(row)
    capscore={m:Counter() for m in WORLDS};caprows=[]
    for row in panel["capacity_endpoints"]:
        p=row["pillars"];x=predict(p);caprows.append({**row,"模型":x})
        for m,v in x.items():
            for k in ("C4","C5a","C5b","C6"):
                z=v[k]
                capscore[m][row["id"]+":"+k+":"+("吻合" if z==row["label"] else "冲突" if z in ("能任财","不能任财") else "弃权")]+=1
    for ident,p,label in [("A452","辛丑 丁酉 丁巳 丁未","能任财"),("A456","庚申 乙酉 丙申 丙申","不能任财")]:
        x=predict(p.split());caprows.append({"id":ident,"pillars":p.split(),"label":label,"模型":x})
        for m,v in x.items():
            for k in ("C4","C5a","C5b","C6"):
                z=v[k]
                capscore[m][ident+":"+k+":"+("吻合" if z==label else "冲突" if z in ("能任财","不能任财") else "弃权")]+=1
    ctx=[]
    for ident,p,dy,yr,scope in [
        ("H5-01","乙卯 癸未 辛酉 戊子",None,None,"卯酉冲下身与财俱旺"),
        ("X-YH-001","己未 戊辰 甲寅 癸酉",None,None,"定真论财多身旺例"),
        ("X-YH-002","乙酉 壬午 壬午 癸卯",None,None,"定真论身弱不能任癸财"),
        ("R12E-02","甲寅 癸酉 乙酉 乙酉",None,None,"评注明确身弱；G10位置对照"),
        ("R12E-03","戊寅 壬戌 壬戌 己酉",None,None,"杀重身轻相对语境"),
        ("R11G-01","甲午 丁卯 戊子 戊午",None,None,"无本气根有中气根语境"),
        ("X-YH-005","辛亥 庚子 甲申 乙丑",None,None,"无本气根得长生语境"),
        ("A1022","庚子 戊寅 戊子 丁巳",None,None,"身弱难敌"),
        ("C-YH-021","丙子 辛卯 丙子 辛卯",None,None,"兼身又弱；C4/C5承受冲突"),
        ("X-YH-004","己巳 己巳 甲寅 己巳",None,None,"身旺财旺"),
        ("A460","戊子 丁巳 甲辰 丙寅","戊午",None,"财厚语境"),
        ("A460","戊子 丁巳 甲辰 丙寅","壬戌",None,"损财语境"),
        ("A667","己卯 丁卯 丙辰 壬辰","癸亥","庚申","破印语境")]:
        ctx.append({"id":ident,"四柱":p,"岁运":[dy,yr],"口径":scope,"模型":predict(p.split(),dy,yr)})
    return {"去重":len(known),"统计":stats,"触发命例":trig,"触发详情":trig_detail,"明确旺衰数":len(rows),
            "评分":score,"逐例":rows,"新端点":newrows,"新端点评分":newscore,
            "承受端点":caprows,"承受评分":capscore,"语境":ctx,
            "限制":"G1–G5/C1–C4冻结未改；G6–G11与C5/C6为同源开发后检验，14标签与新增4标签均非真独立。C5a/C5b为两读并列，不选优；C6仅月支本气财代理（不完整司权表）。G9/G10是位置对照，不是候选优选。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R14D_AUDIT_SAVED "+str(out))

