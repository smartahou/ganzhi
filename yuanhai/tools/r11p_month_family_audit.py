# -*- coding: utf-8 -*-
"""R11p: audit monthly family, textual role and actual use separately."""
import json
from pathlib import Path
from yuanhai.engine import paipan, month_family, tuiyan
from yuanhai.tools import r11e_autonomy_audit as a

# Frozen before comparison: only explicit fixed-A words, not chapter titles.
# Role naming is NOT a label for actual final use.
TEXT=(
 ("C-YH-005",401,"巳酉丑合局为印綬","会局称印（原文局字与四柱不齐）","印",None),
 ("C-YH-006",452,"用庚金为财","财干命名","财","庚"),
 ("C-YH-007",456,"用辛为财","财干命名","财","辛"),
 ("C-YH-014",791,"正官制伏去了","日刃制伏专题，不是月令取格","官",None),
 ("H5-04",667,"用卯为印","明言卯为印（年月均卯）","印",None),
)

def run():
    raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
    labels={}
    for id,line,quote,kind,fam,stem in TEXT:
        assert quote in raw[line-1],id
        labels[id]={"行":line,"引文":quote,"范围":kind,"类别":fam,"命名干":stem}
    a0=a.run(a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    rows=[]
    for r in a0["命例"]:
        c=paipan.build_chart_from_pillars(r["四柱"])
        s=next(x["finding"] for x in tuiyan.build_chain(r["四柱"])["chain"] if x["step"]=="取格候选")
        closed=s["宝法后查"]["月藏类别裁决"]["唯一类别"]
        if closed is None:
            continue
        cross=s["月令类别跨读法"]
        l=labels.get(r["id"])
        monthly={h["stem"] for h in c["pillars"][1]["hidden"]}
        rows.append({"id":r["id"],"四柱":r["四柱"],"月藏唯一":closed,
                     "已列并集":cross["已列类别并集"],"跨已列唯一":cross["跨已列读法唯一类别"],
                     "文本":l,"命名干在月藏":None if not l or not l["命名干"] else l["命名干"] in monthly,
                     "原文类别吻合":None if not l else l["类别"]==closed,
                     "时杀条件":s["月官纯杂字面条件"]["时杀条件"]})
    return {"11盘":rows,"跨已列唯一":sum(bool(r["跨已列唯一"]) for r in rows),
            "显式卯印文本":sum(bool(r["文本"] and r["文本"]["范围"].startswith("明言卯") and r["原文类别吻合"]) for r in rows),
            "固定A命名财干":sum(bool(r["文本"] and r["文本"]["命名干"]) for r in rows),
            "生产全局覆盖":a0["总体"],
            "限制":"文本角色标签不是实际唯一格或用神标签；日刃专题不作月令取格反例，命名干不等于最终所用；其余未建立严格月令标签。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
