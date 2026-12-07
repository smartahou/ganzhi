"""Reconstruct selected Zengshan commercial judgments from chart and question."""

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import sixyao as yao

BR = yao.BRANCHES
ELEM = yao.ELEMENT_OF_BRANCH
EL = {b: yao.WUXING.index(e) for b, e in ELEM.items()}
OP = {a: BR[(i + 6) % 12] for i, a in enumerate(BR)}
UNION = dict(zip(BR, "丑子亥戌酉申未午巳辰卯寅"))
DAY = tuple(yao.STEMS[i % 10] + BR[i % 12] for i in range(60))
SEASON = dict(zip("亥子丑寅卯辰巳午未申酉戌", "水水土木木土火火土金金土"))
TRINES = (frozenset("申子辰"), frozenset("巳酉丑"), frozenset("寅午戌"), frozenset("亥卯未"))
PROGRESS = set(zip("寅巳申亥丑辰未戌", "卯午酉子辰未戌丑"))
QUESTIONS = {"囤买", "货何时得价", "卖货", "何时脱货", "指地购货",
             "未指定货物", "借款", "贩运牲畜"}


def relation(source, target):
    return (EL[target] - EL[source]) % 5


def rooted_from(source, target):
    # The same earth element can still be an exact branch clash.
    return OP[source] != target and relation(source, target) in (0, 1)


def plate(base, changed):
    pre = yao.resolve(base)
    post = yao.resolve(changed) if changed else pre
    moves = [i for i, (a, b) in enumerate(zip(pre["bits"], post["bits"]), 1) if a != b]
    panel = yao.line_rows(base, changed, moves)
    roles = {line["relative"] for line in panel["rows"]}
    cabinet = {line["pos"]: line for line in yao.line_rows(panel["palace"])["rows"]
               if line["relative"] not in roles}
    return panel, cabinet


def time_flags(branch, month, day):
    day_branch = day[1]
    month_delta = (EL[branch] - yao.WUXING.index(SEASON[month])) % 5
    return {
        "月旺相": month_delta in (0, 1),
        "月破": OP[month] == branch,
        "日冲": OP[day_branch] == branch,
        "旬空": branch in yao.xun_kong(day),
        "月扶生": rooted_from(month, branch),
        "日扶生": rooted_from(day_branch, branch),
        "月合": UNION[month] == branch,
        "日合": UNION[day_branch] == branch,
        "月克": relation(month, branch) == 2,
        "日克": relation(day_branch, branch) == 2,
    }


def prepare(row):
    panel, hidden = plate(row["base"], row.get("changed"))
    lines = panel["rows"]
    for line in lines:
        branch = line["branch"]
        flags = time_flags(branch, row["month"], row["day"])
        line["state"] = flags
        flags["暗动"] = not line["moving"] and flags["日冲"] and flags["月旺相"] and not flags["月破"]
        flags["日破"] = not line["moving"] and flags["日冲"] and not flags["暗动"]
        if line["changed"]:
            changed = line["changed"]["branch"]
            flags["回头克"] = relation(changed, branch) == 2
            flags["回头生"] = relation(changed, branch) == 1
            flags["化进"] = (branch, changed) in PROGRESS
            flags["化退"] = (changed, branch) in PROGRESS
            line["changed"]["state"] = time_flags(changed, row["month"], row["day"])
    return panel, hidden


def action_graph(panel, broad=False):
    """L -> L for moving base lines, V -> its own L for ordinary change effects."""
    edges = []
    moving = [l for l in panel["rows"] if l["moving"] or l["state"]["暗动"]]
    for source in moving:
        if source["state"]["月破"] or source["state"].get("回头克"):
            continue
        for target in panel["rows"]:
            if target["pos"] == source["pos"]:
                continue
            rel = relation(source["branch"], target["branch"])
            if rel in (1, 2):
                edges.append({"from": f'L{source["pos"]}', "to": target["pos"],
                              "branch": source["branch"], "action": "生" if rel == 1 else "克"})
    for source in panel["rows"]:
        if not source["changed"]:
            continue
        branch = source["changed"]["branch"]
        targets = panel["rows"] if broad else [source]
        for target in targets:
            rel = relation(branch, target["branch"])
            if rel in (1, 2):
                edges.append({"from": f'V{source["pos"]}', "to": target["pos"],
                              "branch": branch, "action": "生" if rel == 1 else "克"})
    return edges


def local_view(line, edges):
    state = line["state"]
    incoming = [e for e in edges if e["to"] == line["pos"]]
    root = [w for w in ("月扶生", "日扶生") if state[w]]
    if state.get("回头生"):
        root.append("回头生")
    root.extend(e["from"] + "生" for e in incoming if e["action"] == "生"
                and e["from"] != f'V{line["pos"]}')
    return {"pos": line["pos"], "branch": line["branch"], "relative": line["relative"],
            "state": state, "root": root,
            "blockers": [e for e in incoming if e["action"] == "克"]}


def select(lines, views, role, preferred):
    candidates = [line for line in lines if line["relative"] == role]
    anchored = [line for line in candidates if preferred and line[preferred]]
    if anchored:
        return anchored
    # A support set which strictly contains another dominates it. This
    # tie policy is an explicit implementation choice; unresolved ties remain.
    evidence = {line["pos"]: set(views[line["pos"]]["root"])
                | {w for w in ("月旺相", "月合", "日合") if line["state"][w]}
                for line in candidates}
    return [line for line in candidates if not any(
        evidence[line["pos"]] < evidence[other["pos"]] for other in candidates)]


def subject_forecast(constraints, subject, month, day, question):
    result = {"use": constraints, "verdict": None, "clock": [], "time_constraints": []}
    status = constraints["state"]
    blockers = constraints["blockers"]
    usable = constraints["root"] and not (status["月破"] or status["旬空"] or status["日破"])
    if question == "借款" and usable and blockers and not status.get("回头克"):
        source_branches = {e["branch"] for e in blockers}
        if len(source_branches) == 1 and all(e["from"].startswith("L") for e in blockers):
            branch = UNION[next(iter(source_branches))]
            offset = (BR.index(branch) - BR.index(day[1])) % 12
            result.update(verdict="待合住克财爻可借",
                          clock=[{"unit": "day", "offset": offset, "branch": branch}])
        return result
    if status.get("回头克") and not usable:
        result["verdict"] = "标的受克，缺复原条件"
        if subject["shi"]:
            result["scope"] = ["标的", "本人风险"]
            result["time_constraints"] = [{"kind": "再遇本人月破", "branch": OP[subject["branch"]]}]
        return result
    if question == "囤买":
        if not constraints["root"]:
            result["verdict"] = "衰无根，不宜囤"
        elif status.get("化进"):
            result["verdict"] = "财化进，价涨不宜囤"
        elif usable and not blockers and not status["月旺相"]:
            result["verdict"] = "衰而有根，可作候选"
            result["time_constraints"] = [{"kind": "待生旺", "element": ELEM[subject["branch"]]}]
        return result
    if question in ("卖货", "何时脱货", "货何时得价") and usable and not status.get("回头克"):
        if not blockers:
            result["verdict"] = "具当前得价条件"
            result["clock"] = [{"unit": "month", "offset": 0, "branch": month}]
        elif all(e["from"].startswith("L") for e in blockers):
            individual = {OP[e["branch"]] for e in blockers}
            result["time_constraints"] = [{"kind": "冲去克财爻", "branch": b} for b in sorted(individual)]
            if len(individual) == 1:
                branch = next(iter(individual))
                result.update(verdict="待克财爻遇冲",
                              clock=[{"unit": "month", "offset": (BR.index(branch) - BR.index(month)) % 12,
                                      "branch": branch}])
    return result


def judge(row, broad=False):
    allowed = {"id", "month", "day", "base", "changed", "question", "premise"}
    if set(row) - allowed or row["question"] not in QUESTIONS:
        raise ValueError("Unsupported input")
    panel, hidden = prepare(row)
    lines = panel["rows"]
    edges = action_graph(panel, broad)
    views = {l["pos"]: local_view(l, edges) for l in lines}
    question = row["question"]
    role = "子孙" if question == "贩运牲畜" else "妻财"
    preferred = "ying" if question == "指地购货" else "shi"
    if question == "贩运牲畜":
        targets = [line for line in lines if line["relative"] == role]
    else:
        targets = select(lines, views, role, preferred)
    result = {**row, "chart": panel, "edges": edges,
              "candidate_uses": [t["pos"] for t in targets],
              "hidden_uses": [l for l in hidden.values() if l["relative"] == role],
              "verdict": None, "clock": [], "branches": []}
    for use in targets:
        result["branches"].append(subject_forecast(views[use["pos"]], use, row["month"], row["day"], question))
    if len(targets) == 1:
        result["verdict"] = result["branches"][0]["verdict"]
        result["clock"] = result["branches"][0]["clock"]
    elif question == "贩运牲畜":
        bad_stock = [t["pos"] for t in targets if t["state"]["月破"] or
                     t["changed"] and t["changed"]["relative"] == "官鬼"]
        if targets and len(bad_stock) == len(targets):
            result["verdict"] = "牲畜损耗"
        shi = next(l for l in lines if l["shi"])
        prices = [e for e in edges if e["to"] == shi["pos"] and e["action"] == "生"
                  and e["from"] in {f'L{l["pos"]}' for l in lines if l["relative"] == "妻财"}]
        if prices:
            result["distinct_outcome"] = {"endpoint": "财本", "datum": "财暗动/明动生世，有缓冲证据",
                                          "support": prices}
    if question == "未指定货物":
        result["verdict"] = None
        result["reason"] = "品类无定则；无特定标的"
    if question == "指地购货" and len(targets) == 1:
        use = targets[0]
        shi = next(l for l in lines if l["shi"])
        result["premise_partition"] = {"应位": use["pos"], "时令价位候选": "偏低" if
                                       not use["state"]["月旺相"] else "无",
                                       "自身受助": shi["state"]["日扶生"]}
    if question == "何时脱货" and result["verdict"] == "具当前得价条件":
        shi = next(l for l in lines if l["shi"])
        if shi["state"]["暗动"]:
            result["action_gate"] = "世暗动，需实际移货或动身；时令并非成交本身"
    return result


def structural_audit():
    """Tabulate reachable trine witnesses and locality of moving-line changes."""
    counts = Counter()
    distinct_local = Counter()
    examples = {}
    for pre, post in itertools.product(yao.HEXES.values(), repeat=2):
        chart, _ = plate(pre["full"], post["full"])
        rows = chart["rows"]
        motions = [line for line in rows if line["moving"]]
        counts["all_charts"] += 1
        for group in itertools.combinations(rows, 3):
            if frozenset(l["branch"] for l in group) in TRINES and sum(l["moving"] for l in group) >= 2:
                counts["base_trine_witnesses"] += 1
                assert len({(l["pos"] - 1) // 3 for l in group}) == 2
        for left, right in ((0, 2), (3, 5)):
            endpoints = [rows[left], rows[right]]
            if not all(l["moving"] for l in endpoints):
                continue
            counts["double_endpoint_motions"] += 1
            variants = [l["changed"]["branch"] for l in endpoints]
            a, b = (l["branch"] for l in endpoints)
            assert (BR.index(b) - BR.index(a)) % 12 in (4, 8)
            missing = BR[(2 * BR.index(b) - BR.index(a)) % 12]
            for candidate in variants:
                assert (frozenset((a, b, candidate)) in TRINES) == (candidate == missing)
            if missing in variants:
                counts["reachable_local_trines"] += 1
                signature = ("内" if left == 0 else "外", missing,
                             "".join(map(str, (l["pos"] - left for l in rows[left:right + 1] if l["moving"]))))
                distinct_local[signature] += 1
                examples.setdefault("/".join(signature), [pre["full"], post["full"],
                                                          [l["pos"] for l in motions], a, b, missing])
        for line in motions:
            i = line["pos"]
            isolated = yao.HEXES[yao.flip_bits(pre["bits"], [i])]
            lone_product = isolated["nayin"][i - 1]
            actual = line["changed"]["branch"]
            counts["moving_tokens"] += 1
            if lone_product == actual:
                continue
            counts["moving_tokens_product_depends_on_other_motion"] += 1
            old_rel = relation(lone_product, line["branch"])
            new_rel = relation(actual, line["branch"])
            if (old_rel == 2) != (new_rel == 2):
                counts["return_control_flips"] += 1
                examples.setdefault(f"回头克 {old_rel == 2}→{new_rel == 2}", [
                    pre["full"], isolated["full"], post["full"], i,
                    line["branch"], lone_product, actual, [l["pos"] for l in motions],
                ])
    return {"counts": dict(counts), "local_trines": {"/".join(k): v for k, v in distinct_local.items()},
            "witnesses": examples}


def village_dispute():
    """Original scope switch 离之坤, with calendar blockers shown separately."""
    row = {"base": "离为火", "changed": "坤为地", "month": "卯", "day": "丁巳"}
    panel, _ = prepare(row)
    groups = []
    for first, last in ((0, 2), (3, 5)):
        participants = [panel["rows"][i] for i in (first, last)]
        assert all(line["moving"] for line in participants)
        originals = [l["branch"] for l in participants]
        variants = [l["changed"] for l in participants]
        membership = next(v for v in variants if frozenset(originals + [v["branch"]]) in TRINES)
        groups.append({"originals": originals, "changed_participant": membership,
                       "possible": True, "has_empty_participant_at_start": membership["state"]["旬空"]})
    return {"chart": panel, "scope_structural": "内外合局",
            "scope_if_both_groups_must_already_be_usable": None,
            "groups": groups, "original_report": "外金克内木；衰金不克旺木；六冲变六冲，劝解散，未成讼。"}


def main():
    dataset = json.loads((HERE / "70-六爻商贸断例.json").read_text(encoding="utf-8"))
    comparisons = []
    for row in dataset["cases"]:
        standard = judge(row)
        unrestricted = judge(row, broad=True)
        comparisons.append({"input_only_result": standard,
                            "unrestricted_change_edges_added": [e for e in unrestricted["edges"]
                                                                if e not in standard["edges"]],
                            "unrestricted_change_verdict": unrestricted["verdict"],
                            "unrestricted_change_clock": unrestricted["clock"],
                            "revealed_source": dataset["reported"][row["id"]]})
    result = {"commercial_source_replay": comparisons, "exclusions": dataset["excluded"],
              "structural_audit": structural_audit(), "two_village_source_witness": village_dispute()}
    (HERE / "70-六爻商贸结果.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
