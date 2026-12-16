# -*- coding: utf-8 -*-
"""Reconstruct selected source mechanisms, without treating case claims as observations."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import paipan, shishen_profile, effect_paths, effect_constraints
from engine.effect_counterfactual import key


def run():
    cases = {c["id"]: c for c in json.loads((ROOT / "kb/cases/cases.json").read_text(encoding="utf-8"))["cases"]}
    raw = (ROOT.parent / "research/原典库/渊海子平.txt").read_text(encoding="utf-8")
    rows = []

    def prepare(cid, anchors):
        c = cases[cid]
        assert all(c["pillars"])
        full = "【" + "，".join(c["pillars"]) + "】"
        i = raw.index(full)
        passage = raw[i:].split("\n\n")[0]
        assert all(q in passage for q in anchors), (cid, anchors)
        chart = paipan.build_chart_from_pillars(c["pillars"])
        g = effect_paths.analyze_paths(shishen_profile.build_profile(chart)["positions"],
                                       day_stem=chart["day_master"]["stem"])
        return c, g

    def select(g, relation, source, target):
        nodes = {n["id"]: n for n in g["载体"]}
        result = [key(e) for e in g["潜在关系"] if e["关系"] == relation
                  and source(nodes[e["源"]]) and target(nodes[e["目标"]])]
        assert result, relation
        return result

    def match(pos, stem, where):
        return lambda n: n["position"] == pos and n["stem"] == stem and n["where"] == where

    def clause(keys, val, quote, interpretation):
        return {"任一": [(k, val) for k in keys], "依据": quote, "解释": interpretation}

    def add(c, g, name, vs, cs):
        rows.append({"id": c["id"], "篇目": c["source_passage"], "口径": name,
                     "载体": g["载体"], "约束": cs,
                     **effect_constraints.solve(g, vs, cs)})

    c, g = prepare("C-YH-009", ["喜得丙子合辛丑之杀"])
    he = select(g, "合杀", match("时","丙","stem"), match("年","辛","stem"))
    attack = select(g, "杀攻身", match("年","辛","stem"), lambda n: n["十神"] == "日主")
    add(c,g,"合杀成立不等于攻身完全消失",he+attack,
        [clause(he,True,"喜得丙子合辛丑之杀","指定时丙合年辛；不由贵断推攻身失效")])

    c, g = prepare("C-YH-010", ["火剋庚金","又无制伏"])
    killers = lambda n: n["where"] == "stem" and n["position"] in ("月","时") and n["stem"] == "丙"
    attacks = select(g,"杀攻身",killers,lambda n:n["十神"]=="日主")
    controls = select(g,"食伤制杀",lambda n:True,killers)
    cs = [clause(attacks,True,"火剋庚金","两明丙至少一条攻身有效；不强行分别断")]
    add(c,g,"保守：无制伏可指制力不足",attacks+controls,cs)
    add(c,g,"强读：无制伏指所检食伤制杀边均失效",attacks+controls,cs+[
        clause([e],False,"又无制伏","额外强读；不等于原文唯一含义") for e in controls])

    c, g = prepare("C-YH-013", ["壬水伤其丙火","又申中有庚七杀"])
    harm = select(g,"偏印夺食",match("时","壬","stem"),match("月","丙","stem"))
    downstream = select(g,"食伤制杀",match("月","丙","stem"),match("时","庚","hidden"))
    add(c,g,"受伤不等于下游完全失效",harm+downstream,[
        clause(harm,True,"壬水伤其丙火","取明透时壬与月丙；不推断丙完全失效")])

    c, g = prepare("C-YH-018", ["其二子之水为财","剋丁火生气，反生月中七杀","七杀来剋身"])
    water = lambda n:n["position"] in ("年","日") and n["stem"]=="癸" and n["where"]=="hidden"
    killer = match("月","甲","hidden")
    harms = select(g,"财克印",water,match("时","丁","stem"))
    feeds = select(g,"财生杀",water,killer)
    attacks = select(g,"杀攻身",killer,lambda n:n["十神"]=="日主")
    add(c,g,"二子水的集体叙述按至少一条边解释",harms+feeds+attacks,[
        clause(harms,True,"剋丁火生气","二子之水至少一条克丁边有效"),
        clause(feeds,True,"反生月中七杀","二子之水至少一条生甲边有效；不必同一子"),
        clause(attacks,True,"七杀来剋身","月藏甲对戊的攻身边")])
    return {"性质":"已知原典开发例的条件重构，非盲测；二值仅表达局部假设",
            "结果":rows,"未纳入":[{"id":"C-YH-015","原因":"时柱缺失；不补造四柱"},
                                     {"id":"C-YH-020","原因":"与009同盘异文，不重复"}]}


if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
