"""提供新盘给独立试读者，或验证并执行已经写好的两套解释。"""
import argparse
import json
from pathlib import Path

from yuanhai.engine import experimental_r50 as m, dayun
from yuanhai.tools.r48_read import packet

INSTRUCTION = ("只据四柱和十神，从整盘先给出主线和一种取向不同的异解。两者各写取象依据、"
               "木火土金水再来时的取向（助为1，损为-1，未定为0），再写能区分两说的反证。"
               "勿查原书，不看所问运，不预测现实事件。")


def guide(pillars, index=1):
    item = packet(pillars, index=index)
    template = {"序": index, "四柱": list(pillars), "反证": ""}
    for key in ("主线", "异解"):
        template[key] = {"取象": "", "取向": dict.fromkeys(m.ELEMENTS, 0)}
    return {"任务": INSTRUCTION, "盘面": item, "格式": template}


def validate(p, guess, index):
    if (not isinstance(guess, dict) or guess.get("四柱") != list(p) or guess.get("序") != index
            or not isinstance(guess.get("反证"), str) or not guess["反证"].strip()):
        raise ValueError("核对序号、四柱和反证")
    profiles = []
    for key in ("主线", "异解"):
        row = guess.get(key)
        if not isinstance(row, dict) or not isinstance(row.get("取象"), str) or not row["取象"].strip():
            raise ValueError("取象缺失")
        profiles.append(m.weights(row.get("取向")))
    if profiles[0] == profiles[1]:
        raise ValueError("两说的五行取向必须有区别")
    return profiles


def compare(p, guess, index=1):
    whole = m.assess(p)
    a, b = validate(p, guess, index)
    readings = {"AI主线": a, "AI异解": b, "程序主线": whole["主线"]["取向"],
                "程序异解": whole["异解"]["取向"]}
    steps = {}
    for forward in (True, False):
        for luck in dayun.dayun_sequence(p[1], forward, 12):
            events = m.effects(p, luck)
            scores = {key: sum(m.evaluate(events, v).values()) for key, v in readings.items()}
            for key in ("AI主线", "程序主线"):
                scores[key + "仅干支"] = sum(m.evaluate(events[:2], readings[key]).values())
            scores["重取"] = sum(m.evaluate(events, m.diagnose(p, luck)[0]["取向"]).values())
            steps[luck] = scores
    return {"试读": guess, "程序": whole, "顺逆各十二步": steps,
            "说明": "分值高表示较支持所取路线。分歧运是可供核对的假设，不代表真实运序。"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pillars", nargs=4)
    ap.add_argument("--read", type=Path)
    args = ap.parse_args()
    out = compare(args.pillars, json.loads(args.read.read_bytes())) if args.read else guide(args.pillars)
    print(json.dumps(out, ensure_ascii=False, indent=1))
