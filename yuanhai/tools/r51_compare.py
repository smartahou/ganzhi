"""给定一盘和两步大运，先从原局选段，再检验换段能否使排序反转。"""
import argparse
import json
from yuanhai.engine import continuity, dayun
from yuanhai.tools.r9_external_strength import calendar_consistent


def compare(pillars, left, right, link=None):
    p = tuple(pillars)
    base = continuity.assess(p, link=link)
    if left == right or not calendar_consistent(p):
        raise ValueError("请检查四柱干支和两步不同的大运")
    direction = next((f for f in (True, False)
                      if {left,right} <= set(dayun.dayun_sequence(p[1], f, 12))), None)
    if direction is None:
        raise ValueError("需同属月柱顺行或逆行的前十二步")
    a,b = [continuity.capacities(continuity.inspect(p,gz)) for gz in (left,right)]
    def best(links):
        return {1:left, -1:right, 0:"欠定"}[continuity.order(a,b,links)]
    table = {k: {left:a[k], right:b[k], "偏取":best([k])} for k in continuity.LINKS}
    change = {v["偏取"] for v in table.values()} >= {left,right}
    return {"四柱": list(p), "方向": "顺" if direction else "逆", "模式":base["模式"],
            "先定关系": base["观察对象"], "先定关系偏取": best(base["观察对象"]),
            "换关系能否翻转": change, "假设顺序": base["假设顺序"], "各段对照":table,
            "依据": {s:continuity.assess(p,s,link=link)["阶段"][-1] for s in (left,right)},
            "边界": "不指定关系时先选最耐撤的一段或并列者。换段只检验另一解释。"
                  "干支自洽不能证明具体出生日期，比较只涉及结构维持。"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pillars",nargs=4)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--link",choices=continuity.LINKS)
    args = parser.parse_args()
    print(json.dumps(compare(args.pillars,args.left,args.right,args.link),ensure_ascii=False,indent=1))
