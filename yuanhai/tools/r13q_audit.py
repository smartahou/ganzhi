# -*- coding: utf-8 -*-
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r13m_audit as m,r13n_audit as n,r13p_audit as p
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(pillars,dy=None,yr=None):
    c,g,pr,w=prev.predict(pillars,dy,yr)
    combos=exp.combination_worlds(g)
    out={}
    for k in WORLDS:
        kill=exp.killer_goal_projection(c,g,pr,w[k],exp.scoped_killer_use(c,g,pr,w[k]),combos)
        fol=exp.following_experiment(c,g,w[k],kill)
        mode=exp.mode_experiment(c,g,w[k],kill,fol)
        out[k]={"F":fol["模型"],"F4/F5":mode["F4/F5"],"模式":mode["模式"],
                "制杀变更":{a:len(b["变更控制边"]) for a,b in mode["会局制杀竞争"]["模型"].items()},
                "局":mode["会局制杀竞争"]["局"],"杀印路径数":len(mode["独立杀印路径"])}
    return out

def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={}
    for _,path in (*base.SOURCES,("R13m",m.PATH),("R13n",n.PATH),("R13p",p.PATH)):
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            pillars=c["pillars"]
            if not all(pillars) or tuple(pillars) in seen or path in (base.q.PATH,m.PATH,n.PATH,p.PATH) and not calendar_consistent(pillars):continue
            seen.add(tuple(pillars))
            split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (m.PATH,n.PATH,p.PATH) else "开发"
            for k,x in predict(pillars).items():
                rec={f"{a}:{v}":1 for a,v in {**x["F"],**x["F4/F5"]}.items()}
                rec.update({f"{a}:{v['模式']}":1 for a,v in x["模式"].items()})
                rec["会局改变制杀"]=bool(x["制杀变更"]["V2"])
                stats[k].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[k].update(rec)
    rows=[]
    for c in json.loads((base.ROOT/p.PATH).read_text(encoding="utf8"))["cases"]:
        if calendar_consistent(c["pillars"]):
            rows.append({**c,"模型":predict(c["pillars"])})
    # Legal phase perturbations, not historical phase reconstruction:
    # new exposed controller of same element should remove V2 exemption;
    # clash cannot silently delete original group in this natal-only model.
    phase=[]
    target=next(x for x in rows if x["id"]=="R13P02")
    for dy in ("丙寅","丁卯","辛酉","癸亥"):
        phase.append({"假设运":dy,"模型":predict(target["pillars"],dy)})
    return {"去重":len(seen),"统计":stats,"分组":splits,"逐例":rows,"阶段反事实":phase,
            "限制":"三正例已见构造，非独立；V2是局内独立控制撤回假说，V3保留未决；原局会局固定，不裁岁运破局。"}
