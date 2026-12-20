# -*- coding: utf-8 -*-
"""R15h: 印/财 endpoints for C1a-C1b and 弃印就财, natal vs luck split.
Frozen building blocks only; direction check, not a verdict engine."""
import json
from collections import Counter
from yuanhai.engine import paipan, shishen_profile, phase_effects, shishen
from yuanhai.tools import r13b_audit as base

def counts(chart):
    p=shishen_profile.build_profile(chart)
    def n(*names):
        return sum(p["counts"].get(x,{}).get("total",0) for x in names)
    return {"印":n("正印","偏印"),"财":n("正财","偏财"),"官杀":n("正官","偏官"),
            "食伤":n("食神","伤官"),"比劫":n("比肩","劫财")}

def graph_edges(chart, dayun=None, year=None):
    p=shishen_profile.build_profile(chart)
    g=phase_effects.phase_graph(chart,p,dayun=dayun,year=year)
    ns={x["id"]:x for x in g["载体"]}
    out=Counter()
    for e in g["潜在关系"]:
        tag=""
        pts=(ns[e["源"]]["position"],ns[e["目标"]]["position"])
        if "大运" in pts or "流年" in pts: tag="(岁运)"
        out[e["关系"]+tag]+=1
    return out

def strong_carriers(chart, elem):
    from yuanhai.engine import relations
    n=0
    for p in chart["pillars"]:
        if relations.ELEM_OF_GAN[p["stem"]]==elem: n+=1
        for h in p["hidden"]:
            if h["element"]==elem and h["qi"]=="本气": n+=1
    return n


def run():
    panel=json.loads((base.ROOT/"kb/supplemental/print_wealth_endpoint_r15h.json").read_text(encoding="utf8"))
    rows=[]
    for case in panel["cases"]:
        c=paipan.build_chart_from_pillars(case["pillars"])
        cc=counts(c)
        from yuanhai.engine import relations
        dm=relations.ELEM_OF_GAN[c["day_master"]["stem"]]
        cc["财显"]=strong_carriers(c, relations.KE[dm])
        cc["印显"]=strong_carriers(c, next(k for k,v in relations.SHENG.items() if v==dm))
        e0=graph_edges(c)
        row={"id":case["id"],"expect":case["expect"],"nature":case["nature"],
             "计数":cc,"原局财克印":e0.get("财克印",0),
             "原局财生杀":e0.get("财生杀",0)}
        if case["id"]=="R15H-04":
            e1=graph_edges(c,year="庚申")
            row["庚申年"]= {"财克印":e1.get("财克印",0),"财克印(岁运)":e1.get("财克印(岁运)",0),
                          "财生杀":e1.get("财生杀",0),"财生杀(岁运)":e1.get("财生杀(岁运)",0)}
        if case["id"]=="R15H-05":
            e1=graph_edges(c,year="壬辰")
            row["壬辰年"]= {"财克印":e1.get("财克印",0),"财克印(岁运)":e1.get("财克印(岁运)",0),
                          "财生杀":e1.get("财生杀",0),"财生杀(岁运)":e1.get("财生杀(岁运)",0)}
        rows.append(row)
    # direction checks
    checks=[]
    r={x["id"]:x for x in rows}
    checks.append({"命题":"印旺无财→欠福（P044）","验证":
                   f"印计数{r['R15H-01']['计数']['印']}，财显{r['R15H-01']['计数']['财显']}（寅中戊为余气虚藏）",
                   "判定":"相容" if (r["R15H-01"]["计数"]["印"]>0 and r["R15H-01"]["计数"]["财显"]==0) else "冲突"})
    p2=r["R15H-02"]
    checks.append({"命题":"财旺+印并见而富贵（P037）","验证":
                   f"财{p2['计数']['财']}/印{p2['计数']['印']}并见","判定":
                   "相容" if p2["计数"]["财"]>0 and p2["计数"]["印"]>0 else "冲突"})
    p3=r["R15H-03"]
    checks.append({"命题":"原局财克印凶（P045）","验证":
                   f"原局财克印边 {p3['原局财克印']}","判定":
                   "相容" if p3["原局财克印"]>0 else "冲突"})
    p4=r["R15H-04"]
    checks.append({"命题":"原局财弱、庚申年财破印（P046）","验证":
                   f"原局财{p4['计数']['财']}；庚申年财克印岁运边 {p4.get('庚申年',{}).get('财克印(岁运)',0)}",
                   "判定":"相容" if p4.get("庚申年",{}).get("财克印(岁运)",0)>0 else "冲突"})
    p5=r["R15H-05"]
    checks.append({"命题":"原局无财、壬辰年财+生杀坏印（P012）","验证":
                   f"原局财{p5['计数']['财']}；壬辰年财克印岁运边 {p5.get('壬辰年',{}).get('财克印(岁运)',0)}、财生杀岁运边 {p5.get('壬辰年',{}).get('财生杀(岁运)',0)}",
                   "判定":"相容" if (p5.get("壬辰年",{}).get("财克印(岁运)",0)>0 and p5.get("壬辰年",{}).get("财生杀(岁运)",0)>0) else "冲突"})
    return {"端点":rows,"检查":checks,
            "判读":"原局端点与岁运端点分层成立：P045 原局财克印已现（凶）；P046/P012 原局财弱而庚申/壬辰岁运新入财克印（及P012财生杀），与文本逐阶段叙事一致；P044 印旺无财（相容且为弃印就财方向的直接锚）；P037 财旺与正印并见而富贵——对『财旺即破印为祸』是明文反例，支持财印条件化而非单调规则。C1a/C1b 仍未区分：两读都允许 P037 财印并存为贵态（层别不同）。",
            "限制":"方向检查非断语验证；计数类未判力量；P037 印非月令格神的读法未展开；全部已见；岁运并见不构成先后。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15H_AUDIT_SAVED "+str(out))
