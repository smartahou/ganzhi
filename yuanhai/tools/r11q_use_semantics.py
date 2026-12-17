# -*- coding: utf-8 -*-
"""R11q: source semantics and coverage; no text labels used for predictions."""
import json
from pathlib import Path
from yuanhai.tools import r11e_autonomy_audit as a
from yuanhai.engine import tuiyan

# Explicitly scope each occurrence; not a classifier of all words 用.
TEXT=(
 (452,"丁用壬官，用庚金为财","C-YH-006","十神命名及生官叙述",False),
 (456,"丙用癸官，用辛为财","C-YH-007","十神命名及财旺叙述",False),
 (460,"初运伤官见财格，取戊土为财","C-YH-024","明确初运格与所取财干，未区分同干载体",True),
 (663,"此日用癸为印","H5-02","印干命名及旺的叙述，未指定唯一载体",False),
 (665,"此日戊用丁为印綬","H5-03","印干命名及会局、财损印叙述",False),
 (667,"此命用卯为印，用癸为官","H5-04","并列印官角色，未指定唯一载体",False),
 (1855,"元命用神，方为我用","原则","所用贵神得位与日主能任分开",False),
 (1872,"四柱中所专用神，无官杀气，惟偏财正财当旺而已","原则","明确专用财的条件叙述，非具体命例",False),
 (2585,"身旺者用财，身弱者用印","原则","俱彰时强弱条件取舍",False),
 (4028,"以中和而为用","原则","总体原则而非指名载体",False),
 (4837,"用之为官，不可伤","原则","已选对象的保护条件",False),
)
def run():
    raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
    text=[]
    for line,quote,id,scope,selected in TEXT:
        assert quote in raw[line-1],(line,quote)
        text.append({"行":line,"引文":quote,"对象":id,"语义":scope,"明确阶段取用":selected})
    audit=a.run(a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    count={"载体":0,"无所检结构伤害边":0,"有结构边但效力欠定":0}
    charts={"有无所检伤害边载体":0,"有待证伤害载体":0}
    for r in audit["命例"]:
        f=next(s["finding"] for s in tuiyan.build_chain(r["四柱"])["chain"] if s["step"]=="用神·去留")
        rows=f["撮要护用对象审查"]["逐载体"]
        count["载体"]+=len(rows)
        for x in rows:
            count[x["局部证据"]]+=1
            assert x["护用结论"]=="未选用，不裁护用"
        charts["有无所检伤害边载体"]+=any(x["局部证据"]=="无所检结构伤害边" for x in rows)
        charts["有待证伤害载体"]+=any(x["局部证据"]=="有结构边但效力欠定" for x in rows)
    return {"文本":text,"载体统计":count,"命例统计":charts,"全局覆盖":audit["总体"],
            "限制":"文本语义为保守人工标注；初运明确所取财干仍不等于唯一载体；无所检边只在作用图范围成立。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
