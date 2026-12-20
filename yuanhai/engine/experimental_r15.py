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
    print_elem=next(x for x,v in relations.SHENG.items() if v==dm)
    print_roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==print_elem]
    base={"月令本气十神":monthly,"实验身旺":strong,"财透干":[n["稳定标识"] for n in wealth_stems],
          "财锚载体":monthly_wealth_anchor,"日干在日支十二运":sit,"坐下死绝":dead,"P3原目标":p3,
          "印本气根数":len(print_roots)}
    if monthly not in PRINT or not strong or not wealth_anchored:
        return {**base,"S1":"不适用","S1b":"不适用","候选目标":p3}
    if dead:
        return {**base,"S1":"欠定（坐下死绝否决）","S1b":"欠定（坐下死绝否决）","候选目标":p3,
                "依据":"L4429 印綬見財…坐下死絕；否决不是断凶"}
    cand=sorted(set(p3)|{"财"})
    return {**base,"S1":"实验提名财竞争",
            "S1b":"实验提名财竞争" if print_roots else "收紧不适用（印无本气根）",
            "候选目标":cand,
            "依据":"L2845 弃印就财明偏正；L2585 身旺者用财；L340/346 伤官用财；印本气根收紧另参L669/671印綬诗诀惧财运",
            "限制":"偏正未分（L2845 要求明偏正，本轮未实现）；S1b只加印本气根收紧；不断唯一用神、不删印功能、非成格。"}

def switch_refined(chart,graph,world,purpose,grounded):
    """R15c: scoped readings of 印/财 choice grounded in the 印绶格 corpus.
    S2 positive (弃印就财条件化): monthly principal print AND 印重 (principal
    print carriers plus exposed print stems >= 2) AND body grounded-strong (G8)
    AND anchored wealth AND no plural principal official/killer (L689 除非元命
    多官杀 restricts the 身太旺 reading). L699 印綬干头重见比…运入财乡福禄真,
    L693 木逢壬癸水漂流…财旺运返凶为吉.
    S2 negative (印绶诗诀惧财运 band): monthly principal print + anchored wealth
    + body not grounded-strong (L657 用印綬为妙，最怕财运伤印; L669/L671 死绝
    并财地; L683 逢财运来伤印).
    S3 (L693 drift): wood day master, no principal self-root, 印重 water-laden
    (principal print carriers >=2) and anchored wealth -> wealth-returning trial
    even when G8 is not 旺. Nomination only; polarity 偏正 remains unresolved.
    """
    ns={n["id"]:n for n in graph["载体"]}
    dm=chart["day_master"]["element"];stem=chart["day_master"]["stem"]
    principal=[n for n in ns.values() if n["position"]=="月" and n["where"]=="hidden" and n["qi"]=="本气"]
    monthly=principal[0]["十神"] if len(principal)==1 else None
    print_elem=next(x for x,v in relations.SHENG.items() if v==dm)
    kill_elem=next(x for x,v in relations.KE.items() if v==dm)
    wealth=relations.KE[dm]
    print_roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==print_elem]
    print_stems=[n for n in ns.values() if n["where"]=="stem" and element(n)==print_elem]
    kill_roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==kill_elem]
    wealth_anchored=[n for n in ns.values() if element(n)==wealth and (n["where"]=="stem" or n["qi"]=="本气")]
    self_roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==dm]
    strong=grounded["模型"]["G8"]=="旺"
    p3=list((purpose.get("目标") or {}).get("P3") or [])
    heavy=len(print_roots)+len(print_stems)>=2
    base={"月令本气十神":monthly,"印本气数":len(print_roots),"透印数":len(print_stems),
          "印重":heavy,"官杀本气数":len(kill_roots),"财锚数":len(wealth_anchored),
          "实验身旺":strong,"本气自根数":len(self_roots),"P3原目标":p3}
    if monthly not in PRINT:
        return {**base,"S2":"不适用","S2负":"不适用","S3":"不适用","候选目标":p3}
    s2=heavy and strong and bool(wealth_anchored) and len(kill_roots)<2
    s2n=bool(wealth_anchored) and not strong
    s3=(dm=="木" and not self_roots and len(print_roots)>=2 and bool(wealth_anchored))
    cand=sorted(set(p3)|({"财"} if (s2 or s3) else set()))
    return {**base,
            "S2":"实验提名财竞争" if s2 else "实验不提名（印轻/身非旺/财无锚/多官杀）",
            "S2负":"实验忌财候选（身非旺月印有财）" if s2n else "不适用",
            "S3":"财返吉试验（水多木漂）" if s3 else "不适用",
            "候选目标":cand,
            "依据":"L689 印綬不宜身太旺…除非元命多官杀；L699 印綬干头重见比…运入财乡福禄真；L693 木逢壬癸水漂流…财旺运返凶为吉；L657/669/671/683 印格惧财运",
            "限制":"S2/S2负/S3均提名/忌候选，不断吉凶；偏正未分；印重阈值2为实验操作化；不改P1–P7与S1。"}

def strength_clash(chart,graph,world,matching):
    """R15e: surgical readings for the month-root x clash/group blind spot.
    Pre-registered in docs/review_r15e.md before implementation. G8 is frozen
    and used only as fallback; the three rules never delete any effect edge.
    R1 (禄刃抗冲): month branch holds a principal same-element root and the day
    stem is 临官/帝旺 at the month -> 旺 even under structural clash or possible
    independent attack (YH-009-P069 甲木旺+寅申冲; YH-010-P013 冲起卯刃).
    R2 (剋身局废根): a complete sanhe/sanhui whose element attacks the day
    element, with every principal same-element root inside the group branches
    -> 弱 (YH-009-P068 亥卯未木局剋己身弱). Wealth/print/companion groups and
    half-combinations never trigger; an outside principal root blocks it
    (YH-007-P007/P034 财局身旺 as the reverse boundary).
    R3 (死绝无气): day stem at 病/死/墓/绝 on both month and day branches with
    no principal same-element root -> 弱 (YH-007-P036 火病申死酉乃为无气;
    YH-009-P016 金死于子身弱). R3b additionally counts 胎.
    Precedence: R1 positive; else R2/R3 negative; else frozen G8. Positive and
    negative firing together yields 欠定, never a silent pick.
    G17/G17e add the pre-existing R14c 乙寅司势 caveat to R1 *after* the
    pre-registered G16 family was audited (one conflict R12D-07); they are
    reported as post-hoc variants, not as the preregistered model.
    """
    from . import experimental_r14 as r14, heju
    ns=list(graph["载体"])
    dm=chart["day_master"]["element"];stem=chart["day_master"]["stem"]
    bs={p["position"]:p["branch"] for p in chart["pillars"]}
    month=bs["月"];day=bs["日"]
    sm=changsheng.stage(stem,month)[0];sd=changsheng.stage(stem,day)[0]
    principal=[n for n in ns if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==dm]
    month_root=[n for n in principal if n["position"]=="月"]
    r1=bool(month_root) and sm in ("临官","帝旺")
    groups=heju.detect_sanhe(chart)+heju.detect_sanhui(chart)
    attacking=[g for g in groups if relations.KE[g["五行"]]==dm]
    attack_branches={b for g in attacking for b in g["支"]}
    in_group=[n for n in principal if bs.get(n["position"]) in attack_branches]
    r2=bool(attacking) and bool(principal) and len(in_group)==len(principal)
    death=("病","死","墓","绝")
    r3a=sm in death and sd in death and not principal
    r3b=(sm in death or sm=="胎") and (sd in death or sd=="胎") and not principal
    g8=r14.grounded_strength(chart,graph,world,matching)["模型"]["G8"]
    from . import polarity_strength
    pol=bool(polarity_strength.inspect(chart)["月令持势结构"])
    def combine(pos,neg):
        if pos and neg:return UNKNOWN
        if pos:return "旺"
        if neg:return "弱"
        return g8
    # G17: G16 family with the pre-existing R14c 乙寅司势 caveat applied to
    # R1, added after G16 showed one conflict (R12D-07 乙寅弱). Kept as a
    # separate variant, never silently merged into the pre-registered G16.
    vals={"G16a":combine(r1,False),"G16b":combine(False,r2),"G16c":combine(False,r3a),
          "G16d":combine(False,r3b),"G16":combine(r1,r2 or r3a),"G16e":combine(r1,r2 or r3b),
          "G17":combine(r1 and not pol,r2 or r3a),
          "G17e":combine(r1 and not pol,r2 or r3b),
          "G8":g8}
    return {"模型":vals,"日干月十二运":sm,"日干日支十二运":sd,
            "本气同类根":[n["稳定标识"] for n in principal],
            "月支本气禄刃":r1,"剋身全字局":[g["局"] for g in attacking],
            "局内本气根":[n["稳定标识"] for n in in_group],
            "R1":r1,"R2":r2,"R3a":r3a,"R3b":r3b,"乙寅司势竞争":pol,
            "依据":"YH-009-P068/P069、YH-010-P013、YH-007-P007/P034/P036、YH-009-P016；规则预登记于 review_r15e.md",
            "限制":"R1/R2/R3为原创结构操作化；半合/拱合不触发R2；R2仅要求全部本气根在局内；与G8同真冲突→欠定；不改任何作用边与其余冻结模型；全部标签为已见开发。"}

def switch_polarity(chart,graph,world,purpose,grounded):
    """R15f: 偏正 operationalization for the 弃印就财 corpus (hypothesis only).
    Polarity tags reuse the node ten-god labels; no rule is promoted. Four
    competing readings (H-P1 偏印+偏财, H-P2 wealth-polarity only,
    H-P3 print-polarity only, H-P4 current S2) are reported side by side, plus
    S3p (枭重漂木) restricting the drift-wood reading to 偏印 principal roots.
    Conflict resolution for the constructed probe: S2负 by 正印 month plus a
    non-枭 S3 -> S3 withdrawn, negative band kept; other overlaps stay listed.
    C1 adjudication (post-hoc, L2845+L693): on S2负∧S3 overlap, 正印 month keeps
    the negative band while 偏印 month follows the drift-wood wealth reading.
    Anchors: YH-004-P009, YH-007-P016/P027/P028, YH-009-P033, YH-031-P051,
    YH-033-P038/P039, YH-038-P036, YH-042-P037.
    """
    ns={n["id"]:n for n in graph["载体"]}
    dm=chart["day_master"]["element"]
    principal=[n for n in ns.values() if n["position"]=="月" and n["where"]=="hidden" and n["qi"]=="本气"]
    monthly=principal[0]["十神"] if len(principal)==1 else None
    wealth=relations.KE[dm]
    wealth_stems=[n for n in ns.values() if n["where"]=="stem" and element(n)==wealth]
    wealth_roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==wealth]
    wpol=sorted({n["十神"] for n in wealth_stems+wealth_roots})
    print_elem=next(x for x,v in relations.SHENG.items() if v==dm)
    print_roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==print_elem]
    zp=sum(1 for n in print_roots if n["十神"]=="正印")
    pp=sum(1 for n in print_roots if n["十神"]=="偏印")
    base=switch_refined(chart,graph,world,purpose,grounded)
    s2=base["S2"]=="实验提名财竞争";s2n=base["S2负"].startswith("实验忌财候选")
    s3=base["S3"]=="财返吉试验（水多木漂）"
    has_pw="偏财" in wpol
    hp1=s2 and monthly=="偏印" and has_pw
    hp2=s2 and has_pw
    hp3=s2 and monthly=="偏印"
    s3p=s3 and pp>=2
    probe_resolved=(s2n and monthly=="正印" and s3 and not s3p)
    adjud=None
    if s2n and s3:
        adjud=("C1:S2负保留(正印)" if monthly=="正印" else
               "C1:S3财返吉(偏印枭重漂木)" if monthly=="偏印" else "C1:欠定(印偏正不明)")
    return {"月支本气印偏正":monthly,"财锚偏正":wpol,"印本气正/偏":[zp,pp],
            "S2":base["S2"],"S2负":base["S2负"],"S3":base["S3"],
            "H-P1":hp1,"H-P2":hp2,"H-P3":hp3,"H-P4(现行)":s2,
            "S3p枭重":s3p,
            "冲突":{"S2负∧S3":s2n and s3,"正印负带消解":probe_resolved,"C1裁决":adjud},
            "依据":"YH-034(实为YH-033)-P038 弃印就财明偏正；YH-007-P027 正财喜印綬；YH-009-P033 偏印定义；YH-038-P036 身旺偏财必取横财；YH-042-P037 偏财忌比肩",
            "限制":"偏正分类为原典内置，但弃印就财的偏正细则原文未给；H-P1–P3为竞争读法，只作登记不选优；刚柔(弃财就杀)未实现；S3p仅由构造探针+漂木盘一致性提出，非同源独立证据；不改S1/S2/S3/K6冻结输出。"}

def killer_over_print(chart,graph):
    """R15b K6: 杀重身轻 skeleton, counting principal-qi carriers only.
    Structural, world-independent. No self principal root, at least one
    official/killer principal-qi hidden carrier, and more such killers than
    print principal-qi carriers -> weak trial. 印透/杀透 recorded as context.
    Not a strength scale; a single-order comparison of principal carriers.
    """
    ns=list(graph["载体"])
    dm=chart["day_master"]["element"]
    kill_elem=next(x for x,v in relations.KE.items() if v==dm)
    print_elem=next(x for x,v in relations.SHENG.items() if v==dm)
    self_roots=[n for n in ns if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==dm]
    ks=[n for n in ns if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==kill_elem]
    ps=[n for n in ns if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==print_elem]
    ks_stem=[n for n in ns if n["where"]=="stem" and element(n)==kill_elem]
    ps_stem=[n for n in ns if n["where"]=="stem" and element(n)==print_elem]
    base={"官杀本气数":len(ks),"印本气数":len(ps),"透官杀数":len(ks_stem),"透印数":len(ps_stem),
          "本气自根数":len(self_roots),
          "官杀本气位":[n["稳定标识"] for n in ks],"印本气位":[n["稳定标识"] for n in ps]}
    if self_roots:
        return {**base,"K6":"不适用","原因":"有本气自根，K6只管杀重身轻的无根形态"}
    if ks and len(ks)>len(ps):
        return {**base,"K6":"弱候选","依据":"杀重身轻（相对语境）；只比较本气载体数，非总分",
                "限制":"相对于载体数是序比较非气量；无官杀本气时不适用；不改G1–G11。"}
    return {**base,"K6":"不适用","原因":"无官杀本气或印本气不少于官杀本气"}
