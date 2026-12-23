"""R50 第二批试读。首组已揭晓，登记复试规则，禁用原文与待比较运。"""
import json
from yuanhai.engine import whole_flow as flow
from yuanhai.tools import r50_freeze as first, r50_read
from yuanhai.tools.r9_external_strength import calendar_consistent

OUT = first.ROOT / "docs/r50_second_frozen.json"
FLOW = ("顺势", "若调候须有根")


def forecast(p, guess, i):
    if not calendar_consistent(p):
        raise ValueError("干支不合")
    chart = r50_read.compare(p, guess, i)
    board = flow.inspect(p)
    rows = {}
    for gz,v in chart["顺逆各十二步"].items():
        data = {k: v[k] for k in ("程序主线", "程序异解", "重取", "AI主线", "AI异解", "AI主线仅干支")}
        data.update({k: flow.scores(p, gz, board[k]) for k in FLOW})
        rows[gz] = data
    return {"序": i, "四柱": p, "取势": board, "预判": rows}


def run():
    inputs = json.loads((first.ROOT / "docs/r50_second_input.json").read_bytes())
    guesses = json.loads((first.ROOT / "docs/r50_second_ai.json").read_bytes())
    if (len(guesses) != len(inputs) or len({tuple(p) for p in inputs}) != len(inputs) or
            any(" ".join(p) in first.INPUT for p in inputs)):
        raise ValueError("第二批重复或不全")
    return {"目的": "复查首批异解是否稳定胜过主线。另验顺势与冬夏所需透而有根才逆调两种读法。",
            "规则": "仍以一盘一对整运为单位，正反和弃权全报。程序与AI沿用首批规则。"
                    "顺势及逆调按运支两点，运干有根一点，并列的相生两行须一致判为更优才定方向。"
                    "比较顺势和逆调只看两者判断不同之处。早晚基线分列。两批独立报告，不择优合并。",
            "预判": [forecast(p, g, i) for i,(p,g) in enumerate(zip(inputs,guesses),1)]}


if __name__ == "__main__":
    data = run()
    if OUT.exists() and data != json.loads(OUT.read_bytes()):
        raise ValueError("已有复试封存不同，禁止覆盖")
    if not OUT.exists():
        OUT.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf8"))
    print(len(data["预判"]), "盘已封存")
