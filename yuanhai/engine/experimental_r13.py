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



# R13c: independent occurrence/competition hypotheses; no strict verdict changes.
CONTROL = {"财克印", "食伤制杀", "比劫分财", "官克身", "杀攻身",
           "偏印夺食", "伤官伤官星", "印制伤官", "食神克官候选"}

def context_competition(chart, graph, prediction):
    """H5: resource vulnerability; H6: partial-order control sufficiency.
    Coordinates are independent qualitative evidence, NOT quantities of qi.
    H5 abstention is not a claim that a relation failed.
    H6 predicts relative dominance, not all-edge failure or full pattern success.
    """
    nodes = graph["载体"]
    ns = {n["id"]: n for n in nodes}
    elems = relations.WUXING
    month = chart["pillars"][1]["branch_element"]
    present = set(map(element,nodes))
    vec = {e: (int(month == e), int(relations.SHENG[month] == e),
               int(any(element(n)==e and n["where"]=="stem" and n["十神"]!="日主" for n in nodes)),
               int(any(element(n)==e and n.get("qi")=="本气" for n in nodes)),
               int(any(element(n)==e and n.get("qi")=="本气" and n["position"]=="日" for n in nodes)))
           for e in elems}
    def dominates(a,b):
        return all(x>=y for x,y in zip(vec[a],vec[b])) and vec[a]!=vec[b]
    controller = {v:k for k,v in relations.KE.items()}
    producer = {v:k for k,v in relations.SHENG.items()}
    # A supply channel with an anchor that is not itself dominated is a
    # competing explanation of continued availability; no transitive closure.
    anchors = set(prediction["五行锚定"])
    vulnerable = {}
    for e in elems:
        c,p = controller[e],producer[e]
        rescued = p in anchors and not (controller[p] in present and dominates(controller[p],p))
        vulnerable[e] = c in anchors and dominates(c,e) and not rescued
    model = dict(prediction["模型"]["H1"])
    by_type = {}
    for edge in graph["潜在关系"]:
        by_type.setdefault(edge["关系"],[]).append(edge)
    net = {}
    for t,edges in by_type.items():
        a,b = element(ns[edges[0]["源"]]),element(ns[edges[0]["目标"]])
        if model[t] == EFFECTIVE and vulnerable[a]:
            model[t] = UNKNOWN
        if t in CONTROL:
            # No equation between control sufficiency and occurrence.
            if a not in anchors:
                result = "源无锚"
            elif dominates(a,b):
                result = "实验压制占优"
            elif dominates(b,a):
                result = "实验抗制占优"
            else:
                result = "竞争未决"
            net[t] = {"结果":result,"源":a,"目标":b,
                      "源证据":list(vec[a]),"目标证据":list(vec[b])}
    return {"H5":model,"H6":net,"五行证据":{e:list(v) for e,v in vec.items()},
            "证据顺序":["月本气同类","月本气生","外部透干","支本气","日支本气"],
            "受压且无救援锚":vulnerable,
            "依据":"原创假说：H5控制源的支配与独立救援；H6相对偏序，不比较任意分数",
            "限制":"仅为实验；占优非完全失效，不能代替制伏得宜，未计冲合或司权。"}

def joint_route_projection(graph, old, new, prediction, previous):
    """Exact joint existential implication over edge-only route alternatives.
    Reuse R12b SAT. Non-edge premises are not invented. Any unknown non-edge
    premise can be false, so routes needing one cannot establish a guarantee.
    A positive group clause with a witness outside the relevant variables can
    always be satisfied independently; eliminate it before solving.
    """
    from . import text_effect_evidence as solver
    routes={}
    def add(family,route,carrier):
        cs=dep.normalize(route,carrier)
        if cs is not None and all(a[0]=="边" for c in cs for a in c):
            routes.setdefault(family,[]).append(cs)
    for r in old["逐载体比较"]:
        for route in r["所检路线"]:
            add(r["族"],route,r["载体"]["id"])
    for route in new["直接任财路线"]:
        add("财",route,route["载体"]["id"])
    for route in new["印护官路线"]:
        add("官",route,route["官载体"]["id"])
    grouped={}
    for e in graph["潜在关系"]:
        grouped.setdefault(e["关系"],set()).add((e["源"],e["目标"],e["关系"]))
    result={}
    for name,model in prediction["模型"].items():
        prior={p["族"] for p in previous[name]["局部族证明"]}
        proved=set(prior)
        added=[]
        for family,rs in routes.items():
            if family in prior:
                continue
            # Drop clauses with a group witness outside this family's variables.
            relevant={tuple(a[1:-1]) for route in rs for c in route for a in c}
            claims=[{"ID":t,"量词":"至少一边有效","边":sorted(es),"依据":"实验"+name}
                    for t,es in grouped.items() if model.get(t)==EFFECTIVE and es<=relevant]
            if not claims and not any(not route for route in rs):
                continue
            verdict=solver.classify_alternatives(graph,claims,rs)
            if verdict.startswith("至少一路"):
                proved.add(family)
                added.append(family)
        month=FAMILY.get(prediction["格局"]["试选"])
        use=next(iter(proved)) if len(proved)==1 and month in proved else UNKNOWN
        result[name]={"族":sorted(proved),"新增族":sorted(added),"实验用神试选":use,
                      "限制":"仅无未知非边前提的所检局部路线；组存在假说联合蕴含，非全局成破"}
    return result



# R13d: function-level interference rather than total elemental dominance.
INTERFERENCE = (
    ("财克印","印生身"), ("偏印夺食","食神生财"), ("偏印夺食","食伤制杀"),
    ("食伤制杀","杀攻身"), ("比劫分财","财生官"), ("比劫分财","财生杀"),
    ("印制伤官","伤官生财"), ("印制伤官","伤官伤官星"),
    ("伤官伤官星","官克身"), ("伤官伤官星","官生印"),
)
def functional_interference(graph,model):
    """H7a: exact witness overlap; H7b: shared functional pool hypothesis.

    Both group occurrences are existential. A necessary shared witness is
    identifiable only if every possible pair shares its middle occurrence.
    H7b instead predicts disturbance when at least one shared role-carrier is
    possible, on the hypothesis that the role pool is coupled. It deliberately
    does NOT infer total cessation, target destruction or final adversity.
    """
    groups={}
    for e in graph["潜在关系"]:
        groups.setdefault(e["关系"],[]).append(e)
    rows=[]
    for attack,fn in INTERFERENCE:
        a,b=groups.get(attack,[]),groups.get(fn,[])
        targets={e["目标"] for e in a}
        sources={e["源"] for e in b}
        shared=targets & sources
        if not shared:
            state="无共享功能结构"
        elif model.get(attack)!=EFFECTIVE or model.get(fn)!=EFFECTIVE:
            state=UNKNOWN
        elif len(targets)==len(sources)==len(shared)==1:
            state="共享载体必然"
        else:
            state="共享载体可能非必然"
        pool=("实验功能受扰" if state in ("共享载体必然","共享载体可能非必然") else
              "无共享功能结构" if state=="无共享功能结构" else UNKNOWN)
        rows.append({"攻击":attack,"功能":fn,"H7a":state,"H7b":pool,
                     "攻击目标数":len(targets),"功能源数":len(sources),"共享载体数":len(shared),
                     "完全阻断":UNKNOWN,"全局喜忌":UNKNOWN,
                     "依据":"H7a存在量词逻辑；H7b原创共享功能池；A印绶、倒食篇"})
    return rows

def scoped_positive_projection(graph, model, claimed_edges):
    """Post-hoc comparison only: full group existence vs a narrower label.
    If every witness of any asserted group is in the claimed union, the
    existential label follows. Otherwise it may be compatible but not proved.
    No negative edge claim is made by an insufficient/unknown group.
    """
    wanted={tuple(e) for e in claimed_edges}
    groups={}
    for e in graph["潜在关系"]:
        groups.setdefault(e["关系"],set()).add((e["源"],e["目标"],e["关系"]))
    if not wanted or not wanted <= set().union(*groups.values()):
        raise ValueError("invalid scoped positive label")
    active=[es for t,es in groups.items() if model.get(t)==EFFECTIVE]
    if any(es<=wanted for es in active):
        return "蕴含"
    if any(es & wanted for es in active):
        return "仅相容未蕴含"
    return "未作该组正断"



# R13e. Explicit experimental possible-world mechanics, not strict facts.
# A function is (source occurrence, outgoing relation type), not an element.
DIRECTIONAL_BLOCK = dict()
for _a,_b in INTERFERENCE + (
    ("财克印","偏印夺食"), ("财克印","印制伤官"),
    ("比劫分财","财克印"), ("印制伤官","食伤制杀"),
    ("食神克官候选","官克身"), ("食神克官候选","官生印"),
):
    DIRECTIONAL_BLOCK.setdefault(_a,set()).add(_b)

WORLD_MODELS=("H8","H9","H10")
WORLD_TYPES = {"财生官","财生杀","财克印","印生身","食神生财","伤官生财",
               "食伤制杀","官克身","杀攻身","官生印","杀生印","比劫分财","比劫助身",
               "偏印夺食","伤官伤官星","印制伤官","食神克官候选","财耗身","食伤泄身"}

def grounded_functions(eligible, attacks):
    """Grounded labelling: no arbitrary winner in a mutually dependent cycle."""
    eligible=set(eligible)
    attackers={f:set() for f in eligible}
    for a,b in attacks:
        if a in eligible and b in eligible:
            attackers[b].add(a)
    yes,no=set(),set()
    while True:
        y={f for f in eligible-yes-no if attackers[f]<=no}
        n={f for f in eligible-yes-no if attackers[f]&yes}
        if not y and not n:
            break
        assert not y&n
        yes.update(y); no.update(n)
    return yes,no,eligible-yes-no

def function_worlds(graph, pred):
    """Three competing strong hypotheses about causal interference.
    H8: full source-pool activation baseline; H9: one initial synchronous
    attack round with lasting suppression; H10: grounded counterattack/rescue.
    All three assume every edge of an active source function is effective.
    No anchor -> inactive is also a strong assumption, not an original rule.
    Other relations (notably 合杀) remain unknown. No facts enter strict model.
    """
    ns={n["id"]:n for n in graph["载体"]}
    edges=[e for e in graph["潜在关系"] if e["关系"] in WORLD_TYPES]
    funcs={(e["源"],e["关系"]) for e in edges}
    anchored=set(pred["五行锚定"])
    eligible={f for f in funcs if element(ns[f[0]]) in anchored}
    attacks=set()
    for e in edges:
        for fn in DIRECTIONAL_BLOCK.get(e["关系"],()):
            a,b=(e["源"],e["关系"]),(e["目标"],fn)
            if a in eligible and b in eligible:
                attacks.add((a,b))
    blocked={b for _,b in attacks}
    y,n,u=grounded_functions(eligible,attacks)
    worlds={"H8":(eligible,set(),set()),"H9":(eligible-blocked,blocked,set()),"H10":(y,n,u)}
    out={}
    for m,(yes,no,unknown) in worlds.items():
        no=no|(funcs-eligible)
        assumptions=[{"边":[e["源"],e["目标"],e["关系"]],
                      "状态":"有效" if (e["源"],e["关系"]) in yes else "失效",
                      "理由":m+" 实验功能世界（非原典事实）"}
                     for e in edges if (e["源"],e["关系"]) in yes|no]
        out[m]={"边假设":assumptions,"有效功能":[list(x) for x in sorted(yes)],
                "失效功能":[list(x) for x in sorted(no)],"循环未决":[list(x) for x in sorted(unknown)],
                "无锚功能":[list(x) for x in sorted(funcs-eligible)],
                "攻击对数":len(attacks),"一次受压后恢复":[list(x) for x in sorted(yes&blocked)] if m=="H10" else [],
                "依据":"H8源池全边；H9一次攻击；H10逐轮反制、无根据循环弃权"}
    return out

def body_from_world(graph,world):
    """X6: unopposed functional support/pressure, not net strength score."""
    a={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    support={"印生身","比劫助身"}
    pressure={"官克身","杀攻身","财耗身","食伤泄身"}
    states={k:[a.get((e["源"],e["目标"],e["关系"]),UNKNOWN)
               for e in graph["潜在关系"] if e["关系"] in ts]
            for k,ts in (("扶",support),("压",pressure))}
    y,z=states["扶"],states["压"]
    result=("实验旺" if "有效" in y and all(x=="失效" for x in z) else
            "实验弱" if "有效" in z and all(x=="失效" for x in y) else UNKNOWN)
    return {"结果":result,"扶压状态":states,"依据":"X6单向实际功能假说；未涉及根的独立效力"}

# Only direction relative to a chosen experimental use, not total elemental 喜忌.
USE_DIRECTION={
    "财":({"食神生财","伤官生财"},{"比劫分财"}),
    "印":({"印生身"},{"财克印"}),
    "官":({"财生官"},{"伤官伤官星","食神克官候选"}),
    "食神":({"食神生财"},{"偏印夺食"}),
}

def world_use(chart,graph,pred,world):
    """Run existing route checks with explicit experimental facts.
    X4a: monthly family with at least one intact tested route.
    X4b: exactly one intact tested family, including non-month ones.
    Neither treats route completeness as exhaustive global 成破.
    """
    from . import use_candidates, alternative_use
    body=body_from_world(graph,world)
    strength={"实验旺":"身旺","实验弱":"身弱"}.get(body["结果"])
    old=use_candidates.compare(graph,strength=strength,assumptions=world["边假设"])
    new=alternative_use.inspect(graph,assumptions=world["边假设"])
    families={f:dict(v) for f,v in old["六格路线汇总"].items()}
    for family,key in (("财","直接任财路线"),("官","印护官路线")):
        for route in new[key]:
            status=route["状态"]
            field={"所检条件满足":"满足路线数","待证":"待证路线数","局部受阻":"受阻路线数"}[status]
            families[family][field]+=1
    intact=sorted(f for f,v in families.items() if v["满足路线数"])
    monthly=FAMILY.get(pred["格局"]["试选"])
    x4a=monthly if monthly in intact else UNKNOWN
    x4b=intact[0] if len(intact)==1 else UNKNOWN
    m=families.get(monthly,{})
    state=("实验局部成立" if monthly in intact else
           "实验所检路线均受阻" if m.get("受阻路线数") and not m.get("待证路线数") else UNKNOWN)
    # An optional, narrow trial of 财/印 choice from A L2585; '俱彰' is a
    # visible three-role assumption, not just arbitrary hidden coexistence.
    shown={n["十神"] for n in graph["载体"] if n["where"]=="stem"}
    triad=bool(shown&{"正财","偏财"} and shown&{"正印","偏印"} and "伤官" in shown)
    x7=("财" if strength=="身旺" else "印") if triad and strength else UNKNOWN
    directions={}
    for name,use in (("X4a",x4a),("X4b",x4b),("X7",x7)):
        if use not in USE_DIRECTION:
            continue
        good,bad=USE_DIRECTION[use]
        directions[name]={"取用":use,"喜功能":sorted(good),"忌功能":sorted(bad),
                          "依据":"A L4837–4847及各格生扶语境；仅相对所选功能，非全局五行喜忌"}
    return {"旺衰":body,"完整所检路线族":intact,"逐族":families,
            "月令族":monthly,"月令局部成破":state,"X4a月令取用试选":x4a,
            "X4b唯一取用试选":x4b,"X7俱彰取舍":x7,"相对喜忌":directions,
            "全局成破":UNKNOWN,"全局喜忌":UNKNOWN,
            "限制":"世界假说强投影；任财、得时、制杀轻重和合杀未补；所检路线非全体取法"}



# R13f: distinguish text-scoped hard blocking from generic interference.
SCOPED_MODELS=("H11","H12","H13")
GENERATIVE_FUNCTIONS={"财生官","财生杀","食神生财","伤官生财","印生身",
                      "官生印","杀生印","比劫助身"}

def scoped_worlds(chart,graph,pred,baseline):
    """H11: strict-scope blocking hypothesis, no automatic rescue.
    H12: rival automatic rescue by any initially active 戊 attacking the
    *same* 壬 occurrence (A L1577 tested against L460).
    H13: recognize uncertain rescue and generic soft interference;
    occurrence of attack does not imply sufficient downstream destruction.
    H8 source activation is reused only as experimental starting assumption.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    initial={tuple(a["边"]):a["状态"] for a in baseline["边假设"]}
    def active(e):
        return initial.get((e["源"],e["目标"],e["关系"]))=="有效"
    hard={}
    rescue={}
    if chart["day_master"]["stem"]=="甲":
        for e in es:
            if e["关系"]!="偏印夺食" or not active(e):
                continue
            a,b=ns[e["源"]],ns[e["目标"]]
            if (a["stem"],b["stem"])!=("壬","丙"):
                continue
            f=(b["id"],"食神生财")
            hard.setdefault(f,set()).add(a["id"])
            for k in es:
                if k["关系"]=="财克印" and k["目标"]==a["id"] and ns[k["源"]]["stem"]=="戊" and active(k):
                    rescue.setdefault(a["id"],set()).add(k["源"])
    soft=set()
    for e in es:
        if active(e):
            soft.update((e["目标"],fn) for fn in DIRECTIONAL_BLOCK.get(e["关系"],())
                        if fn in GENERATIVE_FUNCTIONS)
    out={}
    for m in SCOPED_MODELS:
        assumptions=[]
        decisions={}
        for a in baseline["边假设"]:
            f=(a["边"][0],a["边"][2])
            v=a["状态"]
            if v=="有效":
                attackers=hard.get(f,set())
                if attackers:
                    all_rescued=all(rescue.get(i) for i in attackers)
                    if m=="H11":
                        v="失效"
                    elif m=="H12":
                        v="有效" if all_rescued else "失效"
                    else:
                        v=UNKNOWN if all_rescued else "失效"
                elif m=="H13" and f in soft:
                    v=UNKNOWN
            decisions[f]=v
            if v!=UNKNOWN:
                assumptions.append({**a,"状态":v,"理由":m+"：限定功能阻断/救援假说"})
        out[m]={"边假设":assumptions,"有效功能":[list(f) for f,v in sorted(decisions.items()) if v=="有效"],
                "失效功能":[list(f) for f,v in sorted(decisions.items()) if v=="失效"],
                "循环未决":[],"功能受扰未决":[list(f) for f,v in sorted(decisions.items()) if v==UNKNOWN],
                "硬阻断候选":[{"功能":list(f),"攻击源":sorted(v),
                               "可救援":{i:sorted(rescue.get(i,[])) for i in sorted(v)}}
                              for f,v in sorted(hard.items())],
                "一次受压后恢复":[],"依据":"H11 A L704；H12 A L1577自动救援强读；H13竞争欠定；均实验",
                "限制":"不把财克印/比劫分财/制杀普遍转成下游失效；未解制伏轻重、合杀；H8全边激活仍为强假设"}
    return out



# R13g: intended use and ability to realize it are separate endpoints.
CAPACITY_MODELS=("C1","C2","C3")
PURPOSE_MODELS=("P1","P2","P3")
def capacity_experiment(chart, graph, world):
    """Qualitative competing operational reserve hypotheses, not global strength.
    C1: principal same-element branch root (naive binary comparator).
    C2: actual support from rooted source plus own rooted reserve; no-root
        and active load with no rooted support -> cannot. Remaining cases unknown.
    C3: C2 plus context: direct official/killer load in monthly principal role
        calls for independent print support before claiming capacity; a monthly
        support role with rooted support may substitute for own root.
    All operate on H11/H13 world assumptions, not text labels.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    states={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def active(e):
        return states.get((e["源"],e["目标"],e["关系"]))=="有效"
    dm=chart["day_master"]["element"]
    month=chart["pillars"][1]["branch_element"]
    wealth=relations.KE[dm]
    officer=next(k for k,v in relations.KE.items() if v==dm)
    if not any(element(n)==wealth for n in ns.values()):
        return {"适用":False,"模型":{m:"不适用" for m in CAPACITY_MODELS},"证据":{}}
    # Birth roots vs added luck roots are explicitly distinguishable.
    roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==dm]
    root_elems={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    supporting=[e for e in es if e["关系"] in ("印生身","比劫助身") and active(e)]
    rooted=[e for e in supporting if element(ns[e["源"]]) in root_elems]
    prints=[e for e in rooted if e["关系"]=="印生身"]
    # Only a direct load actually hypothesized active, not raw counts.
    loads=[e for e in es if e["关系"] in ("财耗身","官克身","杀攻身","食伤泄身") and active(e)]
    active_wealth=any(e["关系"]=="财耗身" for e in loads)
    monthly_pressure=month==officer and any(e["关系"] in ("官克身","杀攻身") for e in loads)
    seasonal_support=month==dm or relations.SHENG[month]==dm
    c1="能任财" if roots else "不能任财"
    c2=("能任财" if roots and rooted and active_wealth else
        "不能任财" if not roots and not rooted and active_wealth else UNKNOWN)
    c3=(UNKNOWN if c2=="能任财" and monthly_pressure and not prints else
        "能任财" if seasonal_support and prints and active_wealth else c2)
    return {"适用":True,"模型":{"C1":c1,"C2":c2,"C3":c3},
            "证据":{"自根":[n["稳定标识"] for n in roots],"有根实际生扶":[[e["源"],e["关系"]] for e in rooted],
                    "有根印生身":bool(prints),"月令生同":seasonal_support,
                    "月令官杀压力":monthly_pressure,"财耗有效":active_wealth},
            "依据":"A L418–426、452/456、480/482、1855；C1–C3均原创操作化假说",
            "限制":"不是身旺弱标签；无根/有根不自动证充分，月令不等于司权；印过旺及会局未处理"}

def purpose_experiment(chart,graph,pred,world):
    """P1: monthly principal role target (control).
    P2: purpose of output structure can be wealth; 官印/杀印 coupling possible.
    P3: same purposes with context-specific permission and distinct impairment.
    No number of edges/routes determines which goal is selected.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    a={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    def active(e):
        return a.get((e["源"],e["目标"],e["关系"]))=="有效"
    def selected(t, pred=lambda e:True):
        return [e for e in es if e["关系"]==t and active(e) and pred(e)]
    def group(t):
        return [e for e in es if e["关系"]==t]
    monthly=FAMILY.get(pred["格局"]["试选"])
    monthstem=FAMILY.get(chart["pillars"][1]["stem_ten_god"])
    # Monthly authority is natal only. Current phases may activate/deactivate
    # intended functions; no automatic transfer of pattern to luck pillar.
    output={"食神","伤官"}
    month_output=bool({monthly,monthstem}&output)
    gen=selected("食神生财")+selected("伤官生财")
    potential_gen=group("食神生财")+group("伤官生财")
    # Require actual source from natal monthly role, or natal exposed same
    # output type when the monthly principal is output; do not use case ID.
    monthly_gen=[e for e in gen if ns[e["源"]]["position"]=="月" or
                 (monthly in output and ns[e["源"]]["position"] in ("年","时")
                  and ns[e["源"]]["where"]=="stem")]
    monthly_potential=[e for e in potential_gen if ns[e["源"]]["position"]=="月" or
                 (monthly in output and ns[e["源"]]["position"] in ("年","时")
                  and ns[e["源"]]["where"]=="stem")]
    cap=capacity_experiment(chart,graph,world)
    targets={m:[] for m in PURPOSE_MODELS}
    if monthly:
        targets["P1"]=[monthly]
    targets["P2"]=list(targets["P1"])
    targets["P3"]=list(targets["P1"])
    if month_output and monthly_potential:
        targets["P2"]=["财"]
        targets["P3"]=["财"] # intended use persists even during damage
    # A L1892: named directional dependency. Only make a joint prediction
    # when an exact same印 occurrence actually receives 官 and supports 身.
    print_sources={e["源"] for e in selected("印生身")}
    office_print=selected("官生印",lambda e:e["目标"] in print_sources)
    killer_print=selected("杀生印",lambda e:e["目标"] in print_sources)
    if monthly=="印":
        if office_print:
            targets["P2"]=["印","官"]
            targets["P3"]=["印","官"]
    # P3: if only killer-to-print chain exists, retain 印 as goal; killer
    # remains a supporting function, not automatically a second 用神.
    p3=targets["P3"]
    actual=UNKNOWN
    guard=[]
    if p3==["财"]:
        if cap["模型"]["C3"]=="不能任财":
            actual="实验承受受阻"
        elif month_output and not monthly_gen and monthly_potential and all(
                a.get((e["源"],e["目标"],e["关系"]))=="失效" for e in monthly_potential):
            actual="实验生成受阻"
        elif cap["模型"]["C3"]=="能任财" and (monthly_gen if month_output else selected("财耗身")):
            actual="实验可尝试实现"
        guard=["财分夺","党杀攻身","官伤冲突","实际得时"] # residual, not asserted absent
    elif p3 and p3[0]=="印":
        if selected("印生身"):
            actual="实验功能存在"
        if selected("财克印"):
            actual="实验功能受威胁"
        guard=["印损伤程度","救应实际效力","官杀混杂"]
    elif p3==["官"] and selected("财生官"):
        actual="实验功能存在"
        guard=["官伤","官杀竞争","承受能力"]
    # Direction relative to intended target even when capacity is absent.
    # This is a prospective local preference, not a global 喜忌 verdict.
    good,bad=set(),set()
    for f in p3:
        if f in USE_DIRECTION:
            g,b=USE_DIRECTION[f];good.update(g);bad.update(b)
    if p3==["财"] and month_output:
        bad.update(("偏印夺食","印制伤官"))
    if cap["模型"].get("C3")=="不能任财" and p3==["财"]:
        good.update(("印生身","比劫助身"))
    contested=good&bad
    return {"目标":targets,"承受":cap,"P3功能状态":actual,"待证全局条件":guard,
            "相对喜功能":sorted(good-contested),"相对忌功能":sorted(bad-contested),
            "相反功能":sorted(contested),"月令本气族":monthly,"月干族":monthstem,
            "月令食伤实际生财":bool(monthly_gen),"月令食伤生财结构":bool(monthly_potential),
            "官印生身路径":bool(office_print),"杀印生身路径":bool(killer_print),
            "依据":"A L1493/1882–1898 月令提纲；L295/460 食伤用财；L1855–1865 目标与实现分离",
            "限制":"P1–P3目标试选，P3不是已证成格或实际享用；不排除特殊格及其他读法；不把官印共用当普遍规则"}



# R13h: uncertainty-aware reserve and phase-specific preservation of purpose.
def capacity_uncertainty(chart,graph,world,capacity):
    """C4 repairs C3's negative inference from absence of active support.
    Unknown rooted support is not known ineffective. Positive C3 preserved
    only as a competing experimental assertion; no promotion to strict facts.
    """
    v=capacity["模型"]["C3"]
    if v!="不能任财":
        return {"结果":v,"未决有根生扶":[]}
    ns={n["id"]:n for n in graph["载体"]}
    root_elems={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    state={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    unresolved=[[e["源"],e["目标"],e["关系"]] for e in graph["潜在关系"]
                if e["关系"] in ("印生身","比劫助身") and element(ns[e["源"]]) in root_elems
                and state.get((e["源"],e["目标"],e["关系"]),UNKNOWN)==UNKNOWN]
    return {"结果":UNKNOWN if unresolved else v,"未决有根生扶":unresolved,
            "依据":"C4：未知有根扶身不能作为扶身失效"}

def capacity_grounding(chart,graph,world,cap4):
    """R14d C5/C6, appended beside frozen C4 (C4 itself not edited).
    C5a withdraws a positive 能任财 to 欠定 when there is no principal-qi
    self-root, some independently anchored direct attack is active and every
    possibly independent 印生身 source faces an active anchored 财克印.
    C5b states the same precondition as a negative 不能任财 trial; the two can
    disagree and are reported separately. C6: month-branch principal hidden is
    wealth (财), day stem in the month branch is at 病/死/墓/绝/胎 and there is
    no principal-qi self-root -> 不能任财 (A L456 无气; 定真论 财多身弱).
    Neither function feeds back into G6-G11 or into L16.
    """
    from . import changsheng
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    states={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    def state(e):return states.get((e["源"],e["目标"],e["关系"]),UNKNOWN)
    def active(e):return state(e)=="有效"
    def possible(e):return state(e)!="失效"
    dm=chart["day_master"]["element"];stem=chart["day_master"]["stem"]
    root_elems={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    def independent(n):return anchor(n) and element(n) in root_elems
    body=next(n["id"] for n in ns.values() if n["十神"]=="日主")
    principal_roots=[n for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==dm]
    strong_active=[e for e in es if e["目标"]==body and e["关系"] in ("官克身","杀攻身")
                   and active(e) and independent(ns[e["源"]])]
    print_rows=[]
    for p in es:
        if p["目标"]==body and p["关系"]=="印生身" and possible(p) and independent(ns[p["源"]]):
            attacks=[e for e in es if e["目标"]==p["源"] and e["关系"]=="财克印" and active(e) and anchor(ns[e["源"]])]
            print_rows.append({"印生身":[p["源"],p["目标"],"印生身"],"锚定财克印":len(attacks)})
    cond5=not principal_roots and bool(strong_active) and bool(print_rows) and all(x["锚定财克印"] for x in print_rows)
    c4=cap4["结果"]
    month=chart["pillars"][1]["branch"]
    wealth=relations.KE[dm]
    month_wealth=any(n["position"]=="月" and n["where"]=="hidden" and n["qi"]=="本气" and element(n)==wealth for n in ns.values())
    stage=changsheng.stage(stem,month)[0]
    cond6=month_wealth and stage in ("病","死","墓","绝","胎") and not principal_roots
    return {"C4":c4,
            "C5a":UNKNOWN if cond5 and c4=="能任财" else c4,
            "C5b":"不能任财" if cond5 and c4=="能任财" else c4,
            "C6":"不能任财" if cond6 else c4,
            "C5接地条件":cond5,"C6无气财旺条件":cond6,
            "无本气自根":not principal_roots,"独立强攻有效数":len(strong_active),
            "独立印生身":print_rows,"日干月十二运":stage,"月支本气为财":month_wealth,
            "依据":"R14d C5/C6；A L456 无气/财旺生鬼、L1022；定真论评注（未核影印）",
            "限制":"C5a/C5b/C6为实验假说，只从C4正断分叉；不把C4正断当充分；不改C1-C4与严格模型。"}

def integrity_rules(current, prior_attacks, current_attacks):
    """current: core stable source -> (relation, state).
    Attacks: sets of (stable attacker, stable core source, relation).
    D1 any core survives; D2 any known core loss or new active attacker;
    D3 role substitution and new attack-type test (copies not sufficient).
    Returns damage/continuity/unknown relative to the original core, not luck.
    """
    if not current:
        return {m:UNKNOWN for m in ("D1","D2","D3")}
    values=[v for _,v in current.values()]
    new=current_attacks-prior_attacks
    old_types={(current[s][0],t) for _,s,t in prior_attacks if s in current}
    new_types={(current[s][0],t) for _,s,t in current_attacks if s in current}-old_types
    groups={}
    for role,v in current.values():
        groups.setdefault(role,[]).append(v)
    d1="存续" if "有效" in values else "受损" if all(v=="失效" for v in values) else UNKNOWN
    d2="受损" if "失效" in values or new else "存续" if all(v=="有效" for v in values) else UNKNOWN
    d3=("受损" if new_types or any(all(v=="失效" for v in vs) for vs in groups.values()) else
        "存续" if all("有效" in vs for vs in groups.values()) else UNKNOWN)
    return {"D1":d1,"D2":d2,"D3":d3}

def goal_integrity(natal_graph,natal_world,natal_purpose,graph,world):
    """Compare original active source functions, not unstable graph IDs.
    Only food/output->wealth and monthly print->body are covered.
    The same source may generate a different target of its relation in a
    later phase; D1 and D3 hypothesize different replacement permissions.
    Attacks on unrelated carriers are not treated as damage to this core.
    """
    targets=natal_purpose["目标"]["P3"]
    if targets==["财"] and natal_purpose["月令食伤生财结构"]:
        roles={"食神生财","伤官生财"}
        attacks={"偏印夺食","印制伤官"}
        def eligible(n):
            return n["position"]=="月" or (natal_purpose["月令本气族"] in ("食神","伤官")
                    and n["position"] in ("年","时") and n["where"]=="stem")
    elif "印" in targets and natal_purpose["月令本气族"]=="印":
        roles={"印生身"}
        attacks={"财克印"}
        def eligible(n):
            return n["position"]=="月"
    else:
        return {"目标":targets,"模型":{m:UNKNOWN for m in ("D1","D2","D3")},"适用":False}
    def extract(g,w):
        ns={n["id"]:n for n in g["载体"]}
        stable={i:tuple(n["稳定标识"]) for i,n in ns.items()}
        state={tuple(a["边"]):a["状态"] for a in w["边假设"]}
        functions={}
        incoming=set()
        for e in g["潜在关系"]:
            v=state.get((e["源"],e["目标"],e["关系"]),UNKNOWN)
            src,dst=stable[e["源"]],stable[e["目标"]]
            if e["关系"] in roles:
                functions.setdefault((src,e["关系"]),[]).append(v)
            if e["关系"] in attacks and v=="有效":
                incoming.add((src,dst,e["关系"]))
        return ns,functions,incoming
    ns,before,ba=extract(natal_graph,natal_world)
    _,after,aa=extract(graph,world)
    core={(tuple(n["稳定标识"]),role) for n in ns.values() if eligible(n)
          for role in roles if "有效" in before.get((tuple(n["稳定标识"]),role),[])}
    current={}
    for src,role in core:
        vs=after.get((src,role),[])
        state="有效" if "有效" in vs else "失效" if vs and all(v=="失效" for v in vs) else UNKNOWN
        # For these two supported function families each source has exactly one role.
        if src in current and current[src][0]!=role:
            raise ValueError("ambiguous source role")
        current[src]=(role,state)
    ba={a for a in ba if a[1] in current}
    aa={a for a in aa if a[1] in current}
    return {"目标":targets,"适用":True,"模型":integrity_rules(current,ba,aa),
            "原核心状态":[{"载体":list(src),"功能":role,"状态":v} for src,(role,v) in sorted(current.items(),key=str)],
            "新增攻击":[[list(a),list(b),t] for a,b,t in sorted(aa-ba,key=str)],
            "依据":"A L460/667/756；D1可替代、D2关键源及新增攻击、D3同类功能可替代",
            "限制":"攻击发生仅预测受损风险，不代表完全阻断；D1存续不等于无损；不判最终吉凶"}

def reselect_purpose(natal_purpose,graph,purpose,cap4):
    """P4 trial: natal print goal can switch toward wealth during wealth
    principal luck only with an independent same-element natal reserve.
    This is a strong scoped hypothesis, not a universal original rule.
    """
    target=list(natal_purpose["目标"]["P3"])
    if "印" not in target or natal_purpose["月令本气族"]!="印":
        return {"目标":target,"切换":False}
    luck_wealth=any(n["position"]=="大运" and n["where"]=="hidden" and n["qi"]=="本气"
                    and n["十神"] in W for n in graph["载体"])
    natal_root=any(x[0] in ("年","月","日","时") for x in purpose["承受"]["证据"].get("自根",[]))
    switch=luck_wealth and natal_root and cap4["结果"]=="能任财"
    return {"目标":["财"] if switch else target,"切换":switch,
            "证据":{"财乡大运":luck_wealth,"原局自根":natal_root,"任财C4":cap4["结果"]},
            "依据":"A L699 印重财乡福；R11U-06弃印就财；原创限定切换假说",
            "限制":"是否主用转换仍待验证，不以财富吉凶代替原文取用"}



# R13i: compose the separate predictions without replacing their provenance.
def integrate_goal(purpose,cap4,integrity,reselection):
    """Single auditable stage endpoint, retaining separate axes.
    D1 is continuity, not a competing proof of absence of damage.
    D2/D3 concurrence is model agreement, not independent textual proof.
    A new goal must not inherit integrity or preference evidence of an old one.
    """
    target=list(reselection["目标"])
    alternatives=list(purpose["目标"]["P3"])
    ds=integrity["模型"]
    continuity=ds["D1"]
    damage=("受损" if ds["D2"]==ds["D3"]=="受损" else
            "未见新增损伤" if ds["D2"]==ds["D3"]=="存续" else UNKNOWN)
    capacity=cap4["结果"] if "财" in target else "未评价该目标承受"
    original_state=purpose["P3功能状态"]
    if not target:
        result=UNKNOWN
    elif reselection["切换"]:
        result="实验改取待证"
    elif damage=="受损":
        result="实验原功能受损"
    elif target==["财"] and capacity=="不能任财":
        result="实验承受受阻"
    elif target==["财"] and original_state=="实验承受受阻" and capacity==UNKNOWN:
        result="承受未决"
    elif original_state=="实验可尝试实现" and damage=="未见新增损伤" and capacity=="能任财":
        result="实验可用候选"
    elif original_state=="实验可尝试实现":
        result="实验功能候选，完整性未证"
    else:
        result=original_state
    # Do not emit the former target's relative directions after a switch
    # or after the two target readings disagree.
    same=target==alternatives and not reselection["切换"]
    directions={"喜功能":purpose["相对喜功能"],"忌功能":purpose["相对忌功能"],
                "相反功能":purpose["相反功能"]} if same else {
                    "喜功能":[],"忌功能":[],"相反功能":[]}
    if same and target==["财"] and capacity==UNKNOWN and purpose["承受"]["模型"]["C3"]=="不能任财":
        # C4 explicitly withdrew the negative premise used for adding
        # these two directional preferences in P3.
        directions["喜功能"]=[f for f in directions["喜功能"] if f not in ("印生身","比劫助身")]
    return {"目标试选":target,"当前重新试选":alternatives,"目标分歧":target!=alternatives,
            "承受":capacity,"原功能存续":continuity,"原功能损伤":damage,
            "原始P3状态":original_state,"阶段功能结论":result,"相对功能方向":directions,
            "全局成破":UNKNOWN,"全局用神":UNKNOWN,"全局喜忌":UNKNOWN,
            "依据":"R13g/h各独立实验维度合成；D1存续不等于完好；C4修正未知；P4切换不继承旧功能",
            "限制":"仍为已见构造的实验端点，不是全局裁决或现实预测"}



# R13j: a shared control budget, not one full resource copy per edge.
DEGREE_MODELS=("Q1","Q2","Q3")
# Fixed a priori sensitivity grid, not fitted to classical outcomes.
DEGREE_GRID=tuple((hidden,season,feed,lower,upper) for hidden in (0.25,0.5,1.0)
                  for season in (1.0,1.5,2.0) for feed in (0.0,0.5)
                  for lower,upper in ((0.5,2.0),(0.75,1.5)))
def degree_bin(ratio,lower,upper):
    if ratio==0: return "无有效制伏"
    if ratio<lower: return "有制但不足"
    if ratio>upper: return "太过"
    return "得宜"

def killer_degree(chart,graph,world):
    """Q1 occurrence-count baseline, Q2 seasonal/feed weighted ratio,
    Q3 robust agreement across 36 predeclared settings + unknown-edge bounds.
    Shared controllers and feeding sources are counted once, not once per edge.
    Both quantities are hypothesis units, never actual qi measurement.
    """
    ns={n["id"]:n for n in graph["载体"]}
    state={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    es=graph["潜在关系"]
    ks={i for i,n in ns.items() if n["十神"]=="偏官"}
    if not ks:
        return {"适用":False,"模型":{m:"不适用" for m in DEGREE_MODELS},"逐杀投影":{}}
    month=chart["pillars"][1]["branch_element"]
    def ids(t,possible):
        return {e["源"] for e in es if e["关系"]==t and e["目标"] in ks and
                (state.get((e["源"],e["目标"],t),UNKNOWN) in ("有效",UNKNOWN) if possible else
                 state.get((e["源"],e["目标"],t))=="有效")}
    cmin,cmax=ids("食伤制杀",False),ids("食伤制杀",True)
    fmin,fmax=ids("财生杀",False),ids("财生杀",True)
    def mass(i,hidden,season):
        n=ns[i]; e=element(n)
        v=1.0 if anchor(n) else hidden
        return v*(season if e==month else (1+(season-1)/2) if relations.SHENG[month]==e else 1)
    def ratio(cs,fs,hidden,season,feed):
        m=lambda ss:sum(mass(i,hidden,season) for i in ss)
        return m(cs)/(m(ks)+feed*m(fs))
    q1=degree_bin(len(cmin)/len(ks),0.5,2.0) if cmin==cmax else UNKNOWN
    q2=degree_bin(ratio(cmin,fmin,0.5,1.5,0.5),0.5,2.0) if cmin==cmax and fmin==fmax else UNKNOWN
    ranges=[]; bins=set()
    for hidden,season,feed,lo,hi in DEGREE_GRID:
        low=ratio(cmin,fmax,hidden,season,feed)
        high=ratio(cmax,fmin,hidden,season,feed)
        ranges.append((low,high))
        # Map a continuous interval to every touched ordinal bin.
        for x in (low,high):
            bins.add(degree_bin(x,lo,hi))
        if low==0<high: bins.add("有制但不足")
        if high>=lo and low<=hi: bins.add("得宜")
    q3=next(iter(bins)) if len(bins)==1 else UNKNOWN
    models={"Q1":q1,"Q2":q2,"Q3":q3}
    # Experimental allocation convention: proportional target capacity.
    # A pooled value is NEVER a strict per-killer inference. Positive
    # allocation requires direct active control for the particular carrier.
    per={}
    for m,v in models.items():
        per[m]={i:v for i in sorted(ks) if v not in (UNKNOWN,"无有效制伏") and any(
             e["目标"]==i and e["关系"]=="食伤制杀" and state.get((e["源"],i,e["关系"]))=="有效" for e in es)}
    return {"适用":True,"模型":models,"逐杀投影":per,"杀载体数":len(ks),
            "确定制神数":len(cmin),"可能制神数":len(cmax),"确定生杀源数":len(fmin),"可能生杀源数":len(fmax),
            "Q3比例区间":[min(x[0] for x in ranges),max(x[1] for x in ranges)],"Q3可能程度":sorted(bins),
            "Q3逐参数区间":[list(x) for x in ranges],"参数组合":len(DEGREE_GRID),"依据":"A L543/547/588/594；原创无重复资源配额与区间敏感性",
            "限制":"Q1/Q2任意未拟合阈值为对照；Q3只在设定参数族内稳健；食伤克制不含合杀/化杀/刃；比例非全局成破"}

def degree_routes(chart,graph,pred,world,degree,capacity):
    """Pass new experimental predicates to the existing conditional checker.
    Isolate adequacy contribution from independently estimated wealth capacity.
    """
    from . import use_candidates
    strength={"实验旺":"身旺","实验弱":"身弱"}.get(body_from_world(graph,world)["结果"])
    cap=capacity["结果"]
    cap=cap if cap in ("能任财","不能任财") else None
    def run(adequacy=None,wealth=None):
        return use_candidates.compare(graph,strength=strength,assumptions=world["边假设"],
                                      adequacy=adequacy,wealth_capacity=wealth)["六格路线汇总"]
    baseline=run()
    out={"原路线":baseline,"任财传入":run(wealth=cap)}
    for m in DEGREE_MODELS:
        out[m]=run(degree.get("逐杀投影",{}).get(m),cap)
    return out



# R13k: separate access to a remedy from the magnitude after access.
ACCESS_MODELS=("A1","A2","A3")
def control_access(chart,graph,world):
    """Only modifies experimental 食伤制杀 states.
    A1 retains pooled H11/H13 activation.
    A2 requires source access: visible channel, monthly main controller,
       or same-element visible carrier.
    A3 adds independent principal/visible source generating the controller;
       the day master alone is excluded from this independent supply.
    These are strong hypotheses, not strict effects. Hidden-only remedies
    with visible same-element carriers remain possible. No control gate
    is applied to other types, and 合杀 remains independent.
    """
    ns={n["id"]:n for n in graph["载体"]}
    vis={element(n) for n in ns.values() if n["where"]=="stem" and n["十神"]!="日主"}
    indep={element(n) for n in ns.values() if anchor(n) and n["十神"]!="日主"}
    supplied={relations.SHENG[x] for x in indep}
    monthly=chart["pillars"][1]["branch_element"]
    rows={}
    for m in ACCESS_MODELS:
        assumptions=[]; withheld=[]
        for a in world["边假设"]:
            if a["边"][2]=="食伤制杀" and a["状态"]=="有效":
                n=ns[a["边"][0]]
                accessible=element(n) in vis or element(n)==monthly or (m=="A3" and element(n) in supplied)
                if m!="A1" and not accessible:
                    assumptions.append({**a,"状态":"失效","理由":m+"：实验制神未获接入"})
                    withheld.append(a["边"])
                    continue
            assumptions.append(a)
        rows[m]={"边假设":assumptions,"未接入制杀边":withheld,
                 "依据":"A1原世界；A2可接入通道；A3独立生源；均属假说"}
    return rows

def burden_experiment(chart,graph,world):
    """Compare whole-body reserve against distinct demands without assuming
    that the same supportive resource can separately pay every demand.
    B1 simultaneous sum, B2 largest load only, B3 interval agreement.
    Separate whole-body strength proxy and financial capacity output.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    a={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    month=chart["pillars"][1]["branch_element"]
    body=next(n["id"] for n in ns.values() if n["十神"]=="日主")
    support=("印生身","比劫助身")
    types=("财耗身","食伤泄身","官克身","杀攻身")
    def sources(ts,possible):
        return {e["源"] for e in es if e["目标"]==body and e["关系"] in ts and
                (a.get((e["源"],e["目标"],e["关系"]),UNKNOWN) in ("有效",UNKNOWN) if possible else
                 a.get((e["源"],e["目标"],e["关系"]))=="有效")}
    s0,s1=sources(support,False),sources(support,True)
    p0,p1={t:sources((t,),False) for t in types},{t:sources((t,),True) for t in types}
    wealth_exists=any(e["关系"]=="财耗身" for e in es)
    def measures(ss,ps,hidden,season,independent,mode):
        def mass(i):
            n=ns[i]; e=element(n)
            v=1.0 if anchor(n) else hidden
            return v*(season if e==month else 1+(season-1)/2 if relations.SHENG[month]==e else 1)
        reserve=mass(body)+sum(mass(i)*(independent if ns[i]["十神"] in I else 1) for i in ss)
        # The pressure groups are disjoint by ten-god role.
        costs={t:sum(mass(i) for i in v) for t,v in ps.items()}
        demand=sum(costs.values()) if mode=="sum" else max(costs.values())
        other=sum(v for t,v in costs.items() if t!="财耗身") if mode=="sum" else max(v for t,v in costs.items() if t!="财耗身")
        return reserve,demand,costs["财耗身"],other
    # Body ratio is a numerical proxy. Wealth capacity after other load
    # is a separate prediction, even when outputs happen to agree.
    def classify(res,load,wealth,other,slack):
        strong="旺" if res>load*(1+slack) else "弱" if res*(1+slack)<load else UNKNOWN
        cap=("不适用" if not wealth_exists else UNKNOWN if wealth==0 else
             "能任财" if res-other>=wealth*(1+slack) else "不能任财" if res-other<wealth/(1+slack) else UNKNOWN)
        return strong,cap
    def fixed(mode):
        if s0!=s1 or p0!=p1:return UNKNOWN,UNKNOWN if wealth_exists else "不适用"
        return classify(*measures(s0,p0,.5,1.5,.5,mode),.25)
    b1,b2=fixed("sum"),fixed("max")
    poss=set(); capset=set()
    # Bound reserve/demand separately, evaluate threshold inequalities
    # on extremal combinations; no unknown edge assumed inactive.
    for hidden in (.25,.5,1):
        for season in (1,1.5,2):
            for independent in (.5,1):
                for mode in ("sum","max"):
                    a0=measures(s0,p0,hidden,season,independent,mode)
                    a1=measures(s1,p1,hidden,season,independent,mode)
                    for reserve in (a0[0],a1[0]):
                        for load in (a0[1],a1[1]):
                            for wealth in (a0[2],a1[2]):
                                for other in (a0[3],a1[3]):
                                    q,c=classify(reserve,load,wealth,other,.25)
                                    poss.add(q);capset.add(c)
    b3=(next(iter(poss)) if len(poss)==1 else UNKNOWN,next(iter(capset)) if len(capset)==1 else UNKNOWN)
    return {"模型":{m:{"旺衰":x[0],"任财":x[1]} for m,x in zip(("B1","B2","B3"),(b1,b2,b3))},
            "B3可能旺衰":sorted(poss),"B3可能任财":sorted(capset),
            "依据":"A L420/434/482/1855；原创共享承载、总需求与最大需求模型",
            "限制":"数值是假说单位；不是实际气量；B3保守端点测试，未证明中间状态独立可达；未包含合化/司权"}



# R13l: exact matching competition, distinct from quantitative 制伏.
COMBINATION_MODELS=("J1","J2","J3")
def matching_size(edges):
    """Cardinality of a maximum matching in a small five-combination graph.
    General undirected matching by exact vertex recursion; four natal stems
    plus at most two phase stems and existing scoped hidden carriers.
    No graph-order tie breaker is used as a prediction.
    """
    from functools import lru_cache
    from collections import defaultdict
    adj=defaultdict(set)
    for a,b in edges:
        if a==b:raise ValueError("self pair")
        adj[a].add(b);adj[b].add(a)
    @lru_cache(None)
    def f(vs):
        if not vs:return 0
        a=min(vs);remaining=vs-{a}
        return max([f(remaining)]+[1+f(remaining-{b}) for b in adj[a]&remaining])
    return f(frozenset(adj))

def matching_status(edges):
    pairs={tuple(sorted(e)) for e in edges}
    optimum=matching_size(pairs)
    out={}
    for a,b in sorted(pairs):
        p=(a,b)
        forced=matching_size(pairs-{p})<optimum
        possible=1+matching_size({e for e in pairs if a not in e and b not in e})==optimum
        out[p]="有效" if forced else UNKNOWN if possible else "失效"
    return optimum,out

def combination_worlds(graph):
    """J1 every scoped combination active; J2 exclusive maximum matching
    among scoped 合杀; J3 competition with all visible five-combinations.
    All three are strong counterfactual models, not classical facts.
    Pair state is independent of attack, transformation and useful function.
    """
    from itertools import combinations
    ns={n["id"]:n for n in graph["载体"]}
    edges=[e for e in graph["潜在关系"] if e["关系"]=="合杀"]
    pairs={tuple(sorted((e["源"],e["目标"]))) for e in edges}
    visible=[n for n in ns.values() if n["where"]=="stem"]
    legal={frozenset(s) for s in ("甲己","乙庚","丙辛","丁壬","戊癸")}
    all_pairs=pairs|{tuple(sorted((a["id"],b["id"]))) for a,b in combinations(visible,2)
                     if frozenset((a["stem"],b["stem"])) in legal}
    results={}
    for m,ps in (("J1",pairs),("J2",pairs),("J3",all_pairs)):
        size,states=matching_status(ps)
        if m=="J1":states={p:"有效" for p in ps}
        claims=[]
        for e in edges:
            key=tuple(sorted((e["源"],e["目标"])))
            v=states[key]
            if v!=UNKNOWN:
                claims.append({"边":[e["源"],e["目标"],"合杀"],"状态":v,
                               "理由":m+" 实验配对假说"})
        results[m]={"边假设":claims,"所有配对":[list(p) for p in sorted(ps)],
                    "配对状态":[{"载体":list(p),"状态":v} for p,v in sorted(states.items())],
                    "最大配对数":size,"合杀候选数":len(edges),
                    "有效合杀数":sum(a["状态"]=="有效" for a in claims),
                    "未决合杀数":len(edges)-len(claims),
                    "限制":"最大匹配偏好是原创强假说；配对不推出合化、攻身消失或全局成格"}
    return results

def combination_claim(world,edges,mode):
    """Post-hoc existential claim across all maximum matchings, not merely
    any one arbitrarily selected optimal assignment."""
    ps={tuple(p) for p in world["所有配对"]}
    wanted={tuple(sorted(e[:2])) for e in edges}
    if not wanted or not wanted<=ps:raise ValueError("invalid claim")
    if mode=="J1":return "蕴含"
    if matching_size(ps-wanted)<world["最大配对数"]:return "蕴含"
    states={tuple(x["载体"]):x["状态"] for x in world["配对状态"]}
    return "仅相容" if any(states[p]!="失效" for p in wanted) else "冲突"

def combination_routes(chart,graph,worlds,base_world):
    """Do not auto-negate all killer attacks.
    Only apply P026 to an actually predicted named pair, as an optional
    extra strong reading. Use X1/X6 body hypotheses only when available.
    """
    from . import effect_implications,use_candidates
    r={}
    base=[a for a in base_world["边假设"] if a["边"][2]!="合杀"]
    for m,w in worlds.items():
        yes={tuple(a["边"]) for a in w["边假设"] if a["状态"]=="有效"}
        implied={tuple(x["后件"]) for x in effect_implications.inspect(graph)
                 if x["规则"]=="P026" and tuple(x["前件"]) in yes}
        both=base+w["边假设"]
        opt=[a for a in both if tuple(a["边"]) not in implied]+[
            {"边":list(k),"状态":"失效","理由":"P026限定强读实验"} for k in sorted(implied)]
        strength={"实验旺":"身旺","实验弱":"身弱"}.get(body_from_world(graph,base_world)["结果"])
        def run(a):
            rows=use_candidates.compare(graph,strength=strength,assumptions=a)
            return {"杀族路线":rows["六格路线汇总"]["杀"],
                    "合杀路线成立":sum(t["状态"]=="所检条件满足" and t["方案"]=="身旺合杀且该杀不攻身"
                       for x in rows["逐载体比较"] for t in x["所检路线"])}
        r[m]={"仅合":run(both),"P026强读":run(opt),"限定阻断边":[list(k) for k in sorted(implied)]}
    return r



# R13n: targeted killer remedies, not a second complete pattern engine.
def killer_capacity(chart,graph,world):
    """K1 all natal/principal roots, K2 direct natal reserve or season,
    K3 numerical robust body proxy. K2 is a hypothesis about independent
    carrying reserve (not global 旺衰). A direct day root is not invalidated
    merely by branch clash; its actual strength remains an open question.
    """
    ns=graph["载体"]
    killers=[n for n in ns if n["十神"]=="偏官"]
    if not killers:return {"适用":False,"模型":{m:"不适用" for m in ("K1","K2","K3")},"依据":""}
    dm=chart["day_master"]["element"]
    roots=[n for n in ns if n["where"]=="hidden" and n["qi"]=="本气" and element(n)==dm]
    natal_roots=[n for n in roots if n["position"] in ("年","月","日","时")]
    direct=any(n["position"]=="日" for n in natal_roots)
    month=chart["pillars"][1]["branch_element"]
    states={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    attacks=[states.get((e["源"],e["目标"],e["关系"]),UNKNOWN) for e in graph["潜在关系"] if e["关系"]=="杀攻身"]
    supports=[states.get((e["源"],e["目标"],e["关系"]),UNKNOWN) for e in graph["潜在关系"] if e["关系"] in ("印生身","比劫助身")]
    k1="能任杀" if roots else "不能任杀"
    k2=("能任杀" if direct or month==dm and natal_roots else
        "不能任杀" if not roots and "有效" in attacks and not any(v in ("有效",UNKNOWN) for v in supports) else UNKNOWN)
    b=burden_experiment(chart,graph,world)["模型"]["B3"]["旺衰"]
    k3={"旺":"能任杀","弱":"不能任杀"}.get(b,UNKNOWN)
    return {"适用":True,"模型":{"K1":k1,"K2":k2,"K3":k3},
            "证据":{"自根":[n["稳定标识"] for n in roots],"原局日支同类本气":direct,"月支同类":month==dm,
                    "杀攻身状态":attacks,"扶身状态":supports},
            "依据":"A L553/559/608/610/612/1022；K1/K2/K3是实验性承受代理，非旺衰等价"}

def scoped_killer_use(chart,graph,pred,world):
    """Separate explicit scope, remedy, capacity, and ultimate purpose.

    R1 = previous P3 target.
    R2 = monthly branch killer or hour visible killer with a nominated
         monthly controller or actual matching (candidate authority).
    R3 = R2 with an independent capacity proxy and textual remedy condition.
    A nominated hour killer is not automatically the sole chart-wide goal.
    """
    from . import killer_remedies
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    cap=killer_capacity(chart,graph,world)
    pairs=combination_worlds(graph)["J2"]
    ps={tuple(a["边"]):a["状态"] for a in pairs["边假设"]}
    a3=control_access(chart,graph,world)["A3"]
    a={tuple(x["边"]):x["状态"] for x in a3["边假设"]}
    degree=killer_degree(chart,graph,a3)
    q=degree.get("逐杀投影",{}).get("Q3",{})
    rows=[]
    for i,n in ns.items():
        if n["十神"]!="偏官":continue
        controls=[e for e in es if e["关系"]=="食伤制杀" and e["目标"]==i]
        combines=[e for e in es if e["关系"]=="合杀" and e["目标"]==i]
        def aggregate(vals):
            return True if "有效" in vals else None if UNKNOWN in vals else False
        ctrl=aggregate([a.get((e["源"],i,e["关系"]),UNKNOWN) for e in controls])
        cmb=aggregate([ps.get((e["源"],i,e["关系"]),UNKNOWN) for e in combines])
        month_ctrl=aggregate([a.get((e["源"],i,e["关系"]),UNKNOWN) for e in controls if ns[e["源"]]["position"]=="月"])
        month_combo=aggregate([ps.get((e["源"],i,e["关系"]),UNKNOWN) for e in combines if ns[e["源"]]["position"]=="月"])
        attack=aggregate([a.get((i,e["目标"],e["关系"]),UNKNOWN) for e in es if e["源"]==i and e["关系"]=="杀攻身"])
        monthly=n["position"]=="月" and n["where"]=="hidden"
        hour=n["position"]=="时" and n["where"]=="stem"
        nominated=monthly or (hour and (month_ctrl is True or month_combo is True))
        judgments={}
        for k,v in cap["模型"].items():
            strength={"能任杀":"身旺","不能任杀":"身弱"}.get(v)
            # Explicit proxy substitution, not a strict body verdict.
            judgments[k]=killer_remedies.textual_remedy(strength=strength,combination=cmb,
                          control=ctrl,adequacy=q.get(i),body_attack=attack)
        rows.append({"载体":n["稳定标识"],"月支杀":monthly,"时透杀":hour,"月制":month_ctrl,"月合":month_combo,
                     "整体制":ctrl,"合":cmb,"Q3投影":q.get(i,UNKNOWN),"候选提名":nominated,"条件裁决":judgments})
    u=purpose_experiment(chart,graph,pred,world)
    base=u["目标"]["P3"]
    nominated=[x for x in rows if x["候选提名"]]
    # A second hypothesis preserves rival intended targets rather than silently
    # overriding monthly authority. The narrower R3 requires at least one
    # text-based remedy with the K2 body proxy.
    supported=[x for x in rows if any(x["条件裁决"]["K2"][k]["状态"]=="条件支持"
                                     for k in ("身旺合杀","身强制伏中和"))]
    r2=sorted(set(base)|({"杀"} if nominated else set()))
    r3=sorted(set(base)|({"杀"} if supported else set()))
    return {"承载":cap,"逐杀":rows,"目标竞争":{"R1":base,"R2":r2,"R3":r3},
            "有文本条件支持的杀": [x["载体"] for x in supported],
            "依据":"固定A L580/608/563；L602、喜忌篇时杀月制；局部原文条件与竞争目标分离",
            "限制":"K2代入身旺只是实验假说；Q3组投影非真实局部程度；合成立不等于杀不攻身；不以R2/R3多目标为全局裁决"}



# R13o: existential group remedies and load coupled to damage of support.
def coupled_killer_capacity(chart,graph,world,capacity):
    """K4 preserves K2 except for an explicit compound failure hypothesis.
    A wealth source which attacks a rooted print and feeds a killer that
    attacks the body is a coupled failure, not just two unrelated counts.
    Unrooted peers are not an independent reserve under this hypothesis.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    def active(e):return st.get((e["源"],e["目标"],e["关系"]))=="有效"
    def possible(e):return st.get((e["源"],e["目标"],e["关系"]),UNKNOWN)!="失效"
    base=capacity["模型"]["K2"]
    if not capacity["适用"]:
        return {"K4":base,"联合损伤":[],"所有可用有根印受压":False}
    roots={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    own=chart["day_master"]["element"] in roots
    print_possible={e["源"] for e in es if e["关系"]=="印生身" and possible(e) and element(ns[e["源"]]) in roots}
    print_active={e["源"] for e in es if e["关系"]=="印生身" and active(e) and element(ns[e["源"]]) in roots}
    attack_k={e["源"] for e in es if e["关系"]=="杀攻身" and active(e)}
    feeds={(e["源"],e["目标"]) for e in es if e["关系"]=="财生杀" and active(e) and e["目标"] in attack_k}
    damage={(e["源"],e["目标"]) for e in es if e["关系"]=="财克印" and active(e) and e["目标"] in print_possible}
    coupled=[(f,p,k) for f,p in damage for ff,k in feeds if f==ff]
    threatened={p for f,p,k in coupled}
    all_threatened=bool(print_active) and print_possible<=threatened
    # Strong experimental failure rule; does not negate all support edges.
    v="不能任杀" if base==UNKNOWN and not own and all_threatened and attack_k else base
    return {"K4":v,"联合损伤":[[list(ns[i]["稳定标识"]) for i in t] for t in sorted(coupled)],
            "所有可用有根印受压":all_threatened,"独立本气自根":own,
            "依据":"A L1022 同一财源伤印、生杀、杀攻身；K4原创承载失败假说",
            "限制":"有根印受压不等于全部失效；无独立本气根不等于无其他根；本规则为已见重建，非严格结论"}

def group_killer_remedy(graph,capacity,combos=None):
    """Group-level conditions from every optimal J2 matching, without naming
    a particular controlled killer. A disjunctive witness remains disjunctive.
    """
    from . import killer_remedies
    ns={n["id"]:n for n in graph["载体"]}
    if combos is None:combos=combination_worlds(graph)
    es=[e for e in graph["潜在关系"] if e["关系"]=="合杀"]
    scopes={"全部七杀":lambda n:True,"透干七杀":lambda n:n["where"]=="stem",
            "月支七杀":lambda n:n["position"]=="月" and n["where"]=="hidden",
            "时透七杀":lambda n:n["position"]=="时" and n["where"]=="stem"}
    out={}
    for name,pred in scopes.items():
        keys=[[e["源"],e["目标"],e["关系"]] for e in es if pred(ns[e["目标"]])]
        by={}
        for m in COMBINATION_MODELS:
            v=combination_claim(combos[m],keys,m) if keys else "无结构"
            proof=v=="蕴含"
            comb=True if proof else False if v in ("无结构","冲突") else None
            strength={"能任杀":"身旺","不能任杀":"身弱"}.get(capacity)
            res=killer_remedies.textual_remedy(strength=strength,combination=comb)
            by[m]={"组配对":v,"身旺合杀条件":res["身旺合杀"]["状态"]}
        out[name]={"范围边数":len(keys),"模型":by}
    return {"逐组":out,"依据":"R13l 最大匹配组蕴含＋固定A L580/608 条件",
            "限制":"组内至少一杀合成立，非每杀均合或具体边确定；承载代理代身旺仅实验"}

def killer_goal_projection(chart,graph,pred,world,scoped,combos=None):
    cap=coupled_killer_capacity(chart,graph,world,scoped["承载"])
    groups=group_killer_remedy(graph,cap["K4"],combos)
    use_group=groups["逐组"]["全部七杀"]["模型"]["J2"]["身旺合杀条件"]=="条件支持"
    # Intended goal is separate from present realization. Do not erase a
    # natal candidate when its currently measured capacity is insufficient.
    r3=scoped["目标竞争"]["R3"]
    r4=sorted(set(r3)|({"杀"} if use_group else set()))
    ns=graph["载体"]
    # A visible hour killer is a named-pattern authority candidate even if
    # not currently controlled. R5 is wider *nomination*, not a use verdict.
    hour=any(n["position"]=="时" and n["where"]=="stem" and n["十神"]=="偏官" for n in ns)
    r5=sorted(set(scoped["目标竞争"]["R2"])|({"杀"} if hour else set()))
    return {"承载":cap,"组级救应":groups,"R4组级取用竞争":r4,"R5格局目的提名":r5,
            "组级新增支持":use_group and not scoped["有文本条件支持的杀"],
            "组级支持":use_group,"全局成破":UNKNOWN,"全局用神":UNKNOWN,
            "依据":"A L612 二戊一癸；时上一位贵原有与后运制伏分离",
            "限制":"R4是已有功能候选扩展，R5只是目标提名；无唯一全局裁决"}

def repeated_damage(integrity):
    ds=integrity["模型"]
    additions=integrity.get("新增攻击",[])
    lost=[x for x in integrity.get("原核心状态",[]) if x["状态"]=="失效"]
    # D2 may be more sensitive than D3 in same-type repetition; distinguish
    # observed (hypothetical) additional attacks from sufficient destruction.
    risk=ds["D2"]=="受损" and ds["D3"]=="存续" and bool(additions)
    return {"同类新增攻击风险":risk,"新增攻击数":len(additions),"指定功能失效数":len(lost),
            "阶段补充":"实验重复损伤风险" if risk else "实验指定功能失效" if lost else UNKNOWN,
            "依据":"R13M09 原有伤印之财、岁运再伤；D2/D3差异",
            "限制":"新增有效攻击按实验世界计算；不自动证明全部功能失效或全局凶"}



# R13p: following as a competing global mode, not a synonym for weak.
def following_experiment(chart,graph,world,kill):
    from . import congrong
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    dm=chart["day_master"]["element"]
    st={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def state(e):return st.get((e["源"],e["目标"],e["关系"]),UNKNOWN)
    natal=[n for n in ns.values() if n["position"] in ("年","月","日","时")]
    roots=[n for n in natal if n["where"]=="hidden" and element(n)==dm]
    support=[e for e in es if e["关系"] in ("印生身","比劫助身")]
    ctrl=[e for e in es if e["关系"]=="食伤制杀"]
    a=control_access(chart,graph,world)["A3"]
    ac={tuple(x["边"]):x["状态"] for x in a["边假设"]}
    cstate=[ac.get((e["源"],e["目标"],e["关系"]),UNKNOWN) for e in ctrl]
    main=[n for n in natal if n["where"]=="hidden" and n["qi"]=="本气"]
    pressure={"正官","偏官"}
    p=sum(n["十神"] in pressure for n in main)
    k=sum(n["十神"]=="偏官" for n in main)
    entry=congrong.cong_ge(chart)
    formation=entry["会局"]["会官杀_成局"]
    season=chart["pillars"][1]["branch_element"]
    officer=next(x for x,y in relations.KE.items() if y==dm)
    own_root=any(n["qi"]=="本气" and n["position"]=="日" for n in roots)
    principal_root=any(n["qi"]=="本气" for n in roots)
    yin=chart["day_master"]["stem"] in "乙丁己辛癸"
    # Distinguish independent print reservoir from an apparent stem support.
    print_root=any(n["十神"] in I for n in main)
    print_path=any(e["关系"]=="印生身" and ns[e["源"]]["十神"] in I and
                   any(element(t)==element(ns[e["源"]]) and t["十神"] in I for t in main) and state(e)=="有效" for e in support)
    ordinary=(kill["承载"]["K4"]=="能任杀" or kill["组级支持"])
    dominant=bool(formation or (p>=3 and season==officer))
    has_killer=any(n["十神"]=="偏官" for n in natal)
    all_no_control=all(v=="失效" for v in cstate)
    # F1 literal all-hidden root baseline. F2 prioritizes seasonal branch
    # pressure over unrooted/remote support, only in yin-stem reading.
    # F3 adds independent print reserve and actual control veto.
    f1=dominant and has_killer and not roots and not any(state(e) in ("有效",UNKNOWN) for e in support) and all_no_control
    f2=dominant and has_killer and yin and not own_root
    f3=f2 and not print_root and not print_path and all_no_control
    # Explicitly reject only within each experimental model, not strict.
    models={}
    for m,v in (("F1",f1),("F2",f2),("F3",f3)):
        models[m]="从杀" if v else "非从杀" if ordinary or not has_killer else UNKNOWN
    # Ordinary vs print path can coexist as functions. No global formation
    # claim from an isolated route; only the special mode is hypothesized.
    return {"模型":models,"证据":{"本气官杀支数":p,"本气杀支数":k,"官杀会局旧口径":formation,
                "月令官杀元素":season==officer,"日支本气自根":own_root,"全部同类根":len(roots),
                "原局本气同类根":principal_root,"独立印本气":print_root,"有根印生身":print_path,
                "A3制杀状态":cstate,"阴日干":yin,"普通任杀或合杀":ordinary},
            "严格旧检索":entry["从格三态"]["从杀"]["状态"],
            "严格条件":congrong.following_conditions(pressure_dominant=True if dominant else None,
                 no_support=None,no_control=True if not ctrl else None),
            "限制":"F1–F3为竞争性全局从杀试断；不把非从杀等同普通格已成；F2/F3依据评注，未独立验收"}



# R13q: distinguish participation in a group from independently acting remedy.
def formation_control(chart,graph,world):
    """V1 keep A3; V2 group participation removes only unexposed incompatible
    hidden controller's independent control function; V3 withholds that
    inference. Full, old-unclashed natal group in its own season required.
    No stem or branch removed, no actual transformation asserted.
    """
    from . import heju
    ns={n["id"]:n for n in graph["载体"]}
    dm=chart["day_master"]["element"]
    officer=next(k for k,v in relations.KE.items() if v==dm)
    month=chart["pillars"][1]["branch_element"]
    groups=[g for g in heju.detect_sanhe(chart)+heju.detect_sanhui(chart)
            if g["五行"]==officer and g["旧无冲口径"] and month==officer]
    members={p["position"] for p in chart["pillars"] if any(p["branch"] in g["支"] for g in groups)}
    visible={element(n) for n in ns.values() if n["where"]=="stem" and n["十神"]!="日主"}
    a=control_access(chart,graph,world)["A3"]
    def qualified(x):
        n=ns[x["边"][0]]
        return (x["边"][2]=="食伤制杀" and x["状态"]=="有效" and
                n["where"]=="hidden" and n["position"] in members and element(n)!=officer and
                element(n) not in visible)
    out={}
    for m,replacement in (("V1","有效"),("V2","失效"),("V3",UNKNOWN)):
        changed=[];ass=[]
        for x in a["边假设"]:
            if qualified(x) and replacement!="有效":
                ass.append({**x,"状态":replacement,"理由":"实验会局成员功能竞争 "+m})
                changed.append(x["边"])
            else:ass.append(x)
        out[m]={"边假设":ass,"变更控制边":changed}
    return {"模型":out,"局":[g["局"] for g in groups],"成员柱":sorted(members),
            "限制":"旧无冲且得月令为试验入口，不证明会局真实化气；只对未透的局内食伤制杀分歧，不改其他生克"}

def mode_experiment(chart,graph,world,kill,follow):
    """F4/F5: formation competition in the F3 control predicate.
    G1/2 select global experimental *mode* only when follow and ordinary
    support evidence do not conflict. Print-mediated relief remains a
    separate functional hypothesis, never inferred solely from element count.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    ev=follow["证据"]; f2=follow["模型"]["F2"]
    v=formation_control(chart,graph,world)
    fs={}
    for name,vm in (("F4","V2"),("F5","V3")):
        a={tuple(x["边"]):x["状态"] for x in v["模型"][vm]["边假设"]}
        cs=[a.get((x["源"],x["目标"],x["关系"]),UNKNOWN) for x in es if x["关系"]=="食伤制杀"]
        yes=f2=="从杀" and not ev["独立印本气"] and not ev["有根印生身"] and all(x=="失效" for x in cs)
        fs[name]="从杀" if yes else "非从杀" if f2=="非从杀" else UNKNOWN
    st={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    def active(e):return st.get((e["源"],e["目标"],e["关系"]))=="有效"
    print_root={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气" and n["十神"] in I}
    supported={e["源"] for e in es if e["关系"]=="印生身" and active(e) and element(ns[e["源"]]) in print_root}
    paths=[e for e in es if e["关系"]=="杀生印" and active(e) and e["目标"] in supported]
    # In a following hypothesis the same generation path may exist, but
    # without independent rooted print it is not evidence of resisting.
    ordinary=ev["普通任杀或合杀"]
    modes={}
    for m,f in (("G1",f2),("G2",fs["F4"]),("G3",fs["F5"])):
        if f=="从杀" and (ordinary or paths):
            mode=UNKNOWN
        elif f=="从杀":
            mode="从杀"
        elif ordinary and not paths:
            mode="任杀或合杀"
        elif paths and not ordinary:
            mode="杀印功能"
        elif paths and ordinary:
            mode="普通杀印并存"
        else:
            mode=UNKNOWN
        modes[m]={"模式":mode,"全局从格试断":"从杀" if mode=="从杀" else UNKNOWN,
                  "功能取用":["杀"] if mode=="从杀" else [],
                  "方向喜":["财生杀"] if mode=="从杀" else [],
                  "方向忌":["食伤制杀","比劫助身"] if mode=="从杀" else [],
                  "全局成破":UNKNOWN,
                  "限制":"从杀喜财忌根比为条件方向；非从杀模式仍不作全局选格"}
    return {"F4/F5":fs,"会局制杀竞争":v,"独立杀印路径":[[e["源"],e["目标"],e["关系"]] for e in paths],
            "模式":modes,"依据":"A L4545–4547、消息赋注L129/L145；原创会局功能参与假说"}


# R13r: conditional phase directions are not natal pattern recomputation.
def follow_phase(chart,graph,world,natal_mode,current_mode):
    from . import congrong,heju
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    dm=chart["day_master"]["element"]
    following=natal_mode["模式"]["G2"]["全局从格试断"]=="从杀"
    cur=current_mode["模式"]["G2"]["全局从格试断"]
    natal=[n for n in ns.values() if n["position"] in ("年","月","日","时")]
    phase=[n for n in ns.values() if n["position"] in ("大运","流年")]
    phase_ids={n["id"] for n in phase}
    phase_main=[n for n in phase if n["where"]=="hidden" and n["qi"]=="本气"]
    phase_vis=[n for n in phase if n["where"]=="stem"]
    # Directional names are structural proxies, not actual phase efficacy.
    wealth=any(n["十神"] in W for n in phase_main)
    killer=any(n["十神"]=="偏官" for n in phase_main)
    root=any(element(n)==dm for n in phase_main)
    peer=any(n["十神"]=="比肩" for n in phase_vis)
    yi=chart["day_master"]["stem"]=="乙" and set("巳酉丑")<={p["branch"] for p in chart["pillars"]}
    natal_wealth=any(n["十神"] in W and n["where"]=="stem" for n in natal)
    cond=congrong.following_directions(following=True if following else None,
             phase_wealth=True if wealth else None,phase_killer=True if killer else None,
             phase_root=True if root else None,phase_peer=True if peer else None,
             natal_yi_metal=True if yi else None,natal_wealth=True if natal_wealth else None)
    state={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    a3={tuple(a["边"]):a["状态"] for a in control_access(chart,graph,world)["A3"]["边假设"]}
    def active(e,a):return a.get((e["源"],e["目标"],e["关系"]))=="有效"
    feed=[e for e in es if e["源"] in phase_ids and e["关系"]=="财生杀" and active(e,state)]
    control=[e for e in es if e["源"] in phase_ids and e["关系"]=="食伤制杀" and active(e,a3)]
    print_support=[e for e in es if e["源"] in phase_ids and e["关系"]=="印生身" and active(e,state)]
    phase_print_root=any(n["十神"] in I for n in phase_main)
    extra=list({n["phase_gz"][1] for n in phase if n.get("phase_gz")})
    before=heju.inspect_clash_scope(chart)
    after=heju.inspect_clash_scope(chart,extra)
    prior_groups={g["局"]:g for g in before["会局竞争"] if g["旧无冲口径"] and relations.KE[g["五行"]]==dm}
    new_clash=any(g["局"] in prior_groups and not g["旧无冲口径"] for g in after["会局竞争"])
    supportive=wealth or killer or bool(feed)
    adverse=root or peer or bool(control) or bool(phase_print_root and print_support) or new_clash
    # T1 always preserves natal mode. T2 naive recomputation. T3 preserves
    # natal mode as identity and only judges stage compatibility/conflict.
    simple="顺势" if wealth or killer else "逆势" if root or peer else UNKNOWN
    bounded=("双向竞争" if supportive and adverse else "逆势风险" if adverse else
             "顺势支持" if supportive and cur=="从杀" else UNKNOWN)
    if not following or not phase:
        simple=bounded=UNKNOWN
    return {"原局模式":natal_mode["模式"]["G2"]["模式"],"当前重算从杀":cur,
            "T1静态方向":simple,"T3阶段方向":bounded,
            "证据":{"阶段财本气":wealth,"阶段杀本气":killer,"阶段本气根":root,"阶段透比肩":peer,
                    "阶段财生杀":len(feed),"阶段食伤制杀":len(control),
                    "阶段有根印支持":bool(phase_print_root and print_support),"原局官杀局新增冲":new_clash,
                    "乙金局原局透财":yi and natal_wealth},
            "严格文本条件":cond,"实际破从":UNKNOWN,"实际吉凶":UNKNOWN,
            "限制":"T1/T3仅实验方向；T2重算并非实际改格；根、财乡、会局冲为结构代理；不将冲直接断破或将顺势支持当实际发福"}


# R13s: contrast carrying wealth with following it.
def wealth_modes(chart,graph,world,purpose,cap,killer_mode=None):
    from . import congrong,heju
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def active(e):return st.get((e["源"],e["目标"],e["关系"]))=="有效"
    dm=chart["day_master"]["element"]
    wealth=relations.KE[dm]
    month=chart["pillars"][1]["branch_element"]
    natal=[n for n in ns.values() if n["position"] in ("年","月","日","时")]
    main=[n for n in natal if n["where"]=="hidden" and n["qi"]=="本气"]
    roots=[n for n in natal if n["where"]=="hidden" and element(n)==dm]
    principal=any(n["qi"]=="本气" for n in roots)
    visible_support=[n for n in natal if n["where"]=="stem" and n["十神"] in I|{"比肩","劫财"}]
    print_root=any(n["十神"] in I for n in main)
    formed=heju.heju_profile(chart)["会财_成局"]
    count=sum(n["十神"] in W for n in main)
    dominant=bool(formed or count>=3 and month==wealth)
    wealth_present=any(n["十神"] in W for n in natal)
    killer_feed=[e for e in es if e["关系"]=="财生杀" and active(e)]
    attack_ids={e["源"] for e in es if e["关系"]=="杀攻身" and active(e)}
    active_killer_load=[e for e in killer_feed if e["目标"] in attack_ids]
    support=[e for e in es if e["关系"] in ("印生身","比劫助身")]
    # W1 extends the literal no-root/no-support baseline.
    # W2 follows seasonal dominance without principal self root.
    # W3 adds independent or exposed resistance; no universal veto
    # from mere hidden secondary support is inferred.
    w1=dominant and not roots and not any(st.get((e["源"],e["目标"],e["关系"]),UNKNOWN)!="失效" for e in support)
    w2=dominant and not principal
    w3=w2 and not visible_support and not print_root
    carry=cap["结果"]
    targets=purpose["目标"]["P3"]
    follows={}
    for key,flag in (("W1",w1),("W2",w2),("W3",w3)):
        if flag and carry=="能任财":v=UNKNOWN
        elif flag:v="从财"
        elif carry=="能任财" or not wealth_present:v="非从财"
        else:v=UNKNOWN
        follows[key]=v
    modes={}
    for key,f in follows.items():
        # Lack of capacity alone does not imply either following or failure.
        # Only select the latter when the following hypothesis has an
        # independent structural blocker and an active wealth-to-killer load.
        blocker=principal or bool(visible_support) or print_root
        competing_killer=bool(killer_mode and killer_mode["模式"]["G2"]["全局从格试断"]=="从杀")
        if f=="从财" and competing_killer:mode=UNKNOWN
        elif f=="从财":mode="从财"
        elif carry=="能任财" and targets==["财"]:mode="任财"
        elif carry=="不能任财" and dominant and blocker and active_killer_load:mode="财旺承受受阻"
        else:mode=UNKNOWN
        modes[key]={"模式":mode,"目标":["财"] if mode in ("从财","任财","财旺承受受阻") else [],
                    "全局从格试断":"从财" if mode=="从财" else UNKNOWN,
                    "全局成破":UNKNOWN}
    return {"从财":follows,"模式":modes,"证据":{"财本气支数":count,"财局旧无冲":formed,"财主势假说":dominant,
             "同类根数":len(roots),"本气根":principal,"原局透印比":[n["稳定标识"] for n in visible_support],
             "独立印本气":print_root,"财生杀攻身路径数":len(active_killer_load),"C4":carry,"P3":targets},
             "严格条件":congrong.wealth_follow_conditions(),
             "限制":"W1–3为实验；财旺不等于成从，透印比阻从是假说；原局与行运评价分开"}



# R13t: independent support can differ from a nominal 印.
def wealth_dependence(chart,graph,world,wealth,killer_mode=None):
    """Competing mechanisms for the same seasonal wealth pressure.
    W4: a visible unrooted print paired with wealth loses independent
    supporting permission under a strong matching hypothesis.
    W5: pairing merely creates doubt, never removes support.
    W6: a competing exposed output-to-wealth route and no visible peers,
    without requiring a completed print combination.
    These are not transformations of stems or observed facts.
    """
    from itertools import combinations
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    natal=[n for n in ns.values() if n["position"] in ("年","月","日","时")]
    vis=[n for n in natal if n["where"]=="stem"]
    st={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    def active(e):return st.get((e["源"],e["目标"],e["关系"]))=="有效"
    legal={frozenset(x) for x in ("甲己","乙庚","丙辛","丁壬","戊癸")}
    pairs={tuple(sorted((a["id"],b["id"]))) for a,b in combinations(vis,2)
           if frozenset((a["stem"],b["stem"])) in legal}
    size,states=matching_status(pairs)
    root_elements={element(n) for n in natal if n["where"]=="hidden" and n["qi"]=="本气"}
    prints=[n for n in vis if n["十神"] in I]
    peers=[n for n in vis if n["十神"] in ("比肩","劫财")]
    bound=[]
    for n in prints:
        if element(n) in root_elements:continue
        for a,b in pairs:
            if n["id"] not in (a,b):continue
            other=ns[b if a==n["id"] else a]
            if other["十神"] in W and states[(a,b)]=="有效":
                bound.append(n["id"]);break
    unbound=[n["id"] for n in prints if n["id"] not in bound]
    output=[e for e in es if e["关系"] in ("食神生财","伤官生财") and
            ns[e["源"]]["position"] in ("年","月","时") and ns[e["源"]]["where"]=="stem" and active(e)]
    ev=wealth["证据"]
    entry=ev["财主势假说"] and not ev["本气根"] and not ev["独立印本气"]
    no_peer=not peers
    flags={"W4":entry and no_peer and not unbound,
           "W5":entry and no_peer and not prints,
           "W6":entry and no_peer and bool(output)}
    competing=bool(killer_mode and killer_mode["模式"]["G2"]["全局从格试断"]=="从杀")
    result={}
    for m,flag in flags.items():
        if flag and ev["C4"]!="能任财" and not competing:
            mode="从财"
        elif ev["C4"]=="能任财" and ev["P3"]==["财"]:
            mode="任财"
        elif ev["C4"]=="不能任财" and entry and peers:
            # The resistance hypothesis is model-specific. This is not
            # evidence of a particular harmful mechanism or actual poverty.
            mode="财旺承受受阻"
        else:mode=UNKNOWN
        result[m]={"模式":mode,"全局从格试断":"从财" if mode=="从财" else UNKNOWN,
                   "目标":["财"] if mode!=UNKNOWN else [],"全局成破":UNKNOWN}
    return {"模型":result,"证据":{"配对数":size,"印与财强读配对":[ns[i]["稳定标识"] for i in bound],
             "未被该假说撤回的透印":[ns[i]["稳定标识"] for i in unbound],
             "独立透比劫":[n["稳定标识"] for n in peers],
             "透食伤生财边数":len(output),"财势入口":entry,"承受":ev["C4"]},
            "限制":"W4合而失独立依托与W6生财主势是竞争假说；W5不从配对推出印失效；不能任财且透比劫的受阻是试断，非历史事项"}


# R13u: exact recipient continuation rather than element-pool closure.
def wealth_pressure_chain(chart,graph,world):
    """Z1 original H11/H13; Z2 one-hop continuation of seasonal wealth
    reaching a specific unanchored officer/killer; Z3 withhold the newly
    proposed continuation if a remedy may act on that recipient.
    Does not activate other outgoing functions or recursively close the graph.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    original={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    month=chart["pillars"][1]["branch_element"]
    dm=chart["day_master"]["element"]
    wealth=relations.KE[dm]
    anchor_elements={element(n) for n in ns.values() if anchor(n)}
    feeds={"财生杀":"杀攻身","财生官":"官克身"}
    controls={"杀攻身":{"食伤制杀","合杀"},"官克身":{"伤官伤官星","食神克官候选"}}
    def key(e):return (e["源"],e["目标"],e["关系"])
    def active(e,st):return st.get(key(e))=="有效"
    # The feed must itself be effective, not merely a potential incoming edge.
    nominated={}
    if month==wealth:
        for f in es:
            if f["关系"] not in feeds or not active(f,original):continue
            if element(ns[f["目标"]]) in anchor_elements:continue
            for a in es:
                if a["源"]==f["目标"] and a["关系"]==feeds[f["关系"]] and original.get(key(a))=="失效":
                    nominated.setdefault(key(a),[]).append(key(f))
    a3={tuple(a["边"]):a["状态"] for a in control_access(chart,graph,world)["A3"]["边假设"]}
    pairs={tuple(a["边"]):a["状态"] for a in combination_worlds(graph)["J2"]["边假设"]}
    def possible_control(k):
        for a in es:
            if a["目标"]!=k[0] or a["关系"] not in controls[k[2]]:continue
            st=pairs if a["关系"]=="合杀" else a3
            if st.get(key(a),UNKNOWN)!="失效":return True
        return False
    worlds={}
    for name in ("Z1","Z2","Z3"):
        st=dict(original);changed=[]
        if name!="Z1":
            for k,ff in nominated.items():
                v=UNKNOWN if name=="Z3" and possible_control(k) else "有效"
                st[k]=v
                changed.append({"续接":list(k),"前段":[list(f) for f in ff],"状态":v})
        paths=[]
        for f in es:
            if f["关系"] not in feeds or not active(f,st):continue
            for a in es:
                if a["源"]==f["目标"] and a["关系"]==feeds[f["关系"]] and active(a,st):
                    paths.append([list(key(f)),list(key(a))])
        assumptions=[{"边":list(k),"状态":v,"理由":name+" 财生官杀限定续接实验"} for k,v in sorted(st.items()) if v!=UNKNOWN]
        worlds[name]={"边假设":assumptions,"实际链假说":paths,"新增续接":changed,
                      "杀攻身链数":sum(p[1][2]=="杀攻身" for p in paths),
                      "官克身链数":sum(p[1][2]=="官克身" for p in paths)}
    return {"模型":worlds,"依据":"固定A L456 财旺生鬼败克身、L1022财生杀攻身；仅当令财与同一受生对象续接",
            "限制":"Z2/Z3是接入假说；不复活明确被克功能、不递归、不将有攻身链等同身弱或凶；Z3未决制化不判完全失效"}



# R13v: competing mediation mechanics on exact shared intermediaries.
def mediated_worlds(chart,graph,world):
    """Y1 parallel attack/generation. Y2 hard attack suppression through
    an intact rooted print path. Y3 cautious withdrawal of a positive attack
    when a clean path exists. The suppression hypotheses are *not* textual
    entailments. Never turn a damaged print into an automatically intact one.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    def key(e):return (e["源"],e["目标"],e["关系"])
    def state(e):return st.get(key(e),UNKNOWN)
    def active(e):return state(e)=="有效"
    roots={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    body=next(n["id"] for n in ns.values() if n["十神"]=="日主")
    rows=[]; clean=set()
    for a in es:
        if a["目标"]!=body or a["关系"] not in ("杀攻身","官克身"):continue
        relation={"杀攻身":"杀生印","官克身":"官生印"}[a["关系"]]
        paths=[]
        for f in es:
            if f["源"]!=a["源"] or f["关系"]!=relation:continue
            for g in es:
                if g["源"]!=f["目标"] or g["目标"]!=body or g["关系"]!="印生身":continue
                damage=[d for d in es if d["目标"]==g["源"] and d["关系"]=="财克印"]
                rooted=element(ns[g["源"]]) in roots
                v=(state(f),state(g))
                status=("受阻" if "失效" in v else UNKNOWN if UNKNOWN in v else
                        "实际攻击并见" if any(active(d) for d in damage) else
                        "损伤未决" if any(state(d)==UNKNOWN for d in damage) else
                        "所检完整" if rooted else "无独立本气印根")
                if status=="所检完整":clean.add(key(a))
                paths.append({"边":[list(key(f)),list(key(g))],"状态":status,"印有本气同类":rooted,
                              "财伤印边":[{"边":list(key(d)),"状态":state(d)} for d in damage]})
        rows.append({"攻身边":list(key(a)),"原状态":state(a),"印路径":paths})
    out={}
    for m in ("Y1","Y2","Y3"):
        a=dict(st);changed=[]
        for key_ in sorted(clean):
            if m!="Y1" and a.get(key_)=="有效":
                a[key_]="失效" if m=="Y2" else UNKNOWN
                changed.append(list(key_))
        out[m]={"边假设":[{"边":list(k),"状态":v,"理由":m+" 印路径中介假说"} for k,v in sorted(a.items()) if v!=UNKNOWN],
                "撤回攻击":changed,
                "有效攻击数":sum(v=="有效" and k[2] in ("杀攻身","官克身") for k,v in a.items())}
    return {"模型":out,"逐官杀":rows,"完整印中介数":len(clean),
            "依据":"固定A L1892、2577、629/637、667、1022；原创同载体路径与竞争",
            "限制":"所检完整只限已知财伤印、同类本气印根及两边有效，不证实际轻重；Y2/Y3不可当严格事实"}

# R13w: use-relative polarity, preserving coexistence and source identity.
def mediation_goal(chart,graph,purpose,mediated):
    """Compare attack-only, hard-redirection and dual-axis assessments.
    All use the same observed/hypothetical paths. No counting of duplicated
    paths as a scalar strength; use existential groups and explicit unknowns.
    """
    rows=mediated["逐官杀"]
    targets=purpose["目标"]["P3"]
    # 官 and 杀 are not interchangeable; the exact path may belong to
    # the other family, even when both have the same element.
    by={}
    for family,rel in (("官","官克身"),("杀","杀攻身")):
        subset=[r for r in rows if r["攻身边"][2]==rel]
        by[family]={"有中介":any(p["状态"]=="所检完整" for r in subset for p in r["印路径"]),
                    "有受扰中介":any(p["状态"]=="实际攻击并见" for r in subset for p in r["印路径"]),
                    "有未决中介":any(p["状态"] in (UNKNOWN,"损伤未决","无独立本气印根") for r in subset for p in r["印路径"])}
    def summarize(m):
        st={tuple(x["边"]):x["状态"] for x in mediated["模型"][m]["边假设"]}
        active=any(st.get(tuple(r["攻身边"]))=="有效" for r in rows)
        unknown=any(st.get(tuple(r["攻身边"]),UNKNOWN)==UNKNOWN for r in rows)
        return active,unknown
    # Attack-only = Y1, redirected = Y2, preserved parallel Y1 plus
    # actual intact print group; no claim of global success/failure.
    support=any(v["有中介"] for v in by.values())
    damage=any(v["有受扰中介"] for v in by.values())
    def decide(a,u,s,d):
        if "印" not in targets:return UNKNOWN
        if s and (a or d):return "支持与压力并存"
        if s and u:return "支持存在，压力未决"
        if s:return "所检中介支持"
        if a and d:return "受损中介与攻身并存"
        if a:return "攻身压力存在"
        if d:return "中介受扰"
        return UNKNOWN
    a,u=summarize("Y1");b,v=summarize("Y2");c,w=summarize("Y3")
    return {"目标":targets,"逐族":by,
            "模型":{"U1":decide(a,u,False,False),"U2":decide(b,v,support,damage),
                    "U3":decide(a,u,support,damage),"U4":decide(c,w,support,damage)},
            "相对方向":{"喜":[rel for fam,rel in (("官","官生印"),("杀","杀生印")) if "印" in targets and by[fam]["有中介"]],
                        "忌":["财克印"] if "印" in targets and (support or damage) else []},
            "实际化杀":UNKNOWN,"全局成破":UNKNOWN,"全局用神":UNKNOWN,
            "限制":"U1忽略印作对照；U2硬撤攻；U3保留并存；U4撤正断为未决；只针对P3含印目标，不将功能好坏等同吉凶"}



# R13x: purpose selection is not the same problem as intact realization.
def purpose_adjudication(chart,graph,world,purpose,cap,mediation,wealth_dep,killer_mode):
    """Compare the monthly authority hypothesis with the previous P3 and
    actual, independently supported rival purposes. A damaged intended use
    can persist. A rescue dependency is not automatically a new main use.
    """
    from . import use_candidates,alternative_use
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    states={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def state(e):return states.get((e["源"],e["目标"],e["关系"]),UNKNOWN)
    def active(e):return state(e)=="有效"
    base=list(purpose["目标"]["P3"])
    month=purpose["月令本气族"]
    monthprint={e["源"] for e in es if e["关系"]=="印生身" and ns[e["源"]]["position"]=="月"
                and ns[e["源"]]["where"]=="hidden"}
    month_official=any(e["关系"]=="官生印" and e["目标"] in monthprint and active(e)
                       and any(f["关系"]=="印生身" and f["源"]==e["目标"] and active(f) for f in es) for e in es)
    # The monthly print authority is an intended-use hypothesis even when
    # damaged. Do not let monthly exposed output automatically displace it.
    p5=(["印","官"] if month_official else ["印"]) if month=="印" and monthprint else base
    # Rival is nominated only when the earlier output-to-wealth reading has
    # an actual generating function and independently estimated capacity.
    rival=(p5!=base and base==["财"] and purpose["月令食伤实际生财"] and cap["结果"]=="能任财")
    p6=[p5,base] if rival else [p5] if p5 else []
    # Dependency: independent axis, even for a chart whose intended goal
    # is not 印. The graph records support and damage; neither proves a
    # complete switch of use or that the print is the sole necessary cause.
    support=[e for e in es if e["关系"]=="印生身" and active(e)]
    damaged=[e for e in es if e["关系"]=="财克印" and active(e)]
    dependency=[]
    for e in support:
        i=e["源"]
        attacks=[d for d in damaged if d["目标"]==i]
        incoming=[f for f in es if f["目标"]==i and f["关系"] in ("官生印","杀生印") and active(f)]
        dependency.append({"印":ns[i]["稳定标识"],"月令":i in monthprint,
                           "受扰":bool(attacks),"财克印":[d["源"] for d in attacks],
                           "官杀来源":[f["源"] for f in incoming]})
    # Reuse old conditional tests, rather than inventing an intact route
    # from target counts or from absence of a label.
    capacity=cap["结果"] if cap["结果"] in ("能任财","不能任财") else None
    routes=use_candidates.compare(graph,assumptions=world["边假设"],wealth_capacity=capacity)
    timely={i:True for i,n in ns.items() if month=="财" and n["position"]=="月" and n["where"]=="hidden" and n["qi"]=="本气" and n["十神"] in W}
    direct=alternative_use.inspect(graph,assumptions=world["边假设"],wealth_capacity=capacity,
                                  timely_wealth=timely)
    summary=routes["六格路线汇总"]
    intact={f for f,v in summary.items() if v["满足路线数"]}
    if any(x["状态"]=="所检条件满足" for x in direct["直接任财路线"]):intact.add("财")
    # Do not let an unrelated print or officer support a joint monthly
    # target. Require same exact monthly print and uninjured officer.
    ms=mediation["逐官杀"]
    clean_month_officer=False
    for row in ms:
        if row["攻身边"][2]!="官克身":continue
        officer=row["攻身边"][0]
        harms=[e for e in es if e["目标"]==officer and e["关系"] in ("伤官伤官星","食神克官候选")]
        if any(state(e)!="失效" for e in harms):continue
        if any(p["状态"]=="所检完整" and p["边"][0][1] in monthprint for p in row["印路径"]):
            clean_month_officer=True
    active_month=[e for e in support if e["源"] in monthprint]
    clean_month=[e for e in active_month if all(state(d)=="失效" for d in es
                  if d["关系"]=="财克印" and d["目标"]==e["源"])]
    hurt_month=any(d["目标"] in monthprint for d in damaged)
    ordinary=UNKNOWN
    if p5==["财"] and capacity=="能任财" and "财" in intact:
        ordinary="财"
    elif p5==["印"] and clean_month:
        ordinary="印"
    elif set(p5)=={"印","官"} and clean_month_officer:
        ordinary="印官"
    # Limited experimental main-use selection. Do not equate with complete
    # global 成格. A special/ordinary competition or unresolved rival is
    # an explicit abstention, not a priority selected by the engine.
    special=[]
    if wealth_dep["模型"]["W4"]["全局从格试断"]=="从财":special.append("从财")
    if killer_mode["模式"]["G2"]["全局从格试断"]=="从杀":special.append("从杀")
    if len(special)==1 and ordinary==UNKNOWN and not rival:
        selected={"从财":"财","从杀":"杀"}[special[0]]
        basis=special[0]+"实验模式"
    elif not special and ordinary!=UNKNOWN and not rival:
        selected=ordinary;basis="所检月令用途与完整路线"
    else:selected=UNKNOWN;basis="竞争或条件不足"
    function_state=("印支持与受扰并存" if clean_month and hurt_month else
                    "印所检完整" if clean_month else
                    "印目的保留、现受扰" if hurt_month else UNKNOWN) if "印" in p5 else UNKNOWN
    return {"P3":base,"P5月令目的":p5,"P6竞争目的":p6,"印支持依赖":dependency,
            "月印功能":function_state,"完整所检族":sorted(intact),
            "月印完整数":len(clean_month),"同月印官路径完整":clean_month_officer,
            "普通用途试断":ordinary,"特格竞争":special,
            "P7实验主用":selected,"P7依据":basis,"全局成破":UNKNOWN,"全局实际用神":UNKNOWN,
            "限制":"月令本气不是实证司权；财得时代理、局部路线及特格均实验；P7为明确可反驳的限定主用试断，非全局验收；依赖不是唯一用神"}



# R13y: compare route occurrence with sufficient impairment; do not modify
# the previously frozen actual-edge worlds or strict intact-route tests.
def use_guard_experiment(chart,graph,world,purpose,cap,adjudicated,mediation,integrity=None):
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    states={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def key(e):return (e["源"],e["目标"],e["关系"])
    def state(e):return states.get(key(e),UNKNOWN)
    def active(e):return state(e)=="有效"
    def record(e):return {"边":list(key(e)),"状态":state(e),"源":ns[e["源"]]["稳定标识"]}
    def roots(n):
        return any(x["where"]=="hidden" and x["qi"]=="本气" and element(x)==element(n)
                   for x in ns.values())
    def exposed_rooted(e):
        n=ns[e["源"]]
        return n["where"]=="stem" and roots(n)
    def possible(e):return state(e)!="失效"
    target=adjudicated["P5月令目的"]
    body=next(n["id"] for n in ns.values() if n["十神"]=="日主")
    dm=chart["day_master"]["element"]
    self_reserve=any(n["position"] in ("年","月","日","时") and n["where"]=="hidden"
                      and n["qi"]=="本气" and element(n)==dm for n in ns.values())
    month=purpose["月令本气族"]
    old=adjudicated["P7实验主用"]
    special=adjudicated["特格竞争"]
    rival=len(adjudicated["P6竞争目的"])>1
    # A positive route may be examined even if an opponent is effective;
    # exact source and recipient are kept, no hidden attack deleted.
    rows=[]
    if target==["财"]:
        month_output=bool({month,purpose["月干族"]}&{"食神","伤官"})
        for i,n in ns.items():
            if n["十神"] not in W:continue
            gen=[e for e in es if e["目标"]==i and e["关系"] in ("食神生财","伤官生财") and
                 (ns[e["源"]]["position"]=="月" or month in ("食神","伤官") and ns[e["源"]]["position"] in ("年","时") and ns[e["源"]]["where"]=="stem")]
            timely=month=="财" and n["position"]=="月" and n["where"]=="hidden" and n["qi"]=="本气"
            peer=[e for e in es if e["目标"]==i and e["关系"]=="比劫分财"]
            feed=[e for e in es if e["源"]==i and e["关系"]=="财生杀"]
            attacks=[(f,a) for f in feed for a in es if a["源"]==f["目标"] and a["目标"]==body and a["关系"]=="杀攻身"]
            # Independent reserve is a contextual premise, not an edge
            # negation. An exposed rooted peer is a stronger objection.
            strong_peer=any(active(e) and exposed_rooted(e) for e in peer)
            possible_strong_peer=any(possible(e) and exposed_rooted(e) for e in peer)
            pressure=any(active(f) and active(a) for f,a in attacks)
            possible_pressure=any(possible(f) and possible(a) for f,a in attacks)
            for g in ([e for e in gen if active(e)] if month_output else ([None] if timely else [])):
                source_harms=[] if g is None else [e for e in es if e["目标"]==g["源"] and
                        e["关系"] in ("偏印夺食","印制伤官")]
                # Do not mistake an active hidden peer for a demonstrated
                # sufficient loss; do not excuse an independent exposed
                # threat or an active wealth-to-killer attack.
                severe=strong_peer or pressure or any(active(e) and exposed_rooted(e) for e in source_harms)
                unresolved=possible_strong_peer or possible_pressure or any(possible(e) and exposed_rooted(e) for e in source_harms)
                qualified=(self_reserve and cap["结果"]=="能任财" and not severe and not unresolved)
                rows.append({"族":"财","载体":n["稳定标识"],"正路径":None if g is None else list(key(g)),
                             "任财":cap["结果"],"独立自根":self_reserve,"比劫":[record(e) for e in peer],
                             "源受制":[record(e) for e in source_harms],"党杀链":[[record(f),record(a)] for f,a in attacks],
                             "强攻击代理":severe,"强攻击未决代理":unresolved,"限定支持":qualified,
                             "功能发生":True})
    elif "印" in target:
        # Joint officer-print purpose: exact same monthly print. Food
        # candidate is not the explicit 伤官 predicate in A L1870.
        for row in mediation["逐官杀"]:
            if row["攻身边"][2]!="官克身" or set(target)!={"印","官"}:continue
            i=row["攻身边"][0]
            harms=[e for e in es if e["目标"]==i and e["关系"] in ("伤官伤官星","食神克官候选")]
            for p in row["印路径"]:
                a,b=p["边"]
                if ns[a[1]]["position"]!="月" or ns[a[1]]["where"]!="hidden":continue
                if p["状态"]!="所检完整":continue
                observations=[]
                for harm in harms:
                    protect=[e for e in es if e["源"]==a[1] and e["目标"]==harm["源"] and e["关系"]=="印制伤官"]
                    protected=any(active(e) for e in protect)
                    # A L1870 specifically concerns 伤官. The food
                    # candidate remains recorded, not treated as proven
                    # sufficient damage unless independently supported.
                    severe=harm["关系"]=="伤官伤官星" and active(harm) and not protected and exposed_rooted(harm)
                    unresolved=harm["关系"]=="伤官伤官星" and possible(harm) and not protected and exposed_rooted(harm)
                    observations.append({"攻击":record(harm),"同印救应":[record(e) for e in protect],
                                         "有救应假说":protected,"强攻击代理":severe,"强攻击未决代理":unresolved})
                rows.append({"族":"印官","载体":ns[i]["稳定标识"],"正路径":p["边"],"官伤审查":observations,
                             "强攻击代理":any(x["强攻击代理"] for x in observations),
                             "强攻击未决代理":any(x["强攻击未决代理"] for x in observations),
                             "限定支持":not any(x["强攻击未决代理"] for x in observations),
                             "功能发生":True})
    # The stage guard is deliberately separate: continuity alone is not
    # absence of damage; D2 is a risk signal, not sufficient destruction.
    damage=bool(integrity and integrity["模型"]["D2"]=="受损")
    core_lost=bool(integrity and any(x["状态"]=="失效" for x in integrity.get("原核心状态",[])))
    positive=[x for x in rows if x["功能发生"] and (x["族"]!="财" or x["任财"]=="能任财")]
    bounded=[x for x in positive if x["限定支持"]]
    def choose(candidates,stage_guard):
        if old!=UNKNOWN:return old
        if rival or special or not candidates or stage_guard:return UNKNOWN
        f={x["族"] for x in candidates}
        return next(iter(f)) if len(f)==1 else UNKNOWN
    return {"目标":target,"逐路线":rows,"正路径数":len(positive),"有限护用路径数":len(bounded),
            "模型":{"L1":old,"L2":choose(positive,False),"L3":choose(bounded,False),
                    "L4":choose(bounded,damage or core_lost)},
            "阶段风险":damage,"原核心失效":core_lost,
            "依据":"A L418–482、1870、4837–4847；原创强攻击代理和局部救应",
            "限制":"L2只看正路径及承受，是刻意宽松对照；L3/L4强攻击代理不是原典已证充分损伤，未透/食神候选仍记录；不删除任何实际边。旧P7保留仅供比较；阶段风险不是充分破格。全局成破仍欠定"}



# R13aa: group reserve competing with division, and independent stage damage.
def reserve_guard_experiment(chart,graph,guard,adjudicated):
    """L5: only old-unclashed complete seasonal wealth group.
    L6: complete seasonal group may supply reserve despite natal clash.
    L7: like L6, but no inherited positive judgment through an observed
    stage damage/core-loss signal (abstention, not a global negative).
    The group is structural evidence, not an asserted transformation.
    """
    from . import heju
    dm=chart["day_master"]["element"]
    wealth=relations.KE[dm]
    month=chart["pillars"][1]["branch_element"]
    base=guard["模型"]["L4"]
    extra=[]
    for pos in ("大运","流年"):
        gz=next((n.get("phase_gz") for n in graph["载体"] if n["position"]==pos and n.get("phase_gz")),None)
        if gz:extra.append(gz[1])
    natal=heju.inspect_clash_scope(chart)
    phase=heju.inspect_clash_scope(chart,extra)
    ng={g["局"]:g for g in natal["会局竞争"] if g["五行"]==wealth}
    pg={g["局"]:g for g in phase["会局竞争"] if g["五行"]==wealth}
    full=month==wealth and bool(ng)
    clean=full and any(g["旧无冲口径"] for g in ng.values())
    # Compare occurrence-level clash pairs, not just a binary clash flag.
    new_clashes=[]
    for name,g in ng.items():
        if name not in pg:continue
        before={tuple(sorted(c["两载体"])) for c in g["冲对"]}
        new_clashes.extend({"局":name,"冲":c["冲"],"两载体":c["两载体"]}
            for c in pg[name]["冲对"] if tuple(sorted(c["两载体"])) not in before)
    # Only a direct monthly wealth route rejected by peer competition.
    # Do not rescue source loss, active or possible party-killer attack,
    # weak capacity or a different goal.
    candidates=[]
    if guard["目标"]==["财"] and not adjudicated["特格竞争"] and len(adjudicated["P6竞争目的"])==1:
        for row in guard["逐路线"]:
            if row["族"]!="财" or row["正路径"] is not None or row["任财"]!="能任财" or not row["独立自根"]:continue
            if row["限定支持"] or not row["强攻击未决代理"]:continue
            if any(f["状态"]!="失效" and a["状态"]!="失效" for f,a in row["党杀链"]):continue
            if row["源受制"]:continue
            # The only remaining reason for rejection is the rooted
            # exposed peer objection in the previous algorithm.
            candidates.append(row["载体"])
    stage_damage=guard["阶段风险"] or guard["原核心失效"]
    def trial(group):
        if base!=UNKNOWN:return base
        return "财" if group and candidates and not new_clashes and not stage_damage else UNKNOWN
    l5=trial(clean)
    l6=trial(full)
    l7=UNKNOWN if stage_damage else l6
    # Support and impairment are separate truth coordinates; neither
    # absence of support nor absence of a signal proves its negation.
    evidence_damage=stage_damage or bool(new_clashes) or any(x["强攻击代理"] for x in guard["逐路线"])
    support=(l6!=UNKNOWN)
    pair=("支持与损伤风险并存" if support and evidence_damage else
          "所检支持，损伤未证" if support else "损伤风险，支持未证" if evidence_damage else UNKNOWN)
    return {"模型":{"L4":base,"L5":l5,"L6":l6,"L7":l7},
            "财局":{"原局全字齐":full,"旧无冲":clean,"原局局":list(ng),"新增局冲":new_clashes},
            "仅分财拒绝的候选":candidates,"阶段损伤风险":stage_damage,
            "支持损伤双轴":pair,"全局成破":UNKNOWN,
            "依据":"A L452 巳酉丑金局且能任财；A L418–482；原局冲不自动破局",
            "限制":"L6为结构储备抗分夺假说，不能证明财未损；全字齐不是实际成局；新增冲只为风险；L7撤回正断不等于判破"}


# R13ac: a monthly officer need not be subordinated to a wealth purpose.
# The earlier L1–L7 functions remain byte-for-byte unchanged.
def officer_food_experiment(chart,graph,world,purpose,mediation,adjudicated,reserve):
    from . import heju,use_candidates
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def key(e):return (e["源"],e["目标"],e["关系"])
    def state(e):return st.get(key(e),UNKNOWN)
    def active(e):return state(e)=="有效"
    def possible(e):return state(e)!="失效"
    def rec(e):return {"边":list(key(e)),"状态":state(e)}
    dm=chart["day_master"]["element"]
    roots={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    self_root=dm in roots
    body=next(n["id"] for n in ns.values() if n["十神"]=="日主")
    clean_print={n["id"] for n in ns.values() if n["十神"] in I and element(n) in roots
                 and any(e["源"]==n["id"] and e["目标"]==body and e["关系"]=="印生身" and active(e) for e in es)
                 and all(state(e)=="失效" for e in es if e["目标"]==n["id"] and e["关系"]=="财克印")}
    # Capacity proxy independent of C4 wealth; compare own root vs actual
    # intact print reserve. Not a proof that the body is strong.
    reserve_ok=self_root or bool(clean_print)
    monthly=[n for n in ns.values() if n["position"]=="月" and n["where"]=="hidden" and n["十神"]=="正官"]
    natal_bs=[p["branch"] for p in chart["pillars"]]
    month_clash=any(natal_bs[1] in (a,b) and {a,b}<=set(natal_bs) for a,b in heju.LIUCHONG)
    phase_bs=[n["phase_gz"][1] for n in ns.values() if n.get("phase_gz")]
    new_month_clash=any({a,b}=={natal_bs[1],z} for a,b in heju.LIUCHONG for z in phase_bs)
    killer_edges=[e for e in es if e["关系"]=="杀攻身" and possible(e)]
    exposed_killers=[e for e in killer_edges if ns[e["源"]]["where"]=="stem"]
    rows=[]
    for n in monthly:
        i=n["id"]
        wealth=[e for e in es if e["目标"]==i and e["关系"]=="财生官" and active(e)]
        print_chain=[e for e in es if e["源"]==i and e["关系"]=="官生印" and e["目标"] in clean_print and active(e)]
        harms=[e for e in es if e["目标"]==i and e["关系"] in ("伤官伤官星","食神克官候选")]
        unprotected=[];protection=[]
        for a in harms:
            shields=[e for e in es if e["源"] in clean_print and e["目标"]==a["源"] and e["关系"]=="印制伤官" and active(e)]
            protection.append({"攻击":rec(a),"同攻击源救应":[rec(e) for e in shields]})
            if possible(a) and not shields:unprotected.append(a)
        strong_unprotected=[e for e in unprotected if e["关系"]=="伤官伤官星" and
                            ns[e["源"]]["where"]=="stem" and element(ns[e["源"]]) in roots]
        positive=bool(wealth or print_chain)
        # O1 is a stricter contrast: every possible attack/kill blocks.
        # O2 requires principal monthly officer but permits protected or
        # weaker concurrent opposition. O3 expands to all monthly qi.
        o1=n["qi"]=="本气" and positive and reserve_ok and not unprotected and not killer_edges and not month_clash and not new_month_clash
        o2=n["qi"]=="本气" and positive and reserve_ok and not strong_unprotected and not exposed_killers and not new_month_clash
        o3=positive and reserve_ok and not strong_unprotected and not exposed_killers and not new_month_clash
        rows.append({"官":n["稳定标识"],"本气":n["qi"]=="本气",
                     "生官":[rec(e) for e in wealth],"官印":[rec(e) for e in print_chain],
                     "护官":protection,"未护攻击":[rec(e) for e in unprotected],
                     "强未护攻击":[rec(e) for e in strong_unprotected],
                     "支持":{"O1":o1,"O2":o2,"O3":o3}})
    officials={k:"官" if any(x["支持"][k] for x in rows) else UNKNOWN for k in ("O1","O2","O3")}
    # Existing named pattern already recognizes the exact textual entry.
    # Reuse the condition (戊日庚申时, 岁月甲丙卯寅) without invoking
    # any source-labelled case or treating it as global 成格.
    hour=chart["pillars"][3]["ganzhi"]
    entry=chart["day_master"]["stem"]=="戊" and hour=="庚申"
    objections=[p["position"]+p["ganzhi"] for p in chart["pillars"][:2]
                if p["stem"] in "甲丙" or p["branch"] in "卯寅"] if entry else []
    food=[n["id"] for n in ns.values() if n["position"]=="时" and n["where"]=="stem" and n["十神"]=="食神"] if entry else []
    food_gen=[e for e in es if e["源"] in food and e["关系"]=="食神生财" and active(e)]
    food_harms=[e for e in es if e["目标"] in food and e["关系"]=="偏印夺食" and possible(e)]
    exposed_food_harms=[e for e in food_harms if ns[e["源"]]["where"]=="stem"]
    fd={"FD1":"食神" if entry and not objections else UNKNOWN,
        "FD2":"食神" if entry and not objections and food_gen and not food_harms else UNKNOWN,
        "FD3":"食神" if entry and not objections and food_gen and not exposed_food_harms else UNKNOWN}
    old=reserve["模型"]["L7"]
    purpose5=adjudicated["P5月令目的"]
    rival=len(adjudicated["P6竞争目的"])>1
    special=adjudicated["特格竞争"]
    def select(o,f):
        choices={x for x in (old,officials[o],fd[f]) if x!=UNKNOWN}
        if rival or len(choices)>1:return UNKNOWN
        if special and (officials[o]!=UNKNOWN or fd[f]!=UNKNOWN):return UNKNOWN
        # A damaged named food route is not equivalent to a global loss,
        # but a competing old wealth judgment must not erase its objection.
        if entry and objections and old=="财":return UNKNOWN
        return next(iter(choices)) if choices else UNKNOWN
    return {"官提名":{"主气":bool(any(x["本气"] for x in rows)),"月内":bool(rows)},
            "官路线":rows,"官竞争":officials,"官容量代理":{"自根":self_root,"完整印":len(clean_print),
                  "可能杀攻":len(killer_edges),"透杀可能":len(exposed_killers),
                  "原月支冲":month_clash,"阶段新增月冲":new_month_clash},
            "食神专旺":{"入口":entry,"岁月字面异议":objections,
                       "实际生财":[rec(e) for e in food_gen],"可能夺食":[rec(e) for e in food_harms],
                       "模型":fd},
            "模型":{"L7":old,"L8":select("O1","FD2"),"L9":select("O2","FD3"),"L10":select("O3","FD3")},
            "旧目的":purpose5,"实际成破":UNKNOWN,"实际用神":UNKNOWN,
            "严格条件":use_candidates.officer_food_conditions(
                monthly_officer=bool(monthly),food_special_structure=entry,food_special_objection=bool(objections) if entry else None),
            "依据":"M正官论、内十八格正官格、喜忌篇专旺；A L1870；独立承受/护官为原创试验",
            "限制":"O1/2/3比较官月令范围与保护；FD1字面、FD2/3实际食神功能；L8–10是竞争试断，不以特殊食神受扰等同全局破格；无独立验证"}



# R13ad: original-frame wealth vs a transformed/output-dominant frame.
def frame_family(body,other):
    if body==other:return "比劫"
    if relations.SHENG[body]==other:return "食伤"
    if relations.KE[body]==other:return "财"
    if relations.KE[other]==body:return "官杀"
    if relations.SHENG[other]==body:return "印"
    raise ValueError("unknown element relation")

def transformed_use_experiment(chart,graph,world,purpose,cap,adjudicated,officer_food):
    """Compare a new functional mechanism, not a new strength threshold.
    Original and hypothetical transformed reference frames are kept
    separate; no invented replacement day pillar or sexagenary chart.
    """
    from . import heju,huagi
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    st={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def active(e):return st.get((e["源"],e["目标"],e["关系"]))=="有效"
    dm=chart["day_master"]["element"]
    output=relations.SHENG[dm];wealth=relations.KE[dm]
    month=chart["pillars"][1]["branch_element"]
    natal_groups=[g for g in heju.detect_sanhe(chart)+heju.detect_sanhui(chart) if g["五行"]==output]
    clean_group=any(g["旧无冲口径"] for g in natal_groups)
    phase=[]
    for pos in ("大运","流年"):
        gz=next((n.get("phase_gz") for n in ns.values() if n["position"]==pos and n.get("phase_gz")),None)
        if gz:phase.append(gz)
    added_clashes=[(g["局"],gz) for g in natal_groups for gz in phase
                   if any(gz[1] in (a,b) and (b if gz[1]==a else a) in g["支"] for a,b in heju.LIUCHONG)]
    roots={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    visible_opposition=[n["稳定标识"] for n in ns.values() if n["where"]=="stem" and
                        n["十神"] in I|{"比肩","劫财","正官","偏官"}]
    rooted_support=[e for e in es if e["关系"] in ("印生身","比劫助身") and element(ns[e["源"]]) in roots
                    and st.get((e["源"],e["目标"],e["关系"]),UNKNOWN)!="失效"]
    core=[e for e in es if e["关系"] in ("食神生财","伤官生财") and active(e) and
          ns[e["源"]]["position"] in ("年","月","日","时") and
          element(ns[e["源"]])==output and ns[e["目标"]]["where"]=="stem" and
          ns[e["目标"]]["position"] in ("年","月","时")]
    hua=huagi.huagi_profile(chart)["化气候选"]
    frames=[]
    for x in hua:
        transformed=x["化出五行"]
        frames.append({"合":x["合"],"化出":transformed,"旧近似状态":x["化合状态"],
                       "月令得令代理":x["得令"],"竞争条件":x["竞争条件"],
                       "原财五行":wealth,"原财在化出坐标":frame_family(transformed,wealth),
                       "原食伤在化出坐标":frame_family(transformed,output),
                       "实际合化":UNKNOWN,
                       "限制":"只重标未参与化合的元素类别；若合干本身转化则其旧标签也不再可直接套用；非真化裁决"})
    partner=any(x["化出五行"]==output and x["得令"] and not x["竞争条件"]["原文排除线索"]
                and not x["竞争条件"]["其他竞争待辨"] for x in hua)
    entry=month==output and bool(natal_groups) and dm not in roots and not visible_opposition and not rooted_support and bool(core) and not added_clashes
    # QF1 demands the old no-clash group, QF2 allows a natal clash but
    # still demands the independently matched output transformation, QF3
    # tests whether matching is necessary at all. All retain original 财
    # as the goal of the output chain, never as transformed-frame 财.
    eligible={"QF1":entry and partner and clean_group,"QF2":entry and partner,"QF3":entry}
    q={k:"原财顺势支持" if v else UNKNOWN for k,v in eligible.items()}
    old=officer_food["模型"]["L10"]
    # Family compatibility is set inclusion, not string inequality.
    # A joint 印官 route and a separate 官 route are compatible but do
    # not by themselves prove the joint route in the reverse direction.
    prior=officer_food["模型"]["L7"]
    compatible=prior=="印官" and officer_food["官竞争"]["O3"]=="官" and officer_food["食神专旺"]["模型"]["FD3"]==UNKNOWN
    joint=prior if compatible and old==UNKNOWN else old
    def select(v):
        if len(adjudicated["P6竞争目的"])>1 or adjudicated["特格竞争"]:return joint
        if v==UNKNOWN:return joint
        if joint not in (UNKNOWN,"财"):return UNKNOWN
        return "财"
    return {"原日干五行":dm,"化出坐标":frames,"原局食伤全局":[g["局"] for g in natal_groups],
            "旧无冲":clean_group,"新增冲":added_clashes,"有化合方向线索":partner,
            "原财生财路径":[[e["源"],e["目标"],e["关系"]] for e in core],
            "原日主本气根":dm in roots,"透逆势":[list(x) for x in visible_opposition],
            "可能有根生扶":[[e["源"],e["目标"],e["关系"]] for e in rooted_support],
            "原承受":cap["结果"],"模式":q,"同族兼容修复":compatible and old==UNKNOWN,
            "模型":{"L10":old,"L11":joint,"L12":select(q["QF2"]),"L13":select(q["QF3"])},
            "实际合化":UNKNOWN,"实际全局成破":UNKNOWN,
            "依据":"A L1669/1671/2081；M消息赋 L444 化像得令、伤官用财；五行坐标为数学推导",
            "限制":"QF1–3是食伤主势顺势用原财假说，非原文已证从儿格；不把C4不能任财改为能任财；L12/13允许不同机制的原财用途试断；未证实际吉凶"}



# R13ae: distinguish shared attack from a source's independent supply.
def selective_soft_worlds(graph,h11,h13):
    """Only restore previously soft-unknown generation hypotheses.
    H14: exact carrier anchored and all actual attackers non-anchored.
    H15: alternatively, an independently anchored, already effective
    incoming supplier in H13. No recursion, no inference of no injury.
    """
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    def state(w):return {tuple(a["边"]):a["状态"] for a in w["边假设"]}
    a,b=state(h11),state(h13)
    def key(e):return (e["源"],e["目标"],e["关系"])
    supply={"财生官":{"食神生财","伤官生财"},"官生印":{"财生官"}}
    rows=[]
    for e in es:
        k=key(e);fn=e["关系"];src=e["源"]
        if fn not in supply or a.get(k)!="有效" or b.get(k,UNKNOWN)!=UNKNOWN:continue
        attacks=[f for f in es if f["目标"]==src and fn in DIRECTIONAL_BLOCK.get(f["关系"],())
                 and a.get(key(f))=="有效"]
        feeds=[f for f in es if f["目标"]==src and f["关系"] in supply[fn]
               and b.get(key(f))=="有效" and anchor(ns[f["源"]])]
        # Hard losses never qualify. A soft conflict remains recorded.
        independent=anchor(ns[src])
        weak=bool(attacks) and all(not anchor(ns[f["源"]]) for f in attacks)
        h14=independent and weak
        h15=independent and bool(attacks) and (weak or bool(feeds))
        rows.append({"边":list(k),"源独立锚代理":independent,"攻击":[list(key(f)) for f in attacks],
                     "独立锚攻击":[list(key(f)) for f in attacks if anchor(ns[f["源"]])],
                     "既有效补给":[list(key(f)) for f in feeds],"H14":h14,"H15":h15})
    out={"H13":h13}
    for m in ("H14","H15"):
        restored=[x["边"] for x in rows if x[m]]
        funcs={tuple(k[:1]+k[2:]) for k in restored}
        out[m]={**h13,"边假设":[*h13["边假设"],*[{"边":k,"状态":"有效","理由":m+" 独立锚/非递归供给竞争"} for k in restored]],
                "有效功能":sorted([*h13["有效功能"],*[list(f) for f in funcs]]),
                "功能受扰未决":[f for f in h13["功能受扰未决"] if tuple(f) not in funcs],
                "恢复边":restored,
                "限制":"仅财生官、官生印的软未决竞争；不覆盖其他功能，不证明充分护官"}
    return {"世界":out,"逐软未决":rows,"依据":"固定A L434/446/493/1870；原创载体独立锚与补给假说"}


# R13af: authority as an independent function, not mandatory generation.
def direct_officer_experiment(chart,graph,world,officer_food,prior,adjudicated):
    """O4 strict direct gate; O5 risk-tolerant principal monthly officer;
    O6 admits independently anchored secondary monthly officer; O7 permits
    all monthly officers and a weaker combined reserve proxy. O7 is a
    deliberately broad competitor, not a claim of actual capacity.
    """
    from . import use_candidates
    ns={n["id"]:n for n in graph["载体"]}
    es=graph["潜在关系"]
    states={tuple(a["边"]):a["状态"] for a in world["边假设"]}
    def key(e):return (e["源"],e["目标"],e["关系"])
    def state(e):return states.get(key(e),UNKNOWN)
    def active(e):return state(e)=="有效"
    dm=chart["day_master"]["element"]
    roots={element(n) for n in ns.values() if n["where"]=="hidden" and n["qi"]=="本气"}
    allroots={element(n) for n in ns.values() if n["where"]=="hidden"}
    exact={n["stem"] for n in ns.values() if anchor(n)}
    cap=officer_food["官容量代理"]
    reserve=cap["自根"] or cap["完整印"]>0
    # Actual rooted print may still be subject to attack. This deliberately
    # permissive proxy is kept apart from a clean reserve.
    rooted_prints=[e for e in es if e["关系"]=="印生身" and active(e) and
                   element(ns[e["源"]]) in roots]
    mixed=dm in allroots and bool(rooted_prints)
    damage=[e for e in es if e["关系"]=="财克印" and active(e) and
            e["目标"] in {p["源"] for p in rooted_prints}]
    rows=[]
    bystable={tuple(n["稳定标识"]):n for n in ns.values()}
    for row in officer_food["官路线"]:
        n=bystable[tuple(row["官"])];i=n["id"]
        direct=[e for e in es if e["源"]==i and e["关系"]=="官克身" and active(e)]
        intact=not row["强未护攻击"] and not cap["透杀可能"] and not cap["阶段新增月冲"]
        strict=intact and not row["未护攻击"] and not cap["可能杀攻"] and not cap["原月支冲"]
        qualified=bool(direct)
        o4=qualified and row["本气"] and reserve and strict
        o5=qualified and row["本气"] and reserve and intact
        o6=qualified and (row["本气"] or n["stem"] in exact) and reserve and intact
        o7=qualified and (reserve or mixed) and intact
        rows.append({"官":row["官"],"直接官作用":[list(key(e)) for e in direct],
                     "同干锚":n["stem"] in exact,"直接守卫":intact,"全守卫":strict,
                     "支持":{"O4":o4,"O5":o5,"O6":o6,"O7":o7},
                     "仍有官伤风险":bool(row["未护攻击"]),"另有杀压力":bool(cap["可能杀攻"]),
                     "原局月冲风险":cap["原月支冲"]})
    models={k:"官" if any(x["支持"][k] for x in rows) else UNKNOWN for k in ("O4","O5","O6","O7")}
    # Six-yin special mode has explicit scope variants. A text objection
    # to one mode does not negate the presence of ordinary monthly officer.
    hour=chart["pillars"][3]["ganzhi"]
    entry=chart["day_master"]["stem"]=="辛" and hour=="戊子"
    bs=[p["branch"] for p in chart["pillars"]]
    objections=[]
    if entry:
        if any(z in "午未" for z in bs):objections.append("午未")
        if bs.count("子")>1:objections.append("子多")
        if any(p["stem"] in "丙丁" for p in chart["pillars"]):objections.append("丙丁透")
    seasonal=entry and bs[1] in "辰戌丑未"
    special={"入口":entry,"字面异议":objections,"季月印读":seasonal,
             "S1":"朝阳条件候选" if entry and not objections and not seasonal else UNKNOWN,
             "S2":"朝阳读法待辨" if entry and not seasonal else UNKNOWN,
             "依据":"A L1427、1567、1782、2291；季月只作印看为独立异读"}
    old=prior["模型"]["L12"]
    def choose(k,broad=False):
        if models[k]==UNKNOWN:return old
        if len(adjudicated["P6竞争目的"])>1 or adjudicated["特格竞争"]:return old
        if officer_food["食神专旺"]["模型"]["FD3"]!=UNKNOWN:return old
        if old not in (UNKNOWN,"官","印官"):return UNKNOWN
        if broad and special["S2"]!=UNKNOWN:return UNKNOWN
        if not broad and special["S1"]!=UNKNOWN:return UNKNOWN
        return "印官" if old=="印官" else "官"
    return {"官直接路线":rows,"官竞争":models,"承载":{"旧独立储备":reserve,"全藏自根":dm in allroots,
              "组合储备试验":mixed,"有根印生身":[list(key(e)) for e in rooted_prints],
              "印受扰":[list(key(e)) for e in damage]},"六阴朝阳竞争":special,
            "模型":{"L12":old,"L14":choose("O5"),"L15":choose("O6",True),"L16":choose("O7",True)},
            "原文条件":use_candidates.direct_officer_conditions(monthly_officer=bool(rows)),
            "实际全局成破":UNKNOWN,"实际主用":UNKNOWN,
            "依据":"A L491/513–517、1427/1567/1782/2291；直接官用及组合储备是实验推导",
            "限制":"O4–7直接作用不是官为福的证明；O7允许有根印受扰及次藏自根，仅竞争对照。L14–16不推全局吉凶；朝阳字面候选不是实际成格"}


# R13ag: non-monotone accumulation of a resource may harm both neighbours.
def accumulation_experiment(chart,graph):
    """A L89 (supplier overload) and L91 (recipient accumulation).
    Compare structural proxies without reducing the five sickness names
    to the same total functional failure. Direct-anchor count is not qi.
    """
    from collections import Counter
    from . import relations
    nodes=graph["载体"]
    visible=Counter(element(n) for n in nodes if n["where"]=="stem")
    main=Counter(element(n) for n in nodes if n["where"]=="hidden" and n["qi"]=="本气")
    hidden=Counter(element(n) for n in nodes if n["where"]=="hidden")
    total={e:visible[e]+main[e] for e in relations.WUXING}
    dm=chart["day_master"]["element"]
    order=[dm,relations.SHENG[dm],relations.KE[dm],
           next(x for x in relations.WUXING if relations.KE[x]==dm),
           next(x for x in relations.WUXING if relations.SHENG[x]==dm)]
    roles=("身","食伤","财","官杀","印")
    vector={r:{"透":visible[e],"本气":main[e],"全藏":hidden[e],"锚":total[e]} for r,e in zip(roles,order)}
    rows=[]
    for source in relations.WUXING:
        control=next(x for x in relations.WUXING if relations.KE[x]==source)
        after=relations.SHENG[source]
        before=next(x for x in relations.WUXING if relations.SHENG[x]==source)
        for template,victim in (("T2",after),("T3",before)):
            # The two directions use distinct original sickness phrases.
            textkey=(template,victim,source)
            phrase=relations.SICKNESS[textkey]
            greater=total[source]>total[victim]
            tied=total[source]==total[victim] and main[source]>main[victim]
            n1=main[source]>=3 and main[victim]==0
            n2=main[source]>=2 and greater and total[control]==0
            n3=main[source]>=2 and (greater or tied) and total[control]==0
            n4=main[source]>=2 and (greater or tied)
            rows.append({"病象":phrase,"模板":template,"积聚":source,"受影响":victim,"制积聚者":control,
                         "源锚":total[source],"源本气":main[source],"目标锚":total[victim],
                         "目标本气":main[victim],"制积聚锚":total[control],
                         "模型":{"N1":n1,"N2":n2,"N3":n3,"N4":n4},
                         "实际程度":UNKNOWN})
    # If print accumulates, it may bury the body (T2) and obscure/drain
    # the officer supplying that print (T3). This is an independent risk
    # dimension; the two effects cannot be inferred as factual from counts.
    print_elem=order[-1]
    ds=[x for x in rows if x["积聚"]==print_elem]
    dual={k:all(x["模型"][k] for x in ds) for k in ("N1","N2","N3","N4")}
    return {"角色五行":dict(zip(roles,order)),"角色锚向量":{r:[v["透"],v["本气"]] for r,v in vector.items()},
            "角色全藏向量":vector,"逐病象":rows,"印积聚双向风险":dual,
            "实际病象":UNKNOWN,"依据":"A L89/91/4685；原创结构风险代理；相同角色锚向量不可由其本身区分",
            "限制":"N1–4只试结构过量风险；不以此判实际病象、身弱、破格、现实健康；N2–3以克源无锚作为限定代理，N4去该守卫"}

def overload_use_trial(accumulation,direct):
    """Deliberate falsification of a generic negative veto.
    Positive route and negative structural risk may both be present.
    """
    prior=direct["模型"]["L16"]
    dual=accumulation["印积聚双向风险"]
    trial=UNKNOWN if prior in ("官","印官") and dual["N3"] else prior
    return {"原用途":prior,"N3双风险":dual["N3"],
            "L17硬风险否决对照":trial,
            "支持损伤双轴":"官用支持与印积聚风险并存" if prior in ("官","印官") and dual["N3"] else
                "官用途支持" if prior in ("官","印官") else "印积聚风险" if dual["N3"] else UNKNOWN,
            "实际成破":UNKNOWN,
            "限制":"L17为刻意强否决反证对照，非推荐算法；双风险与官印用途支持并存不等于实际损伤"}


def build_experiment(pillars, dayun=None, year=None):
    """Runnable four-pillar entry point; each phase is a new coexisting graph.

    All outputs are experimental. Phase recomputation is not yet a dynamic law.
    No source labels or strict verdicts are read by the experimental functions.
    """
    from . import paipan, shishen_profile, phase_effects, use_candidates, alternative_use, experimental_r14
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
    natal=None
    natal_modes=None
    for dy,yr in phases:
        graph=phase_effects.phase_graph(chart,profile,dy,yr)
        pred=infer(chart,graph)
        old,new=use_candidates.compare(graph),alternative_use.inspect(graph)
        competition=context_competition(chart,graph,pred)
        combined={**pred,"模型":{**pred["模型"],"H5":competition["H5"]}}
        local=local_route_projection(graph,old,new,combined)
        joint=joint_route_projection(graph,old,new,combined,local)
        worlds=function_worlds(graph,pred)
        worlds.update(scoped_worlds(chart,graph,pred,worlds["H8"]))
        world_results={m:world_use(chart,graph,pred,w) for m,w in worlds.items()}
        purposes={m:purpose_experiment(chart,graph,pred,worlds[m]) for m in ("H11","H13")}
        caps={m:capacity_uncertainty(chart,graph,worlds[m],p["承受"]) for m,p in purposes.items()}
        if natal is None:
            natal=(graph,worlds,purposes)
        dynamics={m:{"C4":caps[m],"目标存续":goal_integrity(natal[0],natal[1][m],natal[2][m],graph,worlds[m]),
                     "P4":reselect_purpose(natal[2][m],graph,purposes[m],caps[m])} for m in purposes}
        integrated={m:integrate_goal(purposes[m],caps[m],dynamics[m]["目标存续"],dynamics[m]["P4"]) for m in purposes}
        degrees={m:killer_degree(chart,graph,worlds[m]) for m in purposes}
        degree_use={m:degree_routes(chart,graph,pred,worlds[m],degrees[m],caps[m]) for m in purposes}
        access={m:{a:killer_degree(chart,graph,w) for a,w in control_access(chart,graph,worlds[m]).items()} for m in purposes}
        burden={m:burden_experiment(chart,graph,worlds[m]) for m in purposes}
        combos=combination_worlds(graph)
        combo_routes=combination_routes(chart,graph,combos,worlds["H11"])
        killer_use={m:scoped_killer_use(chart,graph,pred,worlds[m]) for m in purposes}
        killer_group={m:killer_goal_projection(chart,graph,pred,worlds[m],killer_use[m],combos) for m in purposes}
        cumulative={m:repeated_damage(dynamics[m]["目标存续"]) for m in purposes}
        following={m:following_experiment(chart,graph,worlds[m],killer_group[m]) for m in purposes}
        modes={m:mode_experiment(chart,graph,worlds[m],killer_group[m],following[m]) for m in purposes}
        if natal_modes is None:
            natal_modes=modes
        phase_following={m:follow_phase(chart,graph,worlds[m],natal_modes[m],modes[m]) for m in purposes}
        wealth={m:wealth_modes(chart,graph,worlds[m],purposes[m],caps[m],modes[m]) for m in purposes}
        wealth_dep={m:wealth_dependence(chart,graph,worlds[m],wealth[m],modes[m]) for m in purposes}
        pressure_chain={m:wealth_pressure_chain(chart,graph,worlds[m]) for m in purposes}
        mediation={m:mediated_worlds(chart,graph,worlds[m]) for m in purposes}
        mediation_use={m:mediation_goal(chart,graph,purposes[m],mediation[m]) for m in purposes}
        adjudicated={m:purpose_adjudication(chart,graph,worlds[m],purposes[m],caps[m],mediation[m],wealth_dep[m],modes[m]) for m in purposes}
        use_guards={m:use_guard_experiment(chart,graph,worlds[m],purposes[m],caps[m],adjudicated[m],mediation[m],dynamics[m]["目标存续"]) for m in purposes}
        reserve_guards={m:reserve_guard_experiment(chart,graph,use_guards[m],adjudicated[m]) for m in purposes}
        officer_food={m:officer_food_experiment(chart,graph,worlds[m],purposes[m],mediation[m],adjudicated[m],reserve_guards[m]) for m in purposes}
        frames={m:transformed_use_experiment(chart,graph,worlds[m],purposes[m],caps[m],adjudicated[m],officer_food[m]) for m in purposes}
        selective=selective_soft_worlds(graph,worlds["H11"],worlds["H13"])
        selective_officer={m:officer_food_experiment(chart,graph,w,purposes["H13"],mediation["H13"],adjudicated["H13"],reserve_guards["H13"]) for m,w in selective["世界"].items()}
        direct_officer={m:direct_officer_experiment(chart,graph,w,officer_food[m] if m=="H11" else selective_officer[m],frames["H11" if m=="H11" else "H13"],adjudicated["H11" if m=="H11" else "H13"]) for m,w in {"H11":worlds["H11"],**selective["世界"]}.items()}
        accumulation=accumulation_experiment(chart,graph)
        overload_use={m:overload_use_trial(accumulation,v) for m,v in direct_officer.items()}
        r14strength={m:experimental_r14.strength(chart,graph,w) for m,w in {"H11":worlds["H11"],**selective["世界"]}.items()}
        r14risk=experimental_r14.concentration(chart,graph)
        r14reserve={m:experimental_r14.independent_reserve(chart,graph,w,r14strength[m]) for m,w in {"H11":worlds["H11"],**selective["世界"]}.items()}
        rows.append({"阶段":{"大运":dy,"流年":yr},
                     "基础":{"日主":chart["day_master"],"月令":chart["pillars"][1],
                             "依据":"YH-A-001/002 与共享排盘"},
                     "自主推演":pred,"局部取用":local,
                     "竞争实验":competition,"联合局部取用":joint,
                     "功能竞争":{m:functional_interference(graph,v) for m,v in combined["模型"].items()},
                     "功能世界":worlds,"功能世界取用":world_results,
                     "目的与承受实验":purposes,"岁运目的变化实验":dynamics,
                     "阶段综合功能":integrated,"制杀程度实验":degrees,"程度取用实验":degree_use,"制神接入实验":access,"共享承载实验":burden,"合杀竞争实验":combos,"合杀取用实验":combo_routes,"限定杀用实验":killer_use,"组级杀用实验":killer_group,"重复损伤审查":cumulative,"从杀竞争实验":following,"杀格模式实验":modes,"从杀岁运方向实验":phase_following,"财格模式实验":wealth,"从财依托竞争":wealth_dep,"财生官杀续接实验":pressure_chain,"印中介竞争实验":mediation,"印目标中介实验":mediation_use,"主用竞争试断":adjudicated,"护用竞争实验":use_guards,"财局储备护用实验":reserve_guards,"官食主用竞争":officer_food,"化象坐标取用竞争":frames,"限定软干扰实验":selective,"限定软干扰官用":selective_officer,"直接官用竞争":direct_officer,"积聚双向风险":accumulation,"积聚用途竞争":overload_use,"R14承载匹配":r14strength,"R14季节积聚":r14risk,"R14独立依托":r14reserve,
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
