"""同一运柱里，两个事项的两种变化能否由同一套生克选择解释？
py -3.11 -X utf8 -B -m yuanhai.tools.r52_compare 辛未 辛卯 壬辰 己酉 戊子 家业+ 科举- --previous 己丑
"""
import argparse
import json

from yuanhai.engine import transmission as m
from .r52_logic import joint


def compare(p, period, queries, previous=None, token=None):
    if previous and token:
        raise ValueError("撤去一字与比较两步完整运须分开")
    if (len(queries)!=2 or any(q[:-1] not in m.TARGET or q[-1] not in "+-" for q in queries)
            or queries[0][:-1] == queries[1][:-1]):
        raise ValueError("指定两个不同事项和方向，如 家业+ 科举-")
    before, end = m.context(p,period,token or period)
    if previous:
        before = m.board(p,previous)
    changes = m.contrast(before,end)

    def values(q, name):
        return [x if q[-1]=="+" else -x for x in m.by_target(changes[name], q[:-1])]

    rows = {q: values(q,"合计") for q in queries}
    proof = joint(*rows.values())
    return {"四柱": list(p), "运": period, "比较基准": previous or ("撤"+token if token else "原局"),
            "要求": list(queries), "共同选择": proof, "选择次序": list(m.ROLES),
            "逐法": {rule: {k:[values(q,k)[i] for q in queries] for k in changes}
                     for i,rule in enumerate(m.RULES)},
            "说明":"逐法数值已经按要求的方向取正，两项须同时大于零。可达只表示有解释。"
                   "不判断现实得失，不核起运年龄，输入阶段是假设。"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pillars",nargs=4)
    parser.add_argument("period")
    parser.add_argument("queries",nargs=2)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--previous")
    group.add_argument("--token")
    args = parser.parse_args()
    print(json.dumps(compare(args.pillars,args.period,args.queries,args.previous,args.token),
                     ensure_ascii=False,indent=1))
