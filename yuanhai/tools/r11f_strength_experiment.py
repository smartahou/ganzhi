# -*- coding: utf-8 -*-
"""R11f: frozen baseline comparisons and selective agreement, research only."""
import json
from pathlib import Path
from yuanhai.engine import paipan
from yuanhai.tools import r9_strength_audit as old, r9_strength_coverage as cov

ROOT=Path(__file__).resolve().parents[1]
BASE=tuple(cov.MODELS)
EXTRA=("月令与本气根一致","计数月令本气根一致","全藏与本气根一致")
MODELS=BASE+EXTRA
def agree(*values):
    return values[0] if values and values[0] in ("旺","弱") and len(set(values))==1 else "弃权"

def predict(p):
    # Independent of source labels; no case-specific branching, no new weights.
    x=old.inspect(paipan.build_chart_from_pillars(p))
    return {**{m:x[m] for m in BASE},
            EXTRA[0]:agree(x["月支基线"],x["本气根基线"]),
            EXTRA[1]:agree(x["计数基线"],x["月支基线"],x["本气根基线"]),
            EXTRA[2]:agree(x["全藏根基线"],x["本气根基线"])}

def score(rows):
    return {m:{"总数":len(rows),"作答":sum(r["预测"][m] in ("旺","弱") for r in rows),
               "吻合":sum(r["预测"][m]==r["标签"] for r in rows),
               "相反":sum(r["预测"][m] in ("旺","弱") and r["预测"][m]!=r["标签"] for r in rows),
               "弃权或中间态":sum(r["预测"][m] not in ("旺","弱") for r in rows),
               "反例":[r["id"] for r in rows if r["预测"][m] in ("旺","弱") and r["预测"][m]!=r["标签"]]}
            for m in MODELS}

def run():
    rows=[]
    seen=set()
    def add(c,group,label,scope):
        p=tuple(c.get("四柱",c.get("pillars",[])))
        if p in seen:
            return
        seen.add(p)
        rows.append({"id":c["id"],"四柱":list(p),"分组":group,"标签":label,
                     "范围":scope,"预测":predict(list(p))})
    for c in cov.run()["命例"]:
        add(c,"A语境限定" if c["范围限定"] else "A明确全局",c["标签"],c["范围限定"] or c["原文锚点"])
    for c in cov.read_json("holdout/r9j_candidates.json")["cases"]:
        add(c,"异本明确（暂校读）",c["label"],c["anchor"])
    for c in cov.read_json("holdout/r9k_context_cases.json")["cases"]:
        add(c,"异本明确（暂校读）" if c["label"] in ("旺","弱") else "语境附录",
            c["label"],c["scope"])
    supplemental=cov.read_json("kb/supplemental/control_evidence_r10s.json")["cases"]
    for c in supplemental:
        if c["id"]=="R10S-03":
            add(c,"补充评注（待校）","弱",c["anchor"])
        elif c["id"]=="R10S-06":
            # Manifest label mentions 旺, but recorded quote only says 制伏.
            # Keep exploratory, not part of binary score.
            add(c,"语境附录","旺（待原句复核）",c["label"])
    groups={g:score([r for r in rows if r["分组"]==g]) for g in
            ("A明确全局","A语境限定","异本明确（暂校读）","补充评注（待校）")}
    main=[r for r in rows if r["分组"] in ("A明确全局","异本明确（暂校读）")]
    return {"分组":groups,"明确标签合计（含暂校读）":score(main),"命例":rows,
            "限制":"既有已见样本；一致性弃权规则为新研究假说，不是原典充分条件。异本与主本分列，语境附录不计分；不接入生产裁决。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
