"""Print predictions or score them against exposed narrative endpoints (Python 3.7+)."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import sixyao as yao

BRANCHES = yao.BRANCHES
HE = dict(zip(BRANCHES, "丑子亥戌酉申未午巳辰卯寅"))
ADVANCE = set(("寅卯", "巳午", "申酉", "亥子", "丑辰", "辰未", "未戌", "戌丑"))
RETREAT = {pair[::-1] for pair in ADVANCE}
FIELD_ORDER = ("nearest", "uniform", "direct", "text", "bounded")


def opposite(branch):
    return BRANCHES[(BRANCHES.index(branch) + 6) % 12]


def relation(a, b):
    return (yao.WUXING.index(b) - yao.WUXING.index(a)) % 5


def phase(branch):
    return yao.ELEMENT_OF_BRANCH[branch]


def extract_chart(row):
    if not row["base"]:
        return None
    before = yao.resolve(row["base"])
    after = yao.resolve(row["changed"]) if row["changed"] else before
    moving = [i for i, pair in enumerate(zip(before["bits"], after["bits"]), 1) if pair[0] != pair[1]]
    panel = yao.line_rows(row["base"], row["changed"], moving)
    for line in panel["rows"]:
        line["relative_active_at_input"] = (
            line["moving"] or (
                line["branch"] == opposite(row["day"][1])
                and yao.wangshuai(row["month"])[line["element"]] in ("旺", "相")
            )
        )
    hidden = yao.line_rows(panel["palace"])["rows"]
    panel["hidden_candidates"] = [
        {"pos": line["pos"], "branch": line["branch"], "relative": line["relative"]}
        for line in hidden if line["relative"] not in {x["relative"] for x in panel["rows"]}
    ]
    return panel


def rule_times(row, panel):
    """Rule-text features and scoped return mechanisms; no observed labels read."""
    if not panel:
        return {"status": "abstain_no_chart", "trace": [], "candidates": [], "hour": None}
    if row["event"] not in ("return", "letter"):
        return {"status": "abstain_endpoint", "trace": [], "candidates": [], "hour": None}
    lines = panel["rows"]
    shi = next(line for line in lines if line["shi"])
    day = row["day"][1]
    month = row["month"]
    empty = yao.xun_kong(row["day"])
    strength = yao.wangshuai(month)
    role = row["subject"]
    visible = [line for line in lines if line["relative"] == role]
    changed = [line for line in lines if line["changed"] and line["changed"]["relative"] == role]
    moving_targets = [line for line in visible if line["relative_active_at_input"]]
    selected = moving_targets or visible
    anchor = {"day": day, "month": month, "year": row.get("year_branch")}.get(row["grain"])

    def item(kind, branch, object_key):
        return {"rule": kind, "branch": branch, "object": object_key}

    def verdict(status, primary, corroboration=(), hour=None):
        return {"status": status, "trace": [*primary, *corroboration],
                "candidates": sorted({w["branch"] for w in primary}), "hour": hour}

    if row["event"] == "letter":
        attacks = [t for t in moving_targets if t["changed"] and relation(t["changed"]["element"], t["element"]) == 2]
        if attacks and len(attacks) == len(moving_targets):
            negative = [item("文书爻回头克", t["branch"], "文书爻{}".format(t["pos"])) for t in attacks]
            return {"status": "not_obtained", "trace": negative, "candidates": [], "hour": None}
        return verdict("unresolved_letter", [])

    # Only for the event of the already dispatched attendant returning; the
    # letter is separately judged. This clause is inferred from a worked example.
    if (row.get("purpose") == "courier" and shi["relative"] == "子孙"
            and shi["changed"] and shi["changed"]["relative"] == "官鬼"):
        when = opposite(shi["changed"]["branch"])
        return verdict("occurred", [item("人至去忧", day, "世动化鬼")], hour=when)

    if row["grain"] == "day" and shi["branch"] in empty:
        return verdict("occurred", [item("世空速至待冲", opposite(shi["branch"]), "世")])

    if not selected:
        if changed:
            evidence = [item("变爻出用", t["changed"]["branch"], "变{}".format(t["pos"])) for t in changed]
            return verdict("occurred", evidence)
        hidden = [t for t in panel["hidden_candidates"] if t["relative"] == role]
        attacked = [t for t in hidden if (relation(phase(month), phase(t["branch"])) == 2
                                          and relation(phase(day), phase(t["branch"])) == 2)]
        if attacked:
            return {"status": "not_near", "trace": [item("伏用受日月克", t["branch"], "伏") for t in attacked],
                    "candidates": [], "hour": None}
        return verdict("abstain_hidden", [])

    fired = []
    corroboration = []
    statuses = set()
    for t in selected:
        name = "用{}".format(t["pos"])
        branch = t["branch"]
        change = t["changed"]
        phase_ = t["element"]
        if change and relation(change["element"], phase_) == 2:
            statuses.add("blocked")
            corroboration.append(item("用化回头克", branch, name))
            continue
        advancing = change and (branch + change["branch"]) in ADVANCE
        retreating = change and (branch + change["branch"]) in RETREAT
        if advancing:
            statuses.add("not_near")
            if row["grain"] == "year":
                # Worked example permits a distant return despite near blockage.
                fired.append(item("远期动而逢合", HE[branch], name))
                for c in changed:
                    if c["changed"]["branch"] == HE[c["branch"]]:
                        corroboration.append(item("冲解另一动变合", opposite(c["branch"]),
                                                  "变合{}".format(c["pos"])))
            continue
        if branch == opposite(month):
            if t["moving"] or strength[phase_] in ("旺", "相"):
                fired.extend((item("月破填实", branch, name), item("月破逢合", HE[branch], name)))
            else:
                statuses.add("not_near")
            continue
        if branch in empty:
            if t["moving"] or strength[phase_] in ("旺", "相"):
                fired.extend((item("旺动空填实", branch, name), item("旺动空逢冲", opposite(branch), name)))
                for c in lines:
                    if (c["moving"] and c["relative"] == "子孙"
                            and relation(c["element"], shi["element"]) in (0, 1)):
                        corroboration.append(item("动喜神合起", HE[c["branch"]], "子孙{}".format(c["pos"])))
            else:
                statuses.add("not_near")
            continue
        opposing = [
            c for c in lines if c["moving"] and c["changed"]
            and (c["branch"] + c["changed"]["branch"]) in ADVANCE
            and relation(c["element"], phase_) == 2
        ]
        day_support = relation(phase(day), phase_) in (0, 1)
        month_support = relation(phase(month), phase_) in (0, 1)
        if opposing:
            if day_support and month_support and relation(phase_, shi["element"]) == 1:
                for c in opposing:
                    fired.append(item("用得双扶而制动忌", HE[c["branch"]], "忌{}".format(c["pos"])))
            else:
                statuses.add("blocked")
            continue
        if branch == anchor and relation(phase_, shi["element"]) == 2:
            fired.append(item("用值且克世", branch, name))
        elif retreating:
            fired.append(item("化退待原支或变支", branch, name))
            fired.append(item("化退待原支或变支", change["branch"], "变{}".format(t["pos"])))
        elif row["grain"] == "day" and change and relation(phase_, shi["element"]) == 2:
            fired.append(item("动用克世，先取本支", branch, name))
        elif t["moving"]:
            fired.append(item("动用候合", HE[branch], name))
        else:
            fired.append(item("静用候冲", opposite(branch), name))

    status = "possible" if fired else "unresolved"
    if "not_near" in statuses and (not fired or row["grain"] == "year"):
        status = "not_near"
    elif "blocked" in statuses and not fired:
        status = "not_near"
    elif "blocked" in statuses or "not_near" in statuses:
        status = "conflict"
    result = verdict(status, fired, corroboration)
    if any(t["rule"] == "用值且克世" for t in fired) and status == "possible":
        result["candidates"] = sorted({t["branch"] for t in fired if t["rule"] == "用值且克世"})
        result["status"] = "occurred"
    return result


def forecasts(rows):
    result = []
    for row in rows:
        panel = extract_chart(row)
        traced = rule_times(row, panel)
        anchor = {"day": row["day"][1], "month": row["month"],
                  "year": row.get("year_branch"), "hour": "子"}.get(row["grain"])
        list_ = panel["rows"] if panel else []
        candidates = [r for r in list_ if r["relative"] == row["subject"]]
        direct = sorted(candidates, key=lambda r: (not r["moving"], r["pos"]))[:1]
        bounded = []
        if traced["status"] not in ("conflict", "unresolved", "not_obtained", "abstain_no_chart", "abstain_endpoint"):
            support = {
                b: {w["object"] for w in traced["trace"] if w["branch"] == b}
                for b in traced["candidates"]
            }
            joint = [branch for branch, objects in support.items() if len(objects) >= 2]
            bounded = joint or traced["candidates"]
        prediction = {"id": row["id"], "group": row["group"], "event": row["event"], "grain": row["grain"],
                      "source_context": row.get("source"), "plate": panel, **traced}
        prediction["models"] = {"uniform": list(BRANCHES), "nearest": [anchor] if anchor else [],
                                "direct": [r["branch"] for r in direct],
                                "text": traced["candidates"], "bounded": bounded}
        result.append(prediction)
    return result


def score(forecast_bytes, narrative):
    labels = {case["id"]: case for case in narrative["narrative"]}
    records = []
    for prediction in json.loads(forecast_bytes):
        label = labels[prediction["id"]]
        row = {"id": label["id"], "group": prediction["group"],
               "source_context": prediction["source_context"], "status": prediction["status"],
               "time_scores": {}, "reported_hour": label["observed"].get("hour"),
               "forecast_hour": prediction["hour"],
               "author_event": label["author"].get("event"), "observed_event": label["observed"].get("event")}
        for target in ("author", "observed"):
            claim = label[target]
            if (not prediction["grain"] or claim.get("grain") != prediction["grain"]
                    or claim.get("branch") not in BRANCHES):
                continue
            comparison = {}
            for model in FIELD_ORDER:
                window = prediction["models"][model]
                case_values = [(0.2 / 12 + 0.8 / len(window) * (x in window)) if window else 1 / 12
                               for x in BRANCHES]
                expected = claim["branch"]
                p = case_values[BRANCHES.index(expected)]
                comparison[model] = {"hit": expected in window, "width": len(window),
                                     "loss": -math.log(p),
                                     "brier": sum((p0 - (x == expected)) ** 2 for p0, x in zip(case_values, BRANCHES))}
            row["time_scores"][target] = comparison
        records.append(row)

    def summarize(rows, target):
        metrics = {}
        for model in FIELD_ORDER:
            chosen = [row["time_scores"][target][model] for row in rows if target in row["time_scores"]]
            if chosen:
                n = len(chosen)
                metrics[model] = {"n": n, "covered": sum(bool(x["width"]) for x in chosen),
                                  "hist_scope_hit": sum(x["hit"] for x in chosen),
                                  "mean_width": sum(x["width"] for x in chosen) / n,
                                  "loss": sum(x["loss"] for x in chosen) / n,
                                  "brier": sum(x["brier"] for x in chosen) / n}
        return metrics

    return {"prediction_sha256": hashlib.sha256(forecast_bytes).hexdigest(), "rows": records,
            "score_by_source": {t: summarize(records, t) for t in ("author", "observed")},
            "score_within_chapter": {t: summarize([r for r in records if not r["source_context"]], t)
                                     for t in ("author", "observed")}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("forecast", "score"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--labels", type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if args.stage == "forecast":
        if args.labels:
            parser.error("forecast accepts only pre-event fields")
        data = forecasts(json.loads(raw))
    else:
        if not args.labels:
            parser.error("score requires a separate published result file")
        data = score(raw, json.loads(args.labels.read_bytes()))
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
