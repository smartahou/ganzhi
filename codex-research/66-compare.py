"""Finite rule competition. Run with Python 3.7+; standard library only."""

import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path


STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
ELEMENTS = "木火土金水"
JIGONG = "寅辰巳未巳未申戌亥丑"
BRANCH_PHASE = (4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4)
GZ = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
SPECIAL = ("伏吟专门", ())
NO_ATTACK = ("无课内克", ())


def subsets(values):
    for size in range(len(values) + 1):
        yield from combinations(values, size)


def partition_audit(rows, features, output):
    """Find inclusion-minimal sufficient feature subsets on this legal support."""
    good = []
    rejected = {}
    for fields in subsets(features):
        if any(set(prior) <= set(fields) for prior in good):
            continue
        seen = {}
        for i, row in enumerate(rows):
            signature = tuple(row[field] for field in fields)
            prior = seen.setdefault(signature, i)
            if output(rows[prior]) != output(row):
                rejected["+".join(fields) or "empty"] = [prior, i]
                break
        else:
            good.append(fields)
    return {"minimal": good, "collision_indices": rejected}


def encode_liuren(day, shift, first_phase=None):
    stem, branch = day % 10, day % 12
    palace = BRANCHES.index(JIGONG[stem])
    lower_positions = [palace, (palace + shift) % 12, branch, (branch + shift) % 12]
    rows = []
    for i, lower_position in enumerate(lower_positions):
        upper = (lower_position + shift) % 12
        lower_phase = stem // 2 if i == 0 else BRANCH_PHASE[lower_position]
        if i == 0 and first_phase is not None:
            lower_phase = first_phase
        difference = (BRANCH_PHASE[upper] - lower_phase) % 5
        # If lower controls upper this is 贼. The normal ordering is 1 > 0.
        direction = {2: 1, 3: 0}.get(difference)
        lower = STEMS[stem] if i == 0 else BRANCHES[lower_position]
        rows.append((BRANCHES[upper] + lower, upper, direction, int(upper % 2 == stem % 2)))
    return rows


def liuren_result(candidates, shift):
    uppers = tuple(sorted(set(candidates)))
    if shift == 0:
        return SPECIAL
    if not uppers:
        return NO_ATTACK
    return ("初传" if len(uppers) == 1 else "待涉害", uppers)


def certify(completions):
    """Closed set of attainable outputs under the supplied legal completions."""
    outputs = frozenset(completions)
    if not outputs:
        raise ValueError("No legal completion of the input.")
    return outputs, next(iter(outputs)) if len(outputs) == 1 else None


def liuren_reference(lessons, shift):
    lower_attacks = {upper: match for _, upper, order, match in lessons if order == 1}
    upper_attacks = {upper: match for _, upper, order, match in lessons if order == 0}
    pool = lower_attacks or upper_attacks
    return liuren_result([u for u in pool if pool[u]] or pool, shift)


def rank_liuren(lessons, shift, rank):
    scored = [(rank[2 * order + match], upper) for _, upper, order, match in lessons if order is not None]
    best = max((score for score, _ in scored), default=None)
    return liuren_result([upper for score, upper in scored if score == best], shift)


def multiplicity_liuren(lessons, shift):
    counts = Counter(upper for _, upper, order, _ in lessons if order is not None)
    peak = max(counts.values(), default=None)
    return liuren_result([upper for upper, count in counts.items() if count == peak], shift)


def display(result):
    return [result[0], "".join(BRANCHES[u] for u in result[1])]


def liuren_census():
    charts = []
    for d, shift in product(range(60), range(12)):
        rows = encode_liuren(d, shift)
        charts.append((d, shift, rows, liuren_reference(rows, shift)))
    score_rules = {
        "typed_rank": (0, 1, 2, 3),
        "direction_only": (0, 0, 1, 1),
        "parity_first": (0, 2, 1, 3),
        "unfiltered": (0, 0, 0, 0),
    }
    trials = {
        name: [rank_liuren(rows, shift, rank) for _, shift, rows, _ in charts]
        for name, rank in score_rules.items()
    }
    trials["multiplicity"] = [multiplicity_liuren(rows, shift) for _, shift, rows, _ in charts]

    def witness(index, prediction):
        d, shift, rows, reference = charts[index]
        return {"day": GZ[d], "shift": shift, "hour_general_example": "子时" + BRANCHES[shift] + "将",
                "lessons": [[text, order, match] for text, _, order, match in rows],
                "reference": display(reference), "alternative": display(prediction)}

    def compare(predictions, excluded):
        score = Counter()
        for index, (predicted, (_, shift, _, reference)) in enumerate(zip(predictions, charts)):
            if shift in excluded:
                continue
            score["total"] += 1
            score["exact"] += predicted == reference
            score["exact_unique"] += predicted == reference and reference[0] == "初传"
            score["wrong_unique"] += (
                predicted[0] == "初传" and reference[0] == "初传" and predicted != reference
            )
            score["extra_unique"] += predicted[0] == "初传" and reference[0] != "初传"
            score["missed_unique"] += predicted[0] != "初传" and reference[0] == "初传"
            if predicted != reference and "first_disagreement" not in score:
                score["first_disagreement"] = witness(index, predicted)
            if (predicted[0] == reference[0] == "初传" and predicted != reference
                    and "first_wrong_unique" not in score):
                score["first_wrong_unique"] = witness(index, predicted)
        return dict(score)

    def matches(rank, excluded):
        return all(rank_liuren(rows, shift, rank) == result
                   for _, shift, rows, result in charts if shift not in excluded)

    all_orders = list(permutations(range(4)))
    weight_grid = list(product(range(-3, 4), repeat=2))
    adjacent_order_witnesses = []
    for pair in ((0, 1), (1, 2), (2, 3)):
        rank = [0, 1, 2, 3]
        a, b = pair
        rank[a], rank[b] = rank[b], rank[a]
        index, altered = next(
            (i, rank_liuren(lessons, shift, rank))
            for i, (_, shift, lessons, reference) in enumerate(charts)
            if shift not in (0, 6) and rank_liuren(lessons, shift, rank) != reference
        )
        adjacent_order_witnesses.append({"reversed_pair": pair, **witness(index, altered)})

    audit_rows = []
    for day, shift, lessons, result in charts:
        audit_rows.append({
            "day_number": day, "day_parity": day % 2, "shift": shift, "is_伏吟": shift == 0,
            "lower_attack_pool": tuple(sorted({u for _, u, d, _ in lessons if d == 1})),
            "upper_attack_pool": tuple(sorted({u for _, u, d, _ in lessons if d == 0})),
            "result": result,
        })
    partitions = partition_audit(audit_rows, ("day_parity", "is_伏吟", "lower_attack_pool",
                                             "upper_attack_pool"), lambda row: row["result"])
    partitions["collision_inputs"] = {
        name: [[GZ[charts[i][0]], charts[i][1], display(charts[i][3])] for i in indices]
        for name, indices in partitions["collision_indices"].items()
    }
    robust = Counter()
    for index, (_, shift, _, left) in enumerate(charts):
        right = charts[index + (1 if shift != 11 else -11)][3]
        _, certain = certify((left, right))
        robust["same"] += certain is not None
        robust["different"] += certain is None
        robust["one_dispatch_one_unique"] += (left[0] == "初传") != (right[0] == "初传")
    different = robust["different"]
    robust_losses = {"single_endpoint_expected": str(Fraction(different, 2 * len(charts))),
                     "consensus_expected_and_worst": str(Fraction(different, 4 * len(charts))),
                     "single_endpoint_worst": str(Fraction(different, len(charts))),
                     "consensus_coverage": str(Fraction(robust["same"], len(charts)))}
    # On an ambiguous input, the full candidate set is the union of completions.
    case_evidence = []
    for name, day, hour, general, expected in [
        ("重审", "甲子", "寅", "戌", "戌午寅"),
        ("元首", "丁丑", "子", "申", "巳丑酉"),
        ("比用", "戊寅", "子", "巳", "子巳戌"),
    ]:
        shift = (BRANCHES.index(general) - BRANCHES.index(hour)) % 12
        idx = 12 * GZ.index(day) + shift
        result = charts[idx][3]
        assert result[0] == "初传"
        predicted = "".join(BRANCHES[(result[1][0] + k * shift) % 12] for k in range(3))
        case_evidence.append({"name": name, "day": day, "hour": hour, "general": general,
                              "transmissions": predicted, "source": expected, "match": predicted == expected})
    return {
        "opportunities": len(charts),
        "reference_counts": dict(Counter(result[0] for _, _, _, result in charts)),
        "models": {n: compare(p, set()) for n, p in trials.items()},
        "without_fuyin_fanyin": {n: compare(p, {0, 6}) for n, p in trials.items()},
        "strict_orders_matching": [rank for rank in all_orders if matches(rank, set())],
        "ordinary_strict_orders_matching": [rank for rank in all_orders if matches(rank, {0, 6})],
        "linear_weights_matching": [(a, b) for a, b in weight_grid if matches((0, b, a, a + b), set())],
        "role_order": ["上克异", "上克同", "下贼异", "下贼同"],
        "adjacent_order_witnesses": adjacent_order_witnesses,
        "minimum_feature_sets_in_tested_family": partitions,
        "adjacent_shift_stress": {**robust, **robust_losses},
        "guide_examples": case_evidence,
    }


def ise_case():
    day, hour, general = "戊辰", "亥", "午"
    shift = (BRANCHES.index(general) - BRANCHES.index(hour)) % 12
    day_number = GZ.index(day)
    variants = {}
    for name, first, display_stem in [("literal_stem_soil", None, "戊"),
                                      ("palace_proxy_fire", ELEMENTS.index("火"), "丙")]:
        rows = encode_liuren(day_number, shift, first)
        judgment = liuren_reference(rows, shift)
        upper = judgment[1][0]
        variants[name] = {
            "lessons": [[text[0] + display_stem if i == 0 else text, direction, parity]
                        for i, (text, _, direction, parity) in enumerate(rows)],
            "through_biyong": display(judgment),
            "after_hosoi_reading_of_senko_sha": BRANCHES[upper],
            "three_transmissions_after_tie_break": "".join(BRANCHES[(upper + shift * i) % 12]
                                                            for i in range(3)),
            "eligible_for_bangju_under_hosoi_reconstruction": judgment[0] == "待涉害",
        }
    kui = BRANCHES.index("戌")
    earth_palace = (kui - shift) % 12
    primary_triple, primary_bangju = "午丑申", True
    for evidence in variants.values():
        evidence["matches_original_transmissions"] = (
            evidence["three_transmissions_after_tie_break"] == primary_triple
        )
        evidence["matches_original_bangju"] = (
            evidence["eligible_for_bangju_under_hosoi_reconstruction"] == primary_bangju
        )
    return {
        "date_as_read_in_print": "仁平元年五月廿九日戊辰亥时，六月节。提交仁平元年六月廿七日。",
        "offset": shift,
        "source": {"transmissions": primary_triple, "bangju": primary_bangju,
                   "extra_patterns": ["気", "三光"], "after_incident_days": 30},
        "variants": variants,
        "days_from_he_kui": {"he_kui_over": BRANCHES[earth_palace],
                             "span": (9 - kui % 6) * (9 - earth_palace % 6)},
    }


def zeri_census():
    # 卷五. Four 仲-month directional anchors are distinct from day-stem
    # anchors. Their two debated branch realizations never equal the opposite
    # cardinal branch, so both interpretations give the same result here.
    tian_de_by_month = dict(zip("寅卯辰巳午未申酉戌亥子丑", "丁坤壬辛乾甲癸艮丙乙巽庚"))
    hard_dates = {("巳", "癸亥"), ("亥", "丁巳"), ("未", "癸丑"), ("丑", "丁未")}
    models = Counter()
    rows = []
    for month, day in product(range(12), range(60)):
        branch = day % 12
        if branch != (month + 6) % 12:
            continue
        month_name, pillar = BRANCHES[month], GZ[day]
        stem = pillar[0]
        tian = tian_de_by_month[month_name]
        tian_he = STEMS[(STEMS.index(tian) + 5) % 10] if tian in STEMS else ""
        yue = "壬庚丙甲"[month % 4]
        yue_he = STEMS[(STEMS.index(yue) + 5) % 10]
        de = [name for name, symbol in [("天德", tian), ("天德合", tian_he), ("月德", yue),
                                        ("月德合", yue_he)] if symbol == stem]
        disaster = month_name in "子午卯酉"
        aversion = month_name in "卯酉"
        punishment = month_name in "未申"
        hard_triplet = disaster and aversion
        exact_date = (month_name, pillar) in hard_dates
        hard = hard_triplet or exact_date
        shock = disaster or punishment
        core = any(n in ("天德", "月德") for n in de)
        # The mandatory co-presence sentence names 月德 and the 两德合.
        named = any(n in ("月德", "天德合", "月德合") for n in de)

        def decide(rescue):
            if hard:
                return "硬忌"
            if shock:
                return "从本条解除" if rescue else "忌"
            return "须另验宜神"

        scoped = decide(named)
        outcomes = (scoped, decide(core), decide(bool(de)),
                    "不忌" if de else "忌",
                    "硬忌" if hard_triplet else (
                        "从本条解除" if shock and named else "忌" if shock else "须另验宜神"
                    ))
        model_names = ("scoped", "core_only", "all_four", "blanket_de", "no_absolute_date")
        for name, outcome in zip(model_names, outcomes):
            # Outside the explicit hard and shock conditions the blanket
            # override is compared on its own common axis only.
            if name != "blanket_de":
                models[name] += scoped != outcome
        rows.append({"month": month_name, "day": pillar, "de": de, "de_named": named, "de_core": core,
                     "shock": shock, "hard": hard, "disaster": disaster, "aversion": aversion,
                     "punishment": punishment, "absolute_date": exact_date,
                     "hard_triplet": hard_triplet, "month_only": hard_triplet,
                     "results": dict(zip(model_names, outcomes))})
    truth = lambda row: row["results"]["scoped"]
    audit_rows = partition_audit(rows, ("de_named", "shock", "hard", "month"),
                                 truth)
    feature_support = Counter((int(row["disaster"]), int(row["aversion"])) for row in rows)
    return {
        "rows": rows,
        "reference_counts": dict(Counter(truth(row) for row in rows)),
        "disagreements": dict(models),
        "disaster_aversion_grid": {f"{a}{b}": feature_support[a, b] for a, b in product(range(2), repeat=2)},
        "hard_gate_same_as_aversion_on_monthpo": all(row["hard_triplet"] == row["aversion"] for row in rows),
        "hard_gate_disagreements_if_month_only": sum(row["hard"] != row["month_only"] for row in rows),
        "blanket_de_errors_on_explicit_block_or_release": sum(
            (bool(row["de"]) != (truth(row) == "从本条解除"))
            for row in rows if truth(row) != "须另验宜神"
        ),
        "minimal_feature_sets": audit_rows,
    }


def cyclic_states(outputs):
    states = [0] * len(outputs)
    counts = []
    for _ in outputs:
        names = {}
        expanded = [names.setdefault((out, states[(i + 1) % len(states)]), len(names))
                    for i, out in enumerate(outputs)]
        counts.append(len(names))
        if expanded == states:
            return counts[:-1]
        states = expanded
    return counts


def path_gains():
    # g takes a single step and k a double step from the current phase.
    def evaluate(g, k):
        ratios = [k[i] / (g[i] * g[(i + 1) % 5]) for i in range(5)]
        loop = g[0] * g[1] * g[2] * g[3] * g[4]
        order = [g[i] * k[(i + 1) % 5] / (k[i] * g[(i + 2) % 5]) for i in range(5)]
        assert order == [ratios[(i + 1) % 5] / ratios[i] for i in range(5)]
        return [loop, *ratios], order

    def paths(g, k, max_length):
        values = defaultdict(set)
        for origin in range(5):
            for size in range(max_length + 1):
                for route in product((1, 2), repeat=size):
                    effect, phase = Fraction(1), origin
                    for step in route:
                        effect *= (g if step == 1 else k)[phase]
                        phase = (phase + step) % 5
                    values[origin, phase].add(effect)
        return all(len(effects) == 1 for effects in values.values())

    unit = list(map(Fraction, (1, 2, 3, 4, 5)))
    g = [unit[(i + 1) % 5] / unit[i] for i in range(5)]
    k0 = [g[i] * g[(i + 1) % 5] for i in range(5)]
    families = {
        "potential_only": (g, k0),
        "homogeneous_shortcut": (g, [2 * v for v in k0]),
        "inhomogeneous_shortcut": (g, [k0[i] * (i + 1) for i in range(5)]),
    }
    result = {}
    for name, (v, w) in families.items():
        invariants, order = evaluate(v, w)
        new_v = [v[i] * unit[(i + 1) % 5] / unit[i] for i in range(5)]
        new_w = [w[i] * unit[(i + 2) % 5] / unit[i] for i in range(5)]
        assert evaluate(new_v, new_w) == (invariants, order)
        result[name] = {"loop_and_q": list(map(str, invariants)), "order_ratios": list(map(str, order)),
                        "path_independent_through_length_4": paths(v, w, 4),
                        "commutes": all(x == 1 for x in order)}
    grid = (Fraction(1, 2), Fraction(1), Fraction(2))
    grid_count = 0
    expected_exact = 0
    for base_g, base_k in product((grid, grid[::-1], (Fraction(1),) * 3), repeat=2):
        for g_last, k_last in product(grid, repeat=2):
            v, w = (*base_g, Fraction(1), g_last), (*base_k, Fraction(1), k_last)
            inv, _ = evaluate(v, w)
            # Up to length five includes the empty vs five-single-step test.
            exact = all(x == 1 for x in inv)
            assert paths(v, w, 5) == exact
            grid_count += 1
            expected_exact += exact
    return {"families": result, "grid_checked": grid_count, "grid_exact": expected_exact,
            "phase_sign_assignment_compatible_with_s_squared_equals_k": any(
                sign ** 2 == -1 for sign in (-1, 1)
            )}


def algebra_census():
    natal = [i // 2 for i in range(10)]
    transport = [(i + 2) % 5 for i in range(10)]
    pairs = list(product(range(10), repeat=2))
    relation_n = [(natal[b] - natal[a]) % 5 for a, b in pairs]
    relation_u = [(transport[b] - transport[a]) % 5 for a, b in pairs]
    joint = Counter(zip(relation_n, relation_u))
    stem_result = {
        "same_relation_cells": sum(n == u for n, u in zip(relation_n, relation_u)),
        "best_perm_relation_cells": max(sum(p[n] == u for n, u in zip(relation_n, relation_u))
                                        for p in permutations(range(5))),
        "relation_joint_table": [[joint[n, u] for u in range(5)] for n in range(5)],
        "crt_carry_disagreements": sum((natal[(a + b) % 10] - natal[a] - natal[b]) % 5 != 0
                                       for a, b in pairs),
        "natal_successor_refinement": cyclic_states(natal),
        "transport_successor_refinement": cyclic_states(transport),
        "joint_successor_refinement": cyclic_states(list(zip(natal, transport))),
        "static_phase_relabellings_matching_natal": sum(
            all(p[i % 5] == natal[i] for i in range(10)) for p in permutations(range(5))
        ),
        "parity_aware_transform_all_100": all(
            (2 * n + b % 2 - a % 2) % 5 == u for (a, b), n, u in zip(pairs, relation_n, relation_u)
        ),
    }

    order = "金火木水土"
    traversal = {}
    for start in (0, 15):
        for step in range(15):
            k = (start + 4 * step) % 30
            # Each stop represents the adjacent yang/yin pair.
            traversal[k] = order[step // 3]
    residue_map = "土水火木金"
    classical_table = "金火木土金火水土金木水土火木水" * 2
    nayin_rows = []
    for k in range(30):
        even, odd = 2 * k, 2 * k + 1
        total = sum(9 - j % 5 + 9 - j % 6 for j in (even, odd))
        intermediate = residue_map[(49 - total) % 5]
        literal = ELEMENTS[(ELEMENTS.index(intermediate) + 1) % 5]
        compact = order[(k + k // 3) % 5]
        counts = [(STEMS.index("庚辛戊己丙丁"[j % 6]) - j % 10) % 10 + 1 for j in (even, odd)]
        assert counts[0] == counts[1] and counts[0] % 2
        old_number = "土火水金木"[(counts[0] - 1) // 2]
        nayin_rows.append({"pair": GZ[even] + GZ[odd], "table": classical_table[k], "49": literal,
                           "traversal": traversal[k], "residue": compact, "count_stem": old_number})
    proofs = {
        "nayin": {"rows": nayin_rows, "matches_out_of_60": {
            model: 2 * sum(row[model] == row["table"] for row in nayin_rows)
            for model in ("49", "traversal", "residue", "count_stem")
        }},
        "stem": stem_result,
        "path_gains": path_gains(),
        "anchors": {
            "fixed_point_free_reflections": [c for c in range(12) if not any((c - i) % 12 == i for i in range(12))],
            "rotations_preserving_month_break": [s for s in range(12) if all(
                ((d - m) % 12 == 6) == ((d + s - (m + s)) % 12 == 6)
                for d, m in product(range(12), repeat=2))],
        },
    }
    return proofs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"algebra": algebra_census(), "liuren": liuren_census(), "zeri": zeri_census(),
              "historical_ise": ise_case()}
    assert all(n == 60 for n in result["algebra"]["nayin"]["matches_out_of_60"].values())
    assert result["liuren"]["models"]["typed_rank"]["exact"] == 720
    assert all(row["match"] for row in result["liuren"]["guide_examples"])
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(content, encoding="utf-8")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
