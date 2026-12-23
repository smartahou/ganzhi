"""R52 回放封存、分层评分、联合反证和位置复核。"""
from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

from . import r52_freeze as f, r52_logic as logic, r52_position as loc
from .r50_audit import _sequence
from .r52_compare import compare
from . import r52_cross

m = f.model
OUT = f.DOCS / "r52_results.json"


def _require(row):
    if not all(row[k] for k in ("url","quote","chapter","basis")):
        raise ValueError("缺少证据")
    if not _sequence(row["pillars"],row["sequence"]):
        raise ValueError("运表与顺逆不符")
    return loc.calendar_example(row["pillars"])


def _earlier(t):
    a,b = t["better_period"],t["worse_period"]
    if a!=b:
        return t["sequence"].index(a)<t["sequence"].index(b)
    return t["better"]==a[0]


def grade(rows, refs, old):
    if len(rows)!=len(refs) or len(set(r["id"] for r in refs))!=len(rows):
        raise ValueError("题号缺失或重复")
    seen = set(old)
    out = []
    for row,t in zip(rows,refs):
        p = tuple(t["pillars"])
        ab = {t["better"]:t["better_period"],t["worse"]:t["worse_period"]}
        if (row["id"]!=t["id"] or row["pillars"]!=t["pillars"] or row["issue"]!=t["issue"]
                or ab!=dict(zip(row["pair"],row["periods"])) or not set(ab.values())<=set(t["sequence"])):
            raise ValueError("原评对照错位")
        if p in seen:
            raise ValueError("重复原局")
        seen.add(p)
        date = _require(t)
        early = _earlier(t)
        a,b = t["better"],t["worse"]
        preds = dict(row["偏取"])
        preds.update({"恒早": a if early else b, "恒晚":b if early else a,
                      "恒第一项":row["pair"][0],"恒第二项":row["pair"][1]})
        scores = {k:"同" if v==a else "冲" if v==b else "弃" for k,v in preds.items()}
        margins = [n if a==row["pair"][0] else -n for n in row["各法差"]]
        out.append({"编号":row["id"],"事项":row["issue"],"可排历示例":date, "取":a, "舍":b,
                    "早较优":early, "同柱":len(set(ab.values()))==1, "含整运":max(map(len,ab))==2,
                    "运表另有异文":t["sequence"]!=t["printed_sequence"],"同冲弃":scores,
                    "原评方向差":margins,"下界":min(margins),"上界":max(margins)})
    return out


def summarize(rows):
    scores = {}
    for row in rows:
        for k,v in row["同冲弃"].items():
            scores.setdefault(k,[0,0,0])["同冲弃".index(v)] += 1
    return {"盘":len(rows),"各法同冲弃":scores}


def challenge(data):
    old = {tuple(r["四柱"]) for r in f.read(f.DOCS/"r24_results.json")["窗口"]}
    for file in ("periods_r50","periods_r50_second","periods_r51","cross_book_r49"):
        old.update(tuple(r["pillars"]) for r in f.read(f.SUPP/(file+".json")))
    refs = f.read(f.SUPP/"periods_r52.json")
    rows = grade(data["题目"],refs,old)
    panels = {"全部":rows, "运表无异文":[r for r in rows if not r["运表另有异文"]],
              "同柱分字":[r for r in rows if r["同柱"]],"跨柱":[r for r in rows if not r["同柱"]],
              "两边都单字":[r for r in rows if not r["含整运"]],
              "早较优":[r for r in rows if r["早较优"]],"晚较优":[r for r in rows if not r["早较优"]],
              "剔除考试层级不同":[r for r in rows if r["事项"]!="科举"]}
    for key in m.TARGET:
        panels[key] = [r for r in rows if r["事项"]==key]
    swaps = {}
    for cols in permutations(m.TARGET):
        mapping = dict(zip(m.TARGET,cols))
        labels = [r["换事项等权"][mapping[r["issue"]]] for r in data["题目"]]
        swaps["、".join(cols)] = sum(v==t["better"] for v,t in zip(labels,refs))
    hits = {rule:sum(r["原评方向差"][i]>0 for r in rows) for i,rule in enumerate(m.RULES)}
    bound = sum(r["上界"]>0 for r in rows)
    return {"分层": {k:summarize(v) for k,v in panels.items()}, "逐题":rows,
            "无论怎样非负混合也不可能严格同向":[r["编号"] for r in rows if r["上界"]<=0],
            "单题上界之和":bound,"同一选择实际达到":max(hits.values()),
            "达到上界的选择":[r for r,n in hits.items() if n==bound],
            "家业仕途科举依次改用哪个事项的映射":swaps}


def topics(data):
    refs = f.read(f.SUPP/"topics_r52.json")
    masked = data["分事项"]
    if len(refs)!=len(masked):
        raise ValueError("同运分项缺题")
    results = []
    for row,t in zip(masked,refs):
        a,b = t["positive"],t["negative"]
        if (any(row[k]!=t[k] for k in ("pillars","id","dayun","year")) or
                row["dayun"] not in t["sequence"] or {a,b}!=set(row["topics"])
                or (t["scope"]=="干段")!=(row["part"]=="干")):
            raise ValueError("同运分项错位")
        pos,neg = [row["各法变化"][k] for k in (a,b)]
        result = {"编号":t["id"],"范围":t["scope"],"可排历示例":_require(t),"两项":[a,b]}
        if pos is None or neg is None:
            result["说明"] = "缺少预定对象，不作两项解释"
        else:
            result.update({"等权分子":[sum(pos),sum(neg)],
                           "共同选择":logic.joint(pos,[-x for x in neg])})
        results.append(result)
    v, = [t for t in refs if t["id"]=="V05"]
    recheck = compare(v["pillars"],v["dayun"],["家业+","科举-"],previous="己丑")
    return {"各条":results,"V05改用前运作基准不计分":recheck["共同选择"]}


def run():
    data = f.verify()
    return {"范围":"解释电子本论断，例选有偏。所有日期只证明可排历。独立验证整例与现实样本新增均为零。",
            "两条判词":logic.threshold(),"路径歧义":logic.scan(),
            "运段":challenge(data),"分项反证":topics(data),
            "位置":loc.collision(),"成方核查":loc.chapter(),"异书与位置":r52_cross.run()}


if __name__=="__main__":
    report = run()
    f.save(Path(sys.argv[1]) if len(sys.argv)>1 else OUT,report)
    print(report["运段"]["分层"]["全部"])
    print("成方核查",report["成方核查"]["条"])
