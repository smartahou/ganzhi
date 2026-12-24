"""R57 书内步骤复算。原书已经阅读，无命中率或独立预测含义。"""
from pathlib import Path
import sys

from yuanhai.engine import calendar as cal, practice_reading as method
from yuanhai.tools.r55_freeze import DOCS, read, write
from yuanhai.tools.r52_position import calendar_example

OUT = DOCS/"r57_results.json"


def _index(data):
    rows = data["记录"]
    ids = [r["id"] for r in rows]
    index = {r["id"]:r["pillars"] for r in rows}
    if len(ids)!=len(index) or len({tuple(r["pillars"]) for r in rows})!=len(ids):
        raise ValueError("题号或四柱重复，须关联重述")
    references = set()
    entries = list(data["用法"])
    for r in rows:
        if not all(r[k] for k in ("问题","事先可知","讲解","止步")):
            raise ValueError("缺问题或证据边界")
        entries.extend(r["讲解"])
    for s in entries:
        if not s["页段"] or len(s["过程"])<2 or not all(s["过程"]):
            raise ValueError("缺来源定位或步骤")
        references.add(s["来源"])
    if references!=set(data["书目"]):
        raise ValueError("书目与步骤不符")
    return index


def _annual(p, luck, start, end):
    # 按书中示范的整年范围列出候选，不补交运日，不用已知故事年份打分。
    out = []
    for y in range(start,end+1):
        gz = cal.liunian_ganzhi(y)
        item = method.read(p,luck,gz)["运岁复查"]["层次"][-1]
        out.append({"年":y,"柱":gz,"本层引财干":item["引出日藏财"],
                    "冲日库":item["冲日支财库"],"原冲重见":item["重见原局冲日支之字"]})
    return out


def run():
    data = read("../kb/supplemental/readings_r57.json")
    charts = _index(data)
    trace = {}
    for ident,p in charts.items():
        calendar_example(p)
        natal = method.read(p)
        loc = natal["财从何出"]
        trace[ident] = {"月财":loc["月支藏财"],"月本气财":loc["月本气为财"],
                        "明财":loc["财透"],"月财同干透":loc["月藏财同干透"],
                        "夹拱":natal["夹拱假设"],
                        "分段窄条件":natal["分段另读"]["前受制后另有来路"]}
    dates = {}
    for k,ymdh in (("Lu65",(1955,3,17,20)),("Lu130",(1961,6,4,12)),
                   ("Lu145",(1894,12,4,6)),("Lu146",(1963,2,7,18)),("Lu147",(1952,1,23,12))):
        ctx = cal.pillars_from_datetime(*ymdh,0)
        dates[k] = [ctx[x+"_gz"] for x in ("year","month","day","hour")]==charts[k]
    if not all(dates.values()):
        raise ValueError("所用书载日期与示例时支无法复排")
    p = charts["Lu65"]
    years = _annual(p,"乙亥",1988,1997)
    lu = {"分段":method.read(p)["分段另读"],"书列乙亥运起年起十个流年":years,
          "两项同时成立":[r["年"] for r in years if r["本层引财干"] and r["冲日库"]],
          "反查":"原局未已冲丑。丑中辛与时庚同属财而不同干。相同条件每六十年复现，不能反推具体经历。"}
    p = charts["BL"]
    steps = "辛巳 壬午 癸未 甲申 乙酉 丙戌 丁亥".split()
    changed = p[:3]+["癸卯"]
    calendar_example(changed)
    liang = {"举例时柱":p[-1],"连续运":method.career(p,steps),
             "癸未运丁酉年":method.read(p,"癸未","丁酉")["运岁复查"],
             "改卯时":changed[-1],"改时后末运":method.career(changed,steps[-1:])[0]}
    q = charts["S02"]
    return {"性质":"已读材料的结构复算。书目含扫描重本，例数按不同四柱计。未核传记，不作预测成绩。",
            "书目条目":len(data["书目"]),"不同四柱":len(charts),
            "所选书载公历日期用时支中点复排":dates,"原局摘要":trace,
            "陆氏分段":lu,"梁氏事业与岁运":liang,
            "梁氏收支与拱合":method.read(charts["BT"])["到手前后"],
            "邵氏财例":{"原运年":method.read(q,"甲子","丙寅")["运岁复查"],
                       "仅原与年":method.read(q,None,"丙寅")["运岁复查"],
                       "复核":"去掉运仍能凑齐寅午戌。运甲另供食神，不是补齐三支的必要条件。"}}


if __name__=="__main__":
    result = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else OUT,result)
    print(result["书目条目"],result["不同四柱"],result["陆氏分段"]["两项同时成立"])
