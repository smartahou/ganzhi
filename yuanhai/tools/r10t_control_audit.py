# -*- coding: utf-8 -*-
"""R10t fixed structural comparison. Literary endpoints, not real-world labels."""
import json
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, phase_effects, relations as rel, heju, changsheng

ROOT=Path(__file__).resolve().parents[1]
def load(path):
    return {c["id"]:c for c in json.loads((ROOT/path).read_text(encoding="utf-8"))["cases"]}

# Named pairs are text-derived, not inferred labels for every potential edge.
# C010 is a chart-level no-control label; C018 still attacked is not no-control.
DESIGN=(
    ("R10S-01","有制（释例）",("年","己","stem"),("月","壬","hidden"),None,None),
    ("R10S-06","有制（合克混合）",("月","丙","stem"),("时","辛","stem"),None,None),
    ("R10S-07","有制（释例）",("年","庚","stem"),("时","甲","stem"),None,None),
    ("C-YH-010","无制伏（原文全局）",None,None,None,None),
    ("C-YH-018","杀仍攻身（非无制标签）",("年","庚","stem"),("月","甲","hidden"),None,None),
    ("R10S-02","杀重（非无制标签）",("大运","丁","stem"),("时","辛","stem"),"丁丑","壬戌"),
)
HE={frozenset(p) for p in ("甲己","乙庚","丙辛","丁壬","戊癸")}

def report():
    cases={**load("kb/cases/cases.json"),**load("kb/supplemental/control_evidence_r10s.json")}
    rows=[]
    for cid,label,src,dst,dayun,year in DESIGN:
        p=cases[cid]["pillars"]
        c=paipan.build_chart_from_pillars(p)
        g=phase_effects.phase_graph(c,shishen_profile.build_profile(c),dayun,year)
        nodes={n["id"]:n for n in g["载体"]}
        branches=dict(zip(("年","月","日","时"),[x[1] for x in p]))
        branches.update({name:gz[1] for name,gz in (("大运",dayun),("流年",year)) if gz})
        order={name:i for i,name in enumerate(("年","月","日","时"))}
        def identity(n): return (n["position"],n["stem"],n["where"])
        def elem(n): return rel.ELEM_OF_GAN[n["stem"]]
        def roots(n):
            return [x for x in nodes.values() if x["where"]=="hidden" and elem(x)==elem(n)]
        def clash(n):
            return any(frozenset((branches[n["position"]],b)) in
                       {frozenset(x) for x in heju.LIUCHONG}
                       for k,b in branches.items() if k!=n["position"])
        def view(n):
            rr=roots(n)
            return {"id":n["id"],"柱":n["position"],"干":n["stem"],"位":n["where"],"气位":n["qi"],
                    "月支对该干":rel.relation(rel.ELEM_OF_ZHI[p[1][1]],elem(n)),
                    "月支长生":changsheng.stage(n["stem"],p[1][1])[0],
                    "同五行根数":len(rr),"同干根数":sum(x["stem"]==n["stem"] for x in rr),
                    "本气根数":sum(x["qi"]=="本气" for x in rr),
                    "无冲根数（假设口径）":sum(not clash(x) for x in rr),
                    "自身柱支受冲":clash(n)}
        body=next(n for n in nodes.values() if n["十神"]=="日主")
        pairs=[]
        for e in g["潜在关系"]:
            if e["关系"]!="食伤制杀": continue
            a,b=nodes[e["源"]],nodes[e["目标"]]
            if src and identity(a)!=src: continue
            if dst and identity(b)!=dst: continue
            pairs.append({"制神":view(a),"杀":view(b),
                          "原局柱距":abs(order[a["position"]]-order[b["position"]])
                                      if a["position"] in order and b["position"] in order else None,
                          "五合字对":frozenset((a["stem"],b["stem"])) in HE,
                          "财生此杀候选数":sum(x["关系"]=="财生杀" and x["目标"]==b["id"] for x in g["潜在关系"])})
        assert pairs,cid
        rows.append({"id":cid,"文献标签":label,"四柱":p,"岁运":[dayun,year],
                     "日主":view(body),"制杀候选":pairs})
    # Only explicit positive/no-control case-level labels are scored.
    strict=rows[:4]
    tests={
      "存在任一结构制杀边":lambda x:True,
      "制神透干":lambda x:x["制神"]["位"]=="stem",
      "制神有同五行根":lambda x:x["制神"]["同五行根数"]>0,
      "制神有同干根":lambda x:x["制神"]["同干根数"]>0,
      "制神有本气根":lambda x:x["制神"]["本气根数"]>0,
      "制神有无冲根":lambda x:x["制神"]["无冲根数（假设口径）"]>0,
      "月支生或同制神":lambda x:x["制神"]["月支对该干"] in ("生","同"),
      "原局相邻或同柱":lambda x:x["原局柱距"] is not None and x["原局柱距"]<=1,
      "杀透干":lambda x:x["杀"]["位"]=="stem",
      "此杀无财生候选":lambda x:x["财生此杀候选数"]==0,
    }
    results={}
    for name,f in tests.items():
        predicted=[any(f(x) for x in row["制杀候选"]) for row in strict]
        actual=[True,True,True,False]
        results[name]={"命中":sum(a==b for a,b in zip(predicted,actual)),
                       "正例被排除":[r["id"] for r,v in zip(strict[:3],predicted[:3]) if not v],
                       "无制例被误纳":[strict[3]["id"]] if predicted[3] else [],
                       "不含合克混合例的命中":sum(predicted[i]==actual[i] for i in (0,2,3))}
    return {"设计":"3个文本有制（含1合克混合）+1个无制；2个不同端点的压力对照；候选筛选非效力分类",
            "样本":rows,"单条件筛选":results,
            "限制":"有制判词不能赋予每条边效力；样本已知且正例为电子释例，非独立验证。"}

if __name__=="__main__":
    print(json.dumps(report(),ensure_ascii=False,indent=2))
