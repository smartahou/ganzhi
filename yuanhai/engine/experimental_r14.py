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
STRENGTH_MODELS=("B1","B2","B3","V1","V2","V3","V4","V5")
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

