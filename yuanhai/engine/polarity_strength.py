# -*- coding: utf-8 -*-
"""R12e: distinguish the polarity-specific month reading from global strength.

Fixed A L2813 and annotated 消息赋 L358–370. No extrapolation to all
stems or automatic inference of actual month-command efficacy.
"""
from . import relations, changsheng

def inspect(chart):
    p=chart["pillars"]
    d=p[2]["stem"]
    month=p[1]["branch"]
    roots=[{"柱":x["position"],"干":h["stem"],"支":x["branch"],"位":h["qi"]}
           for x in p for h in x["hidden"] if h["element"]==p[2]["stem_element"]]
    peer=[x["position"]+"干甲" for x in p if x["position"]!="日" and x["stem"]=="甲"]
    # The annotation distinguishes 甲 in 寅 and 乙 in 卯, not all ten stems.
    status=("甲正月得时（评注）" if (d,month)==("甲","寅") else
            "乙二月得时（评注）" if (d,month)==("乙","卯") else
            "乙正月阳木司势（评注）" if (d,month)==("乙","寅") else "未覆盖")
    gate=d=="乙" and month=="寅" and bool(peer) and any(r["支"]=="卯" for r in roots)
    return {"日干":d,"月支":month,"粗五行月令":relations.relation(p[1]["branch_element"],p[2]["stem_element"]),
            "阴阳月令读法":status,"甲透载体":peer if d=="乙" else [],
            "结构根":roots,"月令持势结构":gate,
            "原典限定候选":"弱（乙寅月、甲透、卯禄试读）" if gate else "未触发",
            "依据":"固定A L2813；评注五行元理消息赋 L358–370",
            "实际司令":"欠定","实际旺衰":"欠定",
            "限制":"仅检索明确乙木例的结构域；甲透是持势的试验代理，不是实际持势充分条件。不从失令、冲根或同类根计数直接推出全局旺弱。"}
