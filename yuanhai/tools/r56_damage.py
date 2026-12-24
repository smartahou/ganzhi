"""R56 见过 01 与 F03 后的诊断。检查来运对原局路径首尾的直接克制，非独立成绩。"""
from itertools import product
from pathlib import Path
import sys

from yuanhai.engine import flow_destination as flow
from yuanhai.tools import r56_freeze as freeze, r55_audit
from yuanhai.tools.r55_freeze import DOCS, read, write

OUT = DOCS / "r56_damage.json"


def impact(p, path, gz, index=-1):
    target = path[index]
    stem,branch = gz
    rules = flow.rel
    return {"受查":target, "干克":rules.KE[rules.ELEM_OF_GAN[stem]]==target,
            "支克":rules.KE[rules.ELEM_OF_ZHI[branch]]==target,
            "冲本气位":[flow.PLACES[i]+z for i,(_,z) in enumerate(p)
                     if rules.ELEM_OF_ZHI[z]==target and frozenset((z,branch)) in flow.CLASHES]}


def exposed(flags):
    return flags["干克"] or flags["支克"]


def check(pillars, left, right):
    p = tuple(pillars)
    paths,_ = flow._locked(p,"分根")
    traces = {path:{g:{"首":impact(p,path,g,0), "尾":impact(p,path,g)}
                    for g in left+right} for path in paths}
    # 同时受克、同时不受克均不判。任一对或任一路平局，整题弃。
    votes = {}
    tests = {"末环受克":lambda t:exposed(t["尾"]),
             "首环受克":lambda t:exposed(t["首"]),
             "末环兼冲":lambda t:exposed(t["尾"]) or bool(t["尾"]["冲本气位"])}
    for name,test in tests.items():
        votes[name] = freeze.consensus(
            freeze.f.choose("早","晚",not test(trace[a]),not test(trace[b]))
            for trace in traces.values() for a,b in product(left,right))
    return traces,votes


def cases():
    for name in ("periods_r50","periods_r50_second"):
        for r in read("../kb/supplemental/"+name+".json"):
            a,b = sorted((r["better"],r["worse"]), key=r["sequence"].index)
            yield "R50",r["id"],r["pillars"],[a],[b],a==r["better"]
    for r,k in zip(read("r55_input.json"),read("../kb/supplemental/periods_r55.json")):
        yield "R55",r["id"],r["pillars"],k["earlyGroup"],k["lateGroup"],k["better"]=="earlier"
    for data,keys in ((read("r56_frozen.json")["记录"],"periods_r56"),
                      (read("r56_topic_frozen.json")["补试"],"periods_r56_more")):
        for r,k in zip(data,read("../kb/supplemental/"+keys+".json")):
            first = r["运序"]["先段"]
            yield "R56",r["id"],r["pillars"],r[first],r[freeze.SWAP[first]],first==k["better"]


def run():
    rows = []
    for group,ident,p,a,b,better in cases():
        traces,votes = check(p,a,b)
        votes.update({"恒早":"早","恒晚":"晚"})
        rows.append({"批次":group,"编号":ident,"早较优":better,"早":a,"晚":b,"逐路":traces,
                     "裁定":{k:r55_audit._grade(x,better) for k,x in votes.items()}})
    separate = [r for r in rows if r["编号"] not in ("R56-01","F03")]
    return {"性质":"揭晓后的解释检查，含已读旧例。不得计入封存成绩。",
            "逐盘":rows, "全部":r55_audit.summary(rows),
            "去掉启发两例":r55_audit.summary(separate),
            "分批":{g:r55_audit.summary([r for r in rows if r["批次"]==g])
                    for g in ("R50","R55","R56")}}


if __name__=="__main__":
    result = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else OUT,result)
    for k,d in result["分批"].items():
        print(k,{n:x["同冲弃"] for n,x in d.items()})
    print("去掉启发两例",result["去掉启发两例"]["末环受克"])
