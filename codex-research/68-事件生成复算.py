"""Calendar, chart and transition diagnostics on specified public materials."""

import argparse
import hashlib
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import sixyao as yao
from liuren_nine_20261203 import classify_nine

BRANCHES = yao.BRANCHES
GANZHI = [yao.STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]


def oppose(branch):
    return BRANCHES[(BRANCHES.index(branch) + 6) % 12]


def empty_days(day, branch):
    if branch not in yao.xun_kong(day):
        return None
    n = GANZHI.index(day)
    next_xun = 10 - n % 10
    fill = (BRANCHES.index(branch) - n) % 12
    clash = (BRANCHES.index(oppose(branch)) - n) % 12
    offsets = {"next_xun": next_xun, "first_fill": fill,
               "clash_before_exit": clash if 0 < clash < next_xun else None,
               "clash_before_exit_including_origin": clash if clash < next_xun else None}
    return {key: GANZHI[(n + delta) % 60] if delta is not None else None for key, delta in offsets.items()}


def audit_empty_days():
    result = []
    for day in GANZHI:
        for branch in sorted(yao.xun_kong(day)):
            result.append({"day": day, "empty": branch, **empty_days(day, branch)})
    return {"cases": len(result),
            "exit_differs_from_first_fill": sum(r["next_xun"] != r["first_fill"] for r in result),
            "can_clash_strictly_before_exit": sum(r["clash_before_exit"] is not None for r in result),
            "can_clash_before_exit_including_origin": sum(r["clash_before_exit_including_origin"] is not None for r in result),
            "rows": result}


def six_lines(row):
    base = "天雷无妄" if row["base"] == "无妄" else row["base"]
    changed = "天雷无妄" if row["changed"] == "无妄" else row["changed"]
    initial = yao.resolve(base)["bits"]
    final = yao.resolve(changed)["bits"] if changed else initial
    moving = [i for i, (a, b) in enumerate(zip(initial, final), 1) if a != b]
    panel = yao.line_rows(base, changed, moving)
    assert len(moving) == sum(line["moving"] for line in panel["rows"])
    relations = {line["relative"] for line in panel["rows"]}
    hidden = {l["pos"]: l for l in yao.line_rows(panel["palace"])["rows"] if l["relative"] not in relations}
    month, day = row.get("month"), row["day"]
    empty = yao.xun_kong(day)
    out = []
    for line in panel["rows"]:
        b = line["branch"]
        stored = {"position":line["pos"], "branch":b, "relative":line["relative"], "moving":line["moving"],
                  "shi":line["shi"], "ying":line["ying"], "element":line["element"],
                  "xun_empty": b in empty,
                  "month_broken": b == oppose(month) if month else None,
                  "changed":line["changed"] if line["moving"] else None}
        if line["pos"] in hidden:
            f = hidden[line["pos"]]
            stored["hidden"] = {"branch":f["branch"], "relative":f["relative"],
                                "xun_empty":f["branch"] in empty,
                                "flying_relation": (yao.WUXING.index(f["element"]) - yao.WUXING.index(line["element"])) % 5}
        out.append(stored)
    chosen = [line for line in out if line["position"] in row["positions"]]
    diagnostics = {}
    for line in chosen:
        for label, target in (("base", line), ("changed", line["changed"]), ("hidden", line.get("hidden"))):
            if target and target["branch"] in empty:
                diagnostics[str(line["position"]) + "_" + label] = empty_days(day, target["branch"])
    return {**row, "palace":panel["palace"], "lines":out, "chosen_empty_clocks":diagnostics}


def legal_moving_month_break():
    rows = 0
    example = None
    for base, final in itertools.product(yao.HEXES.values(), repeat=2):
        moves = [i for i, (a, b) in enumerate(zip(base["bits"], final["bits"]), 1) if a != b]
        recalc = yao.line_rows(base["full"], final["full"], moves)
        assert yao.flip_bits(base["bits"], moves) == final["bits"]
        for line in recalc["rows"]:
            if line["moving"]:
                rows += 1  # Each moving line has exactly one month that opposes it.
                if example is None and line["relative"] == "父母":
                    example = [base["name"], final["name"], line["pos"], line["branch"], oppose(line["branch"])]
    return {"transitions":len(yao.HEXES)**2, "moving_line_month_combinations":rows,
            "witness_fumu_month_broken_and_moving":example,
            "canonical_short_names_resolving_to_none":[g["name"] for g in yao.HEXES.values() if yao.resolve(g["name"]) is None]}


def liuren(row):
    n = GANZHI.index(row["day"])
    rotation = (BRANCHES.index(row["general"]) - BRANCHES.index(row["hour"])) % 12
    result = classify_nine(n, rotation)
    return {**row, "rotation":rotation, "course":result,
            "wood_and_earth_as_separate_positions": 3 + 3 + 5 if row["id"] == "LR-203" else None,
            "wood_counted_once": 3 + 5 if row["id"] == "LR-203" else None}


def first_events(trace, duration=2):
    """P opens a permission, R cancels it, T supplies a one-slot trigger."""
    p_first = next((i for i, (p, _, _) in enumerate(trace) if p), None)
    t_first = next((i for i, (_, _, t) in enumerate(trace) if t), None)
    maxima = max(p_first, t_first) if p_first is not None and t_first is not None else None
    out = {"max_of_first_dates":maxima, "instant_intersection":None,
           "permanent_permission":None, "expiring_permission_with_reset":None}
    expires = -1
    for day, (p, r, t) in enumerate(trace):
        if p:
            expires = day + duration
        if r:
            expires = day
        permitted = {"instant_intersection":p,
                     "permanent_permission":p_first is not None and p_first <= day,
                     "expiring_permission_with_reset":day < expires}
        for key, allowed in permitted.items():
            if t and allowed and out[key] is None:
                out[key] = day
    return out


def transition_audit():
    slots = [(p, r, t) for (p, r), t in itertools.product(((0, 0), (1, 0), (0, 1)), (0, 1))]
    counts = Counter()
    for trace in itertools.product(slots, repeat=4):
        out = first_events(trace)
        counts["all_trajectories"] += 1
        counts["any_disagreement"] += len(set(out.values())) != 1
        for model, value in out.items():
            counts[model] += value is not None
    examples = {}
    for name, raw in {"permission_then_trigger": "P T - -", "trigger_then_permission": "T P - -",
                      "expired_before_trigger": "P - T -", "withdrawn_before_trigger": "P RT - -"}.items():
        examples[name] = {"input":raw, "first_dates_zero_based":first_events([(int("P" in x), int("R" in x), int("T" in x))
                                                                              for x in raw.split()])}
    return {"counts":dict(counts), "witnesses":examples}


def risk_clock(rate, exposures):
    survival = 1.0
    event_mass = []
    for exposure in exposures:
        leave = -math.expm1(-rate * exposure)
        event_mass.append(survival * leave)
        survival *= 1 - leave
    mass = math.fsum(event_mass)
    return {"rate": rate, "event_mass": event_mass, "no_event": survival,
            "conditional_time": [p / mass for p in event_mass] if mass else None}


def forecast(inputs):
    return {"calendar":audit_empty_days(), "legal_sixyao":legal_moving_month_break(),
            "sixyao":[six_lines(r) for r in inputs["六爻"]],
            "liuren":[liuren(r) for r in inputs["六壬"]], "transitions":transition_audit(),
            "risk_clock":[risk_clock(rate, [1, 1]) for rate in (math.log(2), math.log(4))]}


def compare(raw, results):
    forecast = json.loads(raw)
    charts = {row["id"]: row for row in forecast["sixyao"]}
    timings = []
    for row in results["六爻"]:
        if "timing" not in row:
            continue
        data = row["timing"]
        chart = charts[data["case"]]
        diagnostic = empty_days(chart["day"], data["target_branch"])
        timings.append({"case":chart["id"], "observed":data["observed_day"], "candidates":diagnostic,
                        "match": [key for key, date in diagnostic.items() if date == data["observed_day"]]})
    labels = {row["id"]:row for row in results["六壬"]}
    matches = {row["id"]:row["course"]["sanc"] == labels[row["id"]]["recorded_transmissions"] for row in forecast["liuren"]}
    return {"forecast_sha256":hashlib.sha256(raw).hexdigest(), "lunar_case_timing":timings,
            "liuren_transmission_matches":matches, "fixed_public_frame":results["固定卷段"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("forecast", "compare"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--labels", type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if args.operation == "forecast":
        if args.labels:
            parser.error("forecast uses only source inputs")
        output = forecast(json.loads(raw))
    else:
        if args.labels is None:
            parser.error("compare requires public labels")
        output = compare(raw, json.loads(args.labels.read_bytes()))
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
