"""隔离输入与复核。默认只生成给阅读者的四柱资料，接收独立试读后才运行结构模型。"""
import argparse
import json
from pathlib import Path

from yuanhai.engine import experimental_r47, experimental_r48 as model

INSTRUCTION = (
    "只据所给盘面试读古籍可能讨论的整体关系。先遮住运年，区分全局要处理的对象、手段和干扰。"
    "给出可被反例推翻的解释，再按给定运年讨论相对原局的变化。勿查原断或给出现实预测。"
    "返回单个 JSON 对象。主角、关联各填财、官、杀、印、食伤、刃、比劫、冲刑、欠定之一，"
    "身填旺、弱、欠定之一，状态填成立、受阻、欠定之一。取象、反证各填一句。"
    "运年为逐组的助、损、平、欠定数组，无则空数组。"
)


def packet(pillars, periods=(), index=1):
    p = list(pillars)
    model.observe(p)
    periods = [list(pair) for pair in periods]
    for d, y in periods:
        if not (d or y):
            raise ValueError("运和年不能同时为空")
        model.observe(p, d, y)
    nodes = list(experimental_r47._nodes(p, None, None))
    return {"序": index, "四柱": p,
            "十神": [" ".join(n["名"] + n["神"] for n in nodes if n["序"] == i) for i in range(4)],
            "运年": periods}


def validate(source, guess):
    roles = set(model.FAMILY.values()) | {"刃", "冲刑", "欠定"}
    if not isinstance(guess, dict):
        raise ValueError("需要单盘试读对象")
    for k, choices in (("主角", roles), ("关联", roles), ("身", ("旺", "弱", "欠定")),
                       ("状态", ("成立", "受阻", "欠定"))):
        if not isinstance(guess.get(k), str) or guess[k] not in choices:
            raise ValueError("试读字段错误 " + k)
    if guess["主角"] == guess["关联"] != "欠定":
        raise ValueError("请区分主角和关联角色")
    if any(not isinstance(guess.get(k), str) or not guess[k].strip() for k in ("取象", "反证")):
        raise ValueError("试读需要取象与反证")
    if (not isinstance(guess.get("运年"), list) or len(guess["运年"]) != len(source["运年"])
            or any(v not in ("助", "损", "平", "欠定") for v in guess["运年"])):
        raise ValueError("检查所问运年")
    if any(guess.get(k, source[k]) != source[k] for k in ("序", "四柱")):
        raise ValueError("试读与盘面不符")


def compare(source, guess):
    validate(source, guess)
    p = source["四柱"]
    base = model.assess(p)
    roles = {guess["主角"], guess["关联"]}
    gaps = [k for k in ("身", "主角", "状态") if guess[k] != base[k]]
    opposition = [x for x in base["同一作用的两种解释"]
                  if roles.issubset({x["从"], x["经"], x["至"]})]
    changes = []
    for (d, y), direction in zip(source["运年"], guess["运年"]):
        stage = model.assess(p, d, y)["阶段"][-1]
        changes.append({"运": d, "年": y, "试读": direction, "结构": stage["相对原局"],
                        "换解释": {k: v["方向"] for k, v in stage["若更换原局解释"].items()},
                        "改变": stage["相对原局的路径变化"]})
    return {"盘面": source, "外部试读": guess, "结构推演": base, "不同项": gaps,
            "涉及两角色的相反路径": opposition, "运年对照": changes,
            "说明": "分歧是待检验问题。程序只校验格式和位置关系，不判哪条叙述属实。"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pillars", nargs=4)
    parser.add_argument("--period", nargs=2, action="append", default=[], help="大运 流年，缺项填 -")
    parser.add_argument("--read", type=Path, help="单盘试读 JSON")
    args = parser.parse_args()
    source = packet(args.pillars, [[x if x != "-" else None for x in pair] for pair in args.period])
    data = (compare(source, json.loads(args.read.read_bytes())) if args.read else
            {"任务": INSTRUCTION, "盘面": source})
    print(json.dumps(data, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
