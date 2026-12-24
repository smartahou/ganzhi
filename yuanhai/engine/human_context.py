"""R59 书例复核。分开四柱中能复算的位置、讲者的解释和不同时间听到的事实。"""
from itertools import combinations

from . import experimental_r48, practice_reading as pr


def position(pillars):
    """只标明暗与同现，未据此推算现实身份。"""
    p = tuple(pillars)
    experimental_r48._check(p,None,None)
    nodes = pr._board(p)
    groups = {}
    for family in ("比劫","食伤","财","官杀","印"):
        groups[family] = {
            x:[name+"@"+loc for loc,g,name,c in nodes if c==family and loc[1]==x]
            for x in ("干","支")}
    pairs = {"干合":[],"支冲":[],"支六合":[]}
    for (a,(g,z)),(b,(h,w)) in combinations(zip(pr.PLACES,p),2):
        if pr.GAN_HE[g]==h:
            pairs["干合"].append(a+g+b+h)
        for table,k in ((pr.CLASH,"支冲"),(pr.PAIRS,"支六合")):
            if frozenset((z,w)) in table:
                pairs[k].append(a+z+b+w)
    roots = pr._select(nodes,"比劫",shown=False)
    return {"十神位置":groups,"关系":pairs,
            "藏干同五行":roots, "藏干与日干相同":[x for x in roots if x[-1]==p[2][0]],
            "财局实支齐":pr._formations({z for _,z in p},pr.rel.KE[pr.rel.ELEM_OF_GAN[p[2][0]]])}


# 背景资料的取得时间可以不明。作者回忆的答话依然只是书里记述的答话。
SOURCES = {"事先已知":"原已知道","书载背景":"背景所载","来人回话":"来人所述",
           "旁人补述":"旁人所述","后信转述":"后来信中提及","本人回忆":"事后回忆"}
NON_FACTS = ("设问","解释")
SCOPE = ("谁","何时","事项")


def _check(row, field):
    if (not isinstance(row,dict) or row.get(field) not in ("是","否")
            or any(not isinstance(row.get(k),str) or not row[k].strip() for k in SCOPE)):
        raise ValueError("核对须指明谁、何时、事项和是或否")


def compare(claim, records):
    """同一主体、时期、事项才可正反对照。词条由读者编码，不猜测自由文字同义。"""
    _check(claim,"假设")
    exact, excluded = [],[]
    for i,r in enumerate(records):
        _check(r,"回答")
        src = r.get("所据")
        if not isinstance(src,str) or (src not in NON_FACTS and src not in SOURCES):
            raise ValueError("未知资料来源")
        reasons = [k+"不同" for k in SCOPE if claim[k]!=r[k]]
        if src in NON_FACTS:
            reasons.append("只有"+src)
        if reasons:
            excluded.append({"序":i+1,"排除理由":reasons})
        else:
            exact.append({"序":i+1,"来源":SOURCES[src],"回答":r["回答"]})
    answers = {x["回答"] for x in exact}
    if not answers:
        state = "未回答"
    elif len(answers)>1:
        state = "说法冲突"
    elif claim["假设"] in answers:
        state = "同向"
    else:
        state = "相反"
    return {"所查":claim,"对照":state,"可对读":exact,"不采用":excluded}


def interview(card):
    if not isinstance(card,dict) or set(card)!={"记录","核对"} or not all(
            isinstance(v,list) for v in card.values()) or not card["核对"]:
        raise ValueError("请给一组记录和需要逐项核对的假设")
    return [compare(c,card["记录"]) for c in card["核对"]]
