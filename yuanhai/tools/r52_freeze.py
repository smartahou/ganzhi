"""只读旧题和遮蔽判词的新题。在揭晓前封存程序选择。"""
from pathlib import Path
import json

from yuanhai.engine import transmission as model, experimental_r50, dayun
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SUPP = ROOT / "kb/supplemental"
# 旧 32 盘仅取同一事项，不收安稳、跨事项和两步都在进阶的比较。
DEV = {"家业": "T02 T05 T06 T08 T11 U02 U03 U04 U05 U06 U07 U08 V09 V10",
       "仕途": "T01 T04 T10 U10 V06", "科举": "T09 V05"}


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf8"))


def dev_rows():
    data = {v["id"]: v for name in ("periods_r50", "periods_r50_second", "periods_r51")
            for v in read(SUPP / (name+".json"))}
    for issue, items in DEV.items():
        for key in items.split():
            yield data[key], issue


def diff(p, a, b):
    return model.delta(model.totals(*model.board(p, a)), model.totals(*model.board(p, b)))


def train():
    trials = {}
    for ref, issue in dev_rows():
        change = diff(ref["pillars"], ref["better"], ref["worse"])
        trials[ref["id"]] = model.by_target(change, issue)
    hits = [sum(x > 0 for x in line) for line in zip(*trials.values())]
    winners = [r for r,n in zip(model.RULES,hits) if n == max(hits)]
    return {"按题": DEV, "各法同向": dict(zip(model.RULES,hits)), "最优": winners}


def _trial(p, period, token, relay=None):
    before, end = model.context(p, period, token)
    if relay is not None:
        before, end = (before[0],relay), (end[0],relay)
    return model.contrast(before, end)


def choices(p, pair, periods, issue, trained):
    if issue not in model.TARGET or not calendar_consistent(p):
        raise ValueError("事项或四柱不符")
    a, b = pair
    if (a == b or len(periods) != 2 or not any(set(periods) <= set(dayun.dayun_sequence(p[1], f, 12))
                                               for f in (False, True))):
        raise ValueError("须为两个不同标记，且同在一条运序中")
    target = model.TARGET[issue]
    inputs = list(zip(periods, pair))
    trials = [_trial(p, gz, tok) for gz,tok in inputs]
    change = model.delta(*(t["合计"] for t in trials))
    margins = model.by_target(change, issue)

    def prefer(value):
        return a if value > 0 else b if value < 0 else "未定"

    def shared(values):
        return prefer(min(values) if min(values)>0 else max(values) if max(values)<0 else 0)

    def mean(x, y):
        return prefer(sum(model.by_target(model.delta(x,y), issue)))

    def fixed(active):
        return mean(*(_trial(p, gz, tok, active)["合计"] for gz,tok in inputs))

    def old(gz, tok):
        weights = experimental_r50.diagnose(p)[0]["取向"]
        events = experimental_r50.effects(p, gz)
        subset = events if tok == gz else events[:1] if tok == gz[0] else events[1:]
        return sum(experimental_r50.evaluate(subset, weights).values())

    selected = [v for rule,v in zip(model.RULES, margins) if rule in trained]
    isolated = [model.partial(p, t) for t in pair]
    pred = {"整柱内边际": prefer(sum(margins)), "一致才选": shared(margins),
            "旧题最优一致": shared(selected),
            "只取标记": mean(*(model.totals(*s) for s in isolated)),
            "忽略分段": mean(*(model.totals(*model.board(p,g)) for g in periods)),
            "仅看显位": prefer(isolated[0][0][target]-isolated[1][0][target]),
            "只走一步": fixed(()), "固定原局中继": fixed(model.board(p)[1]),
            "全可转出": fixed(model.FULL), "R50按字": prefer(old(*inputs[0])-old(*inputs[1]))}
    parts = {name:sum(model.by_target(model.delta(*(t[name] for t in trials)), issue))
             for name in ("新到","旧位改道")}
    if periods[0] == periods[1] and pred["整柱内边际"] != pred["只取标记"]:
        raise ValueError("同柱交互项未相消")
    return {"偏取": pred, "各法差": list(margins), "等权分子": parts,
            "换事项等权": {k: prefer(sum(model.by_target(change, k))) for k in model.TARGET}}


def multi():
    out = []
    for row in read(DOCS / "r52_multi_input.json"):
        if set(row) != {"id","pillars","dayun","year","part","topics"} or row["year"]:
            raise ValueError("只核指定运段，输入不得携带答案")
        p, gz = row["pillars"], row["dayun"]
        tok = {"干": gz[0], "支": gz[1], "全": gz}[row["part"]]
        changes = _trial(p, gz, tok)["合计"]
        questions = {k: list(model.by_target(changes,k)) if k in model.TARGET else None
                     for k in row["topics"]}
        out.append({**row, "各法变化": questions})
    return out


def readers(row):
    guesses = []
    for filename, pair in zip(("a","b"), (row["pair"], row["pair"][::-1])):
        records = read(DOCS / ("r52_read_" + filename + ".json"))
        rec, = [r for r in records if r["id"] == row["id"]]
        if rec["pair"] != pair or not rec["reason"].strip() or rec["choice"] not in pair+["未定"]:
            raise ValueError("试读顺序或选项不符")
        guesses.append(rec["choice"])
    a,b = guesses
    return {"试读甲": a, "试读乙": b, "试读一致": a if a == b else "未定"}


def freeze():
    training = train()
    rows, used = [], set()
    for row in read(DOCS / "r52_input.json"):
        if set(row) != {"id","pillars","issue","pair","periods"} or row["id"] in used:
            raise ValueError("只收无判词的唯一题号")
        used.add(row["id"])
        guess = choices(row["pillars"],row["pair"],row["periods"],row["issue"],training["最优"])
        guess["偏取"].update(readers(row))
        rows.append({**row, **guess})
    return {"规则": list(model.RULES), "训练": training, "题目": rows, "分事项": multi(),
            "方案": "新整步运对不足，改测原文点名干支的比较。同一柱两字与跨柱分开。"
                  "按比劫食伤财官杀印依次决定生克，所有位置共用。家业看财、仕途看官杀、科举看印。"
                  "主试在整运背景下撤去所指字，完整运则与原局比。取32种选择等权的边际差，正取第一项，负取第二项，平弃。"
                  "另报旧21盘训练最优一致、孤立、整柱、计数、一步、原中继、全中继、R50按字、早晚、两顺序试读。"
                  "分列同向、冲突、弃权以及换事项和早晚。排除重盘、历法不合、所比两运不在同一序列、"
                  "缺少同项比较。运表另有错字的另列敏感性。无干支分治年数假设。"
                  "同运多事项另查原局至当运或单字边际能否同现两方向，家人和自身安危没有预定对应，不做映射。"}


def verify(create=False):
    data = freeze()
    dest = DOCS / "r52_frozen.json"
    if create and not dest.exists():
        save(dest, data)
    if read(dest) != data:
        raise ValueError("封存与重算不同")
    return data


if __name__ == "__main__":
    f = verify(True)
    print(len(f["题目"]), f["训练"]["最优"])
