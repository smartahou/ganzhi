# -*- coding: utf-8 -*-
"""R13o: verify disjunctive remedy, coupled capacity and repeated damage."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r13h_audit as dyn,r13m_audit as m,r13n_audit as n
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    combos=exp.combination_worlds(g)
    return {k:exp.killer_goal_projection(c,g,pr,w[k],exp.scoped_killer_use(c,g,pr,w[k]),combos) for k in WORLDS}
def run():
    seen=set();stat={m:Counter() for m in WORLDS}
    splits={s:{m:Counter() for m in WORLDS} for s in ("开发","准留出","新增电子本")}
    for _,path in (*base.SOURCES,("R13m",m.PATH),("R13n",n.PATH)):
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,m.PATH,n.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p))
            split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (m.PATH,n.PATH) else "开发"
            for k,x in predict(p).items():
                rec={"K4:"+x["承载"]["K4"]:1,"组级支持":x["组级支持"],"组级新增支持":x["组级新增支持"],
                     "R4含杀":"杀" in x["R4组级取用竞争"],"R5含杀":"杀" in x["R5格局目的提名"]}
                stat[k].update(rec);splits[split][k].update(rec)
    cases=[
        ("A608","辛丑 乙未 乙卯 丙子","合杀可用"),
        ("A612","丁巳 戊申 壬子 戊申","组级合杀可用"),
        ("M01","甲申 丙寅 乙卯 辛巳","杀用语境"),
        ("M03","壬午 庚戌 甲午 庚午","杀目的语境"),
        ("M05","癸丑 辛酉 乙卯 癸未","能任杀"),
        ("A1022","庚子 戊寅 戊子 丁巳","不能任杀"),
        ("A610","甲午 丙寅 庚子 丙子","不能任杀语境")]
    endpoints=[{"ID":i,"标签":l,"四柱":p,"模型":predict(p.split())} for i,p,l in cases]
    phases=[]
    for i,p,dy,yr in [
        ("M09","庚戌 甲申 癸丑 丁巳","己丑","丙寅"),
        ("A460","戊子 丁巳 甲辰 丙寅","壬戌",None),
        ("A667","己卯 丁卯 丙辰 壬辰","癸亥","庚申"),
        ("A756","辛酉 甲午 戊午 甲寅","辛卯","壬辰"),
        ("A667前","己卯 丁卯 丙辰 壬辰","癸亥",None)]:
        x=dyn.stage(p.split(),dy,yr)
        phases.append({"ID":i,"四柱":p,"岁运":[dy,yr],"模型":{k:{"D":v["完整功能"]["模型"],
                       "补充":exp.repeated_damage(v["完整功能"])} for k,v in x.items()}})
    return {"样本":len(seen),"全统计":stat,"分组":splits,"逐端点":endpoints,"重复损伤":phases,
            "限制":"新增电子本为已见重建材料；非独立；R4与R5非全局用神，K4为强负断实验；历史89保持独立统计。"}
if __name__=="__main__":print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
