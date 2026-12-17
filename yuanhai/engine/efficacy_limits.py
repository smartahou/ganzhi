# -*- coding: utf-8 -*-
"""R12n: textual failure of an action vs insufficiency vs adverse outcome.

A matched source statement is not automatically a chart fact. Qualitative
predicates belong to one designated edge; a season is a calendar fact only.
"""
from . import relations as rel, text_effect_evidence as sat
from .effect_counterfactual import key

# id, direction, source element, target element, explicit conditions,
# calendar restriction, consequence type, fixed-A line
RULES=(
 ("N01","克","火","金",("火隔水",),None,"阻断强读",4607),
 ("N02","克","金","木",("金沉水",),None,"阻断强读",4609),
 ("N03","克","金","木",("源为熔金","目标坚刚木"),"巳午未","不足",4653),
 ("N04","克","土","水",("源湿土","目标水泛"),"亥子丑","不足",4655),
 ("N05","克","金","木",("源出土之金",),None,"不足",4675),
 ("N06","生","木","火",("源浮木","水泛"),None,"阻断强读",4651),
 ("N07","生","土","金",("源燥土","火炎"),None,"不足",4649),
 ("N08","生","金","水",("源废铁销金",),None,"不足",4659),
)
GENERATES={"印生身","食神生财","伤官生财","财生官","财生杀","官生印","杀生印"}
CONTROLS={"食伤制杀","偏印夺食","伤官伤官星","印制伤官","财克印",
          "比劫分财","食神克官候选","杀攻身","官克身"}

def inspect(chart,graph):
    ns={n["id"]:n for n in graph["载体"]}
    month=chart["pillars"][1]["branch"]
    rows=[]
    for e in graph["潜在关系"]:
        direction="生" if e["关系"] in GENERATES else "克" if e["关系"] in CONTROLS else None
        if not direction:
            continue
        s,t=ns[e["源"]],ns[e["目标"]]
        for rid,d,src,dst,pre,season,consequence,line in RULES:
            if direction!=d or (rel.ELEM_OF_GAN[s["stem"]],rel.ELEM_OF_GAN[t["stem"]])!=(src,dst):
                continue
            if season and month not in season:
                continue
            rows.append({"ID":rid+":"+str(s["id"])+":"+str(t["id"])+":"+e["关系"],
                         "规则":rid,"边":list(key(e)),"前提":list(pre),"季节限制":season,
                         "后件":consequence,"依据":"固定A L"+str(line),"实际状态":"欠定"})
    return rows

def compare(chart,graph,edge,*,facts=(),denied=(),enabled=(),effect=None,adequacy=None):
    """Logical possibilities of one edge. '足' means sufficient for the
    specified function, not favourable or optimal. Zero efficacy cannot suffice.
    '不足' still allows some efficacy. Complete block is an extra reading.
    """
    e=tuple(edge)
    rows=[r for r in inspect(chart,graph) if tuple(r["边"])==e]
    if not rows:
        raise ValueError("outside textual scope")
    if effect not in (None,True,False) or (effect is not None and type(effect) is not bool):
        raise ValueError("invalid effect")
    if adequacy not in (None,True,False) or (adequacy is not None and type(adequacy) is not bool):
        raise ValueError("invalid adequacy")
    facts,denied,enabled=set(facts),set(denied),set(enabled)
    allowed={p for r in rows for p in r["前提"]}
    if facts&denied or (facts|denied)-allowed or enabled-{r["规则"] for r in rows}:
        raise ValueError("out-of-scope or contradictory conditions")
    models=[(False,False),(True,False),(True,True)]
    if effect is not None:
        models=[m for m in models if m[0]==effect]
    if adequacy is not None:
        models=[m for m in models if m[1]==adequacy]
    used=[]
    for r in rows:
        req=set(r["前提"])
        r["条件"]="不符" if req&denied else "匹配（假设）" if req<=facts else "欠定"
        if r["规则"] not in enabled or r["条件"]!="匹配（假设）":
            continue
        used.append(r["ID"])
        models=[m for m in models if not m[0]] if r["后件"]=="阻断强读" else [m for m in models if not m[1]]
    return {"边":list(e),"逐规则":rows,"启用并匹配":used,
            "相容状态":[{"有效":a,"足以完成所检功能":b} for a,b in models],
            "条件有效性":("有效" if models and all(m[0] for m in models) else
                         "失效" if models and not any(m[0] for m in models) else "欠定"),
            "条件充分性":("足" if models and all(m[1] for m in models) else
                         "不足" if models and not any(m[1] for m in models) else "欠定"),
            "条件互斥":not models,"实际状态":"欠定",
            "限制":"仅对指定生克边及其功能；形象谓词不由四柱数量自动推出。失效与不足不可混同；充分不等于吉利或不过度。"}

def summary(chart,graph):
    from collections import Counter
    rows=inspect(chart,graph)
    return {"候选":rows,"分规则":dict(Counter(r["规则"] for r in rows)),"已启用":[],"实际状态":"欠定"}
