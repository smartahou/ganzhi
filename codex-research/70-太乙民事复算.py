"""Recompute two civilian year-count criteria from the Taiyi annual input."""

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RING = "子丑艮寅卯辰巽巳午未坤申酉戌乾亥"
CORNERS = {"乾": "东", "艮": "南", "巽": "西", "坤": "北"}
PALACE = dict(zip("子艮卯巽午坤酉乾", (8, 3, 4, 9, 2, 7, 6, 1)))
YEARS_WITH_SOUTHERN_TOUR = {1684, 1689, 1699, 1703, 1705, 1707}


def count_path(start, stop):
    cursor = RING.index(start)
    if PALACE.get(RING[cursor]) == stop:
        return stop
    value = PALACE.get(RING[cursor], 1)
    cursor = (cursor + 1) % 16
    while PALACE.get(RING[cursor]) != stop:
        value += PALACE.get(RING[cursor], 0)
        cursor = (cursor + 1) % 16
    return value


def state(year):
    i = year - 724  # The Tang year is ordinal 0 in all cycles used here.
    position = (1, 2, 3, 4, 6, 7, 8, 9)[(i // 3) % 8]
    main_eye = "申酉戌乾乾亥子丑艮寅卯辰巽巳午未坤坤"[i % 18]
    control = "寅丑子亥戌酉申未午巳辰卯"[i % 12]
    ke_eye = RING[(RING.index(main_eye) + RING.index("艮") - RING.index(control)) % 16]
    branch = "子丑寅卯辰巳午未申酉戌亥"[i % 12]
    home = next(b for b, p in PALACE.items() if p == position)
    return {"year": year, "q": i % 72 + 1, "taiyi": position, "palace": home,
            "wenchang": main_eye, "guest_eye": ke_eye, "branch": branch,
            "host_count": count_path(main_eye, position), "guest_count": count_path(ke_eye, position),
            "both_corners": home in CORNERS and main_eye in CORNERS,
            "tour_direction_if_both_corners": CORNERS.get(main_eye) if home in CORNERS else None,
            "wood_trine_year": branch in "亥卯未"}


def civic(count, branch_ok, low, triple):
    if count <= low:
        return "不举"
    if count >= 16 and (branch_ok or not triple):
        return "举"
    return "未定"


def run():
    trace = [state(year) for year in range(724, 796)]
    reference = json.loads((HERE / "太乙岁局复核数据.json").read_text(encoding="utf-8-sig"))
    check = reference["卷三立成对照"]["行"]
    assert [row["host_count"] for row in trace] == [row[5] for row in check]
    assert [row["guest_count"] for row in trace] == [row[6] for row in check]
    corner_offsets = [r["q"] for r in trace if r["both_corners"]]
    by_eye_phase = [sum(trace[i]["palace"] in CORNERS for i in range(phase, 72, 18))
                    for phase in range(18)]
    assert by_eye_phase == [2] * 18
    corners_by_pair = Counter((r["palace"], r["wenchang"]) for r in trace if r["both_corners"])
    assert corners_by_pair["乾", "乾"] == 0
    school = {}
    for role in ("host_count", "guest_count"):
        school[role] = {}
        for low, trine in ((9, False), (9, True), (5, True)):
            predictions = [civic(row[role], row["wood_trine_year"], low, trine) for row in trace]
            school[role][f"low_{low}_trine_{trine}"] = dict(Counter(predictions))
    tours = []
    for year in range(1684, 1708):
        tours.append({**state(year), "southern_tour": year in YEARS_WITH_SOUTHERN_TOUR,
                      "both_corners_phase_sensitivity": [state(year+i)["both_corners"] for i in (-1, 0, 1)]})
    return {"round": trace, "corner_offsets_1_based": corner_offsets,
            "taiyi_corner_hits_per_each_wenchang_phase_out_of_four": by_eye_phase,
            "corner_witnesses_by_exact_pair": {"/".join(pair): n for pair, n in corners_by_pair.items() if n},
            "compare_civic_thresholds": school, "kangxi_southern_tours": tours}


if __name__ == "__main__":
    (HERE / "70-太乙民事结果.json").write_text(
        json.dumps(run(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
