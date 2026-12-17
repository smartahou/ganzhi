# -*- coding: utf-8 -*-
"""R12b: frozen source-claim reconstruction and route coverage.

Labels are used here as text evidence, never in ordinary four-pillar input.
Strict versus stronger interpretations are deliberately kept separate.
"""
import json
from pathlib import Path
from collections import Counter
from yuanhai.engine import paipan, shishen_profile, phase_effects, text_effect_evidence as ev
from yuanhai.engine import use_candidates, alternative_use, joint_use
from yuanhai.tools import r11l_effect_label_audit as old, r11u_source_challenge as extra

ROOT=Path(__file__).resolve().parents[1]

def graph(p,dy=None,yr=None):
    c=paipan.build_chart_from_pillars(p)
    return phase_effects.phase_graph(c,shishen_profile.build_profile(c),dy,yr)

def select(g,relation,predicate):
    ns={n["id"]:n for n in g["载体"]}
    return [[e["源"],e["目标"],e["关系"]] for e in g["潜在关系"]
            if e["关系"]==relation and predicate(ns[e["源"]],ns[e["目标"]])]

def claim(ident,source,edges,mode="至少一边有效"):
    if not edges:
        raise ValueError("empty source projection "+ident)
    return {"ID":ident,"依据":source,"边":edges,"量词":mode}

def build_groups():
    db={c["id"]:c["pillars"] for c in json.loads((ROOT/"kb/cases/cases.json").read_text(encoding="utf8"))["cases"]}
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    groups={}
    def group(cid,p,dy,yr):
        k=(cid,dy,yr)
        if k not in groups:
            groups[k]={"图":graph(p,dy,yr),"四柱":p,"主张":[],"强读":[]}
        return groups[k]
    for ident,cid,line,anchor,dy,yr,relation,src,dst,label,scope in old.DESIGN:
        if label!="有作用" and ident!="E06":
            continue
        assert anchor in raw[line-1],ident
        r=group(cid,db[cid],dy,yr)
        def match(x,selectors):
            return any(x["position"]==pos and (stem=="*" or x["stem"]==stem) and x["where"]==where
                       for pos,stem,where in selectors)
        edges=select(r["图"],relation,lambda s,t:match(s,src) and match(t,dst))
        source="固定A L%d %s"%(line,anchor)
        if ident=="E06":
            r["强读"].append(claim(ident,source,edges,"全部边失效"))
        elif ident=="E04":
            # One compound text claim, not two independent witnesses.
            prev=next(x for x in r["主张"] if x["ID"]=="E03")
            prev["ID"]="E03+E04"
            prev["边"]+=edges
        else:
            r["主张"].append(claim(ident,source,edges))
    for c in json.loads((ROOT/extra.PATH).read_text(encoding="utf8"))["cases"]:
        ident=c["id"]
        if c["label"]!="集合正例" and ident!="R11U-13":
            continue
        dy,yr=c["context"].get("dayun"),c["context"].get("liunian")
        r=group(ident,c["pillars"],dy,yr)
        if ident=="R11U-13":
            edges=select(r["图"],"食神克官候选",lambda s,t:s["stem"]=="癸" and s["where"]=="stem"
                         and t["stem"]=="丙" and t["position"]=="时" and t["where"]=="hidden")
        else:
            edges=select(r["图"],c["relation"],lambda s,t:extra.scope(ident,s,t))
        r["主张"].append(claim(ident,c["source"]+" "+c["locator"]+" "+c["anchor"],edges))
    return groups

def run():
    rows=[]
    for (cid,dy,yr),r in build_groups().items():
        g=r["图"]; claims=r["主张"]
        rs=joint_use.routes(use_candidates.compare(g),alternative_use.inspect(g))
        result=ev.analyze(g,claims)
        scores=Counter(ev.classify_route(g,claims,x["clauses"]) for x in rs)
        families={family:ev.classify_alternatives(g,claims,[x["clauses"] for x in rs if x["族"]==family])
                  for family in sorted({x["族"] for x in rs})}
        sensitivity=None
        if r["强读"]:
            sc=claims+r["强读"]
            sensitivity={"效力":ev.analyze(g,sc),"路线":dict(Counter(ev.classify_route(g,sc,x["clauses"]) for x in rs))}
        rows.append({"命例":cid,"岁运":[dy,yr],"主张数":len(claims),"主张":claims,
                     "效力":result,"路线数":len(rs),"路线分类":dict(scores),"分族至少一路":families,"强读敏感性":sensitivity})
    totals=Counter()
    family_totals=Counter()
    for r in rows:
        totals.update(r["路线分类"])
        family_totals.update(r["分族至少一路"].values())
    return {"阶段盘":len(rows),"原文主张":sum(r["主张数"] for r in rows),
            "必然边":sum(len(r["效力"]["必然边"]) for r in rows),
            "仍不确定边":sum(len(r["效力"]["仍不确定边"]) for r in rows),
            "路线":sum(r["路线数"] for r in rows),"路线分类":dict(totals),"分族至少一路统计":dict(family_totals),
            "分族支持明细":[{"命例":r["命例"],"岁运":r["岁运"],"族":k,"结论":v} for r in rows for k,v in r["分族至少一路"].items() if "由文本条件支持" in v],
            "逐盘":rows,"限制":"原文条件输入后的复现覆盖，不是无标签自主预测。强读不计主统计，整体制伏与未明确逐边的语句不转成边事实。"}

def incomplete_blade():
    """A L752: missing hour, exact named natal 庚 and 卯藏乙; no fabricated hour."""
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    assert "则杀不能伤身" in raw[751]
    stems="甲乙丙丁戊己庚辛壬癸"
    branches="子丑寅卯辰巳午未申酉戌亥"
    rows=[]
    for i,b in enumerate(branches):
        h=stems[i%10]+b # 甲日五鼠，甲子起
        g=graph(["庚申","己卯","甲寅",h])
        comb=select(g,"合杀",lambda s,t:s["position"]=="月" and s["stem"]=="乙" and s["where"]=="hidden"
                    and t["position"]=="年" and t["stem"]=="庚" and t["where"]=="stem")
        attack=select(g,"杀攻身",lambda s,t:s["position"]=="年" and s["stem"]=="庚" and s["where"]=="stem"
                      and t["十神"]=="日主")
        claims=[claim("L752-合","固定A L752 卯中乙木配合",comb),
                claim("L752-攻","固定A L752 则杀不能伤身（限定年庚读法）",attack,"全部边失效")]
        result=ev.analyze(g,claims)
        rows.append({"假设时柱":h,"效力":result})
    return {"假设时柱数":len(rows),"两条限定边均可复现":sum(len(r["效力"]["必然边"])==2 for r in rows),
            "逐时":rows,"限制":"不是十二个独立命例；只验证未知时柱不改变指定两边的结构与文本投影。"}

if __name__=="__main__":
    print(json.dumps({"主审计":run(),"缺时敏感性":incomplete_blade()},ensure_ascii=False,indent=2))
