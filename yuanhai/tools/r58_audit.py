"""R58 对照书面首项，与现实成败、命中率无关。"""
from collections import Counter
from pathlib import Path
import sys

from yuanhai.engine.first_question import CODES, propose
from yuanhai.tools import r58_freeze as freeze
from yuanhai.tools.r55_freeze import DOCS, read, write


def summarize(rows):
    return {"题数":len(rows), "原书分布":dict(Counter(r["书中"] for r in rows)),
            "各法首项相同":{k:sum(r["书中"]==r["选择"][k] for r in rows)
                         for k in rows[0]["选择"]}}


def crossed(panel, rows):
    table = []
    for q,r in zip(panel,rows):
        peers = [x for x in panel if x["ask"]==q["ask"] and x["id"]!=q["id"]]
        if not peers:
            continue
        options = [propose(x["pillars"],q["ask"],q["luck"],q["year"])["首项"]["代号"]
                   for x in peers]
        table.append({"id":r["id"],"原配相同":r["选择"]["程序"]==r["书中"],
                      "错配相同":options.count(r["书中"]),"错配总数":len(options)})
    return {"可比较":len(table),"原配相同":sum(x["原配相同"] for x in table),
            "错配平均相同":round(sum(x["错配相同"]/x["错配总数"] for x in table),3),
            "逐项":table}


def grade(records, keys, panel):
    if not records or [r["id"] for r in records]!=[x["id"] for x in keys]:
        raise ValueError("题号与原页错位")
    rows = []
    for r,x in zip(records,keys):
        if x["first"] not in CODES or not all(x[k].strip() for k in
                ("book","page","genre","cut","action","reason","alternative","feedback","limit")):
            raise ValueError("首项、原页或反馈缺失")
        rows.append({"id":r["id"],"来源":x["book"],"书中":x["first"],"选择":r["选择"]})
    if [q["id"] for q in panel]!=[r["id"] for r in rows]:
        raise ValueError("题面未对齐")
    seen = {tuple(r["pillars"]) for name in ("r55_input.json","r56_charts.json","r56_further.json")
            for r in read(name)}
    from yuanhai.tools.r55_audit import _old_panels
    seen.update(_old_panels())
    selected = [x for x in panel if tuple(x["pillars"]) not in seen]
    ids = {x["id"] for x in selected}
    primary = [r for r in rows if r["id"] in ids]
    pairs = Counter((r["选择"]["程序"],r["书中"]) for r in primary)
    return {"口径":"首项大类相同，不能代替理由相同、现实核实或预测成功。",
            "全部":summarize(rows),"主表":summarize(primary),
            "曾见四柱":[r["id"] for r in rows if r["id"] not in ids],
            "主表按书":{book:summarize([r for r in primary if r["来源"]==book])
                        for book in sorted({r["来源"] for r in primary})},
            "同题材错配":crossed(selected,primary),
            "程序到原书":{a+"→"+b:n for (a,b),n in sorted(pairs.items())},"逐例":rows}


def run():
    frozen = read("r58_frozen.json")
    if frozen!=freeze.run():
        raise ValueError("原问题或试读已变化")
    keys = read("../kb/supplemental/readings_r58.json")
    if freeze.digest(keys)!=read("r58_key_digest.json")["原页记录摘要"]:
        raise ValueError("原页标注偏离封存")
    return grade(frozen["记录"],keys,read("r58_questions.json"))


if __name__=="__main__":
    output = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r58_results.json",output)
    print(output["全部"])
