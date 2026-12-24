"""先保存完整运段的选择。程序只读题面，试读分两次提交，乙的题序和选项均反转。"""
from itertools import product
from pathlib import Path
import sys

from yuanhai.tools import r55_audit, r55_freeze as f

OUT = f.DOCS / "r56_frozen.json"
SWAP = {"A":"B", "B":"A", "弃":"弃"}


def order(p, a, b):
    if not a or not b or len(set(a+b)) != len(a+b):
        raise ValueError("空运段或重复运柱")
    for forward in (True, False):
        seq = f.dayun.dayun_sequence(p[1], forward, 12)
        if not all(v in seq for v in a+b):
            continue
        x,y = seq.index(a[0]),seq.index(b[0])
        if (seq[x:x+len(a)] == a and seq[y:y+len(b)] == b and
                (x+len(a) <= y or y+len(b) <= x)):
            return {"顺逆":"顺" if forward else "逆", "先段":"A" if x<y else "B",
                    "A起":x+1, "B起":y+1}
    raise ValueError("两段须在同一运序，段内连续，段间可隔运")


def consensus(votes):
    choices = set(votes)
    return choices.pop() if len(choices)==1 else "弃"


def program(p, a, b):
    rows = []
    for x,y in product(a,b):
        guesses = f.predict(p,x,y)["各法"]
        if guesses != f.predict(p,y,x)["各法"]:
            raise AssertionError("交换选项后结果变化")
        mapping = {x:"A", y:"B", "弃":"弃"}
        rows.append({"运柱":[x,y],"各法":{k:mapping[v] for k,v in guesses.items()}})
    return rows, {k:consensus(r["各法"][k] for r in rows) for k in rows[0]["各法"]}


def readings(ids, i):
    first,second = [f.read("r56_%s%d.json" % (stage,i)) for stage in ("first","second")]
    if any([r["id"] for r in panel]!=ids[::1-2*i] for panel in (first,second)):
        raise ValueError("试读错位")
    out = {}
    for start,end in zip(first,second):
        if (not all(start[k].strip() for k in ("主张","异解","改判")) or
                not end["依据"].strip() or type(end["改判"]) is not bool or end["选"] not in SWAP):
            raise ValueError("试读内容缺失")
        out[end["id"]] = SWAP[end["选"]] if i else end["选"]
    return out


def run():
    charts,periods = f.read("r56_charts.json"), f.read("r56_periods.json")
    ids = [r["id"] for r in charts]
    if len(set(ids)) != len(ids) or ids != [r["id"] for r in periods]:
        raise ValueError("题号重复或错位")
    seen = r55_audit._old_panels() | {tuple(r["pillars"]) for r in f.read("r55_input.json")}
    ai = [readings(ids, i) for i in range(2)]
    rows = []
    for chart, segments in zip(charts, periods):
        ident = chart["id"]
        p, a, b = chart["pillars"], segments["A"], segments["B"]
        if tuple(p) in seen:
            raise ValueError("重复命例 "+ident)
        seen.add(tuple(p))
        seq = order(p,a,b)
        pairs, votes = program(p,a,b)
        first,second = (panel[ident] for panel in ai)
        votes.update({"恒早":seq["先段"], "恒晚":SWAP[seq["先段"]],
                      "试读甲":first, "试读乙":second,
                      "两读一致":consensus((first,second)),
                      "三方一致":consensus((first,second,votes["守原处"]))})
        rows.append({**chart, **segments, "排历见证":f.calendar_example(p),
                     "运序":seq, "交叉":pairs, "各法":votes})
    return {"选项":"统一还原为 periods 中的 A、B。乙所见选项及题序相反。", "记录":rows}


if __name__=="__main__":
    result = run()
    f.write(Path(sys.argv[1]) if len(sys.argv)>1 else OUT,result)
    print("已存",len(result["记录"]),"题")
