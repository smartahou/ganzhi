"""R47 揭晓后。只比较五合关系可覆盖的位置数，不作去留及吉凶裁定。"""


def _maximum(adjacency, limit):
    """目标至多占一次。每源 limit 个槽，沿增广路重排已占槽。"""
    occupied = {}

    def place(target, seen):
        for actor in adjacency[target]:
            for slot in range(limit):
                key = actor, slot
                if key in seen:
                    continue
                seen.add(key)
                if key not in occupied or place(occupied[key], seen):
                    occupied[key] = target
                    return True
        return False

    for target in sorted(adjacency):
        place(target, set())
    return sorted([actor, target] for (actor, _), target in occupied.items())


def _profile(edges, overlap):
    unique = sorted(set(map(tuple, edges)))
    left, right = {}, {}
    for a, b in unique:
        left.setdefault(a, []).append(b)
        right.setdefault(b, []).append(a)
    # 同一来源的五合对象必同干。容量从一逐步增加至首次全覆盖。
    curve = []
    witness = []
    for k in range(1, 1 + len(right)):
        witness = _maximum(right, k)
        curve.append(len(witness))
        if len(witness) == len(right):
            break
    return {"一对一上限": curve[0] if curve else 0, "可达目标数": len(right),
            "全覆盖最低单源上限": len(curve), "逐级覆盖数": curve,
            "一源多目标": {a: v for a, v in left.items() if len(v) > 1},
            "多源一目标": {b: v for b, v in right.items() if len(v) > 1},
            "同对兼克": [[a, b] for a, b in unique if (a, b) in overlap],
            "最低容量分配示例": witness}


def capacity(stage):
    """只算第三方的五合。日主自合、非合的制杀另论。双透只看该口径的并列首选。"""
    overlap = set(map(tuple, stage["合杀兼食伤克杀"]))
    groups = {"双透": stage["首选合"]["双透"], "目标先": stage["首选合"]["目标先"],
              "全部候选": stage["第三方五合"]}
    return {k: _profile(v, overlap) for k, v in groups.items()}
