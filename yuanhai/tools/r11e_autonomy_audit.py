# -*- coding: utf-8 -*-
"""R11e: autonomous coverage, no original judgments passed to the engine."""
import json
from pathlib import Path
from yuanhai.engine import tuiyan

ROOT=Path(__file__).resolve().parents[1]
SOURCES=(
 ("主库","kb/cases/cases.json"),
 ("补充语境","holdout/r9k_context_cases.json"),
 ("补充制伏","kb/supplemental/control_evidence_r10s.json"),
 ("补充挑战","kb/supplemental/control_challenge_r10u.json"),
)
EXPANDED=SOURCES+(("旧R5留出","holdout/r5/manifest.json"),
                  ("异本候选","holdout/r9j_candidates.json"))

def run(sources=SOURCES):
    seen=set()
    rows=[]
    for group,path in sources:
        for c in json.loads((ROOT/path).read_text(encoding="utf-8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen:
                continue
            seen.add(tuple(p))
            # No stated judgment, labels, selected use, strength, or effect
            # assumptions enter the production chain. Natal-only comparison.
            s={v["step"]:v["finding"] for v in tuiyan.build_chain(p)["chain"]}
            f=s["旺衰·强弱分层"]
            g=s["取格候选"]
            u=s["用神·去留"]["取用方案比较"]
            rows.append({"id":c["id"],"来源组":group,"四柱":p,
                         "综合旺衰":f["旺衰证据"]["综合旺衰"],
                         "实际成破":g["实际成破"],"实际用神":u["实际用神"],
                         "格候选数":len(g["格候选集"]),
                         "满足路线数":sum(x["满足路线数"] for x in u["六格路线汇总"].values()),
                         "局部财用":u["任财审查"]["综合所检条件"]})
    def stats(rs):
        return {"样本":len(rs),"成功运行":len(rs),
                "有格候选":sum(r["格候选数"]>0 for r in rs),
                "自主旺衰有裁决":sum(r["综合旺衰"]!="欠定" for r in rs),
                "自主成破有裁决":sum(r["实际成破"]!="欠定" for r in rs),
                "自主用神有裁决":sum(r["实际用神"]!="欠定" for r in rs),
                "至少一条完整局部路线通过":sum(r["满足路线数"]>0 for r in rs)}
    return {"总体":stats(rows),"分组":{g:stats([r for r in rows if r["来源组"]==g]) for g,_ in sources},
            "命例":rows,"性质":"既有开发及补充样本的无标签输入覆盖审计，非独立盲测、非正确率。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
