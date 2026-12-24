"""R59 查书例、核对出处或试一张无名盘。例子见 docs/review_r59.md。"""
import argparse
import json
import sys

from yuanhai.engine import human_context, reading_methods
from yuanhai.tools.r55_freeze import read
from yuanhai.tools.r9_external_strength import calendar_consistent


def cases():
    return read("../kb/supplemental/readings_r59.json")


def cards():
    return read("../kb/supplemental/dialogues_r59.json")


def study(p):
    if (not isinstance(p,list) or not all(isinstance(x,str) for x in p)
            or not calendar_consistent(p)):
        raise ValueError("按年月日时给四柱，先检查干支和月、时搭配")
    obs,keys = reading_methods.match(p)
    return {"位置":obs,"可回查":reading_methods.notes(keys),
            "说明":"只按结构找可比较的段落。不同案例的处境、问话和结果不随条件移入新盘。"}


def book(key):
    row = next((r for r in cases() if r["id"]==key),None)
    if not row:
        raise ValueError("例号未登记")
    out = {"书例":row,**study(row["pillars"])}
    group = row["group"]
    dialogue = cards().get(group)
    if dialogue:
        out.update({"同组记录":dialogue["记录"],"分项核对":human_context.interview(dialogue)})
    return out


def run(data):
    if isinstance(data,dict) and set(data)=={"四柱"}:
        return study(data["四柱"])
    return human_context.interview(data)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--case",help="B1、D4、S2 等，不指定则从标准输入读 JSON")
    args = cli.parse_args()
    result = book(args.case) if args.case else run(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
    print(json.dumps(result,ensure_ascii=False,indent=1))
