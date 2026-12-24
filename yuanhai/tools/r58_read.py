"""R58 无名面谈，标准输入一条 JSON。示例见 docs/review_r58.md。"""
import json
import sys

from yuanhai.engine import inquiry, period_evidence
from yuanhai.tools.r9_external_strength import calendar_consistent


def run(data):
    if not isinstance(data,dict) or set(data)-{"四柱","问","大运","流年","具体来意","答复"}:
        raise ValueError("只收四柱、问、具体来意、岁运和两项内的答复")
    p = data.get("四柱")
    if (not isinstance(p,list) or not all(isinstance(x,str) for x in p)
            or not calendar_consistent(p)):
        raise ValueError("请按年月日时给四柱，检查五虎遁与五鼠遁")
    out = inquiry.consult(p,data.get("问","综合"),data.get("大运"),data.get("流年"),
                          data.get("答复",[]),data.get("具体来意"))
    if data.get("大运"):
        out["本运对照"] = period_evidence.screen(p,data["大运"])
    out["界限"] = "只核干支搭配，未核实际出生与交运时间。初读保留作对照，来意和回答另记。"
    return out


if __name__=="__main__":
    print(json.dumps(run(json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))),
                     ensure_ascii=False,indent=1))
