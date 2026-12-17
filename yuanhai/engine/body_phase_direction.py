# -*- coding: utf-8 -*-
"""R11j: phase contribution directions, not actual strength or fortune."""
from . import relations, canggan, shishen

DIRECTIONS = {"同":"扶","生":"扶","克":"制身","被生":"泄身","被克":"耗身"}
PRESSURE = {"制身","泄身","耗身"}

def inspect(day_stem, gz):
    if (len(gz)!=2 or gz[0] not in relations.GAN or gz[1] not in relations.ZHI
            or relations.GAN.index(gz[0])%2 != relations.ZHI.index(gz[1])%2):
        raise ValueError("invalid sexagenary phase")
    dm=relations.ELEM_OF_GAN[day_stem]
    carriers=[{"干":gz[0],"位":"透干"}]+[{"干":h["stem"],"位":h["qi"]} for h in canggan.hidden_of(gz[1])]
    for c in carriers:
        c["十神"]=shishen.ten_god(day_stem,c["干"])["name"]
        c["关系"]=relations.relation(relations.ELEM_OF_GAN[c["干"]],dm)
        c["方向"]=DIRECTIONS[c["关系"]]
        c["实际效力"]="欠定"
    def classify(cs):
        dirs={c["方向"] for c in cs}
        if not dirs:
            return "欠定"
        if dirs=={"扶"}:
            return "扶"
        if dirs<=PRESSURE:
            return "耗泄制"
        return "混合"
    return {"干支":gz,"逐载体":carriers,
            "透干方向":classify(carriers[:1]),"支本气方向":classify(carriers[1:2]),
            "干支本气方向":classify(carriers[:2]),"全藏方向":classify(carriers),
            "实际身强弱":"欠定","实际变化":"欠定",
            "限制":"五行方向是结构资格；印可能不生、比劫可能受制、克泄耗不必然降低实际身强弱。"}
 
def compare(day_stem, before, after):
    """Two expressly chosen phases. No assumption of chronological succession."""
    b,a=inspect(day_stem,before),inspect(day_stem,after)
    views={}
    for k in ("透干方向","支本气方向","干支本气方向","全藏方向"):
        pair=b[k],a[k]
        views[k]={"前":pair[0],"后":pair[1],
                  "方向转向":"转扶" if pair==("耗泄制","扶") else
                  "转耗泄制" if pair==("扶","耗泄制") else "无单向转向证据"}
    return {"前":b,"后":a,"分口径":views,"实际强弱变化":"欠定",
            "限制":"两阶段方向改变不等于合力改变；未比较其余生克的有效性、轻重及会局。"}

def conditional_direction(changes, *, other_contributions_fixed=False):
    """Partial order in a declared additive/monotone contribution hypothesis.

    Each entry denotes the change in an already established contribution's
    magnitude (not presence/absence of an edge). No weights or net sums.
    """
    if type(other_contributions_fixed) is not bool:
        raise ValueError("fixed context must be boolean")
    changes=list(changes)
    ids=set()
    signs=[]
    for c in changes:
        i=c["贡献"]
        if not isinstance(i,str) or not i or i in ids or not c.get("依据"):
            raise ValueError("unique contribution and reason required")
        ids.add(i)
        kind,delta=c["性质"],c["幅度变化"]
        if kind not in ("扶","耗泄制") or delta not in ("增加","减少","不变","欠定"):
            raise ValueError("invalid contribution comparison")
        signs.append(None if delta=="欠定" else 0 if delta=="不变" else
                     1 if (kind,delta) in (("扶","增加"),("耗泄制","减少")) else -1)
    if not other_contributions_fixed or not signs or None in signs or (1 in signs and -1 in signs):
        verdict="欠定"
    elif 1 in signs:
        verdict="趋强（条件模型）"
    elif -1 in signs:
        verdict="趋弱（条件模型）"
    else:
        verdict="同向量不变（条件模型）"
    return {"变化假设":changes,"其余贡献固定":other_contributions_fixed,
            "条件方向":verdict,"实际变化":"欠定",
            "限制":"单调可分贡献是假设，非原典充分定理；必须已知实际幅度次序及其余项固定。混合方向不以计数抵销。"}
