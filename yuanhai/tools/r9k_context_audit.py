# -*- coding: utf-8 -*-
"""R9k: keep explicit and contextual labels separate; no refitting."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import paipan
from tools import r9_strength_audit as old, r9_strength_coverage as coverage, r9_external_strength as external

def run():
    m=coverage.read_json("holdout/r9k_context_cases.json")
    seen={tuple(c["pillars"]) for f in ("kb/cases/cases.json","holdout/r5/manifest.json","holdout/r9j_candidates.json")
          for c in coverage.read_json(f)["cases"]}
    strict, contextual=[],[]
    for c in m["cases"]:
        p=tuple(c["pillars"])
        assert p not in seen and external.calendar_consistent(p), c["id"]
        seen.add(p)
        row={"id":c["id"],"四柱":list(p),"标签":c["label"],"范围":c["scope"],
             "原文定位":c["primary_locator"],**old.inspect(paipan.build_chart_from_pillars(list(p)))}
        if c["label"] in ("旺","弱"):
            strict.append(row)
        else:
            contextual.append(row)
    return {"明确标签（既有测试四柱，非新盲测）":strict,"明确标签比较":coverage.score(strict),
            "限定语境反例候选（不计准确率）":contextual,
            "限制":"原文及补字尚未核影印；既有测试输入、注释/歌释语境与严格原局标签分别记录。不得据此调参或宣称实际预测有效。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
