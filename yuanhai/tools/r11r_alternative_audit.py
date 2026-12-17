# -*- coding: utf-8 -*-
"""R11r: structural reachability and C024 target-identification limits."""
import json
from pathlib import Path
from yuanhai.engine import paipan,shishen_profile,phase_effects,alternative_use,use_candidates
from yuanhai.tools import r11e_autonomy_audit as a

def graph(p):
    c=paipan.build_chart_from_pillars(p)
    return phase_effects.phase_graph(c,shishen_profile.build_profile(c))

def run():
    raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
    for line,quote in ((418,"财要得时，不要财多"),(420,"可以胜任"),(460,"取戊土为财"),
                       (1870,"又无印綬制之"),(1896,"要人财旺"),(4839,"用之为财，不可劫")):
        assert quote in raw[line-1]
    a0=a.run(a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    stats={"财载体":0,"无结构食伤生财边的财载体":0,"无旧财路线载体":0,
           "无结构食伤生财边的财盘":0,"新增直接任财路线":0,"新增印护官路线":0,
           "无假设新增路线通过":0}
    detail=None
    for r in a0["命例"]:
        g=graph(r["四柱"])
        old=use_candidates.compare(g)
        new=alternative_use.inspect(g)
        ws=new["直接任财路线"]
        stats["财载体"]+=len(ws)
        stats["无结构食伤生财边的财载体"]+=sum(not w["可选生财边"] for w in ws)
        stats["无结构食伤生财边的财盘"]+=any(not w["可选生财边"] for w in ws)
        stats["无旧财路线载体"]+=sum(not x["所检路线"] for x in old["逐载体比较"] if x["族"]=="财")
        stats["新增直接任财路线"]+=len(ws)
        stats["新增印护官路线"]+=len(new["印护官路线"])
        stats["无假设新增路线通过"]+=sum(x["状态"]=="所检条件满足" for x in ws+new["印护官路线"])
        if r["id"]=="C-YH-024":
            # Freeze explicit textual stem only for post-hoc comparison.
            # Structural candidates do not receive this label as input.
            ns={n["id"]:n for n in g["载体"]}
            detail=[{"柱":w["载体"]["position"],"位":w["载体"]["where"],"干":w["载体"]["stem"],
                     "透丙丁均可生此财":{ns[e[0]]["stem"] for e in w["可选生财边"] if ns[e[0]]["where"]=="stem"}>={"丙","丁"}}
                     for w in ws]
    return {"统计":stats,"C024财载体":detail,"C024原文":"A L460 月中戊受丙丁生，初运取戊为财；不证明只取月戊。",
            "生产全局覆盖":a0["总体"],"限制":"既有样本结构审计；未输入取用答案或效力，非独立预测验证。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
