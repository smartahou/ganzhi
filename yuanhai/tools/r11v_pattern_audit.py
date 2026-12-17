# -*- coding: utf-8 -*-
"""R11v: compare positive and negative textual pattern labels without fitting."""
import json
from pathlib import Path
from collections import Counter
from yuanhai.engine import paipan, special_priority, textual_patterns
from yuanhai.tools import r11u_source_challenge as prior, r11e_autonomy_audit as a
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT=Path(__file__).resolve().parents[1]
PATH="kb/supplemental/pattern_challenge_r11v.json"
BASE=prior.BASE+(("R11u新增评注",prior.PATH),)

def run():
    old=a.run(BASE)
    seen={tuple(r["四柱"]) for r in old["命例"]}
    new=json.loads((ROOT/PATH).read_text(encoding="utf-8"))["cases"]
    for c in new:
        assert calendar_consistent(c["pillars"]) and tuple(c["pillars"]) not in seen,c["id"]
        seen.add(tuple(c["pillars"]))
    u=json.loads((ROOT/prior.PATH).read_text(encoding="utf-8"))["cases"]
    neg=[{**c,"pattern":p,"label":"明确否格"} for c,p in
         zip([c for c in u if c["id"] in ("R11U-10","R11U-11","R11U-12")],
             ("归禄格","壬骑龙背格","六乙鼠贵格"))]
    rows=[]
    for c in new+neg:
        chart=paipan.build_chart_from_pillars(c["pillars"])
        r=special_priority.inspect(chart)
        current=[x for x in r["逐读法"] if x["格"]==c["pattern"]]
        oldread=[x for x in textual_patterns.inspect(chart)["逐条裁决"] if x["格"]==c["pattern"]]
        rows.append({"id":c["id"],"格":c["pattern"],"标签":c["label"],"月藏类别":r["月藏六格类别"],
                     "月藏同干透":r["月藏同干透出"],"旧入口命中":any(x["入口匹配"] for x in oldread),
                     "新入口命中":any(x["入口"] for x in current),
                     "逐读法":{x["读法"]:x["字面裁决"] for x in current},
                     "逐忌项":{x["读法"]:x["命中"] for x in current}})
    strict=[r for r in rows if r["标签"] in ("取此格","明确否格")]
    def score(pred):
        return {"吻合":sum(pred(r)==(r["标签"]=="取此格") for r in strict),
                "相反":[r["id"] for r in strict if pred(r)!=(r["标签"]=="取此格")]}
    models={"旧入口即取格":score(lambda r:r["旧入口命中"]),
            "新入口即取格":score(lambda r:r["新入口命中"]),
            "月藏有六格一律废特格":score(lambda r:r["新入口命中"] and not r["月藏类别"]),
            "月藏同干透六格一律废特格":score(lambda r:r["新入口命中"] and not r["月藏同干透"]),
            "任一读法排除即废特格":score(lambda r:r["新入口命中"] and "该读法排除" not in r["逐读法"].values())}
    dragon=[r for r in strict if r["格"]=="壬骑龙背格"]
    dragon_score={k:{"吻合":sum((r["逐读法"][k]!="该读法排除")== (r["标签"]=="取此格") for r in dragon),
                     "样本":len(dragon)} for k in ("仅正官全藏试读","官杀全藏试读")}
    expanded=a.run(BASE+(("R11v特格对照",PATH),))
    return {"新增":len(new),"二值对照":len(strict),"模型":models,"龙背探索":dragon_score,"逐例":rows,
            "全局覆盖":expanded["总体"],
            "限制":"既见原文的正反例，非盲测。普通格优先为待证假说，不能把格名选择等同吉凶。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
