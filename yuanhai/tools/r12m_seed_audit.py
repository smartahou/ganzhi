# -*- coding: utf-8 -*-
"""R12m: score frozen hypotheses without labels in candidate generation."""
from yuanhai.engine import paipan, efficacy_hypotheses as hyp, effect_implications as imp, text_effect_evidence as sat
from yuanhai.tools import r12b_text_effect_audit as old

def evaluate_group(chart,g,claims,negative=()):
    predictions=hyp.inspect(chart,g)
    positives=[c for c in claims if c["量词"]=="至少一边有效"]
    rows={}
    rules=imp.inspect(g)
    observed,_=sat.compile_claims(g,claims)
    negative_cs,_=sat.compile_claims(g,negative)
    for name,edges in predictions.items():
        selected=set(edges)
        hits=[c["ID"] for c in positives if selected&set(map(tuple,c["边"]))]
        misses=[c["ID"] for c in positives if c["ID"] not in hits]
        negative_hits=[c["ID"] for c in negative if selected&set(map(tuple,c["边"]))]
        seeds=hyp.assumptions(g,edges)
        clauses,_=sat.compile_claims(g,seeds)
        clauses.extend(frozenset(((tuple(r["前件"]),False),(tuple(r["后件"]),False))) for r in rules)
        consistent=sat.satisfiable(clauses)
        # A positive-only seed not hitting a known positive is abstention.
        # A seed that hits a negative projection directly contradicts it.
        derived_negative=[c["ID"] for c in negative if consistent and all(not sat.satisfiable(clauses,{tuple(e):True}) for e in c["边"])]
        rows[name]={"种子数":len(edges),"正例命中":hits,"正例未命中":misses,
                    "负例冲突":negative_hits,"联合强读互斥":not consistent,
                    "强读推得负例":derived_negative,
                    "与正例不相容":not sat.satisfiable(clauses+observed),
                    "与含强读负例不相容":not sat.satisfiable(clauses+observed+negative_cs)}
    return rows

def run():
    groups=old.build_groups()
    rows=[]
    for (cid,dy,yr),r in groups.items():
        chart=paipan.build_chart_from_pillars(r["四柱"])
        rows.append({"命例":cid,"岁运":[dy,yr],
                     "模型":evaluate_group(chart,r["图"],r["主张"],r["强读"])})
    # Two further exact positive projections frozen in R12d.
    for ident,p,relation,s,t in (
        ("R12D-03","庚子 戊寅 壬子 壬寅","印生身",("年","庚","stem"),("日","壬","stem")),
        ("R12D-04","己酉 丙子 丙寅 辛卯","官生印",("月","癸","hidden"),("时","乙","hidden"))):
        chart=paipan.build_chart_from_pillars(p.split());g=old.graph(p.split())
        def loc(n):return (n["position"],n["stem"],n["where"])
        es=old.select(g,relation,lambda a,b:loc(a)==s and loc(b)==t)
        claims=[old.claim(ident,"R12d 冻结原文",es)]
        rows.append({"命例":ident,"岁运":[None,None],"模型":evaluate_group(chart,g,claims)})
    scores={}
    for m in hyp.MODELS:
        rs=[r["模型"][m] for r in rows]
        scores[m]={"种子总数":sum(r["种子数"] for r in rs),
                   "正例命中":sum(len(r["正例命中"]) for r in rs),
                   "正例未命中":sum(len(r["正例未命中"]) for r in rs),
                   "负例冲突":sum(len(r["负例冲突"]) for r in rs),
                   "强读互斥盘":sum(r["联合强读互斥"] for r in rs),
                   "强读推得负例":sum(len(r["强读推得负例"]) for r in rs),
                   "与正例不相容盘":sum(r["与正例不相容"] for r in rs),
                   "与含强读负例不相容盘":sum(r["与含强读负例不相容"] for r in rs),
                   "未命中ID":[i for r in rs for i in r["正例未命中"]]}
    return {"阶段盘":len(rows),"模型":scores,"逐盘":rows,
            "限制":"开发文本正例召回与单个强读负例敏感性；未标注种子不算正确，不能计算精确率。规则先冻结再执行，不是独立盲测。"}

if __name__=="__main__":
    import json
    print(json.dumps(run(),ensure_ascii=False,indent=2))
