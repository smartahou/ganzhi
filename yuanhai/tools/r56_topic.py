"""R56 事项试验。freeze 不读取新增题的优劣，audit 先核对题面再评分。"""
from itertools import product
from pathlib import Path
import sys

from yuanhai.engine import topic_chain as model
from yuanhai.tools import r56_freeze as freeze, r56_audit as audit
from yuanhai.tools.r55_freeze import read, write, DOCS, calendar_example

OUT = DOCS / "r56_topic_frozen.json"
RESULT = DOCS / "r56_topic.json"


def one(r):
    p,t,a,b = (r[k] for k in ("pillars","topic","A","B"))
    order = freeze.order(p,a,b)
    _,old = freeze.program(p,a,b)
    trace = {g:model.profiles(p,t,g) for g in a+b}
    picks = {k:old[k] for k in ("守原处","仅问到达","旧主线")}
    picks.update({"恒早":order["先段"],"恒晚":freeze.SWAP[order["先段"]]})
    for k in trace[a[0]]:
        picks[k] = freeze.consensus(
            freeze.f.choose("A","B",trace[x][k],trace[y][k]) for x,y in product(a,b))
    return {**r, "运序":order, "排历见证":calendar_example(p),
            "三环":model.chain(p,t), "逐运":trace, "各法":picks}


def predict():
    dev = [{**r,**s} for r,s in zip(read("r56_charts.json"),read("r56_periods.json"))
           if r["topic"] in model.START]
    new = read("r56_further.json")
    seen = freeze.r55_audit._old_panels()
    for name in ("r55_input.json","r56_charts.json"):
        seen.update(tuple(r["pillars"]) for r in read(name))
    ids = set()
    for r in new:
        p = tuple(r["pillars"])
        if (p in seen or r["id"] in ids or set(r)!={"id","pillars","topic","A","B"}):
            raise ValueError("补试重复或字段不符")
        seen.add(p)
        ids.add(r["id"])
    return {"开发":[one(r) for r in dev], "补试":[one(r) for r in new]}


def run():
    saved = read(OUT.name)
    if saved!=predict():
        raise ValueError("补试判断不符封存")
    result = {}
    for group,name in (("开发","periods_r56"),("补试","periods_r56_more")):
        panel = saved[group]
        keys = read("../kb/supplemental/"+name+".json")
        if group=="开发":
            keys = [k for k in keys if k["id"] in {r["id"] for r in panel}]
        result[group] = audit.grade(panel,keys)
    return result


if __name__=="__main__":
    if sys.argv[1]=="freeze":
        result,path = predict(),OUT
    elif sys.argv[1]=="audit":
        result,path = run(),RESULT
        for k,x in result.items():
            print(k,{method:v["同冲弃"] for method,v in x["全部"].items()})
    else:
        raise ValueError("请选择 freeze 或 audit")
    write(Path(sys.argv[2]) if len(sys.argv)>2 else path,result)
