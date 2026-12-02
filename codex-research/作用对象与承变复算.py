# -*- coding: utf-8 -*-
"""复核原条条件表与限定操作下的状态下界。使用 Python 3 标准库。"""

from collections import Counter, defaultdict
from itertools import combinations, product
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


def check_casts(charts, branches):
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


def check_relay(charts):
    relay = json.loads((ROOT / "生克分流复算.json").read_text(encoding="utf-8"))
    offsets = relay["关系"]
    relations = {offset: name for name, offset in offsets.items()}
    for names, endpoint, direct, reverse in relay["递传两步"]:
        assert endpoint == sum(offsets[name] for name in names) % 5
        assert direct == relations.get(endpoint)
        assert reverse == relations.get(-endpoint % 5)
    assert [names for names, _, direct, _ in relay["递传两步"] if direct] == ["生生"]

    for target in range(5):
        roles = {name: (target + rel) % 5 for name, rel in relay["相对用神"].items()}
        yuan, ji, chou = (roles[name] for name in ("元神", "忌神", "仇神"))
        assert (target - yuan) % 5 == offsets["生"]
        assert (target - ji) % 5 == offsets["克"]
        assert (yuan - ji) % 5 == offsets["生"]
        assert [x for x in range(5) if (yuan - x) % 5 == offsets["克"]] == [chou]
        assert [x for x in range(5) if (ji - x) % 5 == offsets["生"]] == [chou]
        assert (ji - roles["制忌候选"]) % 5 == offsets["克"]

    phases = relay["五行生序"]
    branch_phase = dict(zip("子丑寅卯辰巳午未申酉戌亥", "水土木木土火火土金金土水"))
    for case in relay["六爻复原"]:
        before, after = (charts[name] for name in case["卦"])
        changes = [
            i for i, (a, b) in enumerate(zip(before["卦画"], after["卦画"]), 1) if a != b
        ]
        assert changes == case["明动"]
        assert [after["纳支"][i - 1] for i in changes] == case["明动爻所化"]
        nodes = []
        for index, branch in case["原盘三节点施中受"]:
            assert before["纳支"][index - 1] == branch
            nodes.append(phases.index(branch_phase[branch]))
        assert [(y-x) % 5 for x, y in zip(nodes, nodes[1:])] == [1, 1]
        assert (nodes[-1]-nodes[0]) % 5 == 2
        assert case["原典"] in relay["原典"]

    def direct(p, u, v):
        return p * (1-u), p * (1-u*v), p

    for u, v, sent, expected in relay["P为1的四格"]:
        assert sent == u * v and list(direct(1, u, v)) == expected
    signatures = list(map(list, zip(*(direct(1, u, v) for u, v in relay["最低分辨组合"]))))
    assert signatures == relay["按组合的三模型签名"]
    assert len({tuple(s) for s in signatures}) == 3
    assert all(len(set(direct(1, u, v))) <= 2 for u, v in product(range(2), repeat=2))
    for p, u, v, z in product(range(2), repeat=4):
        early, late, _ = direct(p, u, v)
        assert late - early == p*u*(1-v)
        assert max(z, late) - max(z, early) == (1-z)*p*u*(1-v)

    counter = relay["连续反制结构"]
    target = phases.index(counter["起始被克"])
    assert counter["往后反制链"] == [phases[(target - 2*n) % 5] for n in range(1, 7)]
    assert len(set(counter["往后反制链"][:5])) == 5


def check_branch_groups(charts):
    data = json.loads((ROOT / "三合时位与作用范围复算.json").read_text(encoding="utf-8"))
    branches = data["地支"]
    readings = data["读数"]
    groups = [frozenset(range(r, 12, 4)) for r in range(4)]
    matches = Counter()
    for r, _, members, middle, joins, opposes, harms in data["组与仲位"]:
        assert "".join(branches[x] for x in sorted(groups[r])) == members
        anchor = branches.index(middle)
        assert anchor in groups[r] and middle in "子午卯酉"
        assert [branches[(1-anchor) % 12], branches[(anchor+6) % 12], branches[(7-anchor) % 12]] == [
            joins, opposes, harms
        ]
        for y in range(12):
            active = []
            for x in groups[r]:
                if (x+y) % 12 == 1:
                    active.append("合")
                if (x-y) % 12 == 6:
                    active.append("冲")
                if (x+y) % 12 == 7:
                    active.append("害")
            assert len(active) == int(y not in groups[r])
            matches[active[0] if active else "局内无合冲害"] += 1
    assert matches == readings["四局乘十二支的裸配对计数"]

    parts = [(r, frozenset(pair)) for r, g in enumerate(groups) for pair in combinations(g, 2)]
    full = list(enumerate(groups))

    def trial(r, s):
        return tuple(groups[r] <= s | {y} for y in range(12))

    assert [1, len({r for r, _ in parts}), len({trial(r,s) for r,s in parts})] == readings["两支虚一的状态"]
    combined = parts + full
    assert [len({len(s) for _, s in combined}), len({trial(r,s) for r,s in combined}),
            len({(r, trial(r,s)) for r,s in combined})] == readings["含已足者后状态"]

    def sequence(x, d):
        return tuple((x+i*d) % 12 for i in range(3))

    tables = [sequence(x,d) for x,d in product(range(12), repeat=2)]
    triples = [p for p in tables if frozenset(p) in groups]
    assert len(tables) == readings["六壬所有盘差与首支组合"]
    assert set(triples) == {sequence(x,d) for x,d in product(range(12), (4,8))}
    assert len(triples) == readings["严格三合组合"]
    half = [p for p in tables if max(len(g & set(p)) for g in groups) == 2]
    assert len(half) == readings["恰有两不同支同组的三传组合"]
    assert {((q[1]-q[0]) % 12) for q in half} == {2,10}

    def voids(day):
        return {(10*(day//10)+i) % 12 for i in (10,11)}

    def slots(values, selected):
        return tuple(i for i, x in enumerate(values, 1) if x in selected)

    present = Counter()
    signatures = {}
    typed_signatures = set()
    for p in triples:
        d = (p[1]-p[0]) % 12
        homes = tuple((x-d) % 12 for x in p)
        traces = []
        pairs = []
        for day in range(0,60,10):
            upper = slots(p,voids(day))
            lower = slots(homes,voids(day))
            assert len(upper) <= 1 and lower == tuple(i % 3 + 1 for i in upper)
            present[upper] += 1
            traces.append(upper)
            pairs.append((upper,lower))
        signatures[p] = tuple(traces)
        typed_signatures.add(tuple(pairs))
    assert sum(present.values()) == readings["严格三合且考虑六旬组合"]
    assert [present[k] for k in ((), (1,), (2,), (3,))] == readings["无空及初中末旬空"]
    assert sum(v for k,v in present.items() if k) == readings["同时有一传旬空和另一传坐空"]
    assert [len({tuple(map(bool,s)) for s in signatures.values()}), len(set(signatures.values())),
            len({(p[0] % 4, sig) for p,sig in signatures.items()})] == readings["固定三传比较六旬所得类数"]
    assert len(typed_signatures) == readings["见旬空位后另问坐空位的类数"]
    twin = data["状态同例"]
    assert signatures[tuple(map(branches.index,twin["水顺"]))] == signatures[tuple(map(branches.index,twin["金顺"]))]

    for case in data["六爻复盘"]:
        before, after = (charts[name] for name in case["卦变"])
        moved = [i for i,(a,b) in enumerate(zip(before["卦画"],after["卦画"]),1) if a!=b]
        assert moved == case["明动"]
        supplied = [before["纳支"][i-1] for i in moved]
        assert supplied == case["明动本支"]
        dark = case["暗动"]
        if dark:
            assert before["纳支"][dark["爻"]-1] == dark["旧支"]
            assert (branches.index(dark["旧支"])-branches.index(dark["对冲日支"])) % 12 == 6
            supplied.append(dark["旧支"])
        if case["补支"]:
            pair = frozenset(map(branches.index,supplied))
            group, = (g for g in groups if pair <= g)
            assert group - pair == {branches.index(case["补支"])}

    stems = "甲乙丙丁戊己庚辛壬癸"
    for case in data["六壬复盘"]:
        stem, branch = case["日"]
        day, = (i for i in range(60) if stems[i%10] == stem and branches[i%12] == branch)
        assert {branches[x] for x in voids(day)} == set(case["旬空支"])
        d = (branches.index(case["干上"])-branches.index(case["日干地盘寄支"])) % 12
        assert d == case["盘差"]
        p = sequence(branches.index(case["三传天"][0]), d)
        assert [branches[x] for x in p] == case["三传天"]
        homes = tuple((x-d) % 12 for x in p)
        assert [branches[x] for x in homes] == case["三传坐支"]
        assert list(slots(p, voids(day))) == case["旬空传位"]
        assert list(slots(homes, voids(day))) == case["坐空传位"]
        for lower, upper in case.get("四课下上", []):
            lower = case["日干地盘寄支"] if lower == stem else lower
            assert branches[(branches.index(lower)+d) % 12] == upper


if __name__ == "__main__":
    cast_data = json.loads((ROOT / "纳支合冲复算.json").read_text(encoding="utf-8"))
    charts = {row[0]: dict(zip(cast_data["全盘列"], row)) for row in cast_data["全盘"]}
    check_phase_paths()
    check_casts(charts, cast_data["地支次序"])
    total, full, phase, no_release = check_examples()
    count, classes = check_transitions()
    check_relay(charts)
    check_branch_groups(charts)
    print(f"{total} textual rows. Agreement: rule {full}, phase only {phase}, without protector release {no_release}.")
    print(f"{count} reachable encodings. Minimum classes: {classes}.")
    print("Relay checked: 4 path types, 3 casts, 2 discriminating settings, and a 5-step countering cycle.")
    print("Branch groups checked: 24 ordered triads, 144 triad/decad combinations, and 2/12/24 classes.")
