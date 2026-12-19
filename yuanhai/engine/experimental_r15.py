# -*- coding: utf-8 -*-
"""R15a: pre-registered 弃印就财 switch skeleton (L2845/L2585), a hypothesis only.

The aphorism 弃印就财明偏正 requires distinguishing 偏/正 and is not a global
fact. This module only tests the trigger skeleton and two textual guards:
- no anchored wealth -> no switch (L663 印旺无财发福不厚 is a contrast, not a
  counterexample, because it lacks wealth altogether);
- day stem at 病/死/墓/绝 judged on the day branch -> veto (L4429 印綬見財，
  運又重見，坐下死絕，必歸黃泉).
No edge is deleted; the printed purpose is retained; output is a nomination.
"""
from . import relations, changsheng
UNKNOWN="欠定"
PRINT={"正印","偏印"}
SIT_DEAD=("病","死","墓","绝")
def element(n):return relations.ELEM_OF_GAN[n["stem"]]

def use_switch(chart,graph,world,purpose,grounded):
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def active(e):return st.get((e["源"],e["目标"],e["关系"]))=="有效"
    dm=chart["day_master"]["element"];stem=chart["day_master"]["stem"]
    principal=[n for n in ns.values() if n["position"]=="月" and n["where"]=="hidden" and n["qi"]=="本气"]
    monthly=principal[0]["十神"] if len(principal)==1 else None
    wealth=relations.KE[dm]
    wealth_stems=[n for n in ns.values() if n["where"]=="stem" and element(n)==wealth]
    wealth_anchored=[n for n in ns.values() if element(n)==wealth and (n["where"]=="stem" or n["qi"]=="本气")]
    strong=grounded["模型"]["G8"]=="旺"
    day_branch=chart["pillars"][2]["branch"]
    sit=changsheng.stage(stem,day_branch)[0]
    dead=sit in SIT_DEAD
    p3=list((purpose.get("目标") or {}).get("P3") or [])
    monthly_wealth_anchor=[n["稳定标识"] for n in wealth_anchored]
    base={"月令本气十神":monthly,"实验身旺":strong,"财透干":[n["稳定标识"] for n in wealth_stems],
          "财锚载体":monthly_wealth_anchor,"日干在日支十二运":sit,"坐下死绝":dead,"P3原目标":p3}
    if monthly not in PRINT or not strong or not wealth_anchored:
        return {**base,"S1":"不适用","候选目标":p3}
    if dead:
        return {**base,"S1":"欠定（坐下死绝否决）","候选目标":p3,
                "依据":"L4429 印綬見財…坐下死絕；否决不是断凶"}
    cand=sorted(set(p3)|{"财"})
    return {**base,"S1":"实验提名财竞争","候选目标":cand,
            "依据":"L2845 弃印就财明偏正；L2585 身旺者用财；L346 伤官用财不宜印乡",
            "限制":"偏正未分（L2845 要求明偏正，本轮未实现）；不断唯一用神、不删印功能、非成格。"}
