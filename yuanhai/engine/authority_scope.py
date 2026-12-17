# -*- coding: utf-8 -*-
"""R12i: separate pattern anchor, selected carrier and conditional authority.

Fixed A references refer to the repository's line-indexed base text.
No text-conditioned result is a global fortune or strength judgement.
"""
from . import month_family, shensha, changsheng, shishen_profile, effect_paths
from .effect_counterfactual import evaluate, key

WEALTH={"正财","偏财"}
OFFICER={"正官","偏官"}
PEER={"比肩","劫财"}

def inspect(chart, graph=None, *, month_use=None, strength=None, assumptions=(), selected_month=None):
    """Explicit premises are counterfactual, never inferred from a chart name.

    selected_month identifies a real *monthly hidden occurrence*, rather than
    a named seasonal stem or a concrete use carrier in another pillar.
    """
    if month_use not in (None,"有用","无用") or strength not in (None,"旺","弱"):
        raise ValueError("invalid explicit premise")
    if graph is None:
        graph=effect_paths.analyze_paths(shishen_profile.build_profile(chart)["positions"],
                                         day_stem=chart["day_master"]["stem"])
    ns={n["id"]:n for n in graph["载体"]}
    d=chart["day_master"]["stem"]
    y,m,day,h=chart["pillars"]
    if selected_month is not None:
        if type(selected_month) is not int or selected_month not in ns or not (
            ns[selected_month]["position"]=="月" and ns[selected_month]["where"]=="hidden"):
            raise ValueError("selected_month must be an actual monthly hidden occurrence")
    states={key(e):e["条件状态"] for e in evaluate(graph,list(assumptions))["改变的边"]}
    natal=[n for n in ns.values() if n["position"] in ("年","月","日","时") and n["十神"]!="日主"]
    def loc(pos=None,where=None,gods=None):
        return [n for n in natal if (pos is None or n["position"] in pos)
                and (where is None or n["where"]==where) and (gods is None or n["十神"] in gods)]
    monthly=loc(("月",),"hidden")
    visible=loc(("年","时"),"stem",WEALTH|OFFICER)
    # A L1656 requires strength for the exposed year/hour route; it does
    # not authorize an independent year-based pattern in the Bao reading.
    outside=[{"载体":n,"条件":"身旺","条件状态":"已给定（假设）" if strength=="旺" else
              "所需条件不符（假设）" if strength=="弱" else "欠定",
              "实际可用":"欠定","依据":"固定A L1656"} for n in visible]
    fc=loc(gods=WEALTH|OFFICER)
    fallback={"财官实体":fc,"印载体":loc(gods={"正印","偏印"}),
              "全藏无财官":not fc,"次看印绶":"全藏无财官字面满足" if not fc else "无有效财官读法另待证",
              "实际取印":"欠定","依据":"固定A L1660"}
    # Scope of hour-killer control: exact occurrence, not every killer.
    killers=[]
    for k in loc(("时",),gods={"偏官"}):
        edges=[e for e in graph["潜在关系"] if e["目标"]==k["id"] and
               e["关系"]=="食伤制杀" and ns[e["源"]]["position"]=="月"]
        vals=[states.get(key(e),"欠定") for e in edges]
        outcome=("月制干强条件匹配（假设）" if "有效" in vals and strength=="旺" else
                 "所列食伤月制路线受阻" if vals and all(v=="失效" for v in vals) else
                 "身旺条件不符（假设）" if strength=="弱" else "欠定")
        killers.append({"时杀":k,"月制边":[{"边":list(key(e)),"状态":v} for e,v in zip(edges,vals)],
                        "条件裁决":outcome,"实际制伏":"欠定","实际为权":"欠定",
                        "依据":"固定A L1397；食伤制杀为所检月制窄读"})
    # A L4377 distinguishes the selected wealth's location. The same peer
    # occurrence can have different textual cautions against different wealth.
    wealth=[]
    for n in loc(gods=WEALTH):
        scope=("月上财" if n["position"]=="月" else
               "时上偏财" if n["position"]=="时" and n["十神"]=="偏财" else None)
        if scope is None:
            continue
        peers=[e for e in graph["潜在关系"] if e["目标"]==n["id"] and
               e["关系"]=="比劫分财" and ns[e["源"]]["position"] in ("年","月","日","时")]
        wealth.append({"载体":n,"范围":scope,
                       "条文":"比肩不忌" if scope=="月上财" else "怕逢兄弟",
                       "分财边":[{"边":list(key(e)),"状态":states.get(key(e),"欠定")} for e in peers],
                       "实际分财":"欠定","实际喜忌":"欠定","依据":"固定A L4377；L4371/L4383财轻受劫另查"})
    # A L1675 describes taking a specified monthly use to the hour's 绝.
    # Stage is a fact from the table; the selected use is an explicit premise.
    reversal=[]
    for n in monthly:
        stage=changsheng.stage(n["stem"],h["branch"])[0]
        active=selected_month==n["id"] and month_use=="有用"
        if stage=="绝":
            reversal.append({"月藏":n,"时支":h["branch"],"十二长生":stage,
                             "条文条件":"返象条件匹配（假设）" if active else "须先证该月藏为用",
                             "实际失用":"欠定","依据":"固定A L1675"})
    # A L4297 qualifies a general gong filling taboo when the month is useful.
    from . import tege
    gong=[x for x in tege.detect(chart) if x["格"]=="拱禄拱贵"]
    filled=any(any("填实" in s for s in x["满足"]) for x in gong)
    gong_state=("提纲有用须另论（假设）" if filled and month_use=="有用" else
                "填实忌项仍待实际取格" if filled and month_use=="无用" else
                "提纲是否有用待证" if filled else "未检出已编填实结构")
    buildlu=shensha.LU[d]==m["branch"]
    # Do not erase the day/hour blade or the hidden peer. This is a monthly
    # interpretation only, and fire多 remains a separate unresolved premise.
    fire=[n for n in natal if n["position"] in ("年","时") and n["stem"] in "丙丁"]
    wu_scope=d=="戊" and m["branch"]=="午"
    return {"宝法月令入口":[{"载体":n,"类别":month_family.family(d,n["stem"])} for n in monthly],
            "年时透财官路线":outside,"无财官次看印":fallback,"时杀月制":killers,
            "财星位置忌项":wealth,"返象时支条件":reversal,
            "拱格填实与提纲":{"填实结构":filled,"条件裁决":gong_state,"依据":"固定A L1423/L4297"},
            "建禄另查财官":{"月建禄":buildlu,"财官透干":loc(where="stem",gods=WEALTH|OFFICER) if buildlu else [],
                          "依据":"固定A L4283/L4554"},
            "戊午月印刃":{"入口":wu_scope,"月刃读法":"勿作刃看（限定条文）" if wu_scope else "不适用",
                         "岁时火实体":fire if wu_scope else [],"火多":"欠定","实际取印":"欠定","依据":"固定A L1433"},
            "前提":{"月令有用":month_use,"身旺弱":strength,"指定月藏":selected_month},
            "实际取格":"欠定","实际用神":"欠定",
            "限制":"宝法取格入口与其他篇取用载体不等同。条件匹配仅对指定文本规则；不证实际得令、制伏、成格或吉凶。"}


# A L108: one reading of 制之/益之 takes the antecedent as the
# actual damaging object, rather than the month-use itself. Keep it scoped.
MONTH_GUARDS={
    "正官":"伤官伤官星","正财":"比劫分财","偏财":"比劫分财",
    "正印":"财克印","偏印":"财克印","食神":"偏印夺食",
}
CONTROL={"印制伤官","比劫分财","财克印","食伤制杀","合杀"}
FEED={"食神生财","伤官生财","官生印","杀生印","财生官","财生杀"}

def protect_month(graph, *, selected_month=None, assumptions=()):
    """Scoped A L108 guard, with the pronoun antecedent declared as a reading.

    Conditional preferences do not turn a rescue into an effective blockage.
    No other occurrence of the same stem inherits a guard.
    """
    ns={n["id"]:n for n in graph["载体"]}
    if selected_month is not None and (type(selected_month) is not int or selected_month not in ns or
       ns[selected_month]["position"]!="月" or ns[selected_month]["where"]!="hidden" or
       ns[selected_month]["十神"] not in MONTH_GUARDS):
        raise ValueError("expected a real scoped monthly use carrier")
    states={key(e):e["条件状态"] for e in evaluate(graph,list(assumptions))["改变的边"]}
    rows=[]
    edges=graph["潜在关系"]
    def describe(e):
        return {"边":list(key(e)),"源":ns[e["源"]],"目标":ns[e["目标"]],
                "状态":states.get(key(e),"欠定")}
    for target in ns.values():
        if target["position"]!="月" or target["where"]!="hidden" or target["十神"] not in MONTH_GUARDS:
            continue
        for attack in edges:
            if attack["目标"]!=target["id"] or attack["关系"]!=MONTH_GUARDS[target["十神"]]:
                continue
            selected=selected_month==target["id"]
            harmful=states.get(key(attack))=="有效"
            control=[describe(e) for e in edges if e["目标"]==attack["源"] and e["关系"] in CONTROL]
            feed=[describe(e) for e in edges if e["目标"]==attack["源"] and e["关系"] in FEED]
            rows.append({"月神":target,"坏月神边":describe(attack),"制其坏神候选":control,"益其坏神候选":feed,
                         "条文取向":"宜制坏神、不宜益坏神（条件读法）" if selected and harmful else "待证所选月神及伤害",
                         "制益并见":bool(control and feed),"有效制益并见":any(x["状态"]=="有效" for x in control) and any(x["状态"]=="有效" for x in feed),
                         "实际恢复":"欠定","依据":"固定A L108；L4837–4843指定用的护用条文",
                         "限制":"制之、益之以坏神为指代的试读；有效控制不等于阻断坏月神，益坏神不等于其力量已足；不跨载体传递。"})
    return {"逐月神":rows,"指定月神":ns.get(selected_month),"实际取用":"欠定"}
