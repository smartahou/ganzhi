# -*- coding: utf-8 -*-
"""R15d: archive frozen-model verdicts on explicit fixed-A judgment cases.
No labels enter any engine. Outcome-style labels (败/灾/阶段) are not binary
strength labels and are not scored as such."""
import json
from collections import Counter
from yuanhai.engine import experimental_r14 as r14, experimental_r13 as r13, experimental_r15 as r15
from yuanhai.tools import r13b_audit as base, r13f_audit as f
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")
PANEL="kb/supplemental/judgment_endpoint_r15d.json"

def predict(p):
    c,g,pr,w=f.predict(p)
    out={}
    for m in WORLDS:
        match=r14.strength(c,g,w[m])
        x=r14.independent_reserve(c,g,w[m],match)
        gr=r14.grounded_strength(c,g,w[m],match)
        purpose=r13.purpose_experiment(c,g,pr,w[m])
        cap4=r13.capacity_uncertainty(c,g,w[m],purpose["承受"])
        cg=r13.capacity_grounding(c,g,w[m],cap4)
        s1=r15.use_switch(c,g,w[m],purpose,gr)
        rs=r15.switch_refined(c,g,w[m],purpose,gr)
        out[m]={"G4":x["模型"]["G4"],"G8":gr["模型"]["G8"],"G11":gr["模型"]["G11"],
                "C4":cap4["结果"],"C5a":cg["C5a"],"C6":cg["C6"],
                "P3":purpose["目标"]["P3"],"S1":s1["S1"],"S2":rs["S2"],"S2负":rs["S2负"],"S3":rs["S3"]}
    out["K6"]=r15.killer_over_print(c,g)["K6"]
    return out

def run():
    panel=json.loads((base.ROOT/PANEL).read_text(encoding="utf8"))
    rows=[];summary={m:Counter() for m in WORLDS}
    for case in panel["cases"]:
        p=case["pillars"]
        valid=calendar_consistent(p)
        x=predict(p) if valid else None
        rows.append({**case,"形式一致":valid,"模型":x})
        if valid:
            for m in WORLDS:
                label=case["label"]
                g8=x[m]["G8"]
                if label in ("旺","弱"):
                    z="吻合" if g8==label else "冲突" if g8 in ("旺","弱") else "弃权"
                else:
                    z="不评分"
                summary[m][case["id"]+":"+z]+=1
                summary[m]["K6:"+x["K6"]]+=1
    return {"去重":len(panel["cases"]),"端点":rows,"G8评分":summary,
            "限制":"败/灾/阶段标签不是旺弱二值，不并入14标签统计；本批只归档冻结模型输出，供后续R15全局成破与岁运验收；不改任何模型。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15D_AUDIT_SAVED "+str(out))
