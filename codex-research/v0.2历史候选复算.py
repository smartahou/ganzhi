"""复算 v0.2 的约束、战事校准覆盖和 MADA 输入覆盖。"""

import argparse
import cmath
import hashlib
import itertools
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent
PHASE_CALIBRATION = (424, 1603)
PATH_CALIBRATION = (1304, 1603)
HOLDOUT = (1604, 1903)
REGIONS = ("西北", "东北", "西南", "东南")
MADA_URL = "https://www.ncei.noaa.gov/pub/data/paleo/treering/reconstructions/asia/cook2010pdsi/"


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
    mixture = [mixed_log_odds(x) for x in additive]
    small_signal = [mixed_log_odds(x * 0.02) for x in additive]
    mixture_ratios = [projection(small_signal, k) / (projection(product, k) * 0.02 ** 2)
                      for k in (1, 11)]
    assert all(abs(r.imag) < 1e-8 for r in mixture_ratios)
    assert abs(mixture_ratios[0] - mixture_ratios[1]) < 1e-4
    assert abs(mixture_ratios[0]) > 0.01
    jitter_retention = [round(0.8 + 0.2 * math.cos(2 * math.pi * k / 60), 7) for k in (1, 11)]
    return {
        "common_modes": sorted(stem_modes & branch_modes),
        "additive_dimension": len(stem_modes | branch_modes),
        "outside_additive_dimension": 60 - len(stem_modes | branch_modes),
        "primitive_60_modes": primitive,
        "illustrative_additive_modes": additive_components,
        "illustrative_product_modes": convolution,
        "illustrative_product_components": components,
        "single_slow_wave_counterexample_at_11": round(2 * abs(projection(slow_only, 11)), 10),
        "omitted_mixture": {
            "within_stratum_log_odds": ["-2+s", "0.4+s"],
            "weights": [0.25, 0.75],
            "two_sidebands_with_small_additive_signal_rescaled": [round(r.real, 7) for r in mixture_ratios],
            "two_sidebands_with_original_additive_signal_amplitudes":
                [round(2 * abs(projection(mixture, k)), 7) for k in (1, 11)],
        },
        "retention_if_20_percent_date_labels_move_one_year_symmetrically": jitter_retention,
    }


def mixed_log_odds(signal):
    low = 1 / (1 + math.exp(2 - signal))
    high = 1 / (1 + math.exp(-0.4 - signal))
    rate = 0.25 * low + 0.75 * high
    return math.log(rate / (1 - rate))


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
    rho = 0.2
    eta = 1.0
    smooth = effects(lambda x, y, z: eta * (rho ** 2 * x + rho * y + z) ** 2)
    ratios = [smooth[1] / smooth[0], smooth[2] / smooth[0]]
    assert math.isclose(ratios[0], rho) and math.isclose(ratios[1], rho ** 2)
    assert math.isclose(smooth[0], smooth[3])
    assert abs(smooth[1]) < math.log(1.10) < smooth[0]
    assert (additive, contiguous, lasting) == ([0, 0, 0, 0], [4, 0, 0, 4], [4, 4, 0, 4])
    return {
        "contrast_order": ["latest_pair", "interrupted_pair", "older_pair", "latest_pair_after_older_drought"],
        "additive_lags": additive,
        "one_year_reset": contiguous,
        "persistent": lasting,
        "smooth_discount_then_quadratic_log_odds": {
            "rho": rho,
            "eta": eta,
            "contrasts": [round(x, 10) for x in smooth],
            "gap_and_older_ratios": [round(x, 10) for x in ratios],
        },
    }


def region_for(row):
    if row.get("location_confidence") not in ("medium", "high"):
        return None
    x, y = (float(row["geo"][key]) for key in ("lon", "lat"))
    return region_at(x, y)


def region_at(x, y):
    if not (100 <= x < 125 and 22.5 <= y < 42.5):
        return None
    return REGIONS[(2 if y < 33 else 0) + (1 if x >= 112 else 0)]


def war_year_counts(rows, window):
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
    return counts


def calibration_counts(counts, window):
    lo, hi = window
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


def within_year_overlap(counts):
    lo, hi = PHASE_CALIBRATION
    blocks = []
    phases = set()
    for start in range(lo, hi + 1, 60):
        mixed = 0
        mixed_with_outcome_variation = 0
        end = min(start + 59, hi)
        for year in range(start, end + 1):
            previous = {bool(counts[region, year - 1]) for region in REGIONS}
            outcome = {bool(counts[region, year]) for region in REGIONS}
            if len(previous) == 2:
                mixed += 1
                if len(outcome) == 2:
                    mixed_with_outcome_variation += 1
                    phases.add((year - 1984) % 60)
        blocks.append([start, end, mixed, mixed_with_outcome_variation])
    return {
        "columns": ["first_year", "last_year", "mixed_previous_state", "also_outcome_varies"],
        "blocks": blocks,
        "mixed_previous_state": sum(row[2] for row in blocks),
        "also_outcome_varies": sum(row[3] for row in blocks),
        "phase_bins_in_years_also_varying_in_outcome": len(phases),
    }


def reconstruct_mada(folder):
    names = ("readme-cook2010mada.txt", "jja-mada-xy.txt", "jja-mada.txt", "jja-mada-calver.txt")
    raw = {name: (folder / name).read_bytes() for name in names}
    xy = [tuple(map(float, line.split())) for line in raw[names[1]].splitlines()]
    recon = [line.split() for line in raw[names[2]].splitlines()]
    assert len(xy) == 534 and list(map(int, recon[0][1:])) == list(range(1, 535))
    assert [int(row[0]) for row in recon[1:]] == list(range(1300, 2006))

    quality_rows = [line.split() for line in raw[names[3]].splitlines()]
    quality_columns = [field.decode("ascii") for field in quality_rows[0]]
    assert quality_columns[:5] == ["LON", "LAT", "CRSQ", "CVRE", "VRSQ"]
    quality = [list(map(float, row)) for row in quality_rows[1:]]
    assert [tuple(row[:2]) for row in quality] == xy

    first_input_year, last_input_year = PATH_CALIBRATION[0] - 3, HOLDOUT[1] - 1
    values = {int(row[0]): [float(item) for item in row[1:]] for row in recon[1:]
              if first_input_year <= int(row[0]) <= last_input_year}
    assert all(len(row) == 534 for row in values.values())
    climate = {}
    grid = {}
    for region in REGIONS:
        available = [i for i, point in enumerate(xy) if region_at(*point) == region]
        fixed = [i for i in available if all(row[i] != -99.999 for row in values.values())]
        weights = [math.cos(math.radians(xy[i][1])) for i in fixed]
        climate[region] = {
            year: math.fsum(row[i] * w for i, w in zip(fixed, weights)) / math.fsum(weights)
            for year, row in values.items()
        }
        ver = [quality[i][4] for i in fixed if quality[i][4] >= 0]
        grid[region] = {
            "ids_one_based": [i + 1 for i in fixed],
            "excluded_due_to_missing": [i + 1 for i in available if i not in fixed],
            "valid_verification_r_squared": len(ver),
            "median_verification_r_squared": median(ver) if ver else None,
            "range_verification_r_squared": [min(ver), max(ver)] if ver else None,
        }

    windows = {"calibration": PATH_CALIBRATION, "holdout": HOLDOUT}
    support = {key: path_support(climate, window) for key, window in windows.items()}
    gap_n = sum(r["patterns"]["101"] for r in support["holdout"][0].values())
    return {
        "source": MADA_URL,
        "original_study": "https://doi.org/10.1126/science.1185188",
        "files_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()},
        "scope": "仅为气候侧输入，无交战或政权结局。下界纳入、上界排除，固定格点、纬度余弦加权。",
        "verification_file_literal_columns": quality_columns,
        "grid": grid,
        "outcome_year_windows": windows,
        "paths_by_window": {key: item[0] for key, item in support.items()},
        "distinct_years_by_path": {key: item[1] for key, item in support.items()},
        "optimistic_gap_precision": {
            "assumption": "独立二项logit，固定其他路径的对数优势，只以101识别中断差分，因此每项Fisher信息至多1/4。",
            "n101": gap_n,
            "minimum_asymptotic_standard_error": 2 / math.sqrt(gap_n) if gap_n else None,
            "minimum_asymptotic_95_half_width": 3.92 / math.sqrt(gap_n) if gap_n else None,
            "equivalence_margin_log_odds": math.log(1.10),
        },
        "regions": REGIONS,
        "first_year": first_input_year,
        "last_year": last_input_year,
        "format": "[year, pdsi for each region in the stated order]",
        "dry_threshold_inclusive": -1,
        "yearly_values": [[year, *(climate[r][year] for r in REGIONS)]
                          for year in range(first_input_year, last_input_year + 1)],
    }


def path_support(climate, window):
    lo, hi = window
    table = {}
    patterns = ["".join(p) for p in itertools.product("01", repeat=3)]
    distinct = {path: set() for path in patterns}
    for region, values in climate.items():
        counts = Counter()
        interval_is_wet = 0
        for year in range(lo, hi + 1):
            raw = [values[year - lag] for lag in (3, 2, 1)]
            path = "".join("1" if value <= -1 else "0" for value in raw)
            counts[path] += 1
            distinct[path].add(year)
            interval_is_wet += int(path == "101" and raw[1] >= 0)
        assert sum(counts.values()) == hi - lo + 1
        table[region] = {"patterns": {p: counts[p] for p in patterns}, "101_middle_nonnegative": interval_is_wet}
    return table, {path: len(years) for path, years in distinct.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mada-dir", type=Path, help="含 NOAA MADA 2010 四个原文件的目录")
    args = parser.parse_args()
    if args.mada_dir:
        print(json.dumps(reconstruct_mada(args.mada_dir), ensure_ascii=False))
        return

    source = HERE.parent / "datasets" / "war" / "war.events.json"
    rows = json.loads(source.read_text(encoding="utf-8-sig"))["events"]
    counts = war_year_counts(rows, PHASE_CALIBRATION)
    data = {
        "scope": "形式验证及已指明的校准窗覆盖。未计算留出成绩或现实效应。",
        "source": "../datasets/war/war.events.json",
        "phase": check_periods(),
        "history_path_examples": check_history(),
        "calibration": {
            "phase_years": PHASE_CALIBRATION,
            "phase_support": calibration_counts(counts, PHASE_CALIBRATION),
            "phase_within_year_support": within_year_overlap(counts),
            "path_years": PATH_CALIBRATION,
            "path_support": calibration_counts(counts, PATH_CALIBRATION),
        },
    }
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
