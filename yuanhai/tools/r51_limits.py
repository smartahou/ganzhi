"""R51 只读 R50 的两批运序。证明固定主线分组、组内共用权重的表达界。

py -3.11 -X utf8 -B -m yuanhai.tools.r51_limits

每盘 d 为评注较优运减另一运。严格同向要求 d 与该组权重的内积为正。
如果组内若干 d 的正系数和为零，至少一盘不可能严格同向。互不重叠的
证书可以分别扣除一盘。穷举三值权重只用于找达到上界的见证和留出复查。
"""
from collections import defaultdict
from itertools import product
import json
from pathlib import Path

from yuanhai.engine import experimental_r50 as model

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = tuple(product((-1, 0, 1), repeat=5))
# 事后发现的不可同时满足的约束。编号仅定位历史记录，不参与选路或计分。
CERTIFICATES = ({"U01": 1}, {"U02": 1, "U07": 1},
                {"T01": 2, "T06": 2, "U03": 1, "U06": 1})


def _read(path):
    return json.loads((ROOT / path).read_bytes())


def _dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def _vector(p, gz, order):
    events = model.effects(p, gz)
    return [sum(sign for _, elem, sign in events if elem == e) for e in order]


def _records():
    rows, seen = {}, set()
    for batch, data, source in (
            ("首批", "r50_frozen", "periods_r50"),
            ("复试", "r50_second_frozen", "periods_r50_second")):
        frozen = _read("docs/" + data + ".json")
        refs = _read("kb/supplemental/" + source + ".json")
        if len(refs) != len(frozen["预判"]):
            raise ValueError("判词数量与封存不符")
        for ref, fixed in zip(refs, frozen["预判"]):
            cid, p = ref["id"], ref["pillars"]
            if cid in rows or tuple(p) in seen or p != fixed["四柱"]:
                raise ValueError("重盘或封存错位 " + cid)
            seen.add(tuple(p))
            lead, _, info = model.diagnose(p)
            if "主线" in fixed and fixed["主线"] != lead:
                raise ValueError("原局取向改变 " + cid)
            name = lead["路线"]
            climate = name in ("寒取暖", "热取润")
            start = 0 if climate else model.ELEMENTS.index(info["日主五行"])
            order = model.ELEMENTS[start:] + model.ELEMENTS[:start]
            w = [lead["取向"][e] for e in order]
            # 复试未保存主线名。用原算法重建后逐一核对两批全部 24 步得分。
            for gz, value in fixed["预判"].items():
                original = (value[frozen["列"].index("程序主线")] if "列" in frozen
                            else value["程序主线"])
                if _dot(w, _vector(p, gz, order)) != original:
                    raise ValueError("得分与封存不符 " + cid + gz)
            a, b = ref["better"], ref["worse"]
            if a == b or not {a, b} <= set(fixed["预判"]):
                raise ValueError("运对与封存不符 " + cid)
            d = [i - j for i, j in zip(_vector(p, a, order), _vector(p, b, order))]
            rows[cid] = {"批次": batch, "四柱": p, "组": name, "优运": a, "另一运": b,
                         "五行顺序": list(order), "差分": d, "封存分差": _dot(d, w)}
    return rows


def _certify(rows, certificates):
    used, proofs = set(), []
    for terms in certificates:
        if not terms or used.intersection(terms) or any(v <= 0 for v in terms.values()):
            raise ValueError("系数须为正，证书之间不能重用同一盘")
        groups = {rows[cid]["组"] for cid in terms}
        if len(groups) != 1:
            raise ValueError("相消必须在同一权重组内")
        total = [sum(n * rows[cid]["差分"][j] for cid, n in terms.items()) for j in range(5)]
        if any(total):
            raise ValueError("差分未相消")
        used.update(terms)
        proofs.append({"组": groups.pop(), "系数": terms, "向量和": total})
    return proofs


def _same_periods(rows):
    left, right = rows["T03"], rows["U04"]
    pair = [left["优运"], left["另一运"]]
    if pair != [right["另一运"], right["优运"]]:
        raise ValueError("同一对运须有相反次序")
    events = {}
    for gz in pair:
        lhs, rhs = [model.effects(row["四柱"], gz) for row in (left, right)]
        if lhs != rhs:
            raise ValueError("新增事件不再相同")
        events[gz] = [list(x) for x in lhs]
    return {"T03偏取": pair[0], "U04偏取": pair[1], "两盘共同事件": events,
            "范围": "只看这两运各自的新增事件，任何固定评分都不能同时排对。两盘原局不同，"
                  "本例不排除依原局选取不同作用对象。此对未计入分组上界的扣减。"}


def _counts(values):
    return [sum(v > 0 for v in values), sum(v < 0 for v in values), sum(v == 0 for v in values)]


def _fit(margins, train):
    hits = [sum(margins[cid][i] > 0 for cid in train) for i in range(len(WEIGHTS))]
    best = max(hits)
    return best, [i for i, count in enumerate(hits) if count == best]


def _holdout(rows, groups, margins, by_batch):
    details = {}
    for cid, row in rows.items():
        others = [j for j in groups[row["组"]] if j != cid and
                  (not by_batch or rows[j]["批次"] != row["批次"])]
        _, winners = _fit(margins, others)
        # 训练组为空时全部 243 组权重并列。不得用留出结果选择并列者。
        values = [margins[cid][i] for i in winners]
        sign = 1 if min(values) > 0 else -1 if max(values) < 0 else 0
        details[cid] = {"同组训练数": len(others), "最优权重数": len(winners),
                        "分差范围": [min(values), max(values)], "裁定": sign}
    return {"同冲弃": _counts([r["裁定"] for r in details.values()]), "逐盘": details}


def run():
    rows = _records()
    proofs = _certify(rows, CERTIFICATES)
    upper = len(rows) - len(proofs)
    groups = defaultdict(list)
    margins = {}
    for cid, row in rows.items():
        groups[row["组"]].append(cid)
        margins[cid] = [_dot(row["差分"], w) for w in WEIGHTS]
    witness = {}
    for name, ids in groups.items():
        best, winners = _fit(margins, ids)
        # 展示一组支持最少非零项的见证。留出环节不使用此选择。
        chosen = min(winners, key=lambda i: sum(abs(x) for x in WEIGHTS[i]))
        good = [cid for cid in ids if margins[cid][chosen] > 0]
        witness[name] = {"分量": list(model.ELEMENTS if name in ("寒取暖", "热取润") else model.ROLES),
                         "组内盘": ids, "权重": list(WEIGHTS[chosen]), "同向盘": good,
                         "同向数": best, "最优权重数": len(winners)}
    lower = sum(len(v["同向盘"]) for v in witness.values())
    if lower != upper:
        raise ValueError("三值见证与实数上界没有合拢")
    return {"限定": "仅限 R50 主线分组不变、每组共用一组分量权重、事件按原方法相加。"
                  "用评注较优运减另一运，内积严格为正才计同向。上界是这批旧题可表达的同向数，"
                  "不能当作预测成绩。留出只隔离权重拟合，既有路线与材料不独立。",
            "盘数": len(rows), "封存同冲弃": _counts([r["封存分差"] for r in rows.values()]),
            "逐盘": rows, "同运反例": _same_periods(rows), "相消证书": proofs, "实数上界": upper,
            "每组穷举数": len(WEIGHTS), "三值下界": lower, "分组见证": witness,
            "逐盘留一": _holdout(rows, groups, margins, False),
            "两批互留": _holdout(rows, groups, margins, True)}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=1))
