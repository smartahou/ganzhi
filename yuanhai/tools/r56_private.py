"""读标准输入。plan 用北京时间生时和第二个立春年，check 只用计划和匿名计数。
这是一项待检验的家业类比，不据此预测收入。程序不写盘，不联网。
"""
from itertools import product
import json
import sys

from yuanhai.engine import dayun, topic_chain, season_pair
from yuanhai.tools import r53_private, r56_field_audit

RULE = ("同口径项目按首次交付所属立春年分组。排除观察不足 30 天者。"
        "验收限首次交付后 30 天内，结清限其中同一窗口内全款到账者。"
        "主指标为结清数除以验收数。每个项目只计一次，两个年段须均已观察完整。")
NAMES = {-1:"前一年", 0:"弃", 1:"后一年"}


def plan(data):
    if set(data)!={"date","time","gender","year"}:
        raise ValueError("制定计划时只接收出生日期、时间、性别、第二个立春年")
    p,anchor,steps,year = r53_private.context(data)
    groups = []
    for y in (year-1,year):
        current,info = dayun.annual_context(anchor,steps,y)
        if not current or info["已排运限外天数"]:
            raise ValueError("两年均须完整落在已排大运内")
        groups.append([(s["大运"], info["流年"]) for s in info["运段"]])
    traces = [[topic_chain.trace(p,"家业",*pair)["三环可行"] for pair in group]
              for group in groups]
    votes = [season_pair.compare(p,a,b)["留"] for a,b in product(*groups)]
    target = [(b>a)-(b<a) for a,b in product(*traces)]
    return {"立春年":[year-1,year], "口径":RULE, "分段三环":traces,
            "试取":NAMES[topic_chain.flow._consensus(target)],
            "守原处对照":NAMES[topic_chain.flow._consensus(votes)]}


def check(saved, counts):
    if saved["口径"] != RULE or saved["试取"] not in NAMES.values():
        raise ValueError("须沿用原计划")
    if len(counts)!=2 or [x["年"] for x in counts]!=saved["立春年"]:
        raise ValueError("年序必须与计划一致")
    for r in counts:
        if (set(r)!={"年","交付","验收","结清","完整"} or r["完整"] is not True or
                any(type(r[k]) is not int for k in ("交付","验收","结清"))
                or not 0<=r["结清"]<=r["验收"]<=r["交付"]):
            raise ValueError("需完整观察且满足交付数 ≥ 验收数 ≥ 结清数 ≥ 0")
    a,b = [r["验收"] for r in counts]
    x,y = [r["结清"] for r in counts]
    out = {"结清件数变化":y-x,"分年":[
        {"年":r["年"],"验收率":round(r["验收"]/r["交付"],4) if r["交付"] else None,
         "验收后结清率":round(r["结清"]/r["验收"],4) if r["验收"] else None}
        for r in counts]}
    if not min(a,b):
        return {**out,"核对":"至少一年无验收，主指标不可比"}
    # Δ件数 = Δ验收数 × 平均结清率 + 平均验收数 × Δ结清率，纯算术拆分。
    out["验收量项"] = round((b-a)*(x/a+y/b)/2,4)
    out["结清率项"] = round((a+b)*(y/b-x/a)/2,4)
    actual = r56_field_audit.direction([x,y],[a,b])
    out["主指标较高"] = NAMES[actual] if actual else "持平"
    out["核对"] = ("持平不计" if not actual else "原判弃权" if saved["试取"]=="弃" else
                 "同" if saved["试取"]==NAMES[actual] else "反")
    return out


if __name__=="__main__":
    data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    if sys.argv[1]=="plan":
        result = plan(data)
    elif sys.argv[1]=="check":
        result = check(data["计划"],data["计数"])
    else:
        raise ValueError("请选择 plan 或 check")
    print(json.dumps(result,ensure_ascii=False,indent=1))
