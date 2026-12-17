# -*- coding: utf-8 -*-
"""R11t: distinguish named officer, structural generation and verified efficacy."""
import json
from collections import Counter
from pathlib import Path
from yuanhai.tools import r11e_autonomy_audit as a, r11r_alternative_audit as prior
from yuanhai.engine import use_candidates, alternative_use, route_dependencies as dep, paipan, relations as rel

def features(chart,g,e):
    ns={n["id"]:n for n in g["载体"]}
    s,t=ns[e[0]],ns[e[1]]
    pos={"年":0,"月":1,"日":2,"时":3}
    month=chart["pillars"][1]["branch_element"]
    roots=lambda n:[x for x in ns.values() if x["where"]=="hidden" and rel.ELEM_OF_GAN[x["stem"]]==rel.ELEM_OF_GAN[n["stem"]]]
    support=lambda n:rel.relation(month,rel.ELEM_OF_GAN[n["stem"]]) in ("同","生")
    return {"源透":s["where"]=="stem","目标透":t["where"]=="stem",
            "同柱或相邻":abs(pos[s["position"]]-pos[t["position"]])<=1,
            "源同类藏根":bool(roots(s)),"目标同类藏根":bool(roots(t)),
            "源另有同类藏根":any(x["id"]!=s["id"] for x in roots(s)),
            "目标另有同类藏根":any(x["id"]!=t["id"] for x in roots(t)),
            "源另有同干藏根":any(x["id"]!=s["id"] and x["stem"]==s["stem"] for x in roots(s)),
            "目标另有同干藏根":any(x["id"]!=t["id"] and x["stem"]==t["stem"] for x in roots(t)),
            "源月支生同":support(s),"目标月支生同":support(t),
            "目标月藏":t["position"]=="月" and t["where"]=="hidden",
            "源无结构分财":not any(x["关系"]=="比劫分财" and x["目标"]==s["id"] for x in g["潜在关系"]),
            "源另有生杀候选":any(x["关系"]=="财生杀" and x["源"]==s["id"] for x in g["潜在关系"])}

def run():
    raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
    for line,q in ((452,"用庚金为财，生壬官"),(456,"丙用癸官，用辛为财"),(456,"财旺生鬼"),
                   (434,"财多生官，要须身健"),(446,"官星得地"),(1894,"月令通官，柱中遇财"),
                   (1898,"乃财生杀旺"),(482,"复被官之剋身")):
        assert q in raw[line-1],(line,q)
    baseline=a.run(a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    rows=[]; named=[]
    for r in baseline["命例"]:
        c=paipan.build_chart_from_pillars(r["四柱"])
        g=prior.graph(r["四柱"])
        ns={n["id"]:n for n in g["载体"]}
        rs=dep.inspect(use_candidates.compare(g),alternative_use.inspect(g))
        single=[x for x in rs if x["最少缺失事实数"]==1 and x["一个最短假设证书"][0][3]=="财生官"]
        edges={tuple(x["一个最短假设证书"][0][1:4]) for x in single}
        for e in sorted(edges):
            rows.append({"id":r["id"],"源":ns[e[0]],"官":ns[e[1]],"特征":features(c,g,e),
                         "同一事实路线数":sum(tuple(x["一个最短假设证书"][0][1:4])==e for x in single),
                         "严格文本效力":"未建立"})
        if r["id"] in ("C-YH-006","C-YH-007"):
            god="壬" if r["id"]=="C-YH-006" else "癸"
            named.append({"id":r["id"],"原文命名官干":god,"原局同干":[n for n in ns.values() if n["stem"]==god],
                          "原局正官载体":[n for n in ns.values() if n["十神"]=="正官"],
                          "原局七杀载体":[n for n in ns.values() if n["十神"]=="偏官"]})
    coverage={k:{"边数":sum(x["特征"][k] for x in rows),
                  "盘数":len({x["id"] for x in rows if x["特征"][k]})}
              for k in rows[0]["特征"]}
    scopes={"C-YH-005":"固定A L401 会局印及食伤变化", "C-YH-008":"固定A L661 官印两全",
            "C-YH-012":"固定A L710 杀印与南方运", "C-YH-014":"固定A L791 官制日刃",
            "C-YH-021":"M卷三P095 刑合及身弱", "H5-05":"固定A L1024 财重",
            "R10S-03":"待校眉批 官旺主弱", "R11G-01":"待校评注 春生弱及刃扶身",
            "X-YH-005":"待校异本 水生木弱语境", "X-YH-006":"待校异本 土虚木旺语境"}
    assert {x["id"] for x in rows}==set(scopes)
    return {"文本范围":scopes,"单事实路线":sum(x["同一事实路线数"] for x in rows),"去重边数":len(rows),
            "命例数":len({x["id"] for x in rows}),"特征覆盖":coverage,"逐边":rows,
            "原文角色反例":named,"严格逐边标签数":0,"自主新裁决":0,
            "全局覆盖":baseline["总体"],
            "限制":"特征覆盖不是预测准确率。固定A的C006/C007命名官干原局缺失；一般原则、官鬼或生杀叙述不得补造逐边财生官标签。十盘的原文须另查，未建立标签不等于明确反例。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
