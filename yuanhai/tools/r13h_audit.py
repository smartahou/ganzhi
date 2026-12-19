# -*- coding: utf-8 -*-
"""R13h: phase goal continuity and uncertain reserve. No outcome labels in prediction."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base, r13f_audit as prior
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")
def snapshot(p,dy=None,yr=None):
    c,g,pred,worlds=prior.predict(p,dy,yr)
    purposes={m:exp.purpose_experiment(c,g,pred,worlds[m]) for m in WORLDS}
    caps={m:exp.capacity_uncertainty(c,g,worlds[m],purposes[m]["承受"]) for m in WORLDS}
    return g,worlds,purposes,caps

def stage(p,dy,yr,natal=None):
    if natal is None:
        natal=snapshot(p)
    g,w,u,cap=snapshot(p,dy,yr)
    return {m:{"完整功能":exp.goal_integrity(natal[0],natal[1][m],natal[2][m],g,w[m]),
               "P4":exp.reselect_purpose(natal[2][m],g,u[m],cap[m]),"C4":cap[m],
               "C3":u[m]["承受"]["模型"]["C3"],"P3":u[m]["目标"]["P3"],"P3状态":u[m]["P3功能状态"]}
            for m in WORLDS}

def legal_lucks(branches):
    # Directional sensitivity only: enumerate legal sexagenary pillars for
    # named branch directions. No reconstructed exact historical luck.
    stems="甲乙丙丁戊己庚辛壬癸"; zhi="子丑寅卯辰巳午未申酉戌亥"
    return [stems[i%10]+zhi[i%12] for i in range(60) if zhi[i%12] in branches]

def run():
    seen=set(); stats={m:Counter() for m in WORLDS}
    splits={k:{m:Counter() for m in WORLDS} for k in ("开发","准留出")}
    for _,path in base.SOURCES:
        for case in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=case["pillars"]
            if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):
                continue
            seen.add(tuple(p))
            g,w,u,cap=snapshot(p)
            for m in WORLDS:
                rec={"C4:"+cap[m]["结果"]:1,"C3→C4改变":cap[m]["结果"]!=u[m]["承受"]["模型"]["C3"],
                     "核心适用":exp.goal_integrity(g,w[m],u[m],g,w[m])["适用"]}
                stats[m].update(rec)
                splits["准留出" if path=="holdout/r5/manifest.json" else "开发"][m].update(rec)
    raw=(base.ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    # Early favorable generation and 癸亥不妨 are not explicit absence
    # of every possible impairment. Score as sensitivity only.
    cases=[
        (460,"戊午己未二运大旺生土","戊子 丁巳 甲辰 丙寅","戊午",None,"存续","语境"),
        (460,"戊午己未二运大旺生土","戊子 丁巳 甲辰 丙寅","己未",None,"存续","语境"),
        (460,"壬戌运有壬剋丙","戊子 丁巳 甲辰 丙寅","壬戌",None,"受损","明确"),
        (667,"癸亥运亦不妨","己卯 丁卯 丙辰 壬辰","癸亥",None,"存续","语境"),
        (667,"乃被庚申破印","己卯 丁卯 丙辰 壬辰","癸亥","庚申","受损","明确"),
        (756,"壬水剋火印","辛酉 甲午 戊午 甲寅","辛卯","壬辰","受损","明确"),
    ]
    rows=[];score={m:Counter() for m in WORLDS}
    for line,anchor,p,dy,yr,label,kind in cases:
        assert anchor in raw[line-1],(line,anchor)
        result=stage(p.split(),dy,yr)
        for m,v in result.items():
            for k,pred in v["完整功能"]["模型"].items():
                verdict="弃权" if pred=="欠定" else "吻合" if pred==label else "冲突"
                score[m][kind+":"+k+":"+verdict]+=1
        rows.append({"行":line,"四柱":p,"岁运":[dy,yr],"标签":label,"口径":kind,"模型":result})
    # R11U-14 annotation is separated from fixed A.
    data=json.loads((base.ROOT/"kb/supplemental/effect_challenge_r11u.json").read_text(encoding="utf8"))["cases"]
    c=next(x for x in data if x["id"]=="R11U-14")
    v=stage(c["pillars"],c["context"]["dayun"],c["context"]["liunian"])
    annotation={"ID":c["id"],"来源":c["source"],"标签":"受损","模型":v}
    # Two named directions, exact pillars not stated; each is one case,
    # not ten/twenty additional independent samples.
    c=next(x for x in data if x["id"]=="R11U-06")
    directions=[]
    for p,branches,label,source in [(c["pillars"],"巳午","弃印就财（评注南方运）",c["source"]),
                   ("庚申 乙酉 丙申 丙申".split(),"申酉","不能胜其财（A L456西方）","A L456")]:
        n=snapshot(p); rr=[]
        for luck in legal_lucks(branches):
            rr.append({"假设大运":luck,"模型":stage(p,luck,None,n)})
        totals={m:Counter() for m in WORLDS}
        for x in rr:
            for m,v in x["模型"].items():
                totals[m]["P4切换财" if v["P4"]["切换"] else "P4未切换"]+=1
                totals[m]["C4:"+v["C4"]["结果"]]+=1
        directions.append({"四柱":p,"方向":branches,"标签":label,"来源":source,"统计":totals,"假设":rr})
    return {"样本":len(seen),"容量":stats,"分组":splits,"阶段评分":score,"逐阶段":rows,"评注破印":annotation,
            "方向敏感性":directions,"限制":"明确损伤3阶段，非独立；语境3阶段单列；评注单列；方向枚举是假设运而非独立样本；D1存续可与损伤并存，比较用作竞争解释；P4仅试选。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
