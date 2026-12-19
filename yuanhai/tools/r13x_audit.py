# -*- coding: utf-8 -*-
"""R13x: evaluate intended purpose and realized experimental use separately."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13s_audit as s,r13f_audit as prev
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    combos=exp.combination_worlds(g);out={}
    for m in WORLDS:
        u=exp.purpose_experiment(c,g,pr,w[m])
        cap=exp.capacity_uncertainty(c,g,w[m],u["承受"])
        kill=exp.killer_goal_projection(c,g,pr,w[m],exp.scoped_killer_use(c,g,pr,w[m]),combos)
        km=exp.mode_experiment(c,g,w[m],kill,exp.following_experiment(c,g,w[m],kill))
        wd=exp.wealth_dependence(c,g,w[m],exp.wealth_modes(c,g,w[m],u,cap,km),km)
        med=exp.mediated_worlds(c,g,w[m])
        out[m]=exp.purpose_adjudication(c,g,w[m],u,cap,med,wd,km)
    return out
def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={}
    for _,path in s.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p))
            split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) else "开发"
            for m,x in predict(p).items():
                rec={"目的改变":x["P3"]!=x["P5月令目的"],"目的竞争":len(x["P6竞争目的"])>1,
                     "有印依赖":bool(x["印支持依赖"]),"P7:"+x["P7实验主用"]:1,
                     "P7依据:"+x["P7依据"]:1,"月印:"+x["月印功能"]:1}
                stats[m].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[m].update(rec)
    raw=(base.ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    panel=[
        (460,"取戊土为财","戊子 丁巳 甲辰 丙寅","戊午",None,["财"],"明确目的"),
        (460,"取戊土为财","戊子 丁巳 甲辰 丙寅","己未",None,["财"],"同例阶段目的"),
        (663,"用癸为印","癸亥 癸亥 甲寅 甲子",None,None,["印"],"印绶篇用语"),
        (665,"戊用丁为印綬","甲寅 庚午 戊戌 壬子",None,None,["印"],"印绶篇用语"),
        (667,"用卯为印，用癸为官","己卯 丁卯 丙辰 壬辰",None,None,["印","官"],"明确共同取用"),
        (661,"官印两全","戊戌 庚申 癸酉 庚申",None,None,["印","官"],"双功能非唯一用"),
        (667,"癸亥运亦不妨","己卯 丁卯 丙辰 壬辰","癸亥",None,None,"阶段语境"),
        (667,"庚申破印","己卯 丁卯 丙辰 壬辰","癸亥","庚申",None,"阶段破印"),
        (1022,"赖有丁火为印綬","庚子 戊寅 戊子 丁巳",None,None,None,"明确生扶依赖非主用标签"),
        (710,"赖火生土","丁未 丁未 己亥 丁卯",None,None,None,"南方运语境非精确岁运"),
        (710,"生杀坏印","丁未 丁未 己亥 丁卯","乙巳","癸亥",None,"阶段损伤语境")
    ]
    score={m:Counter() for m in WORLDS};rows=[]
    def compare(v,target):
        return "弃权" if not v else "吻合" if set(v)==set(target) else "部分" if set(v)<set(target) else "冲突"
    for line,anchor,p,dy,yr,want,kind in panel:
        assert anchor in raw[line-1],(line,anchor)
        x=predict(p.split(),dy,yr)
        for m,v in x.items():
            if want:
                score[m][kind+":P3:"+compare(v["P3"],want)]+=1
                score[m][kind+":P5:"+compare(v["P5月令目的"],want)]+=1
                v7=v["P7实验主用"]
                y=[] if v7=="欠定" else ["印","官"] if v7=="印官" else [v7]
                score[m][kind+":P7:"+compare(y,want)]+=1
        rows.append({"行":line,"锚点":anchor,"四柱":p,"岁运":[dy,yr],"口径":kind,"目的标签":want,"模型":x})
    return {"去重":len(seen),"统计":stats,"分组":splits,"原典端点":rows,"目的评分":score,
            "限制":"目的标签不证明实现；P7评分仅目标相容/冲突/弃权；663/665篇内用语与明示共同取用分层；同例阶段非独立；无真正独立留出"}
