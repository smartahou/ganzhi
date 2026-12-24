"""R58 命例遮页。复算只读匿名题面和试读记录，无原书答案。"""
from pathlib import Path
import hashlib
import json
import sys

from yuanhai.engine import first_question as fq
from yuanhai.tools.r52_position import calendar_example
from yuanhai.tools.r55_freeze import DOCS, read, write


def digest(payload):
    raw = json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf8")).hexdigest()


def forecast(panel, readings):
    seen = {tuple(x["pillars"]) for x in read("../kb/supplemental/readings_r57.json")["记录"]}
    ids = [q["id"] for q in panel]
    if len(set(ids))!=len(panel) or ids!=[r["id"] for r in readings]:
        raise ValueError("试读记录与题面错位")
    out = []
    for q,a in zip(panel,readings):
        if set(q)!=set("id pillars ask known luck year".split()) or not q["known"]:
            raise ValueError("题面有缺项或混入答案")
        p,t = tuple(q["pillars"]),q["ask"]
        if p in seen:
            raise ValueError("与既有案例或本轮重复")
        calendar_example(q["pillars"])
        seen.add(p)
        if a["first"] not in fq.CODES or not all(a[k].strip() for k in
                ("reason","alternative","question","withdraw")):
            raise ValueError("缺试读依据、提问或改判条件")
        guess = fq.propose(p,t,q["luck"],q["year"])
        votes = {"程序":guess["首项"]["代号"], "试读":a["first"],
                 "一律看身":"A", "一律看格":"B","一律取象":"D",
                 "仅来意":"D" if t in ("财路","事业") else "B",
                 "仅原局":fq.propose(p)["首项"]["代号"]}
        out.append({"id":q["id"], "选择":votes, **guess})
    return out


def run():
    panel = read("r58_questions.json")
    readers = read("r58_reader.json")
    return {"题面摘要":digest(panel),"试读摘要":digest(readers),
            "类别":fq.CODES,"记录":forecast(panel,readers)}


if __name__=="__main__":
    output = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r58_frozen.json",output)
    print("冻结首项",len(output["记录"]))
