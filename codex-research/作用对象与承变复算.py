# -*- coding: utf-8 -*-
"""复核原条条件表与限定操作下的状态下界。使用 Python 3 标准库。"""

from collections import defaultdict
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "作用对象与承变复算.json").read_text(encoding="utf-8"))
ACTIONS = ("直止", "开护")


def current(p, j, d, u):
    return int(p and not d and (not j or u))


def transition(state, action):
    p, j, d, u, history = state
    d = int(d or action == "直止")
    u = int(u or action == "开护")
    return p, j, d, u, max(history, current(p, j, d, u))


def reachable_states():
    states = {(p, j, 0, 0, current(p, j, 0, 0)) for p, j in product(range(2), repeat=2)}
    frontier = set(states)
    while frontier:
        frontier = {transition(state, action) for state in frontier for action in ACTIONS} - states
        states |= frontier
    return sorted(states)


def partition(states, observe, refine):
    def group_by(key):
        groups = defaultdict(list)
        for state in states:
            groups[key(state)].append(state)
        return list(groups.values())

    blocks = group_by(observe)
    if not refine:
        return blocks
    while True:
        block_of = {state: index for index, block in enumerate(blocks) for state in block}
        next_blocks = group_by(
            lambda state: (block_of[state], *(block_of[transition(state, name)] for name in ACTIONS))
        )
        if len(next_blocks) == len(blocks):
            return next_blocks
        blocks = next_blocks


def possible_output(fields):
    options = [(0, 1) if value is None else (value,) for value in fields]
    return {current(*values) for values in product(*options)}


def check_phase_paths():
    phases = DATA["五行生序"]
    for attacker in range(len(phases)):
        target = (attacker + 2) % 5
        intermediary = [i for i in range(5) if (i - attacker) % 5 == (target - i) % 5 == 1]
        counter = [i for i in range(5) if (attacker - i) % 5 == 2]
        assert intermediary == [(attacker + 1) % 5]
        assert counter == [(target + 1) % 5]
        assert (counter[0] - intermediary[0]) % 5 == 2


def check_casts():
    cast_data = json.loads((ROOT / "纳支合冲复算.json").read_text(encoding="utf-8"))
    charts = {
        row[0]: dict(zip(cast_data["全盘列"], row))
        for row in cast_data["全盘"]
    }
    branches = cast_data["地支次序"]
    for cast in DATA["附校"]["六爻爻位"].values():
        before, after = (charts[name] for name in cast["起止"])
        change = [i for i, (a, b) in enumerate(zip(before["卦画"], after["卦画"]), 1) if a != b]
        assert change == cast["动位"]
        receive, receive_branch = cast["受克"]
        assert before["纳支"][receive - 1] == receive_branch
        assert receive == before["世爻"]
        source, source_branch = cast["施克"]
        assert source in change
        selected = after if cast["施克取自"] == "之卦" else before
        assert selected["纳支"][source - 1] == source_branch
        release_target = cast.get("护层支", source_branch)
        assert (branches.index(cast["解制支"]) - branches.index(release_target)) % 12 == 6
        if "护层支" in cast:
            assert (branches.index(source_branch) + branches.index(release_target)) % 12 == 1
            assert after["纳支"][source - 1] == release_target

    def within_chart(branches_at_lines, offset):
        indices = [(branches.index(branch) + offset) % 12 for branch in branches_at_lines]
        pairs = list(zip(indices[:3], indices[3:]))
        if all((u - l) % 12 == 6 for l, u in pairs):
            return "六冲"
        if all((u + l) % 12 == 1 for l, u in pairs):
            return "六合"
        return "其余"

    comparison = DATA["结构不足以识别时位的反例"]
    symmetries = [
        offset for offset in range(12)
        if all(within_chart(chart["纳支"], offset) == chart["整卦合冲"] for chart in charts.values())
    ]
    assert symmetries == comparison["保持全部卦名录的平移量"]
    test = comparison["外部合失配"]
    chart = charts[test["卦"]]
    original = chart["纳支"][chart["世爻"] - 1]
    shifted = branches[(branches.index(original) + 6) % 12]
    assert original == test["原世支"] and shifted == test["平移后世支"]
    assert (branches.index(test["月支"]) + branches.index(original)) % 12 == 1
    assert (branches.index(test["月支"]) + branches.index(shifted)) % 12 != 1


def check_examples():
    expected = DATA["预期校验"]
    total = full = phase_only = no_release = 0
    missed = []
    for row in DATA["条件实例"]:
        name, _, source, _, p, j, d, u, _, native = row
        assert source in DATA["原典"]
        total += 1
        full += current(p, j, d, u) == native
        phase_only += native == 1
        no_release += current(p, j, d, 0) == native
        if current(p, j, d, 0) != native:
            missed.append(name)
    assert total == expected["识读条目"]
    assert full == expected["逐条件模型吻合"]
    assert phase_only == expected["只看火克金吻合"]
    assert no_release == expected["省去U吻合"]
    assert missed == expected["省U失配"]
    return total, full, phase_only, no_release


def check_transitions():
    def now(state):
        return current(*state[:4])

    states = reachable_states()
    sizes = {
        "只问当下": len(partition(states, now, refine=False)),
        "问当下与后继": len(partition(states, now, refine=True)),
        "问当下、后继与曾经": len(partition(states, lambda state: (now(state), state[-1]), refine=True)),
    }
    model = DATA["有限状态模型"]
    assert len(states) == model["可达编码"]
    assert sizes == model["闭包同余类"]
    witness = model["顺序见证"]
    initial = tuple(witness["初态"])
    release_first = transition(transition(initial, "开护"), "直止")
    stop_first = transition(transition(initial, "直止"), "开护")
    assert list(release_first) == witness["开护再直止"]
    assert list(stop_first) == witness["直止再开护"]
    assert possible_output((1, 1, 0, None)) == {0, 1}
    assert possible_output((1, 1, 1, None)) == {0}
    for p, j, other in product(range(2), repeat=3):
        assert current(p, j, 1, other) - current(p, j, 0, other) == -p * (1 - j + j * other)
        assert current(p, j, other, 1) - current(p, j, other, 0) == p * (1 - other) * j
    return len(states), list(sizes.values())


if __name__ == "__main__":
    check_phase_paths()
    check_casts()
    total, full, phase, no_release = check_examples()
    count, classes = check_transitions()
    print(f"{total} textual rows. Agreement: rule {full}, phase only {phase}, without protector release {no_release}.")
    print(f"{count} reachable encodings. Minimum classes: {classes}.")
