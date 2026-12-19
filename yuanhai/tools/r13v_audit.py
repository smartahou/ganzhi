# -*- coding: utf-8 -*-
"""R13v/w. Compare hard redirection against independent functional axes."""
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
        v=exp.mediated_worlds(c,g,w[m])
        u=exp.mediation_goal(c,g,exp.purpose_experiment(c,g,pr,w[m]),v)
        out[m]={"中介":v,"取用":u}
    return out
def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={}
    for _,path in s.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p));split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) else "开发"
            for m,x in predict(p).items():
                v=x["中介"];u=x["取用"]
                rec={"有完整中介":bool(v["完整印中介数"]),
                     "Y2撤攻":bool(v["模型"]["Y2"]["撤回攻击"]),
                     "Y1有攻":bool(v["模型"]["Y1"]["有效攻击数"]),
                     "Y2有攻":bool(v["模型"]["Y2"]["有效攻击数"]),
                     "Y3有攻":bool(v["模型"]["Y3"]["有效攻击数"])}
                rec.update({k+":"+z:1 for k,z in u["模型"].items()})
                stats[m].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[m].update(rec)
    # Fixed A endpoints with explicit scope. Historical consequences are not scored.
    raw=(base.ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    panel=[
        (661,"官印两全","戊戌 庚申 癸酉 庚申",None,None,"官印功能正例"),
        (667,"用卯为印，用癸为官","己卯 丁卯 丙辰 壬辰",None,None,"官印共同取用"),
        (667,"癸亥运亦不妨","己卯 丁卯 丙辰 壬辰","癸亥",None,"阶段无妨语境"),
        (667,"庚申破印","己卯 丁卯 丙辰 壬辰","癸亥","庚申","阶段破印"),
        (665,"财能冲印","甲寅 庚午 戊戌 壬子",None,None,"印受损"),
        (1022,"七杀来剋身","庚子 戊寅 戊子 丁巳",None,None,"明确杀攻身且财伤印"),
        (756,"生杀坏印","辛酉 甲午 戊午 甲寅","辛卯","壬辰","联合损伤"),
        (754,"又以午火为印","戊午 戊午 戊午 甲寅",None,None,"刃杀印并见"),
        (710,"引出亥卯未木局","丁未 丁未 己亥 丁卯","乙巳","癸亥","生杀坏印语境")
    ]
    rows=[]
    for line,anchor,p,dy,yr,scope in panel:
        assert anchor in raw[line-1],(line,anchor)
        x=predict(p.split(),dy,yr)
        rows.append({"原文行":line,"锚点":anchor,"四柱":p,"岁运":[dy,yr],"口径":scope,"模型":{m:{"完整中介":v["中介"]["完整印中介数"],
                    "撤回攻击":v["中介"]["模型"]["Y2"]["撤回攻击"],
                    "逐官杀":v["中介"]["逐官杀"],"取用":v["取用"]} for m,v in x.items()}})
    # Existing labels only post-hoc. Report per-label changes, not just sums.
    scores={m:Counter() for m in WORLDS};changes=[]
    for (_,dy,yr),record in labels.build_groups().items():
        c,g,pr,w=prev.predict(record["四柱"],dy,yr)
        for m in WORLDS:
            worlds=exp.mediated_worlds(c,g,w[m])["模型"]
            for claim in record["主张"]+record["强读"]:
                verdicts={}
                for k,v in worlds.items():
                    st={tuple(a["边"]):a["状态"] for a in v["边假设"]}
                    vs=[st.get(tuple(e),"欠定") for e in claim["边"]]
                    if claim["量词"]=="至少一边有效":verdict="吻合" if "有效" in vs else "冲突" if all(z=="失效" for z in vs) else "弃权"
                    else:verdict="吻合" if all(z=="失效" for z in vs) else "冲突" if "有效" in vs else "弃权"
                    verdicts[k]=verdict;scores[m][k+":"+verdict]+=1
                if len(set(verdicts.values()))>1:changes.append({"世界":m,"ID":claim["ID"],"判断":verdicts})
    return {"去重":len(seen),"统计":stats,"分组":splits,"固定A端点":rows,"冻结标签":scores,"逐标签变化":changes,
            "限制":"U分类限目标含印，不是全局成破；原文取用/破印/攻身为不同端点，不将无妨当逐边不攻；已见非独立"}
