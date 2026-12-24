"""R60 在不改试读的条件下复算三组回答，判断理由由遮组核对者留档。"""
from pathlib import Path
import sys

from yuanhai.tools.r55_freeze import DOCS, read, write
from yuanhai.tools.r58_freeze import digest

ARMS = {"orchid":"仅处境","reed":"仅四柱","pine":"两者"}
SCORES = ("主项","回应")


def join(panel, frozen, keys, judgements):
    if digest(keys)!=panel["原页与新事实摘要"]:
        raise ValueError("原页记录或待核事实已改变")
    ids = [q["id"] for q in panel["题面"]]
    if sorted(ids)!=sorted(k["id"] for k in keys) or len(ids)!=len(set(ids)):
        raise ValueError("检查题面与后页")
    maps = panel["编号还原"]
    if set(maps)!=set(ARMS) or any(sorted(m.values())!=sorted(ids) for m in maps.values()):
        raise ValueError("各组应各读每题一次")
    marks = {j["item"]:j for j in judgements}
    if len(marks)!=len(judgements) or sorted(marks)!=sorted(r["item"] for r in frozen):
        raise ValueError("核对编号错位")
    by_id = {key:{} for key in ids}
    for r in frozen:
        k,arm = r["case"],r["arm"]
        if arm not in maps or maps[arm].get(r["id"])!=k or arm in by_id[k]:
            raise ValueError("试读错位或重复")
        j = marks[r["item"]]
        if (any(type(j[s]) is not bool for s in SCORES) or j["主项"] and not j["回应"]
                or j["假设"] not in ("同向","相反","不明")
                or (not j["回应"] and j["假设"]!="不明") or not j["说明"].strip()):
            raise ValueError("问得到、猜得对与证据不明须分开")
        by_id[k][arm] = j
    if any(set(v)!=set(ARMS) for v in by_id.values()):
        raise ValueError("缺少试读")
    return by_id


def compare(groups, score):
    result = {"两者才问到":[],"仅处境才问到":[],"都问到":[],"都没问到":[]}
    for key,arms in groups.items():
        left,right = arms["orchid"][score],arms["pine"][score]
        name = ("都问到" if right else "仅处境才问到") if left else (
                "两者才问到" if right else "都没问到")
        result[name].append(key)
    return result


def run():
    panel, frozen = read("r60_panel.json"),read("r60_frozen.json")
    keys = read("../kb/supplemental/readings_r60.json")
    groups = join(panel,frozen,keys,read("r60_judge.json"))
    summary = {}
    for arm,title in ARMS.items():
        vals = [row[arm] for row in groups.values()]
        summary[title] = {**{s:sum(j[s] for j in vals) for s in SCORES},
                          "答到后假设":{k:sum(j["回应"] and j["假设"]==k for j in vals)
                                     for k in ("同向","相反","不明")}}
    return {"题数":len(groups),"口径":"单个事实及整段回应能否直接回答，不计现实预测得分。",
            "各组":summary,"两者与仅处境逐题对照":{s:compare(groups,s) for s in SCORES},
            "组别":ARMS,"逐题":groups}


if __name__=="__main__":
    output = run()
    write(Path(sys.argv[1]) if len(sys.argv)>1 else DOCS/"r60_results.json",output)
    print(output["各组"])
