# -*- coding: utf-8 -*-
"""R9m: limited, separately labelled readings of seasonal command texts."""
from . import qi_tendency, relations, canggan, shishen

# A/annotated 共载暗藏总诀. Only the reasonably parseable 酉 paragraph
# is modelled here, as successive durations, NOT a definitive reading.
A = {"酉": (("庚",7),("辛",8))}
# Additional 又论节气歌, annotated edition vol.1 L508-525.
# Select lines with explicit/orderable durations or remainder; no invented
# repairs for other months, no stretching to astronomical month length.
B = {
    "寅": (("戊",7),("丙",7),("甲",16)),
    # M2 L512–514: 阳木初旬、阴木中下两旬；旬按名义十日。
    "卯": (("甲",10),("乙",20)),
    "辰": (("乙",9),("癸",3),("戊",18)),
    "巳": (("庚",9),("丙",16),("戊",5)),
    "未": (("丁",9),("乙",3),("己",18)),
    "酉": (("庚",10),("辛",20)),
    "亥": (("戊",7),("甲",5),("壬",18)),
}
JIE = dict(zip("寅卯辰巳午未申酉戌亥子丑",
               ("立春","惊蛰","清明","立夏","芒种","小暑","立秋","白露","寒露","立冬","大雪","小寒")))
SOURCES = {
    "A": "YH-P-001 固定A本；评注本卷一L496-504同段",
    "B": "评注本卷一《又论节气歌》L506-525（电子转录，未核影印）",
    "S": "评注本卷一《二至阴阳相生理》L613-615（电子转录，未核影印）",
}


def _context(branch, ctx):
    depth = qi_tendency.month_depth(ctx)
    if depth["状态"] != "已计算":
        return depth, None
    nxt = "寅卯辰巳午未申酉戌亥子丑"[("寅卯辰巳午未申酉戌亥子丑".index(branch)+1)%12]
    if ctx["prev_jie"].get("name") != JIE[branch] or ctx["next_jie"].get("name") != JIE[nxt]:
        return {"状态":"欠定","原因":"节名与所给月支不一致"}, None
    return depth, depth["节后日数"]


def reading(branch, day_stem, ctx=None):
    if branch not in JIE or day_stem not in relations.GAN:
        raise ValueError("invalid month branch/day stem")
    depth, elapsed = _context(branch, ctx)
    rows=[]
    for ident,table in (("A",A),("B",B)):
        seq=table.get(branch)
        stem=None
        intervals=[]
        start=0
        for g,d in seq or ():
            intervals.append({"干":g,"起":start,"止（不含）":start+d,
                              "属月藏干":g in canggan.members_of(branch)})
            if elapsed is not None and start <= elapsed < start+d:
                stem=g
            start+=d
        status=("未编该月" if seq is None else "时刻欠定" if elapsed is None
                else "超出名义分日范围" if stem is None else "分日候选")
        rows.append({"读法":ident,"出处":SOURCES[ident],"状态":status,
                     "名义分日":intervals,"候选干":stem,
                     "候选十神":shishen.ten_god(day_stem,stem)["name"] if stem else None,
                     "是否月藏干":stem in canggan.members_of(branch) if stem else None,
                     "候选对日主":relations.relation(relations.ELEM_OF_GAN[stem],relations.ELEM_OF_GAN[day_stem]) if stem else None})
    candidates={x["候选干"] for x in rows if x["候选干"]}
    # Solstice text is applied only in the corresponding solar-term month.
    # Its wider temporal scope and exact crossing instant are not specified.
    solstice=None
    relevant=(branch=="子" and day_stem in "甲乙丙丁") or (branch=="午" and day_stem in "庚辛")
    if relevant:
        name="冬至" if branch=="子" else "夏至"
        pos="欠定"
        if elapsed is not None and (ctx.get("zhongqi") or {}).get("name")==name and "距中气日数" in depth:
            delta=depth["距中气日数"]
            pos="前" if delta<0 else "后" if delta>0 else "交点（原文未定）"
        desc=None
        if pos in ("前","后"):
            if day_stem in "甲乙":
                desc="木方死绝，水不甚吉利" if pos=="前" else "木乘暖气；尚须用神入格"
            elif day_stem in "丙丁":
                desc="遇水则灭" if pos=="前" else "不甚忌水；原文以木生解释"
            elif pos=="后":
                desc="金略有气，不甚忌火"
        solstice={"节气":name,"位置":pos,"原文条件描述":desc,"出处":SOURCES["S"],
                  "实际旺衰":"欠定","限制":"仅对应子/午月窄域；前后为历法事实，断语为文本条件而非实际吉凶"}
    return {"月内时间":depth,"分版本候选":rows,
            "跨读法比较":"冲突" if len(candidates)>1 else "候选一致（非定论）" if len(candidates)==1 and all(x["候选干"] for x in rows) else "证据不足",
            "二至条件":solstice,"实际司令":"欠定","实际得令":"欠定",
            "限制":"以真实节后连续日数、半开区间作研究假设；余日按名义30日补足，不拉伸、不跨节补齐。未编全表，不因非藏干删除候选，不以候选改取格或旺衰。"}


def membership_audit():
    """Compare names in the two implemented nominal readings to branch members.
    Durations are table coverage, not physical strength or empirical frequencies.
    """
    rows=[]
    for name,table in (("A",A),("B",B)):
        for branch,seq in table.items():
            members=set(canggan.members_of(branch))
            named={g for g,d in seq}
            rows.append({"读法":name,"月支":branch,"藏干":sorted(members),
                         "分日干":sorted(named),
                         "分日有而月藏无":sorted(named-members),
                         "月藏有而分日未列":sorted(members-named),
                         "名义总日数":sum(d for g,d in seq),
                         "分日非藏名义日数":sum(d for g,d in seq if g not in members)})
    return {"逐月读法":rows,"含非藏干的月读法数":sum(bool(x["分日有而月藏无"]) for x in rows),
            "性质":"已实现的分日读法对照，不代表全书十二月定本或实际气的比例",
            "同一时段多气用事":"欠定",
            "依据":"M2卷一L496–535；A本L66/83；M2 L579"}
