"""揭页后重读，不回写 r58_frozen。试答是合成情景，不充当来人反馈。"""
from pathlib import Path
import sys

from yuanhai.engine import calendar, dayun, period_evidence, practice_reading
from yuanhai.tools import r58_read
from yuanhai.tools.r55_freeze import DOCS, read, write


def grid(p):
    # 探查只看支。用合法干支代表每个支，不假定各运真的经历了十二种流年。
    result = []
    for d in dayun.dayun_sequence(p[1],True,6):
        yes, replace, no_hour = [],[],[]
        for y in calendar.JIAZI[:12]:
            check = period_evidence.trace(p,d,y)
            for x in check["复核"]:
                if x["全取"]:
                    yes.append(y[1]+"年"+x["结构"])
                if x["暂不取时支"]["运岁都取"]:
                    no_hour.append(y[1]+"年"+x["结构"])
                if x["运支可代时支与岁同用"]:
                    replace.append(y[1]+"年"+x["结构"])
        result.append({"运":d,"运支本行属财":check["运支本行属财"],"实支齐":yes,
                       "暂不取时仍齐":no_hour,"运支可代时支与岁同用":replace})
    return result


def variants(q,scene,**period):
    data = {"四柱":q["pillars"],"问":q["ask"],"具体来意":scene,**period}
    initial = r58_read.run(data)
    changes = []
    for a in ("是","否"):
        for b in ("是","否"):
            review = r58_read.run(dict(data,答复=[a,b]))
            changes.append({k:review[k] for k in ("问答","改查","记录")})
    return {"题号":q["id"],"演示场景":scene,"初读先问":initial["初读"]["首项"]["先问"],
            "明确所问后":initial["下一问"],"合成反馈":changes}


def run():
    q = {x["id"]:x for x in read("r58_questions.json")}
    prev = {x["id"]:x["pillars"] for x in read("../kb/supplemental/readings_r57.json")["记录"]}
    p = q["Q08"]["pillars"]
    # 讲者只点出部分支，下面只比较支，不用示例年干解释原文。
    conditions = [("己亥","癸丑","讲堂己亥运丑年"),("庚子","壬辰","讲堂庚子运辰年"),
                  ("己亥","壬辰","固定辰年换运"),("壬辰","庚子","倒换子辰，非本例运序")]
    return {"范围":"揭页后解释，支的对照不作真实排历。合成问答不计入原书或现实成绩。",
            "Q08支位":[{"情形":name,**period_evidence.trace(p,d,y)} for d,y,name in conditions],
            "Q08六运各配十二年支":grid(p),
            "Q08三运连续对照":[period_evidence.screen(p,d) for d in dayun.dayun_sequence(p[1],True,5)[2:]],
            "旧例对照":{"邵财二":period_evidence.trace(prev["S02"],"甲子","丙寅"),
                      "梁癸未运":period_evidence.trace(prev["BL"],"癸未","丁酉"),
                      "梁另允许夹拱":practice_reading.read(prev["BL"],"癸未","丁酉")["运岁复查"]["层次"][-1]["须借夹支才齐"]},
            "面谈演示":[variants(q["Q05"],"单位经营"),variants(q["Q13"],"升迁"),
                        variants(q["Q15"],"任职或经商"),
                        variants(q["Q08"],"财源提前",大运="庚子",流年="壬辰")]}


if __name__=="__main__":
    output = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r58_replay.json",output)
    print("对照运数",len(output["Q08六运各配十二年支"]))
