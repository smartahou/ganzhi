# -*- coding: utf-8 -*-
"""香港天文台2025年冬至一段的六壬历日复算，及《粹言》独立原例。"""

import argparse
import importlib.util
import json
from bisect import bisect_right
from collections import Counter
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path


def load_replay():
    path = Path(__file__).with_name("70-六壬失物复算.py")
    spec = importlib.util.spec_from_file_location("replay_70", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REPLAY = load_replay()
HKO = "https://www.hko.gov.hk/en/gts/astron2025/files/HKO_almanac_2025.pdf#page=20"
CASES_SOURCE = "https://luckclub.cn/daliuren/006/014/"
ORIGIN = datetime(2025, 12, 19)
MINUTES_PER_DAY = 1440
SEED_WINDOW = 5 * MINUTES_PER_DAY
TOTAL_WINDOW = 7 * MINUTES_PER_DAY
# 第19至26天的民历日柱及日出、日入（均为香港时间，单位小时分钟）。
ALMANAC = {
    19: ("壬戌", "06:57", "17:44"), 20: ("癸亥", "06:58", "17:44"),
    21: ("甲子", "06:58", "17:44"), 22: ("乙丑", "06:59", "17:45"),
    23: ("丙寅", "06:59", "17:45"), 24: ("丁卯", "07:00", "17:46"),
    25: ("戊辰", "07:00", "17:47"), 26: ("己巳", "07:01", "17:47"),
}


def clock_minutes(value):
    hour, minute = (int(part) for part in value.split(":"))
    return hour * 60 + minute


TERM = 2 * MINUTES_PER_DAY + clock_minutes("23:03")
PROFILES = {
    "中气换将·民历日界·卯酉排贵": (TERM, False, False),
    "中气换将·子初日界·卯酉排贵": (TERM, True, False),
    "中气换将·民历日界·日出入排贵": (TERM, False, True),
    "月朔民历日初提前换将": (MINUTES_PER_DAY, False, False),
    "冬至次日民历日初推迟换将": (3 * MINUTES_PER_DAY, False, False),
}
BASE_PROFILE = next(iter(PROFILES))
DAY_ADVANCE = "甲乙丙丁戊己庚辛壬癸"


def cyclical_day(civil_day):
    # 公历JDN为Python日序加1721425；同一公式应逐日匹配官方日柱。
    number = (civil_day.toordinal() + 1721425 + 49) % 60
    return DAY_ADVANCE[number % 10] + REPLAY.BRANCHES[number % 12]


@lru_cache(maxsize=None)
def calculate_plate(day, month, hour):
    plate = REPLAY.cast(day, month, hour)
    found = REPLAY.recovery(plate, "占失银")["结论"] == "有可寻证据"
    return plate, found


def calendar_state(elapsed, profile):
    term, early_day, daylight_guiren = profile
    instant = ORIGIN + timedelta(minutes=elapsed)
    civil = instant.date()
    current = instant.hour * 60 + instant.minute
    sunrise, sunset = (clock_minutes(value) for value in ALMANAC[civil.day][1:])
    visible = sunrise <= current < sunset
    day = cyclical_day(civil + timedelta(days=int(early_day and current >= 23 * 60)))
    hour = REPLAY.BRANCHES[((current + 60) // 120) % 12]
    month = "寅" if elapsed < term else "丑"
    plate, found = calculate_plate(day, month, hour)
    guiren_day = visible if daylight_guiren else hour in REPLAY.DAY_HOURS
    guiren = REPLAY.GUIREN[day[0]][not guiren_day]
    ground = REPLAY.rotate(guiren, -plate["盘差"])
    xuanwu = REPLAY.rotate(guiren, 9 if ground in "亥子丑寅卯辰" else -9)
    if not daylight_guiren:
        assert xuanwu == plate["玄武所乘"]
    aligned = xuanwu == month
    light = "昼照" if aligned and visible else "夜阻" if aligned else "未照"
    return {
        "时刻": instant.isoformat(timespec="minutes"), "日": day, "将": month, "时支": hour,
        "太阳可见": visible, "按昼贵": guiren_day, "贵人": guiren, "玄武": xuanwu,
        "盘差": plate["盘差"], "普通三传": plate["三传"],
        "判据": (light, found),
        "71时支代理": REPLAY.capture_checks(plate)["照武判据"],
    }


def run_edges(values):
    return [n for n in range(1, len(values)) if values[n - 1] != values[n]]


def horizon_quotient(values, horizon):
    changes = run_edges(values)
    groups = Counter()
    for start in range(SEED_WINDOW):
        begin = bisect_right(changes, start)
        end = bisect_right(changes, start + horizon)
        future = tuple((point - start, values[point]) for point in changes[begin:end])
        groups[(values[start], future)] += 1
    return {"最小类数": len(groups), "最大类": max(groups.values()), "单元素类": sum(size == 1 for size in groups.values())}


def horizon_table(rows):
    combined = [row["判据"] for row in rows]
    return {str(horizon): {"合看": horizon_quotient(combined, horizon),
                           "只看照武": horizon_quotient([value[0] for value in combined], horizon),
                           "只看失银": horizon_quotient([value[1] for value in combined], horizon)}
            for horizon in (0, 1, 60, 120, 720, 1440, 2880)}


def complete_separation(values, limit):
    if horizon_quotient(values, limit)["最小类数"] != SEED_WINDOW:
        return None
    low, high = 0, limit
    while low < high:
        middle = (low + high) // 2
        if horizon_quotient(values, middle)["最小类数"] == SEED_WINDOW:
            high = middle
        else:
            low = middle + 1
    return low


def schedule_audit(rows):
    edge_fields = {"日": "换日", "将": "换将", "时支": "换时支", "太阳可见": "日出入"}
    edge_counts, outcome_changes = Counter(), Counter()
    events = []
    for before, after in zip(rows[:SEED_WINDOW - 1], rows[1:SEED_WINDOW]):
        triggers = tuple(name for key, name in edge_fields.items() if before[key] != after[key])
        if not triggers:
            assert before["判据"] == after["判据"]
            continue
        name = "+".join(triggers)
        edge_counts[name] += 1
        outcome_changes[name] += before["判据"] != after["判据"]
        events.append({"动作": triggers, "前": before, "后": after})
    return {"动作次数": dict(edge_counts), "其中两判据有变化": dict(outcome_changes), "各动作": events}


def phase_witness(rows):
    first, second = TERM - 2, TERM - 1
    fields = ("日", "将", "时支", "太阳可见", "判据", "贵人", "玄武", "普通三传")
    assert all(rows[first][key] == rows[second][key] for key in fields)
    assert rows[first + 1]["判据"] != rows[second + 1]["判据"]
    return {"两起点": (rows[first], rows[second]), "同过一分钟": (rows[first + 1], rows[second + 1])}


def generates(first, second):
    elements = REPLAY.foundation.BRANCH_ELEM
    phases = REPLAY.foundation.ELEM_IDX
    return (phases[elements[REPLAY.INDEX[second]]] - phases[elements[REPLAY.INDEX[first]]]) % 5 == 1


def classical_replays():
    # 题面与原典对账分开。第3案原问题只写失窃，物品名称仅见作者解释。
    inputs = (
        ("丙申", "酉", "丑", "捕盗", "癸未"), ("壬申", "未", "午", "捕盗", "癸未"),
        ("己亥", "亥", "午", "失窃", "甲申"), ("乙亥", "未", "丑", "追问逃仆能否回", "己卯"),
    )
    checks = []
    for day, month, hour, ask, year in inputs:
        plate = REPLAY.cast(day, month, hour)
        offset = plate["盘差"]
        officer = plate["勾陈所乘"]
        suspect = plate["玄武所乘"]
        officer_yin, suspect_yin = (REPLAY.rotate(branch, offset) for branch in (officer, suspect))
        initial, _, final = plate["三传"]
        checks.append({
            "原问": ask, "年": year, "盘": plate, "复得": REPLAY.recovery(plate, ask),
            "竞争条": {
                "勾阳": officer, "武阳": suspect, "勾阴": officer_yin, "武阴": suspect_yin,
                "勾阳克武阳": REPLAY.branch_overcomes(officer, suspect),
                "勾阴克武阴": REPLAY.branch_overcomes(officer_yin, suspect_yin),
                "武阴克勾阴": REPLAY.branch_overcomes(suspect_yin, officer_yin),
                "勾阴生武阴": generates(officer_yin, suspect_yin),
                "勾坐空": plate["勾陈所临"] in plate["旬空"],
                "末传克初传": REPLAY.branch_overcomes(final, initial),
                "勾阳即太岁支": officer == year[1],
                "照武裸条件": REPLAY.capture_checks(plate)["照武裸条件"],
            },
        })
    references = (
        ("陈菱船", "子申辰", "断当下难擒、八月可获，书末称果如所占。物未载。",
         {"捕获": "后获，章末总验", "羁押": "未载", "赃物复得": "未载"}),
        ("郎应宿", "丑寅卯", "原断虽盗强而捕弱仍可获。书载九月获盗四名。物未载。",
         {"捕获": "九月获盗四名，明载", "羁押": "未载", "赃物复得": "未载"}),
        ("余三子", "巳戌卯", "原断贼获后释，赃物不归，书末仅总称果如所占。衣服、匣盒见作者取类说明。",
         {"捕获": "获，章末总验", "羁押": "后释，章末总验", "赃物复得": "未获，章末总验"}),
        ("祝慕宗", "巳亥巳", "原断逃仆不回，书末称果如所占。无赃物问题。",
         {"捕获": "未分载", "逃仆归返": "不回，章末总验", "赃物复得": "不适用"}),
    )
    for row, (name, ordinary, note, labels) in zip(checks, references):
        assert "".join(row["盘"]["三传"]) == ordinary
        row["原典核对"] = {"索引": name, "三传": ordinary, "书载": note, "分项": labels, "来源": CASES_SOURCE}
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="刷新JSON底稿")
    args = parser.parse_args()
    for day, (reference, _, _) in ALMANAC.items():
        assert cyclical_day(date(2025, 12, day)) == reference
    minutes = {name: [calendar_state(elapsed, profile) for elapsed in range(TOTAL_WINDOW)]
               for name, profile in PROFILES.items()}
    baseline = minutes[BASE_PROFILE]
    baseline_labels = [row["判据"] for row in baseline]
    brute_check = len({tuple(baseline_labels[start:start + 121]) for start in range(SEED_WINDOW)})
    assert brute_check == horizon_quotient(baseline_labels, 120)["最小类数"]
    full_horizon = complete_separation(baseline_labels, 1440)
    alternatives = {}
    for name, rows in minutes.items():
        if name == BASE_PROFILE:
            continue
        pairs = zip(baseline[:SEED_WINDOW], rows[:SEED_WINDOW])
        differences = [n for n, (base, other) in enumerate(pairs) if base["判据"] != other["判据"]]
        alternatives[name] = {"改变两判据的分钟": len(differences),
                              "独立两项": {"照武": sum(baseline[n]["判据"][0] != rows[n]["判据"][0] for n in differences),
                                         "失银": sum(baseline[n]["判据"][1] != rows[n]["判据"][1] for n in differences)},
                              "两判据合看120与1440分钟最小类数": [horizon_quotient([row["判据"] for row in rows], horizon)["最小类数"]
                                                             for horizon in (120, 1440)],
                              "例": [{"基准": baseline[n], "变化口径": rows[n]} for n in differences[:1] + differences[-1:]]}
    ox = sum(REPLAY.capture_checks(REPLAY.cast(day, "丑", hour))["照武裸条件"]
             for day in REPLAY.DAYS for hour in REPLAY.BRANCHES)
    assert ox == 0
    result = {
        "来源": HKO, "日程地点时区": "香港 UTC+08:00", "历表日干支与日出入": ALMANAC,
        "起点分钟数": SEED_WINDOW, "实际历日可观察分钟数": TOTAL_WINDOW,
        "固定地平线内的最小商": horizon_table(baseline), "日程边界": schedule_audit(baseline),
        "两判据在本窗口全部分开所需最短分钟": full_horizon,
        "最短时间前一分钟类数": horizon_quotient(baseline_labels, full_horizon - 1)["最小类数"],
        "逐分钟读出120分钟输出串的独立核对": brute_check,
        "同静态输入在等实时时长后分开": phase_witness(baseline), "不同口径对照": alternatives,
        "六十日十二时丑将裸照武数": ox,
        "基准当下标签分钟": {f"{label[0]}/{label[1]}": count
                            for label, count in sorted(Counter(row["判据"] for row in baseline[:SEED_WINDOW]).items())},
        "独立原例": classical_replays(),
    }
    if args.write:
        output = Path(__file__).with_name("72-六壬历日日程结果.json")
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    keys = ("固定地平线内的最小商", "同静态输入在等实时时长后分开", "不同口径对照")
    print(json.dumps({key: result[key] for key in keys}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
