# -*- coding: utf-8 -*-
"""R9r: falsification of proposed structural necessary conditions for efficacy.

A rule rejecting all edges in an explicitly attested existential group
contradicts that reading of the text. Surviving a group is not proof of
permission, effect, or predictive accuracy.
"""
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import paipan, shishen_profile, effect_paths
from engine.effect_counterfactual import key

PILLAR={"年":0,"月":1,"日":2,"时":3}
# Freeze these before collecting any further cases. The policies are hypotheses,
# not attributions to specific historical authors or competing schools.
POLICIES={
    "仅双方透干":lambda a,b: a["where"]==b["where"]=="stem",
    "至少一方透干":lambda a,b: a["where"]=="stem" or b["where"]=="stem",
    "仅同柱或相邻":lambda a,b: abs(PILLAR[a["position"]]-PILLAR[b["position"]])<=1,
    "仅相距不超过二柱":lambda a,b: abs(PILLAR[a["position"]]-PILLAR[b["position"]])<=2,
    "仅来源透干":lambda a,b: a["where"]=="stem",
    "仅目标透干":lambda a,b: b["where"]=="stem",
    "全部结构边保留":lambda a,b: True,
}


def match(pos=None,stem=None,where=None):
    return lambda n: (pos is None or n["position"] in pos) and (stem is None or n["stem"] in stem) and (where is None or n["where"]==where)


def build_groups():
    cases={c["id"]:c for c in json.loads((ROOT/"kb/cases/cases.json").read_text(encoding="utf-8"))["cases"]}
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
    groups=[]
    def add(cid,quote,relations,source,target,note):
        c=cases[cid]
        marker="【"+"，".join(c["pillars"])+"】"
        para=raw[raw.index(marker):].split("\n\n")[0]
        assert quote in para,(cid,quote)
        chart=paipan.build_chart_from_pillars(c["pillars"])
        g=effect_paths.analyze_paths(shishen_profile.build_profile(chart)["positions"],day_stem=chart["day_master"]["stem"])
        nodes={n["id"]:n for n in g["载体"]}
        es=[{"边":list(key(e)),"源":nodes[e["源"]],"目标":nodes[e["目标"]]}
            for e in g["潜在关系"] if e["关系"] in relations and source(nodes[e["源"]]) and target(nodes[e["目标"]])]
        assert es,(cid,quote)
        groups.append({"命例":cid,"四柱":c["pillars"],"原文":quote,"解释":note,"至少一边有效":es})
    add("C-YH-002","不合时上己巳破印",("财克印",),match("时","己","stem"),match(stem="癸"),
        "时干己克癸印；年干癸与日藏癸均为候选，不强指唯一目标。")
    add("C-YH-009","喜得丙子合辛丑之杀",("合杀",),match("时","丙","stem"),match("年","辛","stem"),
        "时丙与年辛合杀，原文明确，不推导杀攻身完全消失。")
    add("C-YH-010","火剋庚金",("杀攻身",),match("月时","丙"),lambda n:n["十神"]=="日主",
        "月时丙至少一条攻身边；不强定两者俱有效。")
    add("C-YH-013","壬水伤其丙火",("偏印夺食",),match("时","壬","stem"),match("月","丙","stem"),
        "时透壬伤月透丙；不从受伤推出所有下游失效。")
    add("C-YH-018","剋丁火生气",("财克印",),match("年日","癸","hidden"),match("时","丁","stem"),
        "二子水至少一边克时丁。")
    add("C-YH-018","反生月中七杀",("财生杀",),match("年日","癸","hidden"),match("月","甲","hidden"),
        "二子藏癸至少一边生月寅藏甲；两端皆藏。")
    add("C-YH-018","七杀来剋身",("杀攻身",),match("月","甲","hidden"),lambda n:n["十神"]=="日主",
        "月寅藏甲攻戊日主。")
    add("C-YH-024","并透出丙丁火，生其月中之戊土",("食神生财","伤官生财"),match("月时","丙丁","stem"),match("月","戊","hidden"),
        "丙丁生月巳藏戊的集体叙述，保守取至少一边。")
    return groups


def run():
    groups=build_groups()
    rows=[]
    for name,policy in POLICIES.items():
        falsified=[]
        for g in groups:
            if not any(policy(e["源"],e["目标"]) for e in g["至少一边有效"]):
                falsified.append({"命例":g["命例"],"原文":g["原文"],"候选边数":len(g["至少一边有效"])})
        rows.append({"假设":name,"相容组数":len(groups)-len(falsified),
                     "矛盾组数":len(falsified),"矛盾证据":falsified,
                     "结论":"被原文读法反驳" if falsified else "未被此正例集反驳（非证明）"})
    return {"性质":"已知开发例的必要条件反证；存在量词，不是每边标签或盲测",
            "命例数":len({g["命例"] for g in groups}),"组数":len(groups),
            "假设对照":rows,"原文约束组":groups,
            "限制":"只有正向作用原文组；无法检验假阳性或证明充分条件。全保留通过仅是未排除，不等于全有效。C002及C010目标/来源范围有保守解释；不外推岁运、格局或现实。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
