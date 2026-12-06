"""Executable comparisons on public Six-Ren and birth-time material."""

import argparse
import json
import math
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from ganzhi import day_ganzhi_by_jdn, gregorian_to_jdn
from sixyao import BRANCHES, STEMS, ELEMENT_OF_BRANCH, WUXING

GUI_DAY = "丑子亥亥丑子丑午卯卯"
GUI_NIGHT = "未申酉酉未申未寅巳巳"
FORWARD_PALACES = "亥子丑寅卯辰"
GENERALS = ("贵人", "螣蛇", "朱雀", "六合", "勾陈", "青龙", "天空", "白虎", "太常", "玄武", "太阴", "天后")
GZ = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
WUXING_PHASE = {element: i for i, element in enumerate(WUXING)}


def liuren_stealing(day, month_general, hour):
    shift = (BRANCHES.index(month_general) - BRANCHES.index(hour)) % 12
    heavenly = {b: BRANCHES[(i + shift) % 12] for i, b in enumerate(BRANCHES)}
    earthly = {v: k for k, v in heavenly.items()}
    day_light = hour in "卯辰巳午未申"
    noble = (GUI_DAY if day_light else GUI_NIGHT)[STEMS.index(day[0])]
    direction = 1 if earthly[noble] in FORWARD_PALACES else -1
    garnished = {name: BRANCHES[(BRANCHES.index(noble) + j * direction) % 12]
                 for j, name in enumerate(GENERALS)}
    token = garnished["玄武"]
    shadow = heavenly[token]

    def captures(on):
        elem = WUXING_PHASE[ELEMENT_OF_BRANCH[on]]
        day_index = GZ.index(day)
        return [
            {"offset": delta, "date": GZ[(day_index + delta) % 60]}
            for delta in range(1, 8)
            if (elem - ((day_index + delta) % 10) // 2) % 5 == 2
        ]

    return {"day": day, "month_general": month_general, "hour": hour, "shift": shift,
            "noble": noble, "noble_ground": earthly[noble], "order": direction,
            "xuanwu_ground": earthly[token], "xuanwu_chain": [token, shadow, heavenly[shadow]],
            "gouchen": garnished["勾陈"], "zhuque": garnished["朱雀"],
            "competing_capture_day_windows": {"capture_if_control_of_shadow": captures(shadow),
                                              "capture_if_control_of_token": captures(token)}}


def liuren_run():
    examples = [
        ("大全卷八乙卯例", "乙卯", "亥", "午", "卯", "戌"),
        ("断案金耳环", "己丑", "寅", "戌", "巳", "丑"),
        ("断案度牒", "辛卯", "酉", "辰", "卯", "戌"),
    ]
    rows = []
    for id_, day, general, hour, token, ground in examples:
        result = liuren_stealing(day, general, hour)
        rows.append({"id": id_, **result, "recorded_token": token, "recorded_ground": ground,
                     "agrees": result["xuanwu_chain"][0] == token and result["xuanwu_ground"] == ground})
    divergences = []
    for offset in range(12):
        first = BRANCHES[offset]
        candidate = liuren_stealing("乙卯", BRANCHES[(offset + 5) % 12], first)
        if candidate["xuanwu_chain"][0] != "卯":
            divergences.append([first, candidate["month_general"], candidate["xuanwu_chain"][0]])
    return {"charts": rows, "same_day_and_shift_changes_if_lighting_changes": divergences}


def qimen_arrival():
    from qimen_zhigui_propagation_20261205 import tianpan

    # Compare the two stems encoded in the reported diagram to two computed
    # rotating charts. Applying the readout to the latter is a sensitivity test.
    day = GZ.index("甲午")

    def calendar_candidates(day_stem, hour_stem):
        return [
            {"days_after_question": offset, "day": GZ[(day + offset) % 60],
             "hour": STEMS[((day + offset) % 5 * 2 + hour) % 10] + BRANCHES[hour]}
            for offset in range(7)
            if GZ[(day + offset) % 60][0] == day_stem
            for hour in range(12)
            if (offset > 0 or hour >= 3) and STEMS[((day + offset) % 5 * 2 + hour) % 10] == hour_stem
        ]

    rows = [{"chart": "QZG-22书载盘口", "ju": 1, "geng_palace": 2, "gate_palace": 7,
             "geng_over": "乙", "gate_above": "壬", "gate_below": "辛",
             "candidate_windows": calendar_candidates("乙", "辛")}]
    for ju in (1, 9):
        plate, upper = tianpan("阴", ju, "丁卯")
        ground = {palace: stem for stem, palace in plate["pos"].items()}
        geng = next(palace for palace, stem in upper.items() if stem == "庚")
        gate = plate["Pf"]
        rows.append({"chart": "同干读法外推至转盘", "ju": ju, "geng_palace": geng,
                     "gate_palace": gate, "geng_over": ground[geng],
                     "gate_above": upper[gate], "gate_below": ground[gate],
                     "candidate_windows": calendar_candidates(ground[geng], ground[gate])})
    return rows


def liuren_same_chart():
    from liuren_nine_20261203 import classify_nine

    day, general, hour = "己卯", "戌", "寅"
    rotation = (BRANCHES.index(general) - BRANCHES.index(hour)) % 12
    course = classify_nine(GZ.index(day), rotation)
    candidates = []
    for initial in "未卯":
        start = BRANCHES.index(initial)
        candidates.append([BRANCHES[(start + rotation * step) % 12] for step in range(3)])
    return {"case": "徐承局及同日时行者", "anchor": [day, general, hour], "rotation": rotation,
            "four_lessons_upper_lower": ["卯己", "亥卯", "亥卯", "未亥"],
            "competing_courses": candidates, "recorded_transmission": ["未", "卯", "亥"],
            "reconstructed": course}


def pair_boundary():
    # Both birth dates are public; the six-minute gap is a secondary report.
    # The minutes below are possible inputs, not a reconstructed birth clock.
    birth = datetime(1964, 2, 21)
    events = {"Scott_STS103": datetime(1999, 12, 19), "Mark_STS108": datetime(2001, 12, 5)}
    gong = 1
    lunar_day = 9
    assert day_ganzhi_by_jdn(gregorian_to_jdn(1964, 2, 21))[0] == "庚子"
    # Local EST, derived from project sxtwl value 1964-03-05 21:15:59 UTC+8.
    term = datetime(1964, 3, 5, 8, 15, 59)
    base_month = GZ.index("丙寅")
    age_per_day = 1 / 3
    gap = 6

    def clock_bin(m, delta=0):
        return ((m + delta + 60) // 120) % 12

    compatible = range(1440 - gap)
    literal_crossings = [m for m in compatible if clock_bin(m) != clock_bin(m + gap)]
    # Two clock anchors are illustrative. A constant 15 minute change stands
    # for a sensitivity perturbation, not an estimate of apparent solar time.
    perturbed_crossings = [m for m in compatible if clock_bin(m, -15) != clock_bin(m + gap, -15)]
    def first_age(m):
        return (term - birth - timedelta(minutes=m)).total_seconds() / 86400 * age_per_day

    age_summary = {}
    for event, when in events.items():
        age = (when - birth).days / 365.2425
        active_cycles = {math.floor((age - first_age(m)) / 10) for m in range(1440)}
        age_summary[event] = {"date": when.date().isoformat(), "age_years_approx": age,
                              "dayun_choices": [GZ[(base_month + 1 + c) % 60] for c in sorted(active_cycles)]}

    # Ziwei palace arithmetic checks the input collisions, not personality or
    # outcome. Use the natal year/month/day under the local-date convention.
    ziwei_grid = []
    for hour in range(12):
        ming = (1 + gong - hour) % 12
        shen = (1 + gong + hour) % 12
        phase_stem = (2 + (ming - 2) % 12) % 10
        gong_gz = STEMS[phase_stem] + BRANCHES[ming]
        pair = GZ.index(gong_gz) // 2
        nayin = "金火木水土"[(pair + pair // 3) % 5]
        number = " 水木金土火".index(nayin) + 1
        # The online 木三局 diagram prints 初九 under both 辰 and 寅.
        ziwei = {2: [5], 3: [4, 2], 4: [1], 5: [2], 6: [0]}[number]
        stars = [{"紫微": BRANCHES[z], "天府": BRANCHES[(4 - z) % 12]} for z in ziwei]
        # Small limit starts at 戌 for a 申子辰 male. Tai Sui branch remains
        # a separate coordinate. Keep the two major-limit anchors visible.
        time_layers = []
        for event, when in events.items():
            virtual_age = when.year - birth.year + 1   # Both dates follow lunar New Year.
            decade_phase = (virtual_age - number) // 10
            time_layers.append({"event_anchor": event, "virtual_age": virtual_age,
                                "major_ming_start": BRANCHES[(ming + decade_phase) % 12],
                                "major_adjacent_start": BRANCHES[(ming + decade_phase + 1) % 12],
                                "small": BRANCHES[(10 + virtual_age - 1) % 12],
                                "tai_sui": BRANCHES[(when.year - 4) % 12]})
        ziwei_grid.append({"hour": BRANCHES[hour], "ming": BRANCHES[ming],
                           "shen": BRANCHES[shen], "palace_pillar": gong_gz,
                           "natal_career_palace": BRANCHES[(ming - 8) % 12],
                           "lunar_day": lunar_day, "nayin": nayin, "cycle_number": number,
                           "ziwei_tianfu": stars,
                           "wenchang": BRANCHES[(10 - hour) % 12], "wenqu": BRANCHES[(4 + hour) % 12],
                           "zuofu": "辰", "youbi": "戌", "jia_birth_transforms": "廉禄破权武科阳忌",
                           "time_layers_at_event_anchors": time_layers})
    return {"clock_grid": {"cells": len(compatible), "civil_same": len(compatible) - len(literal_crossings),
                           "civil_different": len(literal_crossings),
                           "perturbed_same": len(compatible) - len(perturbed_crossings),
                           "perturbed_different": len(perturbed_crossings),
                           "crossing_start_minutes": literal_crossings, "secondary_gap_minutes": gap},
            "ziping": {"birth_date": birth.date().isoformat(), "year_month_day": ["甲辰", "丙寅", "庚子"],
                       "next_jie_EST": term.isoformat(), "possible_start_age_years": [first_age(1439), first_age(0)],
                       "exact_age_start_shift_days_for_six_minutes": 365.2425 * gap / (1440 * 3),
                       "event_day_gap": (events["Mark_STS108"] - events["Scott_STS103"]).days,
                       "event_anchors": age_summary},
            "ziwei_local_birth_date": ziwei_grid}


def main():
    cmd = argparse.ArgumentParser()
    cmd.add_argument("output", type=Path)
    args = cmd.parse_args()
    p_sharp, p_wide, p_outside = (49 / 60, 25 / 60, 1 / 60)
    narrow_gain = math.log(p_sharp / p_wide)
    narrow_loss = math.log(p_wide / p_outside)
    constraints = {"narrowing_gain_if_retained": narrow_gain, "narrowing_loss_if_removed": narrow_loss,
                   "narrowing_conditional_threshold": narrow_loss / (narrow_loss + narrow_gain),
                   "shared_probability_discordant_pair_logloss_floor": 2 * math.log(2)}
    output = {"liuren": liuren_run(), "liuren_shared_chart": liuren_same_chart(),
              "qimen": qimen_arrival(), "personal_boundary": pair_boundary(),
              "predictive_constraints": constraints}
    assert all(c["agrees"] for c in output["liuren"]["charts"])
    assert output["personal_boundary"]["clock_grid"]["civil_different"] == 72
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
