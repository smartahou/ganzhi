"""R50 揭晓后复核。成对大运只评相对次序，不从文中反推原局。"""
from collections import Counter
import json
from pathlib import Path
import sys

from yuanhai.engine import experimental_r50 as model, dayun, whole_flow
from yuanhai.tools import r50_freeze as freeze, r50_retest as retest

ROOT = freeze.ROOT
OUT = ROOT / "docs/r50_results.json"


def _read(path):
    return json.loads((ROOT / path).read_bytes())


def _score(a, b):
    return "弃" if a is None or b is None or a == b else "同" if a > b else "冲"


def _summarize(rows):
    scores = {}
    for row in rows:
        for k, v in row["裁定"].items():
            scores.setdefault(k, [0, 0, 0])["同冲弃".index(v)] += 1
    return {"盘": len(rows), "同冲弃": scores}


def _sequence(p, s):
    if not 2 <= len(s) <= 12:
        return None
    for forward in (True, False):
        order = dayun.dayun_sequence(p[1], forward, 12)
        if s == order[:len(s)]:
            return "顺" if forward else "逆"
    return None


def _challenge(data, refs, old):
    if len(data["预判"]) != len(refs) or len(set(v["id"] for v in refs)) != len(refs):
        raise ValueError("比对数或编号有误")
    rows, skipped, seen = [], [], set()
    for item, ref in zip(data["预判"], refs):
        p = tuple(ref["pillars"])
        if p != tuple(item["四柱"]):
            raise ValueError("封存与判词四柱或顺序不符")
        seq, a, b = ref["sequence"], ref["better"], ref["worse"]
        order = _sequence(p, seq)
        if p in seen or p in old:
            skipped.append([ref["id"], "重复或已见四柱"])
            continue
        seen.add(p)
        if not order or a == b or a not in seq or b not in seq:
            skipped.append([ref["id"], "运序不合或比较对象不完整"])
            continue
        if not all(ref[k] for k in ("chapter", "url", "quote", "basis")):
            raise ValueError("缺少原文参照")
        first = seq.index(a) < seq.index(b)
        scores = {gz: dict(zip(data["列"], item["预判"][gz])) for gz in (a,b)}
        values = {k: _score(scores[a][k], scores[b][k]) for k in data["列"]}
        values.update({"恒选早": "同" if first else "冲", "恒选晚": "冲" if first else "同"})
        phases = {gz: model.assess(p, gz)["阶段"][-1] for gz in (a,b)}
        if any(scores[gz]["程序主线"] != r["主线"]["合计"] or
               scores[gz]["重取"] != r["若重取"]["本段变化"] for gz,r in phases.items()):
            raise ValueError("封存与执行结果不符")
        rows.append({"编号": ref["id"], "四柱": list(p), "运序": order, "原注偏取": a, "相对不利": b,
                     "优运在前": first, "主线": item["主线"]["路线"], "异解": item["异解"]["路线"],
                     "两运": phases, "预判": scores, "裁定": values})
    conflicts = {}
    for left, right in (("程序主线", "程序异解"), ("程序主线", "AI主线"), ("程序主线", "重取"),
                        ("AI主线", "AI异解"), ("程序主线", "程序主线仅干支")):
        subset = [x for x in rows if {x["裁定"][left], x["裁定"][right]} == {"同","冲"}]
        conflicts[left + "与" + right] = {k: [x["编号"] for x in subset if x["裁定"][k] == "同"]
                                           for k in (left,right)}
    mixed = {r["id"] for r in refs if r["measure"] == "跨事项"}
    return {"排除": skipped, "总体": _summarize(rows), "逐盘": rows, "排序相反时同向的盘": conflicts,
            "剔除跨事项": _summarize([r for r in rows if r["编号"] not in mixed]),
            "优运在前": _summarize([r for r in rows if r["优运在前"]]),
            "优运在后": _summarize([r for r in rows if not r["优运在前"]])}


def _second(data, refs, old):
    if len(data["预判"]) != len(refs) or len({x["id"] for x in refs}) != len(refs):
        raise ValueError("复试条数或编号有误")
    rows, skipped, seen = [], [], set(old)
    for item, ref in zip(data["预判"], refs):
        p = tuple(ref["pillars"])
        if p != tuple(item["四柱"]):
            raise ValueError("复试顺序不符")
        seq, a, b = ref["sequence"], ref["better"], ref["worse"]
        if p in seen:
            skipped.append([ref["id"], "重复或已见"])
            continue
        seen.add(p)
        if not _sequence(p, seq) or a not in seq or b not in seq or a == b:
            skipped.append([ref["id"], "运序不合或不全"])
            continue
        if not all(ref[k] for k in ("chapter", "url", "quote", "basis")):
            raise ValueError("复试缺少原文参照")
        x, y = item["预判"][a], item["预判"][b]
        values = {k: _score(whole_flow.compare(x[k],y[k]),0) if k in retest.FLOW else _score(x[k],y[k])
                  for k in x}
        first = seq.index(a) < seq.index(b)
        values.update({"恒选早": "同" if first else "冲", "恒选晚": "冲" if first else "同"})
        rows.append({"编号": ref["id"], "原注偏取": a, "相对不利": b, "优运在前": first,
                     "两运": {a:x,b:y}, "裁定": values})
    return {"排除": skipped, "总体": _summarize(rows), "逐盘": rows,
            "优运在前": _summarize([r for r in rows if r["优运在前"]]),
            "优运在后": _summarize([r for r in rows if not r["优运在前"]]),
            "调候改变裁定": [x["编号"] for x in rows if x["裁定"]["顺势"] != x["裁定"]["若调候须有根"]]}


def _development():
    cases = {x["id"]: x["pillars"] for x in _read("kb/supplemental/cross_book_r49.json")}
    cases["周例"] = "戊戌 甲子 丁未 庚戌".split()
    pairs = {"H05": ["辛丑", "癸卯"], "H07": ["庚辰", "己卯"], "H08": ["甲辰", "己酉"],
             "H10": ["己未", "癸亥"], "周例": ["庚午", "丁卯"]}
    result = {}
    for key, lucks in pairs.items():
        p = cases[key]
        if not any(set(lucks) <= set(dayun.dayun_sequence(p[1], f, 12)) for f in (True,False)):
            raise ValueError("开发对照不在同序")
        r = model.assess(p)
        result[key] = {"四柱": p, "主线": r["主线"], "异解": r["异解"],
                       "运": [model.assess(p, gz)["阶段"][-1] for gz in lucks]}
    return result


def _scan(old):
    routes, decisions = Counter(), Counter()
    for p in old:
        r = model.assess(p)
        routes[r["主线"]["路线"]] += 1
        decisions["可指出分歧运的盘"] += int(bool(r["分歧运例"]))
        for forward in (True,False):
            for gz in dayun.dayun_sequence(p[1], forward, 12):
                s = model.assess(p, gz)
                if any(s[k] != r[k] for k in ("主线", "异解", "证据", "分歧运例")):
                    raise ValueError("运写回原局")
                step = s["阶段"][-1]
                decisions["运次"] += 1
                decisions["两说相反"] += int(step["两说相反"])
                change = step["若重取"]
                decisions["重取时改路线"] += int(change["路线"] != r["主线"]["路线"])
                decisions["重取有五行反转"] += int(bool(change["方向反转"]))
                decisions["当运助损反向"] += int(step["主线"]["合计"] * change["本段变化"] < 0)
    return {"主线": routes, "比较": decisions}


def run():
    frozen = json.loads(freeze.OUT.read_bytes())
    if frozen != freeze.run():
        raise ValueError("原始封存改变")
    refs = _read("kb/supplemental/periods_r50.json")
    panel = [tuple(x["四柱"]) for x in _read("docs/r24_results.json")["窗口"]]
    old = set(panel)
    old.update(tuple(x["pillars"]) for x in _read("kb/supplemental/cross_book_r49.json"))
    old.update(tuple(x["四柱"]) for x in _read("docs/r49_results.json")["已见"]["盘"])
    old.add(tuple(_read("docs/r49_results.json")["同盘异解"]["四柱"]))
    second = json.loads(retest.OUT.read_bytes())
    if second != retest.run():
        raise ValueError("复试封存改变")
    answers = _read("kb/supplemental/periods_r50_second.json")
    return {"运序检验": _challenge(frozen, refs, old),
            "复试": _second(second, answers, old.union(tuple(r["pillars"]) for r in refs)),
            "开发对照不计分": _development(),
            "旧盘扫描不计分": _scan(panel)}


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    data = run()
    out.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf8"))
    print(data["运序检验"]["总体"], data["运序检验"]["排除"])
