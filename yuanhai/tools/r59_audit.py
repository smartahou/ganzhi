"""R59. 已读后编码的书内对照，无准确率。"""
from collections import Counter
from pathlib import Path
import sys

from yuanhai.engine import calendar, human_context, practice_reading, reading_methods
from yuanhai.tools import r59_read
from yuanhai.tools.r52_position import calendar_example
from yuanhai.tools.r55_freeze import DOCS, read, write


# 附录二例五，按明载年份录事件。共用同一年的事件仍可有不同主体。
EVENTS = [
    (1994,"起办","第一次创业，同年合资"),
    (1996,"债务","十二月负债，创业失败"),
    (1997,"起办","重新创业"),
    (1997,"销售","销售大好"),
    (1997,"股东","年底撤资分家"),
    (2000,"起办","第三次创业"),
    (2007,"生产","被责令关厂"),
    (2008,"舆论","曝光后公司陷入低谷"),
    (2009,"起办","重新创业"),
]


def venture(p):
    rows = []
    for y,what,event in EVENTS:
        gz = calendar.liunian_ganzhi(y)
        rows.append({"年":y,"干支":gz,"所问":what,"书载":event,
                     "辰丑":gz[1] in "辰丑","岁冲原支":practice_reading._touch(p,gz)[1]})
    starts = [x for x in rows if x["所问"]=="起办"]
    def result(items):
        return {"符合":[x["年"] for x in items if x["辰丑"]],
                "不合":[x["年"] for x in items if not x["辰丑"]]}
    recorded = {x["年"] for x in rows}
    blank = [y for y in range(min(recorded),max(recorded)+1) if y not in recorded
             and practice_reading._touch(p,calendar.liunian_ganzhi(y))[1]]
    return {"分事":rows,"全部创业年份":result(starts),"仅再次创业":result(starts[1:]),
            "有冲而未叙的年份":blank,
            "限制":"按书标干支年比较，不推定发生月份。未叙年不能当平年，同年合资不另记一年。实冲只核支，未判虚邀。"}


def run():
    rows, cards = r59_read.cases(),r59_read.cards()
    by_id = {r["id"]:r for r in rows}
    groups = {r["group"] for r in rows}
    if (len(rows)!=len(by_id) or len({tuple(r["pillars"]) for r in rows})!=len(rows)
            or groups-set(by_id) or set(cards)-groups):
        raise ValueError("例号、分组或四柱有误")
    matches, gap, positions = {},[],{}
    for r in rows:
        if (not all(r[k].strip() for k in ("book","pdf","paper","known","story","evidence","insight","check"))
                or len(r["reasoning"])<2 or not all(v.strip() for v in r["reasoning"])):
            raise ValueError("缺少原页、过程或边界")
        p = r["pillars"]
        calendar_example(p)
        key = r["id"]
        o, matches[key] = reading_methods.match(p)
        if bool(o["藏干同五行"])!=bool(o["藏干与日干相同"]):
            gap.append(key)
        positions[key] = {"明干":[x for g in o["十神位置"].values() for x in g["干"]],
                          "同五行":o["藏干同五行"],"同干":o["藏干与日干相同"]}
    refs = {}
    for item in reading_methods.notes(reading_methods.METHODS):
        k = item["条件"]
        found = [i for i,keys in matches.items() if k in keys]
        if set(item["回查例号"])-set(found):
            raise ValueError("规则未在指明的原例中出现 "+k)
        refs[k] = {**item,"同条件各盘":found}
    comparisons = {key:human_context.interview(c) for key,c in cards.items()}
    answers = Counter(r["对照"] for q in comparisons.values() for r in q)
    before = read("r59_before.json")["试问"]
    follow = []
    for q in before:
        key, = [k for k,r in by_id.items() if r["pillars"]==q["pillars"]]
        first = comparisons[key][0]
        follow.append({"例":key,"试问":q["ask"],"所查":first["所查"],"直接答复":first["对照"],
                       "只另知":[r["所查"] for r in comparisons[key][1:] if r["对照"]=="同向"]})
    return {"界限":"问题由研究者拆分，含原来已知、假设、旁证及待核。不是预测成绩。",
            "四柱数":len(rows),"材料组数":len(groups),"有分项组数":len(cards),
            "分项":dict(answers),"揭页前两问":follow,"创业逐年":venture(by_id["D4"]["pillars"]),
            "同五行与同干有别":gap,"方法":refs,"逐例位置":positions,"逐项核对":comparisons}


if __name__=="__main__":
    result = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r59_results.json",result)
    print(result["四柱数"],result["分项"])
