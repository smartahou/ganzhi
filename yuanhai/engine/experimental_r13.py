# -*- coding: utf-8 -*-
"""R13b experimental model using shared strict chart/graph, without changing it.

Group function, edge identity, sufficiency, and desirability are different.
Only an explicit experimental existential projection is used for local routes.
No source labels, case IDs or stated judgments enter inference.
"""
from . import relations, route_dependencies as dep

MODELS = ("H1", "H2", "H3", "H4")
EFFECTIVE = "实验有效"
INSUFFICIENT = "实验不足"
ABSENT = "结构缺失"
UNKNOWN = "欠定"
W = {"正财", "偏财"}
I = {"正印", "偏印"}
FAMILY = {"正财":"财", "偏财":"财", "正印":"印", "偏印":"印",
          "正官":"官", "偏官":"杀", "食神":"食神", "伤官":"伤官"}

def anchor(n):
    return n["where"] == "stem" or n.get("qi") == "本气"

def element(n):
    return relations.ELEM_OF_GAN[n["stem"]]

def infer(chart, graph):
    ns = {n["id"]: n for n in graph["载体"]}
    es = graph["潜在关系"]
    present = {element(n) for n in ns.values()}
    anchored = {element(n) for n in ns.values() if anchor(n)}
    def advance(a):
        return a | {relations.SHENG[e] for e in a if relations.SHENG[e] in present}
    one = advance(anchored)
    fixed = set(anchored)
    while advance(fixed) != fixed:
        fixed = advance(fixed)
    types = sorted({e["关系"] for e in es} | {
        "财生官", "财生杀", "财克印", "印生身", "食神生财", "伤官生财",
        "食伤制杀", "官克身", "杀攻身", "官生印", "杀生印", "比劫分财", "比劫助身"})
    by_type = {t:[e for e in es if e["关系"] == t] for t in types}
    # H1-H3 are restricted to R13a's supported relation families.
    # For other relationships (especially 合杀) don't silently extrapolate.
    supported = {"财生官", "财生杀", "财克印", "印生身", "食神生财", "伤官生财",
                 "食伤制杀", "官克身", "杀攻身", "官生印", "杀生印", "比劫分财", "比劫助身"}
    def evaluate(active):
        return {t:(ABSENT if not ee else UNKNOWN if t not in supported else
                   EFFECTIVE if any(element(ns[e["源"]]) in active for e in ee)
                   else INSUFFICIENT) for t,ee in by_type.items()}
    models = {m:evaluate(a) for m,a in (("H1",anchored),("H2",one),("H3",fixed))}
    # H4: exclusive recipient allocation of the same wealth pool.
    # A visible or principal-qi target has first access; if tied, abstain.
    # This deliberately strong hypothesis is testable, not an established rule.
    h4 = dict(models["H1"])
    competition = {"假说":"同一财池只供官杀之一；目标锚点优先（H4）", "启用":False}
    if all(h4[t] == EFFECTIVE for t in ("财生官","财生杀")):
        rank = {t:any(anchor(ns[e["目标"]]) for e in by_type[t]) for t in ("财生官","财生杀")}
        competition.update({"启用":True,"目标角色有锚":rank})
        if rank["财生官"] == rank["财生杀"]:
            h4["财生官"] = h4["财生杀"] = UNKNOWN
            competition["裁决"] = "优先级相同，弃权"
        else:
            loser = "财生杀" if rank["财生官"] else "财生官"
            h4[loser] = INSUFFICIENT
            competition["裁决"] = loser + "：分配不足"
    models["H4"] = h4
    day = chart["day_master"]["element"]
    month = chart["pillars"][1]["branch_element"]
    support = lambda e: e == day or relations.SHENG[e] == day
    external = [n for n in ns.values() if anchor(n) and n["十神"] != "日主"]
    body = ( "实验旺" if external and support(month) and all(support(element(n)) for n in external)
             else "实验弱" if external and not support(month) and all(not support(element(n)) for n in external)
             else UNKNOWN )
    main = next((h["ten_god"] for h in chart["pillars"][1]["hidden"] if h["qi"]=="本气"), None)
    return {"性质":"原创假说（非严格模型）", "五行存在":sorted(present), "五行锚定":sorted(anchored),
            "模型":models, "竞争":competition,
            "旺衰":{"结果":body,"依据":"X1：月令及外部锚点同向才判断；未独立验收"},
            "格局":{"试选":main if main in FAMILY else UNKNOWN,"成破":UNKNOWN,
                    "依据":"X2：月支本气单读；不排除其他格"},
            "具体作用对象":UNKNOWN,"作用程度":UNKNOWN,"用神":UNKNOWN,"喜忌":UNKNOWN,"最终事项":UNKNOWN}

def local_route_projection(graph, old, new, inference):
    """Sound existential implication under each explicitly experimental group claim.

    Every possible edge witnessing the same group function must itself suffice
    for some local route of a common family. No particular edge is selected.
    INSUFFICIENT is not 'all edges ineffective' and provides no negative atoms.
    """
    routes=[]
    for r in old["逐载体比较"]:
        for route in r["所检路线"]:
            routes.append((r["族"], route, r["载体"]["id"]))
    for route in new["直接任财路线"]:
        routes.append(("财", route, route["载体"]["id"]))
    for route in new["印护官路线"]:
        routes.append(("官", route, route["官载体"]["id"]))
    # A positive singleton common to all remaining clauses suffices for this route.
    # Use every possible singleton, not just one arbitrarily chosen shortest certificate.
    covers={}
    for family, route, carrier in routes:
        cs=dep.normalize(route, carrier)
        if not cs:
            continue
        for atom in set(cs[0]).intersection(*map(set,cs[1:])):
            if atom[0]=="边" and atom[-1]=="有效":
                covers.setdefault(family,set()).add(tuple(atom[1:-1]))
    grouped={}
    for e in graph["潜在关系"]:
        grouped.setdefault(e["关系"],set()).add((e["源"],e["目标"],e["关系"]))
    result={}
    month_family=FAMILY.get(inference["格局"]["试选"])
    for name, model in inference["模型"].items():
        proof=[]
        for relation, witnesses in grouped.items():
            if model[relation] != EFFECTIVE:
                continue
            for family, certs in covers.items():
                if witnesses and witnesses <= certs:
                    proof.append({"关系":relation,"族":family,"全部可能见证数":len(witnesses),
                                  "依据":"假设至少一组内作用有效；每个见证均蕴含同族至少一路满足",
                                  "具体路线":UNKNOWN})
        families=sorted({p["族"] for p in proof})
        # X3 is a narrow, falsifiable use-selection hypothesis; not global成破.
        use=families[0] if len(families)==1 and families[0]==month_family else UNKNOWN
        result[name]={"局部族证明":proof,"实验用神试选":use,
                      "依据":"X3：唯一获局部证明的取用族同时匹配月令本气试选",
                      "全局成破":UNKNOWN,"喜忌":UNKNOWN}
    return result


def build_experiment(pillars, dayun=None, year=None):
    """Runnable four-pillar entry point; each phase is a new coexisting graph.

    All outputs are experimental. Phase recomputation is not yet a dynamic law.
    No source labels or strict verdicts are read by the experimental functions.
    """
    from . import paipan, shishen_profile, phase_effects, use_candidates, alternative_use
    if len(pillars) != 4:
        raise ValueError("expected four pillars")
    chart=paipan.build_chart_from_pillars(pillars)
    profile=shishen_profile.build_profile(chart)
    phases=[(None,None)]
    if dayun:
        phases.append((dayun,None))
    if year:
        phases.append((dayun,year))
    rows=[]
    for dy,yr in phases:
        graph=phase_effects.phase_graph(chart,profile,dy,yr)
        pred=infer(chart,graph)
        local=local_route_projection(graph,use_candidates.compare(graph),
                                     alternative_use.inspect(graph),pred)
        rows.append({"阶段":{"大运":dy,"流年":yr},
                     "基础":{"日主":chart["day_master"],"月令":chart["pillars"][1],
                             "依据":"YH-A-001/002 与共享排盘"},
                     "自主推演":pred,"局部取用":local,
                     "未解决":["全局格局成破","用神全局裁决","喜忌","作用程度","事项与应期"]})
    return {"性质":"R13实验模型；非严格原典结论","四柱":list(pillars),"阶段":rows}

if __name__=="__main__":
    import argparse
    import json
    parser=argparse.ArgumentParser(description="R13 experimental four-pillar model")
    parser.add_argument("pillars",nargs=4)
    parser.add_argument("--dayun")
    parser.add_argument("--year")
    args=parser.parse_args()
    print(json.dumps(build_experiment(args.pillars,args.dayun,args.year),ensure_ascii=False,indent=2))
