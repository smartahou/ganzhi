"""Batch 69 chart-only forecaster. The forecast operation has no answer input."""

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))
from liuren_nine_20261203 import BIDX, BRANCHES, STEMS, JIGONG, classify_nine

CATEGORIES = ("official", "wealth", "travel", "family", "property", "dispute",
              "health", "weather", "other")
PILLARS = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
MODELS = ("uniform", "catalogue", "clock", "pooled", "contrast")
OLD_COUNTS = (12, 19, 28, 10, 53, 10, 0, 0, 6)
GENERALS = ("贵人", "螣蛇", "朱雀", "六合", "勾陈", "青龙", "天空", "白虎",
            "太常", "玄武", "太阴", "天后")
INTENT_WEIGHTS = {"clock": 1.0, "initial": 0.8, "final": 0.5, "stem": 0.5}
FUTURE_WEIGHTS = {"initial": 0.8, "final": 1.0}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def cues(stem, branch, ground, officer, role):
    """Locators from 心印赋, with the stated conditions kept where available."""
    found = {}
    if officer == "朱雀" and (role == "clock" or branch == "卯" and ground == "申"):
        found["travel"] = 1.0
    if officer == "青龙":
        found["wealth"] = 0.7
    if role == "initial" and officer == "白虎" and stem in "庚辛":
        found["health"] = 1.0
    if role in FUTURE_WEIGHTS and officer == "玄武":
        found["property"] = 1.0
    if branch == "酉" and ground == "巳":
        category = {"朱雀": "travel", "青龙": "wealth", "贵人": "official"}.get(officer)
        if category:
            found[category] = 1.0
    if branch == "午" and ground == "亥":
        found["family"] = 1.0
    return found


def chart(day, month_general, hour):
    shift = (BIDX[month_general] - BIDX[hour]) % 12
    noble_table = "丑子亥亥丑子丑午卯卯" if hour in "卯辰巳午未申" else "未申酉酉未申未寅巳巳"
    noble = BIDX[noble_table[STEMS.index(day[0])]]
    direction = 1 if BRANCHES[(noble - shift) % 12] in "亥子丑寅卯辰" else -1
    gods = {BRANCHES[(noble + direction * j) % 12]: god for j, god in enumerate(GENERALS)}
    picked = classify_nine(PILLARS.index(day), shift)
    roles = {"clock": month_general, "stem": BRANCHES[(BIDX[JIGONG[day[0]]] + shift) % 12]}
    if picked["sanc"] and picked["detail"].get("tie") != "forced_first":
        roles["initial"], _, roles["final"] = picked["sanc"]
    return [{
        "role": role,
        "branch": branch,
        "god": gods[branch],
        "ground": BRANCHES[(BIDX[branch] - shift) % 12],
        "cue": cues(day[0], branch, BRANCHES[(BIDX[branch] - shift) % 12], gods[branch], role),
    } for role, branch in roles.items()]


def support(places, weights, deduplicate):
    by_key = {}
    for place in places:
        role = place["role"]
        if role not in weights:
            continue
        for category, strength in place["cue"].items():
            key = (category, place["branch"] if deduplicate else role)
            by_key[key] = max(by_key.get(key, 0), strength * weights[role])
    return {category: sum(strength for key, strength in by_key.items() if key[0] == category)
            for category in CATEGORIES}


def softmax(values):
    weights = {category: math.exp(values[category]) for category in CATEGORIES}
    total = sum(weights.values())
    return {category: 0.15 / len(CATEGORIES) + 0.85 * value / total
            for category, value in weights.items()}


def dated(day, branch):
    index = PILLARS.index(day)
    fill = (BIDX[branch] - BIDX[day[1]]) % 12
    leave = 10 - index % 10
    empty = fill in (leave, leave + 1)
    clash = (fill + 6) % 12
    return {"branch": branch, "fill_or_value": fill, "leave": leave if empty else None,
            "clash_in_xun": clash if empty and 0 < clash < leave else None,
            "empty_at_start": empty}


def forecast_row(row):
    if set(row) - {"id", "day", "general", "hour", "month"}:
        raise ValueError("Extra fields risk disclosure")
    day, general, hour = (row[k] for k in ("day", "general", "hour"))
    if len(hour) == 2 and hour in PILLARS:
        hour = hour[1]
    actual = chart(day, general, hour)
    alternatives = [chart(day, general, counter_hour) for counter_hour in BRANCHES]
    endpoint_models = {}
    for endpoint, weights in (("intent", INTENT_WEIGHTS), ("future", FUTURE_WEIGHTS)):
        observed = support(actual, weights, True)
        shadows = [support(candidate, weights, True) for candidate in alternatives]
        residual = {c: observed[c] - sum(alt[c] for alt in shadows) / len(shadows)
                    for c in CATEGORIES}
        zero = dict.fromkeys(CATEGORIES, 0.0)
        base = dict(zip(CATEGORIES, ((count + 4) / (sum(OLD_COUNTS) + 36) for count in OLD_COUNTS)))
        statistics = {
            "uniform": (zero, None),
            "catalogue": (zero, base),
            "clock": (support(actual, {"clock": 1.0}, False), None),
            "pooled": (support(actual, weights, False), None),
            "contrast": (residual, None),
        }
        endpoint_models[endpoint] = {}
        for model, (scores, p_override) in statistics.items():
            p = p_override or softmax(scores)
            ranking = sorted(CATEGORIES, key=lambda category: -p[category])
            limit = 2 if endpoint == "intent" else 1
            if endpoint == "future" and model in ("clock", "pooled", "contrast"):
                ranking = [c for c in ranking if scores[c] > 1e-12 and any(
                    place["role"] in FUTURE_WEIGHTS and c in place["cue"] for place in actual)]
            claims = ranking[:limit]
            timed = None
            if endpoint == "future" and claims:
                for role in ("final", "initial"):
                    anchor = next((place for place in actual
                                   if place["role"] == role and claims[0] in place["cue"]), None)
                    if anchor and model in ("pooled", "contrast"):
                        timed = dated(day, anchor["branch"])
                        break
            endpoint_models[endpoint][model] = {"p": p, "claims": claims, "date": timed}
    return {"id": row["id"], "day": day, "general": general, "hour": hour,
            "rules": actual, "models": endpoint_models}


def forecast(paths):
    input_path, output = paths
    source = read(input_path)
    rows = [forecast_row(row) for row in source["cases"]]
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Repeated ID")
    write(output, {"input_sha256": sha(input_path), "program_sha256": sha(Path(__file__)),
                   "spec_sha256": sha(HERE / "69-主动预测规格.json"),
                   "dependency_sha256": {name: sha(TOOLS / name) for name in (
                       "liuren_nine_20261203.py", "liuren_foundations_20261203.py")}, "cases": rows})


def evaluate(endpoint, items):
    known = [(prediction, answer) for prediction, answer in items if answer.get(endpoint) in CATEGORIES]
    result = {"n": len(known), "labels": dict(Counter(a[endpoint] for _, a in known)), "models": {}}
    model_target = "intent" if endpoint == "intent" else "future"
    for model in MODELS:
        scored = [(p["models"][model_target][model], a[endpoint]) for p, a in known]
        result["models"][model] = {
            "top1": sum(row["claims"][:1] == [label] for row, label in scored),
            "claimed_hit": sum(label in row["claims"] for row, label in scored),
            "claim_rows": sum(bool(row["claims"]) for row, _ in scored),
            "claim_count": sum(len(row["claims"]) for row, _ in scored),
            "mean_log_loss": sum(-math.log(row["p"][label]) for row, label in scored) / len(scored)
            if scored else None,
        }
    return result


def time_score(items):
    valid = [(p, a) for p, a in items if a.get("observed_event") in CATEGORIES
             and type(a.get("observed_days")) is int and 0 <= a["observed_days"] < 12]
    outcomes = {}
    for model in ("pooled", "contrast"):
        model_outcomes = {}
        for k in ("fill_or_value", "leave", "clash_in_xun"):
            rows = []
            for p, a in valid:
                chosen = p["models"]["future"][model]
                date = (chosen["date"] or {}).get(k)
                rows.append({"id": p["id"], "date": date, "observed_days": a["observed_days"],
                             "same_category": chosen["claims"] == [a["observed_event"]]})
            model_outcomes[k] = {"claims": sum(r["date"] is not None for r in rows),
                                  "date_hits": sum(r["date"] == r["observed_days"] for r in rows),
                                  "joint_hits": sum(r["date"] == r["observed_days"] and r["same_category"]
                                                    for r in rows), "rows": rows}
        outcomes[model] = model_outcomes
    return {"n": len(valid), "baseline_day_0_hits": sum(a["observed_days"] == 0 for _, a in valid),
            "complete_typed_directed_predictive_claims": 0, "models": outcomes}


def score(paths):
    prediction_path, answer_path, output = paths
    prediction = read(prediction_path)
    answers = read(answer_path)
    lookup = {a["id"]: a for a in answers["cases"]}
    if len(lookup) != len(answers["cases"]) or set(lookup) != {p["id"] for p in prediction["cases"]}:
        raise ValueError("Prediction and answer IDs differ")
    items = [(p, lookup[p["id"]]) for p in prediction["cases"]]
    no_topic = [(p, a) for p, a in items if a.get("intent_blind_in_source") is True]
    different = [(p, a) for p, a in items if a.get("intent") in CATEGORIES and
                 a.get("future") in CATEGORIES and a["intent"] != a["future"]]
    report = {k: evaluate(k, items) for k in ("intent", "future", "observed_event")}
    report.update({"blind_intent_in_source": evaluate("intent", no_topic),
                   "future_different_from_question": evaluate("future", different),
                   "timing_observed": time_score(items)})
    write(output, {"input_sha256": prediction["input_sha256"], "prediction_sha256": sha(prediction_path),
                   "answer_sha256": sha(answer_path), "n": len(items), "scores": report})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["forecast", "score"])
    parser.add_argument("paths", type=Path, nargs="+")
    command = parser.parse_args()
    (forecast if command.action == "forecast" else score)(command.paths)
