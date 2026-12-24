"""R55 回放。先比较预测文件，再读答案。每题只计一次，弃权留在分母内。"""
from itertools import product
from pathlib import Path
import sys

from yuanhai.engine import flow_destination as flow
from yuanhai.tools import r55_freeze as freeze

OUT = freeze.DOCS / "r55_results.json"
read = freeze.read


def _count(labels):
    return [labels.count(k) for k in "同冲弃"]


def summary(rows):
    result = {}
    for k in rows[0]["裁定"]:
        scores = [r["裁定"][k] for r in rows]
        sides = [_count([r["裁定"][k] for r in rows if r["早较优"] == early])
                 for early in (True, False)]
        balanced = (round(sum(t[0]/sum(t) for t in sides)/2, 4)
                    if all(sum(t) for t in sides) else None)
        result[k] = {"同冲弃": _count(scores), "早优": sides[0], "晚优": sides[1],
                     "两侧平均同向率": balanced}
    return result


def _direction(v, left, right):
    if v == "弃":
        return v
    if v not in left+right:
        raise ValueError("运柱不在题面")
    return "早" if v in left else "晚"


def _grade(side, early):
    return "弃" if side == "弃" else "同" if (side == "早") == early else "冲"


def _joint(a, b):
    return a if a == b else "弃"


def _group_results(row, key, extra):
    left, right = key["earlyGroup"], key["lateGroup"]
    p = row["pillars"]
    if (row["earlier"] != left[-1] or row["later"] != right[0] or
            not all(key[k] for k in ("source", "evidence", "caveat"))):
        raise ValueError("代表运与整段不一致或出处缺失")
    orders = [freeze._order(p, a, b) for a, b in zip(left+right, (left+right)[1:])]
    if (len({x[0] for x in orders}) != 1 or any(y-x != 1 for _, x, y in
            orders[:len(left)-1]+orders[len(left):])):
        raise ValueError("分段运序不合法")
    pairs = []
    for a,b in product(left, right):
        results = freeze.predict(p, a, b)["各法"]
        pairs.append({"两运": [a,b], "方向": {k: _direction(v, left, right)
                                             for k,v in results.items()}})
    picks = {}
    for k in pairs[0]["方向"]:
        options = {r["方向"][k] for r in pairs}
        picks[k] = next(iter(options)) if len(options)==1 else "弃"
    picks.update({"恒早": "早", "恒晚": "晚"})
    for i, name in enumerate(("整段试读甲", "整段试读乙")):
        r = extra[i][row["id"]]
        if sorted([r["A"], r["B"]]) != sorted([left, right]) or r["选"] not in ("A", "B", "弃"):
            raise ValueError("试读运段错位")
        picks[name] = "弃" if r["选"] == "弃" else "早" if r[r["选"]] == left else "晚"
    if extra[0][row["id"]]["A"] != extra[1][row["id"]]["B"]:
        raise ValueError("两读未换序")
    picks["整段两读一致"] = _joint(picks["整段试读甲"], picks["整段试读乙"])
    return pairs, picks


def _old_panels():
    seen = {tuple(x["四柱"]) for x in read("r24_results.json")["窗口"]}
    for name in ("cross_book_r49", "periods_r50", "periods_r50_second", "periods_r51"):
        seen.update(tuple(x["pillars"]) for x in read("../kb/supplemental/"+name+".json"))
    seen.update(tuple(r["pillars"]) for r in read("r52_input.json"))
    seen.update(tuple(r["四柱"]) for r in read("r54_readings.json")["判例"])
    return seen


def challenge(frozen, keys, extra):
    seen = _old_panels()
    ids = [r["id"] for r in frozen]
    if (len(set(ids)) != len(ids) or ids != [k["id"] for k in keys] or
            any(set(r) != set(ids) for r in extra)):
        raise ValueError("题号重复或错位")
    rows, groups = [], []
    for r, k in zip(frozen, keys):
        if tuple(r["pillars"]) in seen or k["better"] not in ("earlier", "later"):
            raise ValueError("重复盘或标签错误")
        seen.add(tuple(r["pillars"]))
        early = k["better"] == "earlier"
        common = {"编号": r["id"], "早较优": early, "曾查同章": r["曾查同章"]}
        votes = {name: _direction(v, [r["earlier"]], [r["later"]]) for name,v in r["各法"].items()}
        rows.append({**common, "裁定": {name: _grade(x, early) for name,x in votes.items()}})
        pairs, picks = _group_results(r, k, extra)
        groups.append({**common, "交叉": pairs,
                       "裁定": {name: _grade(x, early) for name,x in picks.items()}})
    return {name: {"逐盘": panel, "全部": summary(panel),
                   "未查同章": summary([r for r in panel if not r["曾查同章"]])}
            for name, panel in (("代表运", rows), ("整段复核", groups))}


def replay():
    """固定 R50 的既有事件与路线。事后取优只给覆盖上界。"""
    record = read("r50_results.json")
    old = record["运序检验"]["逐盘"] + record["复试"]["逐盘"]
    refs = {r["id"]: r for name in ("periods_r50", "periods_r50_second")
            for r in read("../kb/supplemental/"+name+".json")}
    rows = []
    for item in old:
        ref = refs[item["编号"]]
        a, b = ref["better"], ref["worse"]
        if [a,b] != [item["原注偏取"], item["相对不利"]]:
            raise ValueError("旧题对照错位")
        base = freeze.predict(ref["pillars"], a, b)
        grades = {k: _grade(_direction(v, [a], [b]), True) for k,v in base["各法"].items()}
        labels = item["裁定"]
        for k in ("主线", "异解"):
            if labels["程序"+k] != grades["旧"+k]:
                raise AssertionError("旧模型复算不一致")
        for k in ("AI主线", "AI异解", "恒选早", "恒选晚"):
            grades[k] = labels[k]
        rows.append({"编号": item["编号"], "早较优": item["优运在前"], "裁定": grades})
    oracle = {}
    for name, names in (("旧程序", ("旧主线", "旧异解")), ("旧试读", ("AI主线", "AI异解")),
                        ("旧四说", ("旧主线", "旧异解", "AI主线", "AI异解"))):
        missing = [r["编号"] for r in rows if not any(r["裁定"][k] == "同" for k in names)]
        oracle[name] = {"至少一说同向": len(rows)-len(missing), "均未同向": missing}
    return {"逐盘": rows, "各法": summary(rows), "事后覆盖上界": oracle}


def contrasts():
    data = []
    for chapter, charts, periods in (
        ("衰旺", ("戊辰 戊午 戊申 己未", "戊戌 丙辰 己巳 己巳"), ("庚申", "辛酉")),
        ("众寡", ("戊午 壬戌 丁卯 癸卯", "癸丑 壬戌 丙午 庚寅"), ("辛酉", "庚申")),
        ("燥湿", ("癸未 丁巳 甲午 庚午", "癸丑 丁巳 甲辰 庚午"), ("癸丑", "壬子")),
        ("同字换位", ("癸卯 辛酉 丙寅 己丑", "己丑 癸酉 丙寅 辛卯"), ("甲辰",))):
        for chart in charts:
            p = chart.split()
            row = {"组": chapter, "四柱": p, "排历见证": freeze.calendar_example(p)}
            runs = {}
            for mode in ("分根", "共根", "月令起"):
                paths = [r["路径"] for r in flow.assess(p, mode=mode)["候选"]]
                runs[mode] = {"原局": paths, "统一加柱": {
                    g: flow.assess(p, g, mode=mode)["较原局"] for g in periods}}
            data.append({**row, "各法": runs})
    return data


def review_ties(frozen):
    """此处已见原评。只列守原处原先的弃权，免与预先封存的各法混淆。"""
    data = []
    for f in ("periods_r50", "periods_r50_second"):
        for r in read("../kb/supplemental/"+f+".json"):
            a,b = sorted((r["better"],r["worse"]), key=r["sequence"].index)
            data.append((r["id"], r["pillars"], a, b, r["better"]))
    refs = read("../kb/supplemental/periods_r55.json")
    data.extend((s["id"], s["pillars"], s["earlier"], s["later"], s[r["better"]])
                for s,r in zip(frozen, refs))
    result = []
    for ident,p,a,b,winner in data:
        if flow.compare(p,a,b)["取"]["留"] != "弃":
            continue
        test = flow.diagnose_tie(p,a,b)
        grade = _grade(_direction(test["试取"], [a], [b]), a == winner)
        result.append({"编号": ident, "两运": [a,b], **test, "核对": grade})
    return result


def reception():
    """揭评后反查。只问运支本气在旧盘能否找到同类承接处。没有把藏干一概当作已显。"""
    rows = []
    for f in ("periods_r50", "periods_r50_second"):
        for r in read("../kb/supplemental/"+f+".json"):
            a,b = sorted((r["better"], r["worse"]), key=r["sequence"].index)
            rows.append((r["id"], r["pillars"], [a], [b], r["better"]==a))
    records = read("r55_input.json")
    refs = read("../kb/supplemental/periods_r55.json")
    rows.extend((r["id"], r["pillars"], k["earlyGroup"], k["lateGroup"], k["better"]=="earlier")
                for r,k in zip(records,refs))
    out = []
    for ident, p, left, right, early in rows:
        board = flow._board(tuple(p), (), "分根")
        active = {g: [flow.PLACES[i]+p[i][1] for i,v in enumerate(board)
                      if flow.rel.ELEM_OF_ZHI[g[1]] in v] for g in left+right}
        votes = [_direction(freeze.choose(a,b,bool(active[a]),bool(active[b])),left,right)
                 for a,b in product(left,right)]
        side = votes[0] if len(set(votes))==1 else "弃"
        out.append({"编号": ident, "早较优": early, "各运原有承接": active,
                    "裁定": {"代表运": _grade(votes[(len(left)-1)*len(right)],early),
                           "整段": _grade(side,early)}})
    return {"旧题": summary(out[:-len(records)]), "本轮": summary(out[-len(records):]), "逐盘": out}


def run():
    saved = read("r55_frozen.json")
    if saved != freeze.run():
        raise AssertionError("封存结果已变化")
    extra = read("r55_group_reads.json")
    ids = [r["id"] for r in saved["记录"]]
    if len(extra) != 2 or any([x["id"] for x in panel] != ids[::1-2*i] for i, panel in enumerate(extra)):
        raise ValueError("整段试读顺序有误")
    challenge_data = challenge(saved["记录"], read("../kb/supplemental/periods_r55.json"),
                               [{r["id"]: r for r in panel} for panel in extra])
    return {"口径": "同、冲、弃三数。代表运为封存比较。整段要求每一对严格同向，"
                    "整段试读在首次揭评后换会话复核，非独立测试。对照仅指与原评的相符性。",
            **challenge_data, "旧题回放": replay(), "开发对照不计分": contrasts(),
            "揭评后替代指派": review_ties(saved["记录"]), "揭评后运支承接": reception()}


if __name__ == "__main__":
    result = run()
    freeze.write(Path(sys.argv[1]) if len(sys.argv)>1 else OUT, result)
    for group in ("代表运", "整段复核"):
        for part in ("全部", "未查同章"):
            print(group, part, {k: x["同冲弃"] for k,x in result[group][part].items()})
    print("旧题守原处", result["旧题回放"]["各法"]["守原处"])
