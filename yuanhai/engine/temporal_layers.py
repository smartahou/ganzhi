# -*- coding: utf-8 -*-
"""R9n: source collation and non-equivalence of three temporal descriptions."""
from . import changsheng, month_command, relations as rel

# M2 卷一《论天干生旺死绝》L218–239: six explicitly named rows.
DIRECT_ROWS = {
    "甲": "亥子丑寅卯辰巳午未申酉戌",
    "乙": "午巳辰卯寅丑子亥戌酉申未",
    "庚": "巳午未申酉戌亥子丑寅卯辰",
    "辛": "子亥戌酉申未午巳辰卯寅丑",
    "壬": "申酉戌亥子丑寅卯辰巳午未",
    "癸": "卯寅丑子亥戌酉申未午巳辰",
}
SEASON_SOURCE = "M 卷二《详解定真论》L49：四时各旺七十二日，四季月土各旺十八日；电子转录水肚疑水旺"
STAGE_SOURCE = "M2 卷一《论天干生旺死绝》L218–239，六行可直接核对"
SEASON_MONTHS = dict(zip("寅卯辰巳午未申酉戌亥子丑","春春春夏夏夏秋秋秋冬冬冬"))
SEASON_ELEM = dict(zip("春夏秋冬","木火金水"))


def audit_table():
    results=[]
    for stem,seq in DIRECT_ROWS.items():
        for i,branch in enumerate(seq):
            got=changsheng.stage(stem,branch)[0]
            expected=changsheng.STAGES[i]
            results.append({"干":stem,"支":branch,"原文位":expected,"引擎位":got,"一致":got==expected})
    return {"直接核对格数":len(results),"一致":sum(x["一致"] for x in results),
            "未直接核对干":list("丙丁戊己"),"逐格":results,"出处":STAGE_SOURCE}


def inspect(stem, branch, ctx=None):
    if stem not in rel.GAN or branch not in SEASON_MONTHS:
        raise ValueError("invalid stem or branch")
    season=SEASON_MONTHS[branch]
    element=rel.ELEM_OF_GAN[stem]
    stage=changsheng.stage(stem,branch)[0]
    seasonal=[SEASON_ELEM[season]]
    if branch in "辰未戌丑":
        seasonal.append("土")
    command=month_command.reading(branch,stem,ctx)
    return {"四时":{"季节":season,"季节主行":SEASON_ELEM[season],
                    "季末土旺另列":branch in "辰未戌丑",
                    "粗分候选":seasonal,"与日干同五行":element in seasonal,
                    "名义日数":{"四时主行":72,"各季土":18,"合年":360},
                    "出处":SEASON_SOURCE,"限制":"季节粗分，不定真实72/18交点；不将四季主行表等同旺相休囚死全表"},
            "十二长生":{"位":stage,"干":stem,"支":branch,
                        "直接对校":stem in DIRECT_ROWS,"出处":STAGE_SOURCE if stem in DIRECT_ROWS else "YH-P-066及现有顺逆推导"},
            "分日司令": [{"读法":x["读法"],"候选干":x["候选干"],
                            "是否月藏干":x["是否月藏干"],"候选对日主":x["候选对日主"]}
                           for x in command["分版本候选"]],
            "月支五行对身":rel.relation(rel.ELEM_OF_ZHI[branch],element),
            "实际得令":"欠定","实际旺衰":"欠定",
            "限制":"四时主行、十干阶段、分日用事对象不同；不以任何一项自动覆盖另一项，不推出力量排序。"}


def officer_timing(day_stem, branch, positions, ctx=None):
    """Compare the two stems of the officer element without ranking efficacy.

    Command names are stem-level textual candidates, not additional physical
    carriers. A match to a stem never selects one of its repeated occurrences.
    """
    from . import shishen
    if day_stem not in rel.GAN or branch not in SEASON_MONTHS:
        raise ValueError("invalid stem or branch")
    cmd=month_command.reading(branch,day_stem,ctx)
    gods=("正官","偏官")
    rows=[]
    for stem in rel.GAN:
        god=shishen.ten_god(day_stem,stem)["name"]
        if god not in gods:
            continue
        t=inspect(stem,branch,ctx)
        rows.append({"干":stem,"十神":god,"原局载体":[dict(p) for p in positions.get(god,[]) if p["stem"]==stem],
                     "四时":t["四时"],"十二长生":t["十二长生"],
                     "分日命名匹配":[{"读法":r["读法"],"候选干":r["候选干"],
                                    "是否同干":None if r["候选干"] is None else r["候选干"]==stem,
                                    "是否同五行":None if r["候选干"] is None else
                                    rel.ELEM_OF_GAN[r["候选干"]]==rel.ELEM_OF_GAN[stem],
                                    "状态":r["状态"]} for r in cmd["分版本候选"]],
                     "实际力量":"欠定"})
    readings=[]
    for r in cmd["分版本候选"]:
        g=r["候选十神"]
        readings.append({"读法":r["读法"],"候选干":r["候选干"],"状态":r["状态"],
                         "官杀类别":g if g in gods else None,
                         "原局同干官杀存在":None if r["候选干"] is None else any(
                             q["干"]==r["候选干"] and q["原局载体"] for q in rows),
                         "实际司令":"欠定"})
    labels=[r["官杀类别"] for r in readings]
    conflict=len(set(labels)-{None})>1
    return {"原局官杀俱见":all(bool(positions.get(g)) for g in gods),"月支":branch,
            "月内时间":cmd["月内时间"],"逐干":rows,"版本候选":readings,
            "官杀司令候选冲突":conflict,
            "实际官杀强弱":"欠定","实际去留":"欠定",
            "依据":"YH-P-049评注（节气深浅与轻重）/ YH-P-001 分日异文",
            "限制":"同干命名匹配不等于载体实际得令；未出现的司令候选不增造十神；十二长生不是力量排序。"}


def officer_midterm_routes(chart):
    """P018/P086: narrow 甲日辛官 example; alternative entry routes.
    These are textual entry conditions only, not a final 正官格 verdict.
    """
    if chart["day_master"]["stem"] != "甲":
        return {"范围":"不适用（仅甲日辛官原例）","路线":[],"实际成格":"欠定"}
    pillars=chart["pillars"]
    month=pillars[1]["branch"]
    ctx=chart.get("calendar_ctx",{}).get("jie_ctx") or {}
    depth=month_command.reading(month,"甲",ctx)["月内时间"]
    mid=ctx.get("zhongqi") or {}
    after=None
    if month=="酉" and mid.get("name")=="秋分" and depth.get("状态")=="已计算" and "距中气日数" in depth:
        delta=depth["距中气日数"]
        after=True if delta>0 else False if delta<0 else None
    exposed=[p["position"] for p in pillars if p["position"]!="日" and p["stem"]=="辛"]
    branches={p["branch"] for p in pillars}
    hidden=[p["position"] for p in pillars if any(h["stem"]=="辛" for h in p["hidden"])]
    def row(name,status,conditions):
        return {"路线":name,"结构条件":status,"仍须核实":conditions}
    return {"范围":"甲日辛官原例","月支":month,"秋分后":after,
            "辛透柱":exposed,"辛藏柱":hidden,"巳酉丑全字":set("巳酉丑")<=branches,
            "路线":[
                row("酉月秋分后","不匹配" if month!="酉" or after is False else
                    "结构匹配" if after is True else "时刻欠定",["官实际得令及成格","身旺及护用"]),
                row("辛未透而巳酉丑全字","结构匹配" if not exposed and set("巳酉丑")<=branches else "不匹配",
                    ["金局实际成局","官实际可用","身旺及护用"]),
                row("年时透辛且地支有官格","待证地支官格" if any(x in exposed for x in ("年","时")) else "不匹配",
                    ["地支实际官格（不能仅以藏辛代替）","身旺及护用"])
            ],"实际成格":"欠定","依据":"YH-P-018/086 A L513/515；M卷三 L16–23",
            "限制":"后两路线不以秋分后为必要条件；结构匹配并不证明官格已成立；秋分交点原文未明。"}


def stage_counterexamples(chart):
    """M2 vol.1 L589–590: specific hour contexts limiting stage-only inference."""
    dm=chart["day_master"]["stem"]
    hour=chart["pillars"][3]
    if (dm,hour["branch"]) not in (("丙","亥"),("戊","巳")):
        return {"原典局部反例":[],"实际旺衰":"欠定","实际取格":"欠定"}
    from . import shishen
    hidden=[{"干":h["stem"],"气位":h["qi"],"十神":shishen.ten_god(dm,h["stem"])["name"]}
            for h in hour["hidden"]]
    fire=dm=="丙"
    named=[h for h in hidden if h["干"]==("甲" if fire else "庚")]
    return {"原典局部反例":[{"范围":"丙日亥时" if fire else "戊日巳时",
             "日干时支长生":changsheng.stage(dm,hour["branch"])[0],
             "原典点名藏干":named,
             "结构说明":"亥藏甲印生丙" if fire else "巳藏庚食神；巳为庚长生",
             "其他作用待证":"印实际生身及全局取用" if fire else
                         "金伤官星的具体对象及效力；不改庚的食神身份",
             "限制":"死绝不必不利" if fire else "建禄不必有利",
             "出处":"M2 卷一《又论五行生旺衰絶吉凶》L589–590（未校影印）"}],
             "实际旺衰":"欠定","实际取格":"欠定"}
