# -*- coding: utf-8 -*-
"""R14a/b: stage-aware resource matching, seasonal concentration.
No outcome labels enter the engine. Stage ranks and resource matching
are explicit competing hypotheses, not measured quantities of qi.
"""
from . import relations, changsheng, month_command, qi_tendency, polarity_strength, heju
from collections import Counter
UNKNOWN="欠定"
SUPPORT={"印生身","比劫助身"}
PRESSURE={"财耗身","食伤泄身","官克身","杀攻身"}
STRENGTH_MODELS=("B1","B2","B3","V1","V2","V3","V4","V5","V6")
def element(n):return relations.ELEM_OF_GAN[n["stem"]]
def anchor(n):return n["where"]=="stem" or n["qi"]=="本气"

def textual_scope(chart):
    """Explicit scoped readings, no global force inferred.
    A L2803/2805/2813, L228/230 and L4588.
    """
    d=chart["day_master"]["stem"]
    return {"庚金土埋专句适用对象":d=="庚","辛金厚土通根对照适用对象":d=="辛",
            "乙归垣失令候选":polarity_strength.inspect(chart)["月令持势结构"],
            "进退气条件":"须另证实际进退；不因长生死地直接判全局",
            "实际旺衰":UNKNOWN,"实际过量":UNKNOWN,
            "依据":"固定A L228/230/2803/2805/2813/4588"}

def _cover(resources, demands):
    """Each carrier is counted once. Sorted greedy is exact for totally
    ordered one-to-one eligibility: resource rank >= demand rank.
    Ranks are ordered tuples, not summable scores. Returns full coverage
    with surplus in number or quality; equality is not a strong verdict.
    """
    a=sorted(resources,reverse=True);b=sorted(demands,reverse=True)
    if len(a)<len(b) or any(x<y for x,y in zip(a,b)):return False
    return len(a)>len(b) or any(x>y for x,y in zip(a,b))

def _rank(n,month,branch,scheme,command=None):
    stage=changsheng.stage(n["stem"],month)[0]
    own=changsheng.stage(n["stem"],branch)[0]
    level=lambda st:2 if st in ("临官","帝旺","长生") else 0 if st in ("病","死","墓","绝") else 1
    direct=int(anchor(n))
    if scheme=="V1":return (0,)
    if scheme=="V2":return (level(stage),direct,level(own))
    # season relation and polarity-specific stage are separate comparisons
    authority=command or relations.ELEM_OF_ZHI[month]
    aff=relations.relation(authority,element(n))
    a=2 if aff=="同" else 1 if aff=="生" else 0
    return (a,direct,level(stage)) if scheme in ("V3","V5") else (direct,level(own),level(stage))

def _verdict(s0,s1,p0,p1,rank):
    # Lower-bound support vs upper-bound pressure, and reverse.
    # Unknown does not count as certainly effective or certainly failed.
    def vals(ids):return [rank(i) for i in ids]
    strong=bool(s0) and _cover(vals(s0),vals(p1))
    weak=bool(p0) and _cover(vals(p0),vals(s1))
    return "旺" if strong and not weak else "弱" if weak and not strong else UNKNOWN

def strength(chart,graph,world):
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    body=next(n["id"] for n in ns.values() if n["十神"]=="日主")
    month=chart["pillars"][1]["branch"]
    bs={p["position"]:p["branch"] for p in chart["pillars"]}
    def branch(n):return bs.get(n["position"]) or n["phase_gz"][1]
    def group(rels,certain):
        return {e["源"] for e in es if e["目标"]==body and e["关系"] in rels and
                (st.get((e["源"],e["目标"],e["关系"]))=="有效" if certain else
                 st.get((e["源"],e["目标"],e["关系"]),UNKNOWN)!="失效")}
    s0=group(SUPPORT,True)|{body};s1=group(SUPPORT,False)|{body}
    p0=group(PRESSURE,True);p1=group(PRESSURE,False)
    vals={}
    for m in ("V1","V2","V3","V4"):
        vals[m]=_verdict(s0,s1,p0,p1,lambda i:_rank(ns[i],month,branch(ns[i]),m))
    # No invented birth date. All recorded nominal command stems plus
    # principal branch element as the unresolved fallback. If date is
    # present use the actual supported candidate reading(s) as a separate
    # output, but never treat non-exhaustive tables as complete.
    ctx=(chart.get("calendar_ctx") or {}).get("jie_ctx")
    reading=month_command.reading(month,chart["day_master"]["stem"],ctx)
    possible={relations.ELEM_OF_GAN[g] for tbl in (month_command.A,month_command.B) for g,_ in tbl.get(month,())}
    possible.add(relations.ELEM_OF_ZHI[month])
    commands={x:_verdict(s0,s1,p0,p1,lambda i:_rank(ns[i],month,branch(ns[i]),"V5",x)) for x in sorted(possible)}
    vals["V5"]=next(iter(commands.values())) if len(set(commands.values()))==1 else UNKNOWN
    vals["V6"]=vals["V2"] if vals["V2"]==vals["V3"]==vals["V4"]==vals["V5"] else UNKNOWN
    return {"模型":vals,"候选司权逐结果":commands,"月令读法":reading,"文本限定":textual_scope(chart),
            "确定扶":len(s0),"可能扶":len(s1),"确定压":len(p0),"可能压":len(p1),
            "日干月长生":changsheng.stage(chart["day_master"]["stem"],month)[0],
            "日干日支长生":changsheng.stage(chart["day_master"]["stem"],bs["日"])[0],
            "载体等级":[{"载体":n["稳定标识"],"V2":_rank(n,month,branch(n),"V2"),"V3":_rank(n,month,branch(n),"V3"),
                         "V4":_rank(n,month,branch(n),"V4")} for i,n in ns.items() if i in s1|p1],
            "依据":"A L106/228/230/2813/4588，消息赋十干生死；匹配和阶段等级原创",
            "限制":"V1只计有效/可能载体；V2月长生优先；V3月生同优先；V4载体位置锚优先；V5有限分日读法情景一致；V6四读一致。单载体匹配是实验约束非实物力学；所有均非真实旺衰。分日候选不完备。"}

def concentration(chart,graph):
    """R14b: seasonal concentration independent of victim counts.
    Explicitly contrast whether the controlling element has a seasonally
    qualified carrier or an independently rooted visible carrier.
    The seasonal concentration itself is not sufficient damage.
    """
    month=chart["pillars"][1]["branch"]
    ns=graph["载体"]
    phase=[n["phase_gz"][1] for n in ns if n["where"]=="stem" and n.get("phase_gz")]
    branches=[p["branch"] for p in chart["pillars"]]+phase
    season=qi_tendency.BRANCH_SEASON[month]
    main=Counter(element(n) for n in ns if n["where"]=="hidden" and n["qi"]=="本气")
    visible={element(n) for n in ns if n["where"]=="stem"}
    groups=heju.inspect_clash_scope(chart,phase)["会局竞争"]
    complete={g["五行"] for g in groups}
    old={g["五行"] for g in groups if g["旧无冲口径"]}
    rows=[]
    for e in relations.WUXING:
        peak=qi_tendency.PEAK_SEASON.get(e)
        # Earth has no single peak in this hypothesis. Its calendar
        # authority is only the seasonal earth month principal proxy.
        timely=(peak==season) if peak else relations.ELEM_OF_ZHI[month]=="土"
        concentration=timely and (main[e]>=2 or e in complete)
        controller=next(x for x in relations.WUXING if relations.KE[x]==e)
        ctrl_peak=qi_tendency.PEAK_SEASON.get(controller)
        ctrl_timely=ctrl_peak==season if ctrl_peak else relations.ELEM_OF_ZHI[month]=="土"
        rooted_visible=controller in visible and main[controller]>0
        ctrl_authority=ctrl_timely and main[controller]>0 or rooted_visible or controller in old
        for t,v in (("T2",relations.SHENG[e]),("T3",next(x for x in relations.WUXING if relations.SHENG[x]==e))):
            rows.append({"病象":relations.SICKNESS[(t,v,e)],"积聚":e,"受影响":v,
                         "本季":timely,"本气数":main[e],"全字会局":e in complete,
                         "制者":controller,"制者本气":main[controller],"制者独立资格代理":bool(ctrl_authority),
                         "模型":{"N5":concentration,"N6":concentration and not ctrl_authority},
                         "实际病象":UNKNOWN})
    return {"逐病象":rows,"原文限定":textual_scope(chart),
            "依据":"固定A L87–97/2803–2821；四季聚集及制者资格为实验假说",
            "限制":"N5不以目标数量判断过量，N6增加制者独立资格；同季不保证得令；全字不是真成局；风险非充分损伤。"}



def independent_reserve(chart,graph,world,matching):
    """R14c: distinguish standing reserve from simultaneous load.
    An unopposed root is not consumed merely because several wealth
    recipients exist. Compare actual direct control with an independent
    strong direct-control proxy; record every load in both alternatives.
    """
    from . import strength_evidence
    nodes={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def key(e):return (e["源"],e["目标"],e["关系"])
    def state(e):return st.get(key(e),UNKNOWN)
    def rec(e):return {"边":list(key(e)),"状态":state(e)}
    def possible(e):return state(e)!="失效"
    def active(e):return state(e)=="有效"
    dm=chart["day_master"]["element"]; stem=chart["day_master"]["stem"]
    bs={p["position"]:p["branch"] for p in chart["pillars"]}
    body=next(n["id"] for n in nodes.values() if n["十神"]=="日主")
    root_elements={element(n) for n in nodes.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    natal_roots=[n for n in nodes.values() if n["position"] in bs and n["where"]=="hidden" and element(n)==dm]
    extra=[n["phase_gz"][1] for n in nodes.values() if n["where"]=="stem" and n.get("phase_gz")]
    scope=heju.inspect_clash_scope(chart,extra)
    clashed={i for a in scope["结构冲对"] for i in a["两载体"]}
    posindex={p["position"]:i for i,p in enumerate(chart["pillars"])}
    root_rows=[]
    for n in natal_roots:
        i=n["id"];p=n["position"];stage=changsheng.stage(stem,bs[p])[0]
        edge=next((e for e in es if e["源"]==i and e["目标"]==body and e["关系"]=="比劫助身"),None)
        root_rows.append({"载体":n["稳定标识"],"日干在根支":stage,"本气":n["qi"]=="本气",
                          "本气根局部阶段":n["qi"]=="本气" and stage in ("临官","帝旺","长生"),
                          "结构冲":posindex[p] in clashed,"助身边":rec(edge) if edge else None,
                          "所检近身储备":p in ("日","时") and n["qi"]=="本气" and stage in ("临官","帝旺","长生") and posindex[p] not in clashed and edge is not None and active(edge)})
    direct=[e for e in es if e["目标"]==body and e["关系"] in ("官克身","杀攻身")]
    other=[e for e in es if e["目标"]==body and e["关系"] in ("财耗身","食伤泄身")]
    independent=lambda n:anchor(n) and element(n) in root_elements
    strong_direct=[e for e in direct if possible(e) and independent(nodes[e["源"]])]
    root_near=any(x["所检近身储备"] for x in root_rows)
    root_any=any(x["本气根局部阶段"] and not x["结构冲"] and x["助身边"] is not None
                 and x["助身边"]["状态"]=="有效" for x in root_rows)
    prints=[e for e in es if e["目标"]==body and e["关系"]=="印生身" and possible(e) and independent(nodes[e["源"]])]
    print_rows=[]
    for p in prints:
        attacks=[e for e in es if e["目标"]==p["源"] and e["关系"]=="财克印" and active(e) and anchor(nodes[e["源"]])]
        print_rows.append({"印生身":rec(p),"锚定财克印":[rec(e) for e in attacks]})
    # Negative trial requires no structural self-root even in residual
    # qi, actual independent attack and every possibly independent
    # resource print under actual anchored wealth attack.
    no_reserve=not natal_roots and any(active(e) for e in strong_direct) and all(x["锚定财克印"] for x in print_rows)
    # Do not extrapolate the polarity-specific 乙/寅 case to all stems.
    polarity=polarity_strength.inspect(chart)["月令持势结构"]
    def choose(positive):
        return "旺" if positive and not no_reserve else "弱" if no_reserve and not positive else UNKNOWN
    vals={"G1":choose(root_near and not any(possible(e) for e in direct)),
          "G2":choose(root_near and not strong_direct),
          "G3":choose(root_any and not strong_direct)}
    vals["G4"]=UNKNOWN if polarity and vals["G3"]=="旺" else vals["G3"]
    # Preserve disagreement instead of overriding with a post-hoc label.
    # G5 uses reserve only if the old matching is inconclusive, or agrees.
    prior=matching["模型"]["V6"]; candidate=vals["G4"]
    vals["G5"]=candidate if prior in (UNKNOWN,candidate) else prior if candidate==UNKNOWN else UNKNOWN
    return {"模型":vals,"原匹配V6":prior,"独立根":root_rows,"可能直接强攻":[rec(e) for e in strong_direct],
            "所有直接克身":[rec(e) for e in direct],"耗泄另列":[rec(e) for e in other],
            "印储备竞争":print_rows,"无独立储备试验":no_reserve,
            "甲乙司势竞争":polarity,
            "原典条件":strength_evidence.independent_strength_conditions(rootless=not natal_roots),
            "实际旺衰":UNKNOWN,"实际任财":UNKNOWN,
            "依据":"A L2555/2557/4683、L452/460；原创近身依托与直接克制资格竞争",
            "限制":"G1全可能直接克拒绝，G2近身根且无独立强克，G3扩任柱本气根，G4乙寅限定线索撤正断为欠定；G5与V6竞争。冲/根不判实际效力，强攻代理不证明充分伤身；不以身有依托判任财。"}

def grounded_strength(chart,graph,world,matching):
    """R14d: competing grounding readings, G1-G5 frozen.
    G6 removes only the structural-clash veto on a near-body grounded root
    (fixed A L458 辛坐酉/乙坐卯 under 卯酉冲 yet 身与财俱旺).
    G7 removes only the independent direct-attack veto on the same root
    (待校读异本定真论 财多身旺 example).
    G8 is the union of both relaxations; polarity (乙寅) withdrawal kept.
    G9/G10 are position controls: any pillar root, with/without direct veto.
    G11 changes only the negative reserve clause from "no hidden root at all"
    to "no principal-qi root"; residual-qi roots no longer block a weak trial
    (fixed A L456 无气, L1022 身弱难敌). All are hypotheses without output labels.
    """
    res=independent_reserve(chart,graph,world,matching)
    rows=res["独立根"]
    strong_possible=any(r["状态"]!="失效" for r in res["可能直接强攻"])
    strong_active=any(r["状态"]=="有效" for r in res["可能直接强攻"])
    possible_direct=any(r["状态"]!="失效" for r in res["所有直接克身"])
    prints=res["印储备竞争"]
    no_reserve=res["无独立储备试验"]
    no_principal=not any(r["本气"] for r in rows)
    no_reserve_principal=no_principal and strong_active and all(p["锚定财克印"] for p in prints)
    polarity=bool(res["甲乙司势竞争"])
    def qual(r):
        return (r["本气"] and r["日干在根支"] in ("临官","帝旺","长生")
                and r["助身边"] is not None and r["助身边"]["状态"]=="有效")
    near_grounded=any(qual(r) and r["载体"][0] in ("日","时") for r in rows)
    any_grounded=any(qual(r) for r in rows)
    root_near=any(r["所检近身储备"] for r in rows)
    root_any=any(qual(r) and not r["结构冲"] for r in rows)
    def choose(pos,neg=no_reserve):
        if pos and not neg:
            return UNKNOWN if polarity else "旺"
        return "弱" if neg and not pos else UNKNOWN
    vals={"G6":choose((root_any or near_grounded) and not strong_possible),
          "G7":choose(root_near),
          "G8":choose(near_grounded or (root_any and not strong_possible)),
          "G9":choose(any_grounded and not strong_possible),
          "G10":choose(any_grounded),
          "G11":choose(root_any and not strong_possible,no_reserve_principal)}
    return {"模型":vals,"近身得地根":near_grounded,"任柱得地根":any_grounded,
            "可能直接克":{"有":possible_direct,"独立强攻可能":strong_possible,"独立强攻有效":strong_active},
            "无本气根":no_principal,"无本气储备试验":no_reserve_principal,
            "旧无独立储备试验":no_reserve,"甲乙司势竞争":polarity,
            "依据":"A L456/458/1022；异本定真论（未核影印）；R14d G6-G11为原创操作化",
            "限制":"G6仅去结构冲否决；G7仅去独立强攻否决；G8合并二者；G9/G10为位置对照，预期R12E-02会被G10误判旺；G11仅改负向储备口径。单一近身本气根不等于充分身旺，得地仍非原典可加总分；无标签输入。"}
