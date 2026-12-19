# -*- coding: utf-8 -*-
"""R9p: compare scoped intact-use routes under a shared partial assignment.

These are deliberately narrow route tests, not all possible uses of a god.
A failed guard excludes the specified intact route, not a carrier or a whole chart.
"""
from .effect_counterfactual import evaluate, key
from . import print_rescue

WEALTH = ("正财","偏财")
PRINT = ("正印","偏印")


def compare(graph, *, strength=None, manifested=None, assumptions=(), adequacy=None, wealth_capacity=None):
    if strength not in (None,"身旺","身弱"):
        raise ValueError("invalid strength")
    if wealth_capacity not in (None, "能任财", "不能任财"):
        raise ValueError("wealth_capacity must be an independent aggregate assumption")
    if manifested is not None and type(manifested) is not bool:
        raise ValueError("manifested must be bool or None")
    nodes={n["id"]:n for n in graph["载体"]}
    edges=graph["潜在关系"]
    adequacy={} if adequacy is None else dict(adequacy)
    for i,s in adequacy.items():
        if type(i) is not int or i not in nodes or nodes[i]["十神"]!="偏官" or s not in ("无有效制伏","有制但不足","得宜","太过"):
            raise ValueError("invalid per-killer adequacy assumption")
    body=next(n["id"] for n in nodes.values() if n["十神"]=="日主")
    assumptions=list(assumptions)
    actual=evaluate(graph,assumptions)
    states={key(e):e["条件状态"] for e in actual["改变的边"]}
    def state(e):
        return states.get(key(e),"欠定")
    def clause(es, expect, name, basis):
        vals=[state(e) for e in es]
        # Positive clauses require all edges effective. Negative clauses
        # forbid the simultaneous efficacy of every edge in the path.
        if expect:
            result="受阻" if "失效" in vals else "满足" if all(v=="有效" for v in vals) else "欠定"
        else:
            result="受阻" if all(v=="有效" for v in vals) else "满足" if "失效" in vals else "欠定"
        return {"条件":name,"边":[list(key(e)) for e in es],"逐边状态":vals,
                "要求":"全部有效" if expect else "不得全部有效","状态":result,"依据":basis}

    def predicate(name, actual, expected, basis):
        return {"条件":name,"边":[],"逐边状态":[],"要求":expected,"假设":actual,
                "状态":"欠定" if actual is None else "满足" if actual==expected else "受阻", "依据":basis}

    def route(name, clauses):
        failed=[c for c in clauses if c["状态"]=="受阻"]
        unknown=[c for c in clauses if c["状态"]=="欠定"]
        return {"方案":name,"状态":"局部受阻" if failed else "待证" if unknown else "所检条件满足",
                "冲突条件":failed,"未决条件":unknown,
                "已满足条件":[c for c in clauses if c["状态"]=="满足"]}

    groups={n["十神"] for n in nodes.values()}
    has_triad=("伤官" in groups and bool(groups.intersection(WEALTH)) and bool(groups.intersection(PRINT)))
    if manifested is True and not has_triad:
        raise ValueError("俱彰 assumption requires all three groups structurally present")
    selected=("财" if strength=="身旺" else "印") if manifested is True and strength else None
    rows=[]
    for i,n in nodes.items():
        god=n["十神"]
        paths=[]
        if god in PRINT:
            guards=[clause([e],False,"此印不受有效财克","YH-P-023/082")
                    for e in edges if e["目标"]==i and e["关系"]=="财克印"]
            for e in edges:
                if e["源"]==i and e["目标"]==body and e["关系"]=="印生身":
                    paths.append(route("印生身且所检财不破此印",
                                       [clause([e],True,"此印有效生身","YH-P-062/064")]+guards))
        elif god in WEALTH:
            # P082 "用之为财，不可劫": a wealth-use intact route must
            # separately test division of this exact wealth occurrence.
            # Presence is not division; an unassigned edge is unknown.
            guards=[clause([e],False,"此财不受有效比劫分夺","YH-P-016/017/082")
                    for e in edges if e["目标"]==i and e["关系"]=="比劫分财"]
            for e in edges:
                if e["源"]!=i or e["关系"]!="财生杀":
                    continue
                for a in edges:
                    if a["源"]==e["目标"] and a["目标"]==body and a["关系"]=="杀攻身":
                        guards.append(clause([e,a],False,"此财不形成党杀攻身路径","YH-P-057/062"))
            for e in edges:
                if e["目标"]==i and e["关系"] in ("食神生财","伤官生财"):
                    paths.append(route(e["关系"]+"且所检党杀路径不贯通及此财未受分夺",
                                       [clause([e],True,"该来源有效生此财",e["依据"])]+guards))
        elif god=="正官":
            guards=[clause([e],False,"此官不受有效伤官之伤","YH-P-013/082")
                    for e in edges if e["目标"]==i and e["关系"]=="伤官伤官星"]
            for e in edges:
                if e["目标"]==i and e["关系"]=="财生官":
                    paths.append(route("财生官且此官不受伤",
                                       [clause([e],True,"该财有效生此官","YH-P-057")]+guards))
                if e["源"]==i and e["关系"]=="官生印":
                    for b in edges:
                        if b["源"]==e["目标"] and b["目标"]==body and b["关系"]=="印生身":
                            protect=[clause([f],False,"此印不受有效财克","YH-P-023/082")
                                     for f in edges if f["目标"]==e["目标"] and f["关系"]=="财克印"]
                            paths.append(route("官印生身且官印所检无伤",
                                [clause([e,b],True,"官印生身贯通","YH-P-062")]+guards+protect))
        elif god=="偏官":
            controls=[e for e in edges if e["目标"]==i and e["关系"]=="食伤制杀"]
            # Adequacy is aggregate for this killer, not attributed to a single food edge.
            for e in controls:
                paths.append(route("食伤制杀且此杀制伏得宜",
                    [clause([e],True,"该食伤有效制此杀","YH-P-020"),
                     predicate("此杀制伏总轻重",adequacy.get(i),"得宜","YH-P-019/020")]))
            for e in edges:
                if e["目标"]==i and e["关系"]=="合杀":
                    attack=next(a for a in edges if a["源"]==i and a["目标"]==body and a["关系"]=="杀攻身")
                    paths.append(route("身旺合杀且该杀不攻身",
                        [predicate("身旺假设",strength,"身旺","YH-P-020"),
                         clause([e],True,"具体合杀有效","YH-P-020"),
                         clause([attack],False,"该杀不攻身","YH-P-026")]))
                if e["源"]==i and e["关系"]=="杀生印":
                    for b in edges:
                        if b["源"]==e["目标"] and b["目标"]==body and b["关系"]=="印生身":
                            protect=[clause([f],False,"此印不受有效财克","YH-P-023/082")
                                     for f in edges if f["目标"]==e["目标"] and f["关系"]=="财克印"]
                            paths.append(route("杀印生身且所检印不破",
                                [clause([e,b],True,"杀印生身贯通","YH-P-057/064")]+protect))
        elif god in ("食神","伤官"):
            relation="食神生财" if god=="食神" else "伤官生财"
            guards=([clause([e],False,"此食不受有效夺食","YH-P-015/024/082")
                     for e in edges if e["目标"]==i and e["关系"]=="偏印夺食"]
                    if god=="食神" else
                    [clause([e],False,"此伤官不形成有效伤官星","YH-P-013/016")
                     for e in edges if e["源"]==i and e["关系"]=="伤官伤官星"])
            for e in edges:
                if e["源"]==i and e["关系"]==relation:
                    paths.append(route(relation+"（所检无伤）",
                        [predicate("身旺假设",strength,"身旺","YH-P-015" if god=="食神" else "YH-P-013"),
                         clause([e],True,"此食伤有效生该财",e["依据"])]+guards))
            # This is only the narrow intact-route reading; food/伤官 may
            # have other functions (including control) and alternate text readings.
        else:
            continue
        states_in=[p["状态"] for p in paths]
        summary=("未涵盖其取用方式" if not paths else
                 "至少一条所检条件满足" if "所检条件满足" in states_in else
                 "全部所检路线受阻" if all(x=="局部受阻" for x in states_in) else "待证")
        family="财" if god in WEALTH else "印" if god in PRINT else {"正官":"官","偏官":"杀","食神":"食神","伤官":"伤官"}[god]
        rows.append({"载体":n,"族":family,"所检路线":paths,"局部汇总":summary,
                     "玄机赋取舍":("符合该分支" if family==selected else "不符合该分支")
                                      if selected and family in ("财","印") else "未裁"})
    families={f:{"载体ID":[r["载体"]["id"] for r in rows if r["族"]==f],
                 "月令锚点ID":[r["载体"]["id"] for r in rows if r["族"]==f and r["载体"]["position"]=="月" and r["载体"]["where"]=="hidden"],
                 "满足路线数":sum(p["状态"]=="所检条件满足" for r in rows if r["族"]==f for p in r["所检路线"]),
                 "待证路线数":sum(p["状态"]=="待证" for r in rows if r["族"]==f for p in r["所检路线"]),
                 "受阻路线数":sum(p["状态"]=="局部受阻" for r in rows if r["族"]==f for p in r["所检路线"])}
              for f in ("官","杀","财","印","食神","伤官")}
    # P016 explicitly distinguishes wealth existing/being旺 from the body's
    # ability to bear it; P017 compares wealth and body rather than counts.
    # The endpoint is family-level, not a separate ability for every 财 node.
    wealth_rows = [r for r in rows if r["族"] == "财"]
    if wealth_capacity is not None and not wealth_rows:
        raise ValueError("wealth_capacity requires structural wealth")
    local_supported = any(r["局部汇总"] == "至少一条所检条件满足" for r in wealth_rows)
    capacity_state = ("不适用（无财载体）" if not wealth_rows else
                      "任财条件不满足（假设）" if wealth_capacity == "不能任财" else
                      "任财条件满足（假设）" if wealth_capacity == "能任财" else "欠定")
    wealth_endpoint = ("不适用" if not wealth_rows else
                       "任财条件受阻（假设）" if wealth_capacity == "不能任财" else
                       "局部路径及任财条件均满足（假设）" if local_supported and wealth_capacity == "能任财" else
                       "局部路径满足但任财未证" if local_supported else "欠定")
    peer_review = []
    for t in graph.get("比劫扶身分财竞争", []):
        assist, divide = state(t["扶身边"]), state(t["分财边"])
        peer_review.append({"比劫载体":t["比劫载体"],
                            "扶身边":list(key(t["扶身边"])), "分财边":list(key(t["分财边"])),
                            "扶身状态":assist, "分财状态":divide,
                            "条件结论":"扶身与分财同时有效（假设）" if assist == divide == "有效" else
                            "仅扶身有效（假设）" if assist == "有效" and divide == "失效" else
                            "仅分财有效（假设）" if assist == "失效" and divide == "有效" else
                            "两边均失效（假设）" if assist == divide == "失效" else "欠定",
                            "依据":t["依据"]})
    # P055 officer-use context: the same print restrains the same attacker
    # and the same wealth can nourish the officer while attacking that print.
    # Do not infer suppression or causation merely from one effective edge.
    officer_guards = []
    restraint = {}
    damage = {}
    funding = {}
    for e in edges:
        if e["关系"] == "印制伤官":
            restraint.setdefault(e["目标"], []).append(e)
        elif e["关系"] == "财克印":
            damage.setdefault(e["目标"], []).append(e)
        elif e["关系"] == "财生官":
            funding[(e["源"],e["目标"])] = e
    for h in edges:
        if h["关系"] != "伤官伤官星":
            continue
        for r in restraint.get(h["源"], []):
            rv,hv = state(r),state(h)
            outcome = ("护官所检条件满足（假设）" if rv=="有效" and hv=="失效" else
                       "指定伤官伤官星仍有效（假设）" if hv=="有效" else
                       "此印制伤官路线受阻（假设）" if rv=="失效" else "欠定")
            wealth = []
            for d in damage.get(r["源"], []):
                f = funding.get((d["源"],h["目标"]))
                if f is None:
                    continue
                wealth.append({"财载体":d["源"], "生官边":list(key(f)), "克印边":list(key(d)),
                               "生官状态":state(f), "克印状态":state(d),
                               "条件结论":"同一财生官且克护官之印（假设）"
                                 if state(f)==state(d)=="有效" else "未证两作用同时有效",
                               "是否阻断印制伤官":"欠定"})
            officer_guards.append({"官载体":h["目标"],"印载体":r["源"],"伤官载体":h["源"],
                                   "制伤边":list(key(r)), "伤官星边":list(key(h)),
                                   "制伤状态":rv,"伤官星状态":hv,"条件结论":outcome,
                                   "财的双重作用":wealth,"实际护官":"欠定",
                                   "依据":"YH-P-055/023/082",
                                   "限制":"须另证此官为用；两边状态独立，不推断因果、轻重或全局成格"})
    return {"共享假设":actual["假设"],"强弱假设":strength,"俱彰假设":manifested,
            "官护用路径":officer_guards,
            "比劫护印":print_rescue.inspect(graph,assumptions),
            "比劫双重作用审查":peer_review,
            "任财审查":{"财载体ID":[r["载体"]["id"] for r in wealth_rows],
                       "外部任财假设":wealth_capacity,"任财条件":capacity_state,
                       "局部生财路线支持":local_supported,"综合所检条件":wealth_endpoint,
                       "依据":"YH-P-016/017（能当其财、不能胜其财、财与日干强弱相等）",
                       "限制":"不由身旺或生财边推出能任财，不由不能任财删除生财边；非最终财用或吉凶裁决"},
            "逐杀轻重假设":adequacy,"六格路线汇总":families,
            "三类结构俱见":has_triad,"玄机赋限定取舍":selected,"逐载体比较":rows,
            "实际用神":"欠定",
            "限制":"六格均有窄域路线检索，未覆盖全部取法、财劫及救应；七杀轻重须独立假设。月令锚点仅结构，路线计数非力量或排序；全部所检路线受阻不是该载体无用。玄机赋仅比较财印，不排除其他格。"}


def purpose_damage_conditions(*, family, positive_function=None, sufficient_damage=None,
                              actual_protection=None):
    """Textual guard, independent of individual effect edges.
    A L4837–4847 states prohibitions; A L1870 specifies effective protection.
    A L418–482 distinguishes capacity and degrees of impairment.
    No implication from any effective attack to sufficient damage.
    """
    if family not in ("财","官","印","食神"):raise ValueError("unsupported family")
    if any(v is not None and type(v) is not bool for v in (positive_function,sufficient_damage,actual_protection)):
        raise ValueError("expected bool or None")
    if sufficient_damage is True and actual_protection is True:
        # They may coexist for different attacks, but not be asserted as
        # a resolved sufficient protection of the same specified function.
        status="同一功能条件冲突待辨"
    elif sufficient_damage is True:status="所指用途受损条件支持"
    elif positive_function is True and sufficient_damage is False:status="所检用途支持条件成立"
    else:status="欠定"
    return {"族":family,"文本条件":status,"实际成破":"欠定",
            "依据":"A L4837–4847；L1870；L418–482",
            "限制":"独立前提：充分损伤非攻击有效的同义词，实际护用非救神存在的同义词；不把条件代入当严格自主裁决"}


def officer_food_conditions(*, monthly_officer=None, officer_source=None, body_capacity=None,
                            sufficient_officer_damage=None, mixed_killer_resolved=None,
                            food_special_structure=None, food_special_objection=None,
                            actual_food_function=None):
    """Two source-scoped conditional routes. No new chart facts inferred.
    The special food condition is not a general rule for all 食神.
    """
    vals=(monthly_officer,officer_source,body_capacity,sufficient_officer_damage,mixed_killer_resolved,
          food_special_structure,food_special_objection,actual_food_function)
    if any(v is not None and type(v) is not bool for v in vals):raise ValueError("expected bool or None")
    def match(*v):return "前提不符" if False in v else "条件支持" if all(x is True for x in v) else "欠定"
    clean=None if sufficient_officer_damage is None else not sufficient_officer_damage
    food_clean=None if food_special_objection is None else not food_special_objection
    return {"正官局部条件":match(monthly_officer,officer_source,body_capacity,clean,mixed_killer_resolved),
            "食神专旺字面条件":match(food_special_structure,food_clean),
            "食神专旺功能条件":match(food_special_structure,food_clean,actual_food_function),
            "实际全局成破":"欠定","实际用神":"欠定",
            "依据":"M 卷二正官论、内十八格正官格；喜忌篇庚申时逢戊日；固定A L1870",
            "限制":"条件支持非自主证明；月内官与正气司权分开；专旺不自动推出独占主用"}


def direct_officer_conditions(*, monthly_officer=None, officer_has_place=None, body_not_weak=None,
                              sufficient_damage=None, mixed_killer_resolved=None,
                              wealth_generation=None):
    """A L491/513–517 and 1870: distinguish officer qualification,
    independently established body capacity and the optional wealth route.
    A direct-office reading is not a proof that 财 is unnecessary in all cases.
    """
    vals=(monthly_officer,officer_has_place,body_not_weak,sufficient_damage,mixed_killer_resolved,wealth_generation)
    if any(v is not None and type(v) is not bool for v in vals):raise ValueError("expected bool or None")
    clean=None if sufficient_damage is None else not sufficient_damage
    def match(*a):return "前提不符" if False in a else "条件支持" if all(v is True for v in a) else "欠定"
    return {"月官直接条件":match(monthly_officer,officer_has_place,body_not_weak,clean,mixed_killer_resolved),
            "财生官另断":wealth_generation,"实际官用":"欠定","全局成破":"欠定",
            "依据":"固定A L491、513–517、1870",
            "限制":"不由官在月即推出得地或身不弱；财生官并非此段字面唯一前提；官用竞争另证"}
