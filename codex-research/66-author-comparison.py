"""Exploratory author-label competition on the already published semantic60 corpus."""

import argparse
import hashlib
import json
import math
import re
import runpy
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
AUTHOR_CORPUS = HERE.parent / "research" / "liuren_semantic60_20261206.json"
RULES = runpy.run_path(str(HERE / "66-compare.py"))
STEMS, BRANCHES, GZ = (RULES[key] for key in ("STEMS", "BRANCHES", "GZ"))
ENCODE = RULES["encode_liuren"]
RANK = RULES["rank_liuren"]
REFERENCE = RULES["liuren_reference"]
LABELS = ("mixed", "pos", "neg")
MODELS = {
    "global": (False, None),
    "matter": (True, None),
    "traditional_on_global": (False, "traditional"),
    "traditional_on_matter": (True, "traditional"),
    "parity_first_on_matter": (True, "parity_first"),
    "direction_only_on_matter": (True, "direction_only"),
    "next_shift_placebo_on_matter": (True, "next_shift"),
}
DAYS = re.compile("([" + STEMS + "][" + BRANCHES + "])日")
HOURS = re.compile("([" + BRANCHES + "])[時时]")
GENERALS = re.compile("([" + BRANCHES + "])[將将]")


def public_rows():
    return json.loads(AUTHOR_CORPUS.read_text(encoding="utf-8"))["items"]


def extract(allowed):
    parsed = [set(pattern.findall(allowed["header"])) for pattern in (DAYS, HOURS, GENERALS)]
    if any(len(values) != 1 for values in parsed):
        return None
    pillar, hour, general = (next(iter(values)) for values in parsed)
    if pillar not in GZ:
        return None
    d = GZ.index(pillar)
    shift = (BRANCHES.index(general) - BRANCHES.index(hour)) % 12
    plate = ENCODE(d, shift)
    next_shift = (shift + 1) % 12
    return {"cid": allowed["cid"], "matter": allowed["matter_group"], "day": pillar,
            "hour": hour, "general": general, "shift": shift,
            "traditional": REFERENCE(plate, shift)[0],
            "parity_first": RANK(plate, shift, (0, 2, 1, 3))[0],
            "direction_only": RANK(plate, shift, (0, 0, 1, 1))[0],
            "next_shift": REFERENCE(ENCODE(d, next_shift), next_shift)[0]}


def features(rows, source):
    result = {"source": source, "admitted": [], "rejected": []}
    for line in rows:
        allowed = {field: line[field] for field in ("cid", "header", "matter_group")}
        row = extract(allowed)
        if row is None:
            result["rejected"].append(allowed["cid"])
        else:
            result["admitted"].append(row)
    return result


def smoothed(labels, prior):
    counts = Counter(labels)
    denominator = len(labels) + 3
    return [(counts[label] + 3 * p) / denominator for label, p in zip(LABELS, prior)]


def predict(model, row, train):
    use_matter, field = MODELS[model]
    base = smoothed([y for _, y in train], [1 / 3] * 3)
    group = train
    if use_matter:
        group = [(x, y) for x, y in train if x["matter"] == row["matter"]]
        base = smoothed([y for _, y in group], base)
    if field:
        base = smoothed([y for x, y in group if x[field] == row[field]], base)
    return base


def scoring(feature_bytes, labels_by_id):
    feature_file = json.loads(feature_bytes)
    sample = [(x, labels_by_id[x["cid"]]) for x in feature_file["admitted"]
              if labels_by_id[x["cid"]] in LABELS]
    groups = defaultdict(list)
    for row, y in sample:
        groups[row["day"], row["shift"]].append((row, y))
    per_item = []
    for key, testing in groups.items():
        train = [pair for cluster, pairs in groups.items() if cluster != key for pair in pairs]
        for row, y in testing:
            runs = {}
            for model in MODELS:
                prob = predict(model, row, train)
                label = LABELS[max(range(len(LABELS)), key=prob.__getitem__)]
                runs[model] = {"label": label, "probabilities": dict(zip(LABELS, prob)),
                               "logloss": -math.log(prob[LABELS.index(y)]),
                               "brier": sum((p - (name == y)) ** 2 for name, p in zip(LABELS, prob))}
            per_item.append({"cid": row["cid"], "block": key, "label": y, "models": runs})
    n = len(sample)
    metrics = {}
    for model in MODELS:
        runs = [(item["models"][model], item["label"]) for item in per_item]
        grades = [r["label"] == y for r, y in runs]
        baseline_grades = [item["models"]["matter"]["label"] == item["label"] for item in per_item]
        metrics[model] = {
            "correct": sum(grades),
            "logloss": sum(r["logloss"] for r, _ in runs) / n,
            "brier": sum(r["brier"] for r, _ in runs) / n,
            "gains_vs_matter": sum(grade and not base for grade, base in zip(grades, baseline_grades)),
            "losses_vs_matter": sum(base and not grade for grade, base in zip(grades, baseline_grades)),
        }
    return {"feature_sha256": hashlib.sha256(feature_bytes).hexdigest(), "scored": n,
            "input_admitted": len(feature_file["admitted"]), "input_rejected": len(feature_file["rejected"]),
            "blocks": len(groups), "labels": dict(Counter(y for _, y in sample)),
            "metrics": metrics, "rows": per_item}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("features", "score"))
    parser.add_argument("file", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--headers", type=Path, help="Optional separate JSON array of input rows.")
    parser.add_argument("--labels", type=Path, help="Optional separate JSON map of case ID to author label.")
    args = parser.parse_args()
    if args.stage == "features":
        if args.labels:
            parser.error("features does not accept --labels")
        if args.headers:
            rows = json.loads(args.headers.read_text(encoding="utf-8"))
            source = args.headers.name
        else:
            rows = public_rows()
            source = AUTHOR_CORPUS.relative_to(HERE.parent).as_posix()
        data, destination = features(rows, source), args.file
    else:
        if not args.output:
            parser.error("score needs --output")
        if args.headers:
            parser.error("score uses frozen features, not --headers")
        if args.labels:
            labels = json.loads(args.labels.read_text(encoding="utf-8"))
        else:
            labels = {row["cid"]: row["author_label"] for row in public_rows()}
        data, destination = scoring(args.file.read_bytes(), labels), args.output
    destination.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
