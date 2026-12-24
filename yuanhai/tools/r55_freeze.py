"""R55 先保存推演，不读取判词。真实的对照和合成实验分开。"""
from pathlib import Path
import json
import sys

from yuanhai.engine import dayun, experimental_r50 as old, flow_destination as flow
from yuanhai.tools.r52_position import calendar_example

DOCS = Path(__file__).resolve().parents[1] / "docs"
OUT = DOCS / "r55_frozen.json"
EXPOSED = {"R55-02", "R55-07", "R55-08"}


def read(name):
    return json.loads((DOCS / name).read_bytes())


def write(path, result):
    path.write_bytes((json.dumps(result, ensure_ascii=False, indent=1)+"\n").encode("utf8"))


def _order(p, a, b):
    for d in (True, False):
        seq = dayun.dayun_sequence(p[1], d, 12)
        if a in seq and b in seq and seq.index(a) < seq.index(b):
            return ["顺" if d else "逆", seq.index(a)+1, seq.index(b)+1]
    raise ValueError("不在同一方向的前十二运内或先后错误")


def choose(a, b, x, y):
    return a if x > y else b if y > x else "弃"


def predict(p, a, b):
    # 参数只含四柱和两个运柱。不接收题号、篇名、原评或更好的一方。
    p = tuple(p)
    result = flow.compare(p, a, b)
    picks = {"守原处": result["取"]["留"], "喜再进": result["取"]["续"],
             "仅问到达": result["取"]["达"]}
    for mode in flow.VARIANTS[1:]:
        picks[mode] = flow.compare(p, a, b, mode)["取"]["留"]
    picks["留达一致"] = picks["守原处"] if picks["守原处"] == picks["仅问到达"] else "弃"
    for k, view in zip(("旧主线", "旧异解"), old.diagnose(p)[:2]):
        values = [sum(old.evaluate(old.effects(p, z), view["取向"]).values()) for z in (a, b)]
        picks[k] = choose(a, b, *values)
    return {"各法": picks, "守原处逐路": result["逐路"]}


def _ai(name, index, rows):
    readings = read(name)
    order = rows[::-1] if index else rows
    if [r["id"] for r in readings] != [x["id"] for x in order]:
        raise ValueError("试读顺序不符")
    out = {}
    for r, q in zip(readings, order):
        if r["取"] not in (q["earlier"], q["later"], "弃") or not all(
                r[k].strip() for k in ("原局", "两运", "反证")):
            raise ValueError("试读内容不完整")
        out[r["id"]] = r["取"]
    return out


def run():
    rows = read("r55_input.json")
    if len({tuple(r["pillars"]) for r in rows}) != len(rows) or len(
            {r["id"] for r in rows}) != len(rows):
        raise ValueError("同题或同盘重复")
    ai = [_ai("r55_ai%d.json" % i, i, rows) for i in range(2)]
    frozen = []
    for i, r in enumerate(rows):
        ident = r["id"]
        a, b = r["earlier"], r["later"]
        p = r["pillars"]
        guess = predict(p, a, b)
        if guess["各法"] != predict(p, b, a)["各法"]:
            raise AssertionError("交换顺序后偏取改变")
        first, second = (g[ident] for g in ai)
        pair = sorted((a,b))
        if i % 2:
            pair.reverse()
        guess["各法"].update({"试读甲": first, "试读乙": second,
                              "两读一致": first if first == second else "弃",
                              "恒早": a, "恒晚": b})
        frozen.append({**r, "曾查同章": ident in EXPOSED, "排历见证": calendar_example(p),
                       "运序": _order(p, a, b), "试读甲选项序": pair, **guess})
    return {"主试验": "按原局显位覆盖及长度锁定分根相生路径，优先守原处。撤支少的比较在前，并列路线须全同向。",
            "预定对照": "旧主线与异解、恒早晚。其他均为探索。先看未查同章组，早优与晚优分列，弃权入分母。",
            "试读": "独立会话各见四柱、事项和两运，乙反转题序与选项。试读可见两运，未独立冻结原局判断。",
            "记录": frozen}


if __name__ == "__main__":
    result = run()
    write(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT, result)
    print("已存", len(result["记录"]), "题")
