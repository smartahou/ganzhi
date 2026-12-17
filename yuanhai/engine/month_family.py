# -*- coding: utf-8 -*-
"""R11p: robustness of the monthly family across explicit named command readings."""
from . import bao_selection, month_command, shishen, relations

# Fixed A L78 names both water stems; no reconstructed day intervals.
NAME_ONLY={"子":("壬","癸")}
def family(day,stem):
    g=shishen.ten_god(day,stem)["name"]
    return next((k for k,v in bao_selection.GROUPS.items() if g in v),"非六格")

def inspect(chart, *, ctx=None):
    day=chart["day_master"]["stem"]
    month=chart["pillars"][1]
    branch=month["branch"]
    if ctx is None:
        ctx=chart.get("calendar_ctx",{}).get("jie_ctx")
    reading=month_command.reading(branch,day,ctx)
    sets=[{"读法":"月藏","依据":"固定A L83","干":[h["stem"] for h in month["hidden"]]}]
    for r in reading["分版本候选"]:
        stems=[q["干"] for q in r["名义分日"]]
        if stems:
            sets.append({"读法":r["读法"],"依据":r["出处"],"干":stems,
                         "时点候选":r["候选干"],"时点状态":r["状态"]})
    if branch in NAME_ONLY:
        sets.append({"读法":"A命名（无分日）","依据":"固定A L78 大雪壬、冬至癸","干":list(NAME_ONLY[branch])})
    for row in sets:
        row["类别"]=sorted({family(day,g) for g in row["干"]})
        row["逐干"]=[{"干":g,"类别":family(day,g)} for g in row["干"]]
        if row.get("时点候选"):
            row["时点类别"]=family(day,row["时点候选"])
    base=sets[0]["类别"]
    known=sorted({k for row in sets for k in row["类别"]})
    only=known[0] if len(known)==1 and known[0]!="非六格" and len(sets)>1 else None
    status=("已列月藏与分日命名类别一致" if only else
            "仅有月藏口径" if len(sets)==1 else
            "月藏类别被其他读法扩展" if set(known)-set(base) else "所列类别仍不唯一或非六格")
    return {"月支":branch,"逐读法":sets,"月藏类别":base,"已列类别并集":known,
            "跨已列读法唯一类别":only,"状态":status,
            "未编完整分日表":True,"实际司令":"欠定","实际取格":"欠定",
            "限制":"全月命名集合不等于某一时点司令；一致仅限已编及固定A命名范围。异本B待影印核对，不把额外命名造作原局藏干。"}

def officer_purity(chart):
    """A L501/511: test direct structural counterconditions of plain officer reading."""
    month=chart["pillars"][1]
    if not any(h["ten_god"]=="正官" for h in month["hidden"]):
        return {"月藏正官":False,"时杀条件":"不适用","实际取格":"欠定"}
    hits=[]
    for p in chart["pillars"]:
        if p["position"] not in ("年","时"):
            continue
        if p["stem_ten_god"]=="偏官":
            hits.append({"柱":p["position"],"干":p["stem"],"位":"透干"})
        hits.extend({"柱":p["position"],"干":h["stem"],"位":h["qi"]}
                    for h in p["hidden"] if h["ten_god"]=="偏官")
    hour=[h for h in hits if h["柱"]=="时"]
    return {"月藏正官":True,"年时偏官":hits,"时杀条件":"字面命中：难以正官言之" if hour else "未见此项时杀",
            "年时混杂条件":"字面命中" if hits else "未见此项年时偏官",
            "依据":"固定A L501/511","实际去留":"欠定","实际取格":"欠定",
            "限制":"若选月令正官的限定读法；未见此项不证明成格，藏杀有效性、去留与其他条件另查。"}
