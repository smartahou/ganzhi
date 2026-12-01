"""复算 v0.2 的约束，只统计战事校准窗的覆盖。"""

import cmath
import itertools
import json
import math
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
PHASE_CALIBRATION = (424, 1603)
PATH_CALIBRATION = (1304, 1603)
REGIONS = ("西北", "东北", "西南", "东南")


def projection(series, mode):
    n = len(series)
    return sum(x * cmath.exp(-2j * math.pi * mode * j / n) for j, x in enumerate(series)) / n


def check_periods():
    points = range(60)
    stem_modes = {k for k in points if k % 6 == 0}
    branch_modes = {k for k in points if k % 5 == 0}
    primitive = [k for k in points if math.gcd(k, 60) == 1]
    stem = [math.cos(6 * 2 * math.pi * j / 60 + 0.7) for j in points]
    branch = [2 * math.cos(5 * 2 * math.pi * j / 60 - 0.4) for j in points]
    product = [x * y for x, y in zip(stem, branch)]
    additive = [x + y for x, y in zip(stem, branch)]
    convolution = [k for k in points if abs(projection(product, k)) > 1e-10]
    additive_components = [k for k in points if abs(projection(additive, k)) > 1e-10]
    slow_only = [math.cos(2 * math.pi * j / 60 + 1.1) for j in points]
    components = []
    for mode in (1, 11):
        component = projection(product, mode)
        components.append({
            "k": mode,
            "amplitude": round(2 * abs(component), 10),
            "phase_radians": round(cmath.phase(component), 10),
        })
    assert sorted(stem_modes & branch_modes) == [0, 30]
    assert len(stem_modes | branch_modes) == 20
    assert convolution == [1, 11, 49, 59]
    assert components == [
        {"k": 1, "amplitude": 1.0, "phase_radians": 1.1},
        {"k": 11, "amplitude": 1.0, "phase_radians": 0.3},
    ]
    assert abs(projection(slow_only, 1)) > 0.49 and abs(projection(slow_only, 11)) < 1e-10
    return {
        "common_modes": sorted(stem_modes & branch_modes),
        "additive_dimension": len(stem_modes | branch_modes),
        "outside_additive_dimension": 60 - len(stem_modes | branch_modes),
        "primitive_60_modes": primitive,
        "illustrative_additive_modes": additive_components,
        "illustrative_product_modes": convolution,
        "illustrative_product_components": components,
        "single_slow_wave_counterexample_at_11": round(2 * abs(projection(slow_only, 11)), 10),
    }


def check_history():
    patterns = [tuple(map(int, s)) for s in map("".join, itertools.product("01", repeat=3))]

    def effects(value):
        rates = {"".join(map(str, p)): value(*p) for p in patterns}
        contiguous = rates["011"] - rates["010"] - rates["001"] + rates["000"]
        interrupted = rates["101"] - rates["100"] - rates["001"] + rates["000"]
        older_pair = rates["110"] - rates["100"] - rates["010"] + rates["000"]
        contiguous_with_older_drought = rates["111"] - rates["110"] - rates["101"] + rates["100"]
        return [contiguous, interrupted, older_pair, contiguous_with_older_drought]

    base = lambda x, y, z: x + 2 * y + 3 * z
    additive = effects(base)
    contiguous = effects(lambda x, y, z: base(x, y, z) + 4 * y * z)
    lasting = effects(lambda x, y, z: base(x, y, z) + 4 * y * z + 4 * x * z)
    assert (additive, contiguous, lasting) == ([0, 0, 0, 0], [4, 0, 0, 4], [4, 4, 0, 4])
    return {
        "contrast_order": ["latest_pair", "interrupted_pair", "older_pair", "latest_pair_after_older_drought"],
        "additive_lags": additive,
        "one_year_reset": contiguous,
        "persistent": lasting,
    }


def region_for(row):
    if row.get("location_confidence") not in ("medium", "high"):
        return None
    x, y = (float(row["geo"][key]) for key in ("lon", "lat"))
    if not (100 <= x < 125 and 22.5 <= y < 42.5):
        return None
    return REGIONS[(2 if y < 33 else 0) + (1 if x >= 112 else 0)]


def calibration_counts(rows, window):
    lo, hi = window
    counts = Counter()
    for row in rows:
        dates = row["gregorian"]
        year = dates["start"]["year"]
        if (not lo - 6 <= year <= hi or row["date_kind"] != "exact"
                or dates["precision"] != "year" or dates["end"] is not None):
            continue
        region = region_for(row)
        if region:
            counts[region, year] += 1
    output = {}
    for region in REGIONS:
        edges = Counter()
        phase_by_edge = {0: set(), 1: set()}
        for year in range(lo, hi + 1):
            previous, current = (int(counts[region, y] > 0) for y in (year - 1, year))
            edges[f"{previous}->{current}"] += 1
            phase_by_edge[previous].add((year - 1984) % 60)
        output[region] = {
            "engagement_records": sum(counts[region, year] for year in range(lo, hi + 1)),
            "edges": {e: edges[e] for e in ("0->0", "0->1", "1->0", "1->1")},
            "phase_bins_by_previous_engagement": [len(phase_by_edge[v]) for v in (0, 1)],
        }
    assert all(sum(part["edges"].values()) == hi - lo + 1 for part in output.values())
    return output


def main():
    source = HERE.parent / "datasets" / "war" / "war.events.json"
    rows = json.loads(source.read_text(encoding="utf-8-sig"))["events"]
    data = {
        "scope": "形式验证及已指明的校准窗覆盖。未计算留出成绩或现实效应。",
        "source": "../datasets/war/war.events.json",
        "phase": check_periods(),
        "history_path_examples": check_history(),
        "calibration": {
            "phase_years": PHASE_CALIBRATION,
            "phase_support": calibration_counts(rows, PHASE_CALIBRATION),
            "path_years": PATH_CALIBRATION,
            "path_support": calibration_counts(rows, PATH_CALIBRATION),
        },
    }
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
