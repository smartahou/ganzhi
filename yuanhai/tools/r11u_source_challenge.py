# -*- coding: utf-8 -*-
"""R11u: frozen annotated source challenges; unchanged production engine."""
import json
from pathlib import Path
from collections import Counter
from yuanhai.tools import r11e_autonomy_audit as a
from yuanhai.tools.r9_external_strength import calendar_consistent
from yuanhai.engine import paipan, shishen_profile, phase_effects, relations, textual_patterns, tuiyan

ROOT=Path(__file__).resolve().parents[1]
PATH="kb/supplemental/effect_challenge_r11u.json"
BASE=a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),)

# Positive text claims are scoped to sets, not arbitrary individual edges.
# Each selector is applied only for retrospective matching, never input to prediction.
def scope(id,s,t):
    if id=="R11U-01":
        return s["stem"] in "戊己" and t["stem"]=="辛" and t["position"] in ("年","月") and t["where"]=="hidden"
    if id=="R11U-02":
        return s["stem"] in "庚辛" and t["position"]=="日" and t["stem"]=="癸"
    if id=="R11U-03":
        return s["position"]=="年" and s["stem"]=="丙" and t["position"] in ("月","日") and t["stem"]=="戊"
    if id=="R11U-04":
        return s["position"] in ("年","日","时") and s["where"]=="hidden" and s["stem"] in "壬癸" and t["十神"]=="日主"
    if id=="R11U-14":
        return s["position"]=="流年" and s["where"]=="stem" and s["stem"]=="壬" and t["position"] in ("年","月","日","时")
    raise ValueError("unknown positive scope")

def run():
    cases=json.loads((ROOT/PATH).read_text(encoding="utf-8"))["cases"]
    baseline=a.run(BASE)
    seen={tuple(r["四柱"]) for r in baseline["命例"]}
    rows=[]; labels=Counter()
    filters=("结构存在","源透干","源目标均透干","同柱或相邻","源另有同类藏根","月支生同源","源无结构分财")
    scores={k:0 for k in filters}
    pos={"年":0,"月":1,"日":2,"时":3}
    for c in cases:
        p=c["pillars"];id=c["id"]
        assert tuple(p) not in seen and calendar_consistent(p),id
        seen.add(tuple(p))
        labels[c["label"]]+=1
        chart=paipan.build_chart_from_pillars(p)
        dy=c["context"].get("dayun");yr=c["context"].get("liunian")
        g=phase_effects.phase_graph(chart,shishen_profile.build_profile(chart),dy,yr)
        ns={n["id"]:n for n in g["载体"]}
        row={"id":id,"标签":c["label"],"原文":c["anchor"]}
        if c["label"]=="集合正例":
            pairs=[(ns[e["源"]],ns[e["目标"]]) for e in g["潜在关系"] if e["关系"]==c["relation"] and scope(id,ns[e["源"]],ns[e["目标"]])]
            assert pairs,id
            rules=(lambda s,t:True,lambda s,t:s["where"]=="stem",
                   lambda s,t:s["where"]==t["where"]=="stem",
                   lambda s,t:s["position"] in pos and t["position"] in pos and abs(pos[s["position"]]-pos[t["position"]])<=1,
                   lambda s,t:any(n["id"]!=s["id"] and n["where"]=="hidden" and relations.ELEM_OF_GAN[n["stem"]]==relations.ELEM_OF_GAN[s["stem"]] for n in ns.values()),
                   lambda s,t:relations.relation(chart["pillars"][1]["branch_element"],relations.ELEM_OF_GAN[s["stem"]]) in ("同","生"),
                   lambda s,t:not any(e["关系"]=="比劫分财" and e["目标"]==s["id"] for e in g["潜在关系"]))
            pred={k:any(f(s,t) for s,t in pairs) for k,f in zip(filters,rules)}
            for k,v in pred.items():scores[k]+=v
            row.update({"集合候选边":len(pairs),"筛选吻合":pred,"实际逐边效力":"欠定"})
        if id in ("R11U-10","R11U-11","R11U-12"):
            name={"R11U-10":"归禄格","R11U-11":"壬骑龙背格","R11U-12":"六乙鼠贵格"}[id]
            row["原有入口读法"]=[r["字面裁决"] for r in textual_patterns.inspect(chart)["逐条裁决"] if r["格"]==name]
        if id=="R11U-13":
            # Explicit element-level claim vs project ten-god taxonomy.
            pairs=[(s,t) for s in ns.values() for t in ns.values() if s["stem"]=="癸" and s["where"]=="stem" and t["stem"]=="丙" and t["position"]=="时" and t["where"]=="hidden"]
            row["原文癸丙克向数"]=sum(relations.relation(relations.ELEM_OF_GAN[s["stem"]],relations.ELEM_OF_GAN[t["stem"]])=="克" for s,t in pairs)
            row["原文源十神"]=sorted({s["十神"] for s,t in pairs})
            row["已建同对象伤官伤官星边数"]=sum(any(e["关系"]=="伤官伤官星" and e["源"]==s["id"] and e["目标"]==t["id"] for e in g["潜在关系"]) for s,t in pairs)
        rows.append(row)
    expanded=a.run(BASE+(("R11u新增评注","kb/supplemental/effect_challenge_r11u.json"),))
    return {"新增数":len(rows),"标签分布":dict(labels),"集合正例筛选":scores,
            "逐例":rows,"旧生产覆盖":baseline["总体"],"扩充生产覆盖":expanded["总体"],
            "限制":"原典文本挑战，不是独立历史实证；集合正例的至少一边为保守投影，筛选仅算召回，不算准确率。未修改生产裁决。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
