# -*- coding: utf-8 -*-
"""R11g: challenge root definitions, not a production strength rule."""
import json
from pathlib import Path
from yuanhai.engine import paipan, strength_evidence
from yuanhai.tools import r11f_strength_experiment as previous
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT=Path(__file__).resolve().parents[1]
MODELS=("同类全藏","同类本气","同干全藏","同干本气","无冲同类本气","无冲同干全藏")
def inspect(p):
    evidence=strength_evidence.inspect(paipan.build_chart_from_pillars(p))
    roots=evidence["得地"]["根载体"]
    filters=(lambda r:True,lambda r:r["位"]=="本气",lambda r:r["同干"],
             lambda r:r["同干"] and r["位"]=="本气",
             lambda r:r["位"]=="本气" and not r["冲对象"],
             lambda r:r["同干"] and not r["冲对象"])
    return {"根":[{k:r[k] for k in ("柱","支","干","位","同干","冲对象","所属全字会局","依托效力")} for r in roots],
            "预测":{m:"旺" if any(f(r) for r in roots) else "弱" for m,f in zip(MODELS,filters)},
            "实际旺衰":evidence["综合旺衰"]}
def run():
    rows=[]
    for r in previous.run()["命例"]:
        rows.append({"id":r["id"],"分组":r["分组"],"标签":r["标签"],"四柱":r["四柱"],**inspect(r["四柱"])})
    h=next(c for c in json.loads((ROOT/"holdout/r5/manifest.json").read_text(encoding="utf-8"))["cases"] if c["id"]=="H5-01")
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
    marker="【"+"，".join(h["pillars"])+"】"
    assert "身与财俱旺" in raw[raw.index(marker):].split("\n\n")[0]
    rows.append({"id":h["id"],"分组":"A明确全局（旧R5补标签）","标签":"旺","四柱":h["pillars"],**inspect(h["pillars"])})
    data=json.loads((ROOT/"kb/supplemental/root_challenge_r11g.json").read_text(encoding="utf-8"))
    for c in data["cases"]:
        assert calendar_consistent(c["pillars"])
        rows.append({"id":c["id"],"分组":"新增语境挑战","标签":c["label"],"四柱":c["pillars"],**inspect(c["pillars"])})
    assert len({tuple(r["四柱"]) for r in rows})==len(rows)
    main=[r for r in rows if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）")]
    def score(rs):
        return {m:{"吻合":sum(r["预测"][m]==r["标签"] for r in rs),"总数":len(rs),
                   "反例":[r["id"] for r in rs if r["预测"][m]!=r["标签"]]} for m in MODELS}
    variants=[{"四柱":r["pillars"],"历法形式相容":calendar_consistent(r["pillars"])} for r in data["collation"][0]["readings"]]
    return {"主比较":score(main),"分组":{g:score([r for r in main if r["分组"]==g]) for g in sorted({r["分组"] for r in main})},
            "待校眉批":score([r for r in rows if r["id"]=="R10S-03"]),
            "异文":variants,"命例":rows,
            "限制":"六种存在性根判据为研究反事实；冲不等于拔根，同干本气不是原典定理，位次为推导；无根得时旺尚无完整明确命例验证。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
