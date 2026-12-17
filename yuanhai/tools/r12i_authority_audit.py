# -*- coding: utf-8 -*-
"""R12i: frozen-library scope coverage; no labels or assumed effects as input."""
import json
from pathlib import Path
from yuanhai.engine import paipan, authority_scope
from yuanhai.tools import r12a_joint_audit as old, r12d_quality_audit as quality, r12e_strength_audit as strength
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT=Path(__file__).resolve().parents[1]
def run():
    seen=set(); rows=[]
    for _,path in old.BASE+(("R11x",old.EXTRA),("R12d",quality.PATH),("R12e",strength.PATH)):
        for c in json.loads((ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or (path==quality.PATH and not calendar_consistent(p)):
                continue
            seen.add(tuple(p))
            r=authority_scope.inspect(paipan.build_chart_from_pillars(p))
            month=[w for w in r["财星位置忌项"] if w["范围"]=="月上财"]
            hour=[w for w in r["财星位置忌项"] if w["范围"]=="时上偏财"]
            mp={e["边"][0] for w in month for e in w["分财边"]}
            hp={e["边"][0] for w in hour for e in w["分财边"]}
            rows.append({"id":c["id"],"年时透财官":len(r["年时透财官路线"]),
                         "月藏六格入口":sum(x["类别"]!="非六格" for x in r["宝法月令入口"]),
                         "全藏无财官":r["无财官次看印"]["全藏无财官"],
                         "时杀":len(r["时杀月制"]),"月制时杀边":sum(len(x["月制边"]) for x in r["时杀月制"]),
                         "月时财不同忌项共源":bool(mp&hp),
                         "月用至时绝候选":len(r["返象时支条件"]),
                         "拱填实":r["拱格填实与提纲"]["填实结构"],
                         "月建禄":r["建禄另查财官"]["月建禄"],
                         "戊午月":r["戊午月印刃"]["入口"],
                         "实际取格":r["实际取格"],"实际用神":r["实际用神"]})
    keys=("年时透财官","月藏六格入口","全藏无财官","时杀","月制时杀边","月时财不同忌项共源","月用至时绝候选","拱填实","月建禄","戊午月")
    return {"盘数":len(rows),"结构命中盘":{k:sum(bool(r[k]) for r in rows) for k in keys},
            "年时透财官载体数":sum(r["年时透财官"] for r in rows),
            "月制时杀边数":sum(r["月制时杀边"] for r in rows),
            "实际取格数":sum(r["实际取格"]!="欠定" for r in rows),
            "实际用神数":sum(r["实际用神"]!="欠定" for r in rows),
            "逐盘":rows,"限制":"仅为结构覆盖与条件检索，未以原文结果反向赋予身旺或作用有效。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
