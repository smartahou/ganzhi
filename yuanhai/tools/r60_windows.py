"""揭页后复算。年份为立春年，兼看可能交运的两段，不以运替人补写事件。"""
from functools import lru_cache
from pathlib import Path
import sys

from yuanhai.engine import calendar as cal, dayun, experimental_r48, practice_reading as pr
from yuanhai.tools.r55_freeze import DOCS, read, write


# 同一章相邻条目，纸205–206。只摘必要的盘、书载年份和作者所用运，非新盲题。
NEAR = [
    ("例二","甲戌 戊辰 丁卯 戊申",[(1975,"甲子")]),
    ("例三","辛巳 庚子 壬子 庚子",[(1972,"壬寅")]),
    ("例四","己卯 癸酉 丁丑 庚子",[(1972,"丁丑"),(1978,"戊寅")]),
    ("例五","甲辰 甲戌 乙巳 甲申",[(1975,None)]),
    ("例六","戊戌 戊午 己卯 己巳",[(1986,"丙辰")]),
]


@lru_cache(maxsize=128)
def candidates(p, gender, end):
    """从1870至最早所查年按四柱反查，不推断哪一世代才是本人。"""
    if gender not in ("M","F"):
        raise ValueError("缺排运方向依据")
    experimental_r48._check(p,None,None)
    found = []
    for y in range(1870,end+1):
        if cal.year_ganzhi_of_astro_year(y)!=p[0]:
            continue
        for j in range(cal.jdn_from_gregorian(y,2,1),cal.jdn_from_gregorian(y+1,2,8)):
            if cal.day_ganzhi_by_jdn(j)!=p[2]:
                continue
            minutes = 120*cal.ZHI.index(p[3][1])
            for offset in (-60,0,59):
                days,rem = divmod(minutes+offset,1440)
                h,m = divmod(rem,60)
                dob = cal.greg_from_jdn(j+days)
                ctx = cal.pillars_from_datetime(*dob,h,m)
                if tuple(ctx[k+"_gz"] for k in ("year","month","day","hour"))!=p:
                    continue
                solar = dict(zip(("y","m","d","hour","minute"),[*dob,h,m]))
                steps = dayun.dayun_full(ctx,*dob,h,m,gender,13)["steps"]
                found.append((y,offset,solar,steps))
    return found


def periods(sample, year):
    _,_,solar,steps = sample
    return [x["大运"] for x in dayun.annual_context(solar,steps,year)[1]["运段"]]


def filter_year(p, lucks, year):
    dm = p[2][0]
    gz = cal.liunian_ganzhi(year)
    name,role = pr._role(dm,gz[0])
    hurt = any(pr._role(dm,d[0])[0]=="伤官" for d in lucks)
    hidden = any(pr._role(dm,g)[0]=="正官" for g in pr._hidden(gz[1]))
    return {"运干伤官且年干正官":hurt and name=="正官",
            "运干伤官且年干官杀":hurt and role=="官杀",
            "运干伤官且年干或支藏正官":hurt and (name=="正官" or hidden),
            "流年支冲日支":frozenset((p[2][1],gz[1])) in pr.CLASH}


def check(p, gender, years):
    p = tuple(p)
    samples = candidates(p,gender,min(years))
    out = []
    for y in sorted({s[0] for s in samples}):
        variants = {}
        for yy,offset,solar,steps in samples:
            if yy!=y:
                continue
            exact = tuple(tuple(periods((yy,offset,solar,steps),v)) for v in years)
            # 另取最接近的整岁，只作敏感性对照。未仿造旧历逐时换算或贴节例外。
            age = int(steps[0]["start_age"]+0.5)
            whole = dayun.dayun_list(p[1],dayun.direction(p[0][0],gender)[0],age,13)
            alt = tuple(tuple(periods((yy,offset,solar,whole),v)) for v in years)
            variants.setdefault((exact,alt),[]).append(offset)
        for (result,alt),offsets in variants.items():
            out.append({"年柱所属年":y,"距时支中点分钟":offsets,
                        "年内相交大运":dict(zip(map(str,years),map(list,result))),
                        "起岁取整对照":dict(zip(map(str,years),map(list,alt)))})
    return out


def run():
    front = {r["id"]:r["pillars"] for r in read("r60_panel.json")["题面"]}
    p = tuple(front["E6"])
    rows = [*NEAR,("例七 E6"," ".join(p),[(1986,"伤官运")])]
    adjacent = []
    for label,s,events in rows:
        pillars = s.split()
        for year,given in events:
            item = {"书例":label,"四柱":pillars,"书载年":year,"书载运":given,
                    "分代复算":check(pillars,"F",[year])}
            for row in item["分代复算"]:
                lucks = row["年内相交大运"][str(year)]
                row["运干伤官且年干正官"] = filter_year(pillars,lucks,year)["运干伤官且年干正官"]
            adjacent.append(item)
    alternatives = []
    for candidate in candidates(p,"F",1986):
        y,offset,_,_ = candidate
        if y!=1945:
            continue
        ledger = {}
        for year in range(1965,1990):
            for key,yes in filter_year(p,periods(candidate,year),year).items():
                ledger.setdefault(key,[])
                if yes:
                    ledger[key].append(year)
        alternatives.append({"距时支中点分钟":offset,**ledger})
    cross = {}
    for key,sex,years in [("E1","M",[1985,1986,1987,1992]),("E2","M",[1986]),
                          ("E4","F",[1986]),("E5","F",[1984,1985])]:
        cross[key] = check(front[key],sex,years)
    return {"范围":"揭页后解释。所有世纪候选均按年柱标注，不认定真实身份或生日。子初换日、依节三日折一年，交界年保留两运。",
            "例七对照":"条件假定年柱属1945。取面询年前25个完整立春年。年支冲日支为另外的竞争读法。",
            "例七逐法候选年":alternatives, "同章相邻各例":adjacent,"其他运年复核":cross}


if __name__=="__main__":
    out = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r60_windows.json",out)
    print(out["例七逐法候选年"][:1])
