# -*- coding: utf-8 -*-
"""香港同离散盘日程对照，以及《六壬存验》连续四案的盘与结局。"""

import argparse
import importlib.util
import json
from bisect import bisect_right
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path


def load_72():
    path = Path(__file__).with_name("72-六壬历日日程复算.py")
    spec = importlib.util.spec_from_file_location("replay_72", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BASE = load_72()
REPLAY = BASE.REPLAY
HKO24 = "https://www.hko.gov.hk/en/gts/astron2024/files/HKO_almanac_2024.pdf#page=20"
HKO25 = "https://www.hko.gov.hk/en/gts/astron2025/files/HKO_almanac_2025.pdf#page=20"
CUNYAN = "https://libokang.com/zh-hans/classics/liuren/verified-cases-preserved-in-liuren/"
DUANAN = "https://shuyuan.zhiming.life/read/六壬断案/"
BEILUE = "https://upload.wikimedia.org/wikipedia/commons/2/2a/NCL-9900009182_%E6%98%8E%E5%AD%A3%E5%8C%97%E7%95%A5_%E4%BA%8C%E5%8D%81%E5%9B%9B%E5%8D%B7_v.2.pdf#page=158"
HUOLU = "https://upload.wikimedia.org/wikipedia/commons/2/25/NLC892-411999019273-50042_%E7%88%9D%E7%81%AB%E9%8C%84_%E7%AC%AC2%E5%86%8A.pdf#page=2"
PALACE = "https://www.dpm.org.cn/court/event/159031.html"

CALENDAR = (
    (datetime(2024, 12, 20), datetime(2024, 12, 21, 17, 21),
     (("戊午", "06:58", "17:44"), ("己未", "06:58", "17:45"), ("庚申", "06:59", "17:45"))),
    (datetime(2025, 12, 15), datetime(2025, 12, 21, 23, 3),
     (("戊午", "06:55", "17:42"), ("己未", "06:56", "17:42"), ("庚申", "06:56", "17:43"))),
)
SEEDS = 24 * 60
TOTAL = 3 * SEEDS
HORIZON = 2160


def timeline(calendar, term=None, midnight_switch=True):
    start, actual_term, rows = calendar
    boundary = actual_term if term is None else term
    for day_offset, (printed, _, _) in enumerate(rows):
        assert BASE.cyclical_day(start.date() + timedelta(days=day_offset)) == printed
    for elapsed in range(TOTAL):
        instant = start + timedelta(minutes=elapsed)
        day_offset, minute = divmod(elapsed, SEEDS)
        day, sunrise, sunset = rows[day_offset]
        if not midnight_switch and minute >= 23 * 60:
            day = BASE.cyclical_day(instant.date() + timedelta(days=1))
        daylit = BASE.clock_minutes(sunrise) <= minute < BASE.clock_minutes(sunset)
        month = "寅" if instant < boundary else "丑"
        hour = REPLAY.BRANCHES[((minute + 60) // 120) % 12]
        plate, found = BASE.calculate_plate(day, month, hour)
        aligned = plate["玄武所乘"] == month
        sunlight = "昼照" if aligned and daylit else "夜阻" if aligned else "未照"
        yield {"香港时刻": instant.isoformat(timespec="minutes"), "日": day, "将": month, "时支": hour,
               "在日出入之内": daylit, "贵人": plate["贵人所乘"], "玄武": plate["玄武所乘"],
               "三传": plate["三传"], "判据": (sunlight, found)}


def boundaries(series, fields):
    for index, (before, after) in enumerate(zip(series, series[1:]), 1):
        fields_changed = tuple(field for field in fields if before[field] != after[field])
        if fields_changed:
            yield index, fields_changed


def next_at(edges, position):
    index = bisect_right(edges, (position, ("\U0010ffff",)))
    return (edges[index][0] - position, edges[index][1]) if index < len(edges) else None


def real_calendar_compare():
    early, late = (list(timeline(calendar)) for calendar in CALENDAR)
    # 仅等距挪动后一历程的换将边界，保后者日出、日入与其他实际日程。仅用于归因。
    borrowed_term = CALENDAR[1][0] + (CALENDAR[0][1] - CALENDAR[0][0])
    late_borrowing = list(timeline(CALENDAR[1], borrowed_term))
    late_with_early_sun = list(timeline((CALENDAR[1][0], CALENDAR[1][1], CALENDAR[0][2])))
    observation = ([row["判据"] for row in early], [row["判据"] for row in late])
    choices = []
    for seq in (early, late):
        choices.append((list(boundaries(seq, ("日", "将", "时支", "在日出入之内"))),
                        list(boundaries(seq, ("判据",)))))
    differing = [i for i in range(TOTAL) if observation[0][i] != observation[1][i]]
    assert differing[0] == int((CALENDAR[0][1] - CALENDAR[0][0]).total_seconds() // 60)
    assert all(row["判据"] == other["判据"] for row, other in zip(early, late_borrowing))
    assert all(row["判据"] == other["判据"] for row, other in zip(late, late_with_early_sun))
    match_counts = Counter()
    starts_by_horizon = Counter()
    for i in range(SEEDS):
        # 绝对日期只供调用日程；同一日干支、月将和时支已蕴含采用口径下整盘相同。
        if any(early[i][key] != late[i][key] for key in ("日", "将", "时支", "在日出入之内", "判据")):
            continue
        match_counts["同盘且同当下日照与判据"] += 1
        if next_at(choices[0][0], i) != next_at(choices[1][0], i):
            continue
        match_counts["再匹配下一历界种类与分钟"] += 1
        if next_at(choices[0][1], i) != next_at(choices[1][1], i):
            continue
        match_counts["再匹配下一输出跃变的分钟"] += 1
        a_first = i + next_at(choices[0][1], i)[0]
        b_first = i + next_at(choices[1][1], i)[0]
        if early[a_first]["判据"] != late[b_first]["判据"]:
            continue
        match_counts["再匹配下一次变化后输出"] += 1
        start = bisect_right(differing, i)
        if start < len(differing) and differing[start] - i <= HORIZON:
            starts_by_horizon[differing[start] - i] += 1
    witness = 23 * 60
    first_split = next(i for i in differing if i >= witness)
    delay = first_split - witness
    assert delay == 1101
    assert next_at(choices[0][0], witness) == next_at(choices[1][0], witness)
    assert next_at(choices[0][1], witness) == next_at(choices[1][1], witness)
    next_change = witness + next_at(choices[0][1], witness)[0]
    assert early[next_change]["判据"] == late[next_change]["判据"]
    assert all(early[i]["判据"] == late_borrowing[i]["判据"] for i in range(first_split + 1))
    first_actual_edges = [[(i - witness, fields) for i, fields in edge_list if witness < i <= first_split]
                          for edge_list, _ in choices]
    snapshots = {label: [early[i], late[i]] for label, i in (
        ("同盘起点", witness), ("下一次实际输出切换", next_change),
        ("首分之前一分钟", first_split - 1), ("首分", first_split),
    )}
    zi_early, zi_late = (list(timeline(c, midnight_switch=False)) for c in CALENDAR)
    zi_first_split = next(i for i in range(witness, TOTAL) if zi_early[i]["判据"] != zi_late[i]["判据"])
    same_day_variations = [i - witness for i in range(witness, first_split + 1)
                           if zi_early[i]["判据"] != early[i]["判据"]]
    return {
        "历表": [HKO24, HKO25], "历法口径": "香港UTC+08:00，民历午夜换日，卯至申排昼贵，中气换月将",
        "配对起点": SEEDS, "筛选层级": dict(match_counts),
        "严格匹配后按连续延时首分的配对数": sum(starts_by_horizon.values()),
        "最短首分的两端范围": (min(starts_by_horizon), max(starts_by_horizon)),
        "按最长观察分钟的已区分配对数": {str(h): sum(n for age, n in starts_by_horizon.items() if age <= h)
                                for h in (1, 60, 120, 720, 1080, 1101, 1200, 1440, 2160)},
        "实证起点距下一历界": next_at(choices[0][0], witness),
        "实证起点距下一输出切换": next_at(choices[0][1], witness), "实证最早输出异时距": delay,
        "从起点至各自下一次换将分钟": [int((term - start).total_seconds() // 60) - witness
                                 for start, term, _ in CALENDAR],
        "实证日程": snapshots, "各边界相对起点": first_actual_edges,
        "子初换日敏感性": {"起点": [zi_early[witness], zi_late[witness]],
                         "起点至前后历程首分分钟": zi_first_split - witness,
                         "到换将前同历期两日界判据距离起点的不同分钟": same_day_variations},
        "反事实对照": {"借前者换将时点后的首分刻": late_borrowing[first_split],
                       "借前者换将时点后与前者三日输出完全一致": True,
                       "单借前者日出入时点后与后者三日输出完全一致": True},
    }


def horse_features(plate, question):
    if question != "占失马":
        return None
    day = plate["日"]
    horse_by_day = dict(zip("子丑寅卯辰巳午未申酉戌亥", "寅亥申巳寅亥申巳寅亥申巳"))[day[1]]
    slots = set(plate["三传"] or ()) | set(plate["干支上神"])
    options = {}
    for branch in dict.fromkeys(("午", horse_by_day)):
        ground = REPLAY.rotate(branch, -plate["盘差"])
        general = next(name for name, upper in plate["天将所乘"].items() if branch == upper)
        options[branch] = {"在传或加日辰": branch in slots, "所临": ground, "所带天将": general,
                           "支旬空": branch in plate["旬空"], "下坐旬空": ground in plate["旬空"]}
    primary, moving = options["午"], options[horse_by_day]
    if moving["在传或加日辰"]:
        selection = horse_by_day
    elif primary["在传或加日辰"]:
        selection = "午"
    else:
        selection = None
    day_sequence = tuple(REPLAY.DAYS)
    n = REPLAY.DAYS[day]
    result = {"名物午": primary, "日支驿马": horse_by_day, "马星": moving,
              "由位置确定的候选": selection, "失马复得": "拒判"}
    if selection and options[selection]["支旬空"]:
        exit_offset = 10 - (n % 10)
        fill_offset = (REPLAY.INDEX[selection] - REPLAY.INDEX[day[1]]) % 12
        result.update({"失马复得": "给可寻及时间候选", "出旬": (exit_offset, day_sequence[(n + exit_offset) % 60]),
                       "同支填实": (fill_offset, day_sequence[(n + fill_offset) % 60])})
    return result


def classical_cases():
    inputs = (
        ("辛亥", "卯", "亥", "镇官占功名"), ("丙寅", "戌", "卯", "索占，原问未明"),
        ("癸卯", "卯", "申", "占失马"), ("丙午", "酉", "午", "被围，问城池安危"),
    )
    rows = []
    for day, month, hour, question in inputs:
        plate = REPLAY.cast(day, month, hour)
        rows.append({"原问": question, "盘": plate, "捕盗条件": REPLAY.capture_checks(plate),
                     "失马限题旁证": horse_features(plate, question)})
    references = (
        ("未亥卯", "原断镇官难久。书载次年五月御敌自刎。"),
        ("子未寅", "先断当朝官被参。事后才知问者为田冢宰，入狱者为其子；题面无对象。"),
        ("卯戌巳", "原断待乙巳填实，书载三日内在刘家集寻得，未记实际日支。"),
        ("申亥寅", "真定内变、燕京有虞为断语。另称京城当日已破、月余闻报；城防、陷城和收到消息分别记。"),
    )
    for row, (transmissions, note) in zip(rows, references):
        assert "".join(row["盘"]["三传"]) == transmissions
        row["原典核对"] = {"普通三传": transmissions, "书载": note, "来源": CUNYAN}
    old = REPLAY.cast("壬午", "丑", "卯")
    lost_horse = rows[2]["盘"]
    assert old["天将所乘"] == lost_horse["天将所乘"]
    assert old["天地盘"] != lost_horse["天地盘"]
    assert rows[2]["失马限题旁证"]["出旬"] == (1, "甲辰")
    assert rows[2]["失马限题旁证"]["同支填实"] == (2, "乙巳")
    assert BASE.cyclical_day(date(1644, 4, 24)) == "丙午"
    assert BASE.cyclical_day(date(1644, 4, 25)) == "丁未"
    return {
        "存验原书连续四条": rows,
        "断案同日同将时的失马与失船": {"同盘": old, "失马编码": horse_features(old, "占失马"),
                          "失马书载": "未见，果然", "失船书载": "初八东南方寻得",
                          "来源": (DUANAN + "25", DUANAN + "26")},
        "断案与存验的三案共用天将映射": lost_horse["天将所乘"],
        "史籍区分城事端点": {"北京外城": ("三月十八丙午申刻", "1644-04-24", BEILUE),
                           "史籍中的京师陷落": ("三月十九丁未", "1644-04-25", HUOLU),
                           "南京收到确信": ("四月十二", PALACE)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="更新同目录底稿")
    args = parser.parse_args()
    result = {"跨年同盘历界对照": real_calendar_compare(), "原典对象对照": classical_cases()}
    if args.write:
        Path(__file__).with_name("73-六壬历期与对象结果.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["跨年同盘历界对照"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
