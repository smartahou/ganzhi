# -*- coding: utf-8 -*-
"""R9x: structural root/lu/stage cross-check, not a new strength model."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import canggan, changsheng, relations, paipan
from tools import r9_strength_coverage


def inspect(stem,branch):
    members=canggan.members_of(branch)
    elem=relations.ELEM_OF_GAN[stem]
    stage=changsheng.stage(stem,branch)[0]
    return {"干":stem,"支":branch,"长生位次":stage,
            "临官禄位代理":stage=="临官",
            "同干藏":stem in members,
            "同五行藏":any(relations.ELEM_OF_GAN[x]==elem for x in members),
            "同五行本气":relations.ELEM_OF_GAN[canggan.HIDDEN[branch]["ben_qi"]]==elem}


def run():
    pairs=[inspect(s,b) for s in changsheng.GAN for b in changsheng.ZHI]
    cases=[]
    for r in r9_strength_coverage.run()["命例"]:
        p=r["四柱"]
        s=p[2][0]
        slots=[{"柱":pos,**inspect(s,gz[1])} for pos,gz in zip(("年","月","日","时"),p)]
        cases.append({"id":r["id"],"四柱":p,"旧标签":r["标签"],"范围":r.get("范围限定"),
                      "逐支":slots,"有同干藏":any(x["同干藏"] for x in slots),
                      "有同五行藏":any(x["同五行藏"] for x in slots),
                      "有本气同类":any(x["同五行本气"] for x in slots),
                      "有临官":any(x["临官禄位代理"] for x in slots)})
    return {"十干十二支":pairs,"命例":cases,
            "限制":"禄位暂以临官表代理；A本仅部分直接锚定。藏干成员为原文口径，本气位次为推导。四者皆结构事实，不作根气实际效力。旧标签含语境例，不更新评分。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
