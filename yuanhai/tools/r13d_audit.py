# -*- coding: utf-8 -*-
"""R13d: functional vulnerability and exact label-granularity audit."""
import json
from collections import Counter
from yuanhai.tools import r13b_audit as base, r12b_text_effect_audit as text_audit
from yuanhai.tools.r9_external_strength import calendar_consistent
from yuanhai.engine import experimental_r13 as exp, paipan

def predict(p,dy=None,yr=None):
    c,g=base.graph(p,dy,yr)
    pred=exp.infer(c,g)
    comp=exp.context_competition(c,g,pred)
    return g,{**pred["模型"],"H5":comp["H5"]}

def run():
    seen=set()
    stats={m:Counter() for m in (*exp.MODELS,"H5")}
    splits={s:{m:Counter() for m in stats} for s in ("开发","准留出")}
    for _,path in base.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):
                continue
            seen.add(tuple(p))
            g,models=predict(p)
            split="准留出" if path=="holdout/r5/manifest.json" else "开发"
            for m,v in models.items():
                rows=exp.functional_interference(g,v)
                rec={"至少一组池受扰":any(x["H7b"]=="实验功能受扰" for x in rows),
                     "至少一组共享必然":any(x["H7a"]=="共享载体必然" for x in rows)}
                for x in rows:
                    k=x["攻击"]+"→"+x["功能"]
                    rec[k+":"+x["H7a"]]=1
                    rec[k+":"+x["H7b"]]=1
                stats[m].update(rec)
                splits[split][m].update(rec)
    exact={m:Counter() for m in stats}
    details=[]
    for (cid,dy,yr),record in text_audit.build_groups().items():
        # Labels are passed only to post-hoc scoring, never predict().
        g,models=predict(record["四柱"],dy,yr)
        for claim in record["主张"]:
            if claim["量词"]!="至少一边有效":
                continue
            row={"ID":claim["ID"],"命例":cid,"边数":len(claim["边"]),"来源":claim["依据"],"模型":{}}
            for m,v in models.items():
                verdict=exp.scoped_positive_projection(g,v,claim["边"])
                exact[m][verdict]+=1
                row["模型"][m]=verdict
            details.append(row)
    stage=[]
    # Existing textual material, not newly independent cases. Clinical and
    # biographical outcomes deliberately not scored.
    for p,dy,yr,attack,fn,scope in [
        ("己卯 丁卯 丙辰 壬辰",None,None,"财克印","印生身","A印绶原局"),
        ("己卯 丁卯 丙辰 壬辰","癸亥",None,"财克印","印生身","A印绶癸亥"),
        ("己卯 丁卯 丙辰 壬辰","癸亥","庚申","财克印","印生身","A印绶庚申破印"),
        ("癸未 乙卯 甲子 己巳",None,None,"财克印","印生身","A阳刃己巳破印"),
        ("庚子 戊寅 戊子 丁巳",None,None,"财克印","印生身","A小儿生杀坏印"),
        ("甲寅 庚午 戊戌 壬子",None,None,"财克印","印生身","A印绶财能冲印"),
        ("辛酉 甲午 戊午 甲寅","辛卯","壬辰","财克印","印生身","A阳刃生杀坏印"),
        ("丙辰 甲午 己未 丁卯","丁酉","壬午","财克印","印生身","R11U-14壬来破印"),
        ("甲戌 丙寅 甲戌 壬申",None,None,"偏印夺食","食神生财","A倒食壬水伤丙火")]:
        g,models=predict(p.split(),dy,yr)
        stage.append({"四柱":p,"岁运":[dy,yr],"语境":scope,
                      "模型":{m:next(x for x in exp.functional_interference(g,v)
                                    if (x["攻击"],x["功能"])==(attack,fn))
                              for m,v in models.items()}})
    return {"样本":len(seen),"功能模型":stats,"分组":splits,"窄域标签":exact,"逐标签":details,
            "阶段":stage,"限制":"H7b仅预测功能受扰，非完全阻断或不吉。阶段已见，非独立检验；窄域统计仅正命题蕴含，未断不等于反例。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
