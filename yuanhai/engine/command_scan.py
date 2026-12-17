# -*- coding: utf-8 -*-
"""R12g: scanned commentary calendar-command reading, independent of carriers.

The scan confirms the printed wording, not the calendar or efficacy model.
Nominal consecutive elapsed-day intervals are a declared interpretation.
"""
from . import month_command, canggan, relations, shishen, month_family, bao_selection, shishen_profile

SOURCE="NLC416-15jh007754-99036《评注渊海子平》卷一，纸页35–36，PDF页53–54"
URL="https://upload.wikimedia.org/wikipedia/commons/1/11/NLC416-15jh007754-99036_%E6%B7%B5%E6%B5%B7%E5%AD%90%E5%B9%B3_%E5%AD%90%E5%B9%B3%E7%9C%9F%E8%A9%AE.pdf"
TABLE={
    "子":(("壬",10),("癸",20)),
    "丑":(("癸",9),("辛",3),("己",18)),
    "寅":(("戊",7),("丙",7),("甲",16)),
    "卯":(("甲",10),("乙",20)),
    "辰":(("乙",9),("癸",3),("戊",18)),
    "巳":(("庚",9),("丙",16),("戊",5)),
    "午":(("丙",10),("丁",10),("己",9)),
    "未":(("丁",9),("乙",3),("己",18)),
    "申":(("己",7),("戊",3),("壬",3),("庚",17)),
    "酉":(("庚",10),("辛",20)),
    "戌":(("辛",9),("丁",3),("戊",18)),
    "亥":(("戊",7),("甲",5),("壬",18)),
}
NOTES={
    "丑":"影印字形疑作五宫；据子、寅之间次序及电子异文丑宫暂释，不视为无争议校字。",
    "午":"上旬阳火按丙及名义10日试读；10+10+9=29，余日不补。",
    "申":"影印明列己七、戊三、壬三、庚十七；己非通常申藏。",
    "戌":"影印第三日项为丁，网页PDF自动转录误为壬；据图校丁。",
}
def inspect(branch,day,ctx=None):
    if branch not in TABLE or day not in relations.GAN:
        raise ValueError("invalid month/day")
    depth,elapsed=month_command._context(branch,ctx)
    hidden=list(canggan.members_of(branch))
    pos=0
    intervals=[]
    current=None
    for stem,days in TABLE[branch]:
        row={"干":stem,"起":pos,"止（不含）":pos+days,
             "属月藏干":stem in hidden,"十神":shishen.ten_god(day,stem)["name"],
             "类别":month_family.family(day,stem),
             "对日主":relations.relation(relations.ELEM_OF_GAN[stem],relations.ELEM_OF_GAN[day])}
        if elapsed is not None and pos<=elapsed<pos+days:
            current=row
        intervals.append(row)
        pos+=days
    names=set(hidden)|{r["干"] for r in intervals}
    # The already implemented A/B/name-only readings must remain visible,
    # including A's explicitly named 子. This is a closed projection only.
    other=month_command.reading(branch,day,ctx)
    for r in other["分版本候选"]:
        names.update(q["干"] for q in r["名义分日"])
    names.update(month_family.NAME_ONLY.get(branch,()))
    families=sorted({month_family.family(day,x) for x in names})
    directions=sorted({relations.relation(relations.ELEM_OF_GAN[x],relations.ELEM_OF_GAN[day]) for x in names})
    gods=sorted({shishen.ten_god(day,x)["name"] for x in names})
    timed=[{"读法":"影印B","候选干":current["干"] if current else None}]
    timed.extend({"读法":r["读法"],"候选干":r["候选干"]} for r in other["分版本候选"] if r["名义分日"])
    active={r["候选干"] for r in timed if r["候选干"]}
    return {"月支":branch,"依据":SOURCE,"链接":URL,"校字说明":NOTES.get(branch,"影印字面与既有B表相合"),
            "月内时间":depth,"名义分日":intervals,"名义总日数":pos,
            "时点状态":"时刻欠定" if elapsed is None else "分日候选" if current else "超出名义范围",
            "时点候选":current,"时点逐读法":timed,
            "时点候选冲突":len(active)>1,
            "月藏外命名":sorted({r["干"] for r in intervals}-set(hidden)),
            "已列命名并集":sorted(names),"六格类别并集":families,
            "已列唯一六格":families[0] if len(families)==1 and families[0]!="非六格" else None,
            "已列唯一十神":gods[0] if len(gods)==1 else None,
            "已列唯一五行方向":directions[0] if len(directions)==1 else None,
            "实际司令":"欠定","实际取格":"欠定",
            "限制":"只涵盖月藏、旧A/B已编和影印B；固定A其余含混月份未完整形式化。影印B与旧B不算独立版本票数。分日命名不生成真实藏干；时点候选不等于实际司权。"}

def for_chart(chart):
    r=inspect(chart["pillars"][1]["branch"],chart["day_master"]["stem"],
              chart.get("calendar_ctx",{}).get("jie_ctx"))
    profile=shishen_profile.build_profile(chart)
    ps=profile["positions"]
    rows=[]
    for stem in r["已列命名并集"]:
        god=shishen.ten_god(chart["day_master"]["stem"],stem)["name"]
        family=month_family.family(chart["day_master"]["stem"],stem)
        exact=[dict(p) for p in ps.get(god,[]) if p["stem"]==stem]
        month=[p for p in exact if p["position"]=="月" and p["where"]=="hidden"]
        outside=[p for p in exact if not (p["position"]=="月" and p["where"]=="hidden")]
        peers=[{"十神":g,**p} for g,items in ps.items() for p in items
               if p["stem"]!=stem and relations.ELEM_OF_GAN[p["stem"]]==relations.ELEM_OF_GAN[stem]]
        follow=bao_selection.FOLLOW.get(family)
        rows.append({"命名干":stem,"十神":god,"六格类别":family,
                     "月藏同干":month,"其他同干载体":outside,"同五行异干载体":peers,
                     "日主自身同干":stem==chart["day_master"]["stem"],
                     "宝法后查":None if not follow else {"类别":follow[0],"关系":follow[1],"依据":follow[2],
                         "载体":[{"十神":g,**p} for g in bao_selection.GROUPS[follow[0]] for p in ps.get(g,[])]},
                     "实际获得司权":"欠定"})
    r["命名与真实载体"]=rows
    return r

def audit():
    rows=[inspect(b,d) for b in TABLE for d in relations.GAN]
    return {"月数":len(TABLE),"日干月支组合":len(rows),
            "旧B相合月数":sum(TABLE[b]==v for b,v in month_command.B.items()),
            "非藏干月份":{b:inspect(b,"甲")["月藏外命名"] for b in TABLE if inspect(b,"甲")["月藏外命名"]},
            "名义日数":{b:sum(n for _,n in v) for b,v in TABLE.items()},
            "唯一五行方向":sum(r["已列唯一五行方向"] is not None for r in rows),
            "唯一六格":sum(r["已列唯一六格"] is not None for r in rows),
            "唯一十神":sum(r["已列唯一十神"] is not None for r in rows)}
