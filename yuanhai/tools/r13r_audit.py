# -*- coding: utf-8 -*-
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r13p_audit as p
WORLDS=("H11","H13")
def snapshot(pillars,dy=None):
    c,g,pr,w=prev.predict(pillars,dy,None)
    combos=exp.combination_worlds(g)
    modes={}
    for k in WORLDS:
        kill=exp.killer_goal_projection(c,g,pr,w[k],exp.scoped_killer_use(c,g,pr,w[k]),combos)
        f=exp.following_experiment(c,g,w[k],kill)
        modes[k]=exp.mode_experiment(c,g,w[k],kill,f)
    return c,g,w,modes

def run():
    # All 60 legal pillars as counterfactual directions, not birth-specific luck.
    stems="甲乙丙丁戊己庚辛壬癸";branches="子丑寅卯辰巳午未申酉戌亥"
    cases=json.loads((base.ROOT/p.PATH).read_text(encoding="utf8"))["cases"]
    rows=[];allstats={m:Counter() for m in WORLDS}
    for case in cases:
        if case["label"]!="从杀":continue
        pp=case["pillars"];c,g,w,natal=snapshot(pp)
        natal_text={k:exp.follow_phase(c,g,w[k],natal[k],natal[k]) for k in WORLDS}
        stats={m:Counter() for m in WORLDS}
        phases=[]
        for i in range(60):
            dy=stems[i%10]+branches[i%12]
            c,g,w,cur=snapshot(pp,dy)
            x={m:exp.follow_phase(c,g,w[m],natal[m],cur[m]) for m in WORLDS}
            phases.append({"假设运":dy,"模型":x})
            for m,v in x.items():
                rec={"T1:"+v["T1静态方向"]:1,"T2:"+v["当前重算从杀"]:1,"T3:"+v["T3阶段方向"]:1,
                     "T1顺而T3逆或竞争":v["T1静态方向"]=="顺势" and v["T3阶段方向"] in ("逆势风险","双向竞争"),
                     "重算仍从但T3逆或竞争":v["当前重算从杀"]=="从杀" and v["T3阶段方向"] in ("逆势风险","双向竞争")}
                stats[m].update(rec);allstats[m].update(rec)
        rows.append({"ID":case["id"],"四柱":pp,"原局":natal_text,"统计":stats,"阶段":phases})
    return {"原典命例":len(rows),"反事实阶段":sum(len(x["阶段"]) for x in rows),"统计":allstats,"逐例":rows,
            "限制":"60合法柱不等于实际大运；180阶段仅3个命局的敏感性，不是独立样本；无历史阶段吉凶评分。"}
