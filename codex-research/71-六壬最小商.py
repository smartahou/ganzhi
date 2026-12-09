# -*- coding: utf-8 -*-
"""在冻结的失物判据上计算可续变的最小商。"""

import argparse
import importlib.util
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path


def load_70():
    path = Path(__file__).with_name("70-六壬失物复算.py")
    spec = importlib.util.spec_from_file_location("replay_70", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REPLAY = load_70()
DAYS = tuple(REPLAY.DAYS)
BRANCHES = tuple(REPLAY.BRANCHES)
STATES = tuple(product(range(60), range(12), range(12)))
INDEX = {state: i for i, state in enumerate(STATES)}
SOLAR = {"未构成照武": "0", "昼例支持自败": "D", "夜例阻断照武": "N", "需日出入资料": "T"}
SHIFTS = {"R": (0, 1, 1), "J": (0, 1, 0), "H": (0, 0, 1), "D": (1, 0, 0)}


def actual_symbols(state):
    day, month, hour = state
    return DAYS[day], BRANCHES[month], BRANCHES[hour]


def shift(state, step, repetitions=1):
    return tuple((old + change * repetitions) % order
                 for old, change, order in zip(state, SHIFTS[step], (60, 12, 12)))


def outputs():
    rows = []
    for state in STATES:
        plate = REPLAY.cast(*actual_symbols(state))
        light = SOLAR[REPLAY.capture_checks(plate)["照武判据"]]
        recover = REPLAY.recovery(plate, "占失银")["结论"] == "有可寻证据"
        rows.append((light, recover))
    return rows


def classes(keys):
    ids, labels = {}, []
    for key in keys:
        if key not in ids:
            ids[key] = len(ids)
        labels.append(ids[key])
    return labels


def refine(observations, moves):
    """在保留当前可观测值的分割上迭代，直至对所有允许变化封闭。"""
    labels = classes(observations)
    transitions = [[INDEX[shift(state, move)] for state in STATES] for move in moves]
    growth = [len(set(labels))]
    while transitions:
        finer = classes((label, *(labels[indices[i]] for indices in transitions))
                        for i, label in enumerate(labels))
        count = len(set(finer))
        if count == growth[-1]:
            assert finer == labels
            break
        growth.append(count)
        labels = finer
    return labels, growth


def size_histogram(labels):
    return dict(sorted(Counter(Counter(labels).values()).items()))


def rotation_rows(observations, labels):
    fibers = defaultdict(list)
    exact_plate = defaultdict(set)
    for state, observed, label in zip(STATES, observations, labels):
        day, month, hour = state
        offset = (month - hour) % 12
        fibers[day, offset].append((hour, observed, label))
        exact_plate[day, offset, BRANCHES[hour] in REPLAY.DAY_HOURS].add(observed)
    per_plate, marker_patterns, cycle_words, cyclic_keys = Counter(), Counter(), Counter(), []
    for rows in fibers.values():
        assert len({observed[1] for _, observed, _ in rows}) == 1
        per_plate[len({label for _, _, label in rows})] += 1
        cycle = "".join(observed[0] for _, observed, _ in sorted(rows))
        marker_patterns["".join(sorted(ch for ch in cycle if ch != "0")) or "无照武"] += 1
        rotations = [cycle[i:] + cycle[:i] for i in range(12)]
        cycle_words[min(rotations)] += 1
    for state in STATES:
        cyclic_keys.append(tuple(observations[INDEX[shift(state, "R", step)]] for step in range(12)))
    assert classes(cyclic_keys) == labels
    return {
        "固定(日,盘差)的商格数分布": dict(sorted(per_plate.items())),
        "同时保留(日,盘差)的总类数": sum(size * count for size, count in per_plate.items()),
        "盘差组的有效照武标记": dict(sorted(marker_patterns.items())),
        "不分起点与复得标记的照武环形词数": len(cycle_words),
        "相差旋转视作同词的照武词表": dict(sorted(cycle_words.items())),
        "完整盘与昼夜的类数": len(exact_plate),
        "完整盘昼夜加当前判据的类数": sum(map(len, exact_plate.values())),
        "完整盘昼夜内现判据分裂组": sum(len(values) > 1 for values in exact_plate.values()),
    }


def common_periods(observations):
    """D、J、H 生成整个平移群。一个等价差向量必须保整个输出表。"""
    frequency = Counter(observations)
    rarest = min(frequency, key=frequency.get)
    anchor = STATES[observations.index(rarest)]
    candidates = [tuple((new - old) % order for new, old, order in zip(state, anchor, (60, 12, 12)))
                  for state, observed in zip(STATES, observations) if observed == rarest]
    periods = []
    for shift_vector in candidates:
        for (day, month, hour), observed in zip(STATES, observations):
            d, j, h = shift_vector
            shifted = ((day + d) % 60, (month + j) % 12, (hour + h) % 12)
            if observations[INDEX[shifted]] != observed:
                break
        else:
            periods.append(shift_vector)
    assert periods == [(0, 0, 0)]
    return {"锚点": actual_symbols(anchor), "锚点观察": rarest,
            "待检验平移数": len(candidates), "共同周期": periods}


def two_member_classes(labels):
    groups = defaultdict(list)
    for state, label in zip(STATES, labels):
        groups[label].append(state)
    by_day = Counter()
    examples = {}
    for members in groups.values():
        if len(members) == 2:
            first, second = (actual_symbols(state) for state in members)
            regime = first[0] + "、" + second[0]
            by_day[regime] += 1
            examples.setdefault(regime, (first, second))
    return {"二元类按日干支分布": dict(sorted(by_day.items())), "每组示例": examples}


def witness(observations):
    side_a = 0, 0, 4  # 甲子、子将、辰时
    side_b = 0, 1, 5  # 甲子、丑将、巳时
    rows = []
    for step in range(12):
        states = [shift(state, "R", step) for state in (side_a, side_b)]
        rows.append({"平移": step, "输入": [actual_symbols(state) for state in states],
                     "判据": [observations[INDEX[state]] for state in states]})
    first_split = next(row for row in rows if row["判据"][0] != row["判据"][1])
    assert first_split["平移"] == 3
    return {"首个分开": first_split, "完整对照": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="更新同目录结构结果")
    args = parser.parse_args()
    observed = outputs()
    partitions = {}
    for mode in ("", "R", "J", "H", "JH", "DR", "DJH"):
        labels, growth = refine(observed, mode)
        partitions[mode or "当下"] = {"类数": growth[-1], "每轮类数": growth,
                                      "类大小分布": size_histogram(labels)}
    rotations, _ = refine(observed, "R")
    rotation = rotation_rows(observed, rotations)
    solar_only, _ = refine([row[0] for row in observed], "R")
    recovery_only, _ = refine([row[1] for row in observed], "R")
    bright_only, _ = refine([row[0] == "D" for row in observed], "R")
    assert len(set(recovery_only)) == 2
    originals = REPLAY.compare_sources()[2:]
    both, _ = refine(observed, "JH")
    detail = {
        "盘数": len(STATES), "输出编码": {"0": "未照", "D": "昼照", "N": "夜阻", "T": "日出入待判"},
        "当前输出频数": {f"{light}/{recover}": count for (light, recover), count in sorted(Counter(observed).items())},
        "观察目标": "照武四状态 × 按70批16种口径差异复核后失银可寻证据布尔值",
        "最小商": partitions, "固定盘差成对移动": rotation,
        "独立更换将和时仍不可区分的二元类": two_member_classes(both),
        "全平移群的共同周期独立复核": common_periods(observed),
        "改变观察目标时的R最小商": {"只看照武四态": len(set(solar_only)), "只看可寻证据": len(set(recovery_only)),
                                  "只看照武昼例支持": len(set(bright_only))},
        "同盘当前同值而继续变化后分开": witness(observed),
        "毕法原例": [{"输入": (row["盘"]["日"], row["盘"]["将"], row["盘"]["时"]), "照武": row["照武"]}
                   for row in originals],
    }
    if args.write:
        path = Path(__file__).with_name("71-六壬最小商结果.json")
        path.write_text(json.dumps(detail, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(detail, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
