# -*- coding: utf-8 -*-
"""R11x: indirect officer routes in Ming volume 5.

These are textual mechanisms, never additional natal stems or ordinary
effective interaction edges. Thresholds for 多 are explicit trial readings.
"""
from collections import Counter
from itertools import combinations
from . import canggan

M = "识典 SDZJ0626 卷五"
E = "常先电子本卷二"
# id, name, day, exact day pillar or None, hour or None, source branch,
# minimum count (trial reading for 多), virtual target, virtual officer,
# explicit route obstruction branch, caution stems, caution branches,
# optional favourable branches, source, route description.
RULES = (
    ("FT-G", "飞天禄马格", "庚", None, None, "子", 2, "午", "丁", "", "丁", "午", "寅未戌", M+" L69 / "+E+" 飞天L59", "子冲午取丁"),
    ("FT-R", "飞天禄马格", "壬", None, None, "子", 2, "午", "己", "丑", "己", "午", "寅未戌", M+" L69 / "+E+" 飞天L59", "子冲午取己"),
    ("FT-X", "飞天禄马格", "辛", None, None, "亥", 2, "巳", "丙", "", "丙", "巳", "申酉丑", M+" L77–79 / "+E+" 飞天L104", "亥冲巳取丙"),
    ("FT-Q", "飞天禄马格", "癸", None, None, "亥", 2, "巳", "戊", "戌", "", "", "申酉丑", M+" L77–79 / "+E+" 飞天L104", "亥冲巳取戊"),
    ("DC-B", "倒冲格", "丙", None, None, "午", 1, "子", "癸", "未", "癸", "子", "", M+" L96 / "+E+" 倒冲L59", "午冲子取癸"),
    ("DC-D", "倒冲格", "丁", None, None, "巳", 1, "亥", "壬", "辰", "壬", "亥", "", M+" L102 / "+E+" 倒冲L84", "巳冲亥取壬"),
    ("YY-J", "子遥巳格", "甲", "甲子", "甲子", "子", 2, "酉", "辛", "申酉丑", "庚辛", "午", "", M+" L135–141 / "+E+" 子遥L59/78", "子藏癸遥合巳戊，动丙合酉辛"),
    ("YY-X", "丑遥巳格", "辛", "辛丑", None, "丑", 2, "巳", "丙", "子", "丙丁", "巳午", "申酉", M+" L145–147 / "+E+" 丑遥L59", "丑遥巳取丙"),
    ("YY-Q", "丑遥巳格", "癸", "癸丑", None, "丑", 2, "巳", "戊", "子", "戊己", "巳午", "申酉", M+" L145–147", "丑遥巳取戊"),
    ("HL-W", "合禄格", "戊", None, "庚申", "申", 1, "卯", "乙", "", "甲乙丙", "巳", "", M+" L118–125", "庚申合卯乙"),
    ("HL-Q", "合禄格", "癸", None, "庚申", "申", 1, "巳", "戊", "", "戊丙", "巳", "", M+" L131", "庚申合巳戊"),
    ("XH-Q", "刑合格", "癸", None, "甲寅", "寅", 1, "巳", "戊", "", "庚戊", "申巳", "", M+" L195–199 / "+E+" 刑合L59", "寅刑巳取戊"),
    ("MG-Y", "六乙鼠贵格", "乙", None, "丙子", "子", 1, "申", "庚", "", "庚辛", "寅午戌申酉丑", "", M+" L114", "子暗合巳，巳动合申取庚"),
    ("CY-X", "六阴朝阳格", "辛", None, "戊子", "子", 1, None, "丙", "", "丙丁", "午", "", M+" L190", "戊动丙取官（虚位未明）"),
)
# A source may name a real stem without defining it as a literal replacement.
# Only scope explicitly stated in the table can yield a textual obstruction.
def inspect_pillars(pillars, dayun=None, liunian=None):
    natal = list(zip(("年","月","日","时"), pillars))
    y,m,d,h = pillars
    branches = Counter(p[1] for p in pillars)
    out = []
    for rid,name,day,dp,hp,src,n,target,off,block,ts,tb,fav,evidence,route in RULES:
        if d[0] != day or (dp and d != dp) or (hp and h != hp) or branches[src] < n:
            continue
        def observe(items):
            # Do not collapse stem and branch hits on the same pillar.
            def both(stems="", zhi=""):
                return [pos+"干"+p[0] for pos,p in items if p[0] in stems]+[
                    pos+"支"+p[1] for pos,p in items if p[1] in zhi]
            real_target=both("",target or "")
            real_off=both(off,"")
            hidden_off=[pos+"藏"+off for pos,p in items if off in canggan.members_of(p[1])]
            return {"条文阻碍":both("",block), "忌项结构":both(ts,tb),
                    "明见目标支":real_target, "明透目标官":real_off, "实藏目标官":hidden_off,
                    "有利字结构":both("",fav), "同柱干支并见": [
                        pos+p for pos,p in items if p[0] in ts and p[1] in tb],
                    "目标官及目标支均见":bool(real_target and real_off)}
        initial=observe(natal)
        phases={}
        for label,gz in (("大运",dayun),("流年",liunian)):
            if gz:
                phases[label]={"新入":observe([(label,gz)]),
                               "并原局":observe(natal+[(label,gz)])}
        if dayun and liunian:
            phases["岁运并见"]=observe(natal+[("大运",dayun),("流年",liunian)])
        out.append({"规则":rid,"格":name,"入口":"所列结构匹配",
                    "来源支":[pos+"支"+p[1] for pos,p in natal if p[1]==src],
                    "多字门槛":n,"门槛说明":"多字取至少二为试验读法" if n==2 else "最低结构检索，不是充分条件",
                    "文献机制":route,"虚目标支":target,"目标正官干":off,
                    "原局":initial,"岁运":phases,"依据":evidence,
                    "条文路径状态":"该读法有明示阻碍" if initial["条文阻碍"] else "未检出所列阻碍",
                    "实际成破":"欠定","实际作用":"欠定","虚目标不入原局":True})
    competition=[]
    for a,b in combinations(out,2):
        shared=sorted(set(a["来源支"]) & set(b["来源支"]))
        same=a["目标正官干"]==b["目标正官干"]
        competition.append({"路线":[a["规则"],b["规则"]],"共用真实来源":shared,
                            "同目标官":same,"目标官计数不可叠加":same,
                            "实际取舍":"欠定"})
    return {"路线":out,"路线并见":competition,"实际唯一格":"欠定",
            "限制":"虚位不生成真实藏干、根气或生克边；忌项只定位，不由单字断减分，未见阻碍不等于有效。岁运不改变原局入口。"}

def inspect(chart, dayun=None, liunian=None):
    return inspect_pillars([p["ganzhi"] for p in chart["pillars"]],dayun,liunian)
